"""MySQL connection helper using PyMySQL with parameterized queries."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pymysql
from pymysql.cursors import DictCursor

from backend.config import settings

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def _connect(*, include_database: bool = True) -> pymysql.connections.Connection:
    kwargs: dict[str, Any] = {
        "host": settings.mysql_host,
        "port": settings.mysql_port,
        "user": settings.mysql_user,
        "password": settings.mysql_password,
        "charset": "utf8mb4",
        "cursorclass": DictCursor,
        "autocommit": False,
        "connect_timeout": 5,
    }
    if include_database:
        kwargs["database"] = settings.mysql_database
    return pymysql.connect(**kwargs)


@contextmanager
def get_connection(*, include_database: bool = True) -> Generator[pymysql.connections.Connection, None, None]:
    """Context manager yielding a MySQL connection with automatic commit/rollback."""
    conn = _connect(include_database=include_database)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_db() -> Generator[pymysql.connections.Connection, None, None]:
    """FastAPI dependency yielding a transactional MySQL connection."""
    with get_connection() as conn:
        yield conn


def check_db_health() -> tuple[bool, str | None]:
    """Ping MySQL and return (is_healthy, error_message)."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1 AS ok")
                row = cursor.fetchone()
                return bool(row and row.get("ok") == 1), None
    except Exception as exc:
        return False, str(exc)


def apply_schema() -> None:
    """Create the MySQL database and tables from backend/schema.sql."""
    raw_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    # Remove single-line SQL comments before splitting statements
    cleaned_lines = [
        line for line in raw_sql.splitlines() if not line.strip().startswith("--")
    ]
    statements = [
        stmt.strip() for stmt in "\n".join(cleaned_lines).split(";") if stmt.strip()
    ]

    with get_connection(include_database=False) as conn:
        with conn.cursor() as cursor:
            for statement in statements:
                cursor.execute(statement)

    ensure_contact_email_columns()


def ensure_contact_email_columns() -> None:
    """Safely add email delivery tracking columns to existing contact_messages tables."""
    required_columns = {
        "email_sent": "BOOLEAN NOT NULL DEFAULT FALSE AFTER status",
        "email_error": "VARCHAR(255) NULL AFTER email_sent",
        "emailed_at": "TIMESTAMP NULL AFTER email_error",
    }
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT COLUMN_NAME
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'contact_messages'
                """,
                (settings.mysql_database,),
            )
            existing = {row["COLUMN_NAME"] for row in cursor.fetchall()}
            for col_name, col_def in required_columns.items():
                if col_name not in existing:
                    cursor.execute(
                        f"ALTER TABLE contact_messages ADD COLUMN {col_name} {col_def}"
                    )
