"""Security helpers: admin API key check, IP hashing, and rate limiting."""

from __future__ import annotations

import hashlib
import hmac
import threading
import time
from collections import defaultdict, deque

from fastapi import Header, HTTPException, Request, status

from backend.config import settings


def hash_ip(ip_address: str | None) -> str | None:
    """Create a salted SHA-256 hash so raw visitor IPs are never persisted."""
    if not ip_address:
        return None
    raw = f"{settings.ip_hash_salt}:{ip_address}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def verify_admin_key(x_admin_key: str | None = Header(default=None, alias="X-Admin-Key")) -> str:
    """Protect /api/admin/* endpoints using the X-Admin-Key header."""
    if not settings.admin_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ADMIN_API_KEY is not configured in .env.",
        )
    if not x_admin_key or not hmac.compare_digest(x_admin_key, settings.admin_api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-Admin-Key header.",
        )
    return x_admin_key


class SlidingWindowRateLimiter:
    """Lightweight in-memory rate limiter for contact submissions."""

    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str) -> None:
        now = time.monotonic()
        cutoff = now - self.window_seconds

        with self._lock:
            bucket = self._hits[key]
            while bucket and bucket[0] < cutoff:
                bucket.popleft()
            if len(bucket) >= self.max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many messages sent recently. Please wait a minute and try again.",
                )
            bucket.append(now)

    def reset(self) -> None:
        """Clear stored hits (used by automated tests)."""
        with self._lock:
            self._hits.clear()


contact_rate_limiter = SlidingWindowRateLimiter(
    max_requests=settings.rate_limit_max_requests,
    window_seconds=settings.rate_limit_window_seconds,
)


def enforce_contact_rate_limit(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    contact_rate_limiter.check(client_ip)
