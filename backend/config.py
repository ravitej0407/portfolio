"""Application settings loaded from environment variables / .env file."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _parse_origins(raw: str) -> list[str]:
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


@dataclass(frozen=True)
class Settings:
    mysql_host: str = os.getenv("MYSQL_HOST", "127.0.0.1")
    mysql_port: int = int(os.getenv("MYSQL_PORT", "3306"))
    mysql_user: str = os.getenv("MYSQL_USER", "root")
    mysql_password: str = os.getenv("MYSQL_PASSWORD", "")
    mysql_database: str = os.getenv("MYSQL_DATABASE", "portfolio_db")

    admin_api_key: str = os.getenv("ADMIN_API_KEY", "")
    ip_hash_salt: str = os.getenv("IP_HASH_SALT", "ravitejcodesphere-default-salt")

    cors_origins: tuple[str, ...] = tuple(
        _parse_origins(
            os.getenv(
                "CORS_ORIGINS",
                "http://127.0.0.1:8000,http://localhost:8000,https://ravitej0407.github.io",
            )
        )
    )

    rate_limit_max_requests: int = int(os.getenv("RATE_LIMIT_MAX_REQUESTS", "5"))
    rate_limit_window_seconds: int = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))

    # Email notification settings (Gmail SMTP with App Password)
    smtp_enabled: bool = os.getenv("SMTP_ENABLED", "true").strip().lower() in ("1", "true", "yes")
    smtp_host: str = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_user: str = os.getenv("SMTP_USER", "ravitej0407@gmail.com").strip()
    smtp_password: str = os.getenv("SMTP_PASSWORD", "").replace(" ", "").strip()
    contact_notify_email: str = os.getenv("CONTACT_NOTIFY_EMAIL", "ravitej0407@gmail.com").strip()


settings = Settings()
