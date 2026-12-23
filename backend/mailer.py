"""Email notification helper (SMTP with STARTTLS, Gmail-ready).

Uses Python's built-in `smtplib` and `email.message.EmailMessage` so no extra
packages are required. For Gmail, generate a 16-character App Password at
https://myaccount.google.com/apppasswords and put it in `.env` as SMTP_PASSWORD.
"""

from __future__ import annotations

import html
import logging
import smtplib
from dataclasses import dataclass
from datetime import datetime, timezone
from email.message import EmailMessage

from backend.config import settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class EmailResult:
    sent: bool
    error: str | None = None


def _sanitize_header(value: str) -> str:
    """Prevent email header injection by removing CR/LF characters."""
    return value.replace("\r", " ").replace("\n", " ").strip()


def is_smtp_configured() -> bool:
    return bool(
        settings.smtp_enabled
        and settings.smtp_host
        and settings.smtp_user
        and settings.smtp_password
        and settings.contact_notify_email
    )


def build_contact_email(
    *,
    message_id: int,
    sender_name: str,
    sender_email: str,
    message_body: str,
    submitted_at: datetime | None = None,
) -> EmailMessage:
    """Build a multipart (plain text + HTML) notification email."""
    safe_name = _sanitize_header(sender_name)
    safe_email = _sanitize_header(sender_email)
    timestamp = (submitted_at or datetime.now(timezone.utc)).strftime("%Y-%m-%d %H:%M UTC")

    msg = EmailMessage()
    msg["Subject"] = f"[RaviTejCodeSphere] New message from {safe_name}"
    msg["From"] = settings.smtp_user
    msg["To"] = settings.contact_notify_email
    msg["Reply-To"] = safe_email

    plain_text = (
        f"New contact message received on RaviTejCodeSphere\n"
        f"-------------------------------------------------\n"
        f"Reference ID : #{message_id}\n"
        f"Name         : {safe_name}\n"
        f"Email        : {safe_email}\n"
        f"Submitted At : {timestamp}\n\n"
        f"Message:\n{message_body}\n\n"
        f"Reply directly to this email to respond to {safe_name}."
    )
    msg.set_content(plain_text)

    escaped_name = html.escape(safe_name)
    escaped_email = html.escape(safe_email)
    escaped_body = html.escape(message_body).replace("\n", "<br>")

    html_body = f"""\
<!DOCTYPE html>
<html>
  <body style="margin:0;padding:24px;background:#07131a;font-family:Arial,sans-serif;color:#eef6f9;">
    <div style="max-width:600px;margin:0 auto;background:#0e222d;border:1px solid rgba(0,242,254,0.28);border-radius:16px;padding:24px;">
      <p style="margin:0 0 6px;color:#00f2fe;font-size:12px;letter-spacing:1.2px;text-transform:uppercase;font-weight:bold;">
        RaviTejCodeSphere &bull; Portfolio Contact
      </p>
      <h2 style="margin:0 0 18px;font-size:20px;color:#ffffff;">
        New message from {escaped_name}
      </h2>
      <table style="width:100%;border-collapse:collapse;margin-bottom:18px;font-size:14px;">
        <tr>
          <td style="padding:6px 0;color:#8bb0bf;width:120px;">Reference ID</td>
          <td style="padding:6px 0;color:#eef6f9;">#{message_id}</td>
        </tr>
        <tr>
          <td style="padding:6px 0;color:#8bb0bf;">Sender</td>
          <td style="padding:6px 0;color:#eef6f9;">{escaped_name}</td>
        </tr>
        <tr>
          <td style="padding:6px 0;color:#8bb0bf;">Reply-To</td>
          <td style="padding:6px 0;"><a href="mailto:{escaped_email}" style="color:#00f2fe;">{escaped_email}</a></td>
        </tr>
        <tr>
          <td style="padding:6px 0;color:#8bb0bf;">Received</td>
          <td style="padding:6px 0;color:#eef6f9;">{timestamp}</td>
        </tr>
      </table>
      <div style="background:#081821;border:1px solid rgba(148,224,240,0.16);border-radius:12px;padding:16px;line-height:1.6;font-size:14px;color:#eef6f9;">
        {escaped_body}
      </div>
      <p style="margin:18px 0 0;font-size:12px;color:#8bb0bf;">
        Hit <strong>Reply</strong> in your inbox to respond directly to {escaped_name}.
      </p>
    </div>
  </body>
</html>
"""
    msg.add_alternative(html_body, subtype="html")
    return msg


def send_email_message(msg: EmailMessage) -> EmailResult:
    """Send an EmailMessage using configured SMTP credentials."""
    if not is_smtp_configured():
        return EmailResult(
            sent=False,
            error="SMTP not configured. Set SMTP_USER and SMTP_PASSWORD (Gmail App Password) in .env.",
        )

    try:
        if settings.smtp_port == 465:
            with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port, timeout=15) as server:
                server.login(settings.smtp_user, settings.smtp_password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(settings.smtp_user, settings.smtp_password)
                server.send_message(msg)
        return EmailResult(sent=True)
    except Exception as exc:
        err = f"{type(exc).__name__}: {exc}"[:250]
        logger.warning("Failed to send notification email: %s", err)
        return EmailResult(sent=False, error=err)


def send_contact_notification(
    *,
    message_id: int,
    sender_name: str,
    sender_email: str,
    message_body: str,
    submitted_at: datetime | None = None,
) -> EmailResult:
    """Build and send a contact form notification to the owner email."""
    msg = build_contact_email(
        message_id=message_id,
        sender_name=sender_name,
        sender_email=sender_email,
        message_body=message_body,
        submitted_at=submitted_at,
    )
    return send_email_message(msg)


def send_test_email() -> EmailResult:
    """Send a short test email to confirm Gmail SMTP configuration works."""
    msg = EmailMessage()
    msg["Subject"] = "[RaviTejCodeSphere] SMTP test successful"
    msg["From"] = settings.smtp_user
    msg["To"] = settings.contact_notify_email
    msg.set_content(
        "Your FastAPI + MySQL portfolio backend is configured correctly to forward "
        "contact form messages to this email address."
    )
    return send_email_message(msg)
