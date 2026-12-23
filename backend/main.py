"""RaviTejCodeSphere — FastAPI + MySQL Backend API.

Run locally from the portfolio root folder:
    uvicorn backend.main:app --reload

Interactive API docs:
    http://127.0.0.1:8000/docs
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import pymysql
from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from backend.config import BASE_DIR, settings
from backend.database import check_db_health, get_connection, get_db
from backend.mailer import is_smtp_configured, send_contact_notification, send_test_email
from backend.schemas import (
    AdminStatsOut,
    ContactCreate,
    ContactCreateResponse,
    ContactMessageOut,
    ContactStatusUpdate,
    MessageStatus,
    PageViewCreate,
    ProjectClickResponse,
    ProjectCreate,
    ProjectOut,
    ProjectUpdate,
    SkillCreate,
)
from backend.security import enforce_contact_rate_limit, hash_ip, verify_admin_key

app = FastAPI(
    title="RaviTejCodeSphere Portfolio API",
    description="FastAPI + MySQL backend serving portfolio data, contact submissions, admin triage, and analytics.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Accept", "X-Admin-Key"],
)


def _decode_json(value: Any, fallback: Any) -> Any:
    if value is None:
        return fallback
    if isinstance(value, (list, dict)):
        return value
    try:
        return json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return fallback


def _fetch_projects(
    cursor: pymysql.cursors.DictCursor,
    *,
    category: str | None = None,
    featured_only: bool = True,
) -> list[dict[str, Any]]:
    clauses: list[str] = []
    params: list[Any] = []

    if featured_only:
        clauses.append("is_featured = TRUE")
    if category:
        clauses.append("category = %s")
        params.append(category)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    cursor.execute(
        f"""
        SELECT id AS db_id, slug, title, category, icon, gradient, description,
               live_url, repo_url, is_featured, click_count, display_order
        FROM projects
        {where_sql}
        ORDER BY display_order ASC, id ASC
        """,
        tuple(params),
    )
    rows = cursor.fetchall()
    if not rows:
        return []

    project_ids = [row["db_id"] for row in rows]
    placeholders = ", ".join(["%s"] * len(project_ids))
    cursor.execute(
        f"SELECT project_id, tag FROM project_tags WHERE project_id IN ({placeholders}) ORDER BY id ASC",
        tuple(project_ids),
    )
    tags_map: dict[int, list[str]] = defaultdict(list)
    for tag_row in cursor.fetchall():
        tags_map[tag_row["project_id"]].append(tag_row["tag"])

    return [
        {
            "id": row["slug"],
            "title": row["title"],
            "category": row["category"],
            "icon": row["icon"],
            "gradient": row["gradient"],
            "description": row["description"],
            "tags": tags_map[row["db_id"]],
            "liveUrl": row["live_url"] or "",
            "repoUrl": row["repo_url"] or "",
            "isFeatured": bool(row["is_featured"]),
            "displayOrder": row["display_order"],
            "clickCount": row["click_count"],
        }
        for row in rows
    ]


def _fetch_skills(cursor: pymysql.cursors.DictCursor) -> list[dict[str, Any]]:
    cursor.execute(
        """
        SELECT id, slug, label, icon, display_order
        FROM skill_categories
        ORDER BY display_order ASC, id ASC
        """
    )
    categories = cursor.fetchall()
    if not categories:
        return []

    cursor.execute(
        """
        SELECT id, category_id, name, icon, level, tone, accent, description, display_order
        FROM skills
        ORDER BY display_order ASC, id ASC
        """
    )
    skills_by_cat: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for row in cursor.fetchall():
        skills_by_cat[row["category_id"]].append(
            {
                "id": row["id"],
                "name": row["name"],
                "icon": row["icon"],
                "level": row["level"],
                "tone": row["tone"],
                "accent": row["accent"],
                "description": row["description"],
            }
        )

    return [
        {
            "id": cat["slug"],
            "label": cat["label"],
            "icon": cat["icon"],
            "items": skills_by_cat[cat["id"]],
        }
        for cat in categories
    ]


def _fetch_education(cursor: pymysql.cursors.DictCursor) -> list[dict[str, Any]]:
    cursor.execute(
        """
        SELECT period, degree, institution, score, summary, tags
        FROM education_entries
        ORDER BY display_order ASC, id ASC
        """
    )
    return [
        {
            "period": row["period"],
            "degree": row["degree"],
            "institution": row["institution"],
            "score": row["score"] or "",
            "summary": row["summary"],
            "tags": _decode_json(row["tags"], []),
            "isTemplate": False,
        }
        for row in cursor.fetchall()
    ]


def _fetch_socials(cursor: pymysql.cursors.DictCursor) -> list[dict[str, Any]]:
    cursor.execute(
        """
        SELECT name, handle, url, icon
        FROM social_links
        ORDER BY display_order ASC, id ASC
        """
    )
    return list(cursor.fetchall())


# ---------------------------------------------------------
# Health & Public Portfolio Endpoints
# ---------------------------------------------------------
@app.get("/api/health", tags=["System"])
def health_check() -> dict[str, Any]:
    db_ok, db_error = check_db_health()
    return {
        "status": "ok" if db_ok else "degraded",
        "database": "connected" if db_ok else "unreachable",
        "email": "configured" if is_smtp_configured() else "not_configured",
        "notify_email": settings.contact_notify_email,
        "error": db_error,
    }


@app.get("/api/portfolio", tags=["Portfolio"])
def get_portfolio(conn: pymysql.connections.Connection = Depends(get_db)) -> dict[str, Any]:
    """Return full portfolio payload so React can hydrate everything in one call."""
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM site_profile WHERE id = 1")
        profile = cursor.fetchone()
        education = _fetch_education(cursor)
        skills = _fetch_skills(cursor)
        projects = _fetch_projects(cursor, featured_only=True)
        socials = _fetch_socials(cursor)

    payload: dict[str, Any] = {
        "education": {"items": education},
        "skills": {"categories": skills},
        "projects": {"items": projects},
        "socials": socials,
    }

    if profile:
        payload["brand"] = {
            "name": profile["brand_name"],
            "handle": profile["brand_handle"],
            "logoShort": profile["logo_short"],
            "year": profile["copyright_year"],
        }
        payload["hero"] = {
            "greeting": profile["hero_greeting"],
            "name": profile["hero_name"],
            "mainTitle": profile["hero_main_title"],
            "tagline": profile["hero_tagline"],
            "typingPhrases": _decode_json(profile["typing_phrases"], []),
            "availability": profile["availability"],
            "profileImage": profile["profile_image"],
            "profileAlt": profile["profile_alt"],
            "profileBadge": profile["profile_badge"],
        }
        payload["about"] = {
            "eyebrow": profile["about_eyebrow"],
            "title": profile["about_title"],
            "paragraphs": _decode_json(profile["about_paragraphs"], []),
            "highlights": _decode_json(profile["about_highlights"], []),
            "meta": _decode_json(profile["about_meta"], []),
        }
        payload["contact"] = {"email": profile["contact_email"]}

    return payload


@app.get("/api/projects", response_model=list[ProjectOut], tags=["Portfolio"])
def list_projects(
    category: str | None = Query(default=None, max_length=80),
    include_all: bool = Query(default=False),
    conn: pymysql.connections.Connection = Depends(get_db),
) -> list[dict[str, Any]]:
    with conn.cursor() as cursor:
        return _fetch_projects(cursor, category=category, featured_only=not include_all)


@app.get("/api/projects/{slug}", response_model=ProjectOut, tags=["Portfolio"])
def get_project(slug: str, conn: pymysql.connections.Connection = Depends(get_db)) -> dict[str, Any]:
    with conn.cursor() as cursor:
        projects = _fetch_projects(cursor, featured_only=False)
    for project in projects:
        if project["id"] == slug:
            return project
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")


@app.post("/api/projects/{slug}/click", response_model=ProjectClickResponse, tags=["Analytics"])
def record_project_click(
    slug: str,
    conn: pymysql.connections.Connection = Depends(get_db),
) -> dict[str, Any]:
    with conn.cursor() as cursor:
        cursor.execute(
            "UPDATE projects SET click_count = click_count + 1 WHERE slug = %s",
            (slug,),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
        cursor.execute("SELECT slug, click_count FROM projects WHERE slug = %s", (slug,))
        row = cursor.fetchone()
    return {"id": row["slug"], "clickCount": row["click_count"]}


@app.get("/api/skills", tags=["Portfolio"])
def list_skills(conn: pymysql.connections.Connection = Depends(get_db)) -> list[dict[str, Any]]:
    with conn.cursor() as cursor:
        return _fetch_skills(cursor)


@app.get("/api/education", tags=["Portfolio"])
def list_education(conn: pymysql.connections.Connection = Depends(get_db)) -> list[dict[str, Any]]:
    with conn.cursor() as cursor:
        return _fetch_education(cursor)


@app.get("/api/socials", tags=["Portfolio"])
def list_socials(conn: pymysql.connections.Connection = Depends(get_db)) -> list[dict[str, Any]]:
    with conn.cursor() as cursor:
        return _fetch_socials(cursor)


@app.post("/api/analytics/view", status_code=status.HTTP_201_CREATED, tags=["Analytics"])
def record_page_view(
    payload: PageViewCreate,
    request: Request,
    conn: pymysql.connections.Connection = Depends(get_db),
) -> dict[str, bool]:
    visitor_hash = hash_ip(request.client.host if request.client else None)
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO page_views (page_path, visitor_hash) VALUES (%s, %s)",
            (payload.page_path[:160], visitor_hash),
        )
    return {"recorded": True}


def _deliver_and_record_email(
    *,
    message_id: int,
    sender_name: str,
    sender_email: str,
    message_body: str,
    submitted_at: Any,
) -> dict[str, Any]:
    """Send contact email via SMTP and persist delivery status in MySQL."""
    result = send_contact_notification(
        message_id=message_id,
        sender_name=sender_name,
        sender_email=sender_email,
        message_body=message_body,
        submitted_at=submitted_at,
    )
    try:
        with get_connection() as bg_conn:
            with bg_conn.cursor() as cursor:
                if result.sent:
                    cursor.execute(
                        """
                        UPDATE contact_messages
                        SET email_sent = TRUE, email_error = NULL, emailed_at = CURRENT_TIMESTAMP
                        WHERE id = %s
                        """,
                        (message_id,),
                    )
                else:
                    cursor.execute(
                        """
                        UPDATE contact_messages
                        SET email_sent = FALSE, email_error = %s
                        WHERE id = %s
                        """,
                        ((result.error or "Unknown email error")[:255], message_id),
                    )
    except Exception:
        pass
    return {"email_sent": result.sent, "email_error": result.error}


# ---------------------------------------------------------
# Contact Submission (Public, Validated & Rate-Limited)
# ---------------------------------------------------------
@app.post(
    "/api/contact",
    response_model=ContactCreateResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Contact"],
)
def submit_contact(
    payload: ContactCreate,
    request: Request,
    background_tasks: BackgroundTasks,
    conn: pymysql.connections.Connection = Depends(get_db),
) -> dict[str, Any]:
    enforce_contact_rate_limit(request)
    ip_digest = hash_ip(request.client.host if request.client else None)

    with conn.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO contact_messages (name, email, message, status, email_sent, ip_hash)
            VALUES (%s, %s, %s, 'new', FALSE, %s)
            """,
            (payload.name, payload.email, payload.message, ip_digest),
        )
        new_id = cursor.lastrowid
        cursor.execute(
            "SELECT id, status, message, created_at FROM contact_messages WHERE id = %s",
            (new_id,),
        )
        row = cursor.fetchone()

    email_queued = is_smtp_configured()
    background_tasks.add_task(
        _deliver_and_record_email,
        message_id=row["id"],
        sender_name=payload.name,
        sender_email=payload.email,
        message_body=payload.message,
        submitted_at=row["created_at"],
    )

    return {
        "id": row["id"],
        "status": row["status"],
        "email_sent": False,
        "email_queued": email_queued,
        "message": "Message sent successfully! I'll get back to you soon.",
        "created_at": row["created_at"],
    }


# ---------------------------------------------------------
# Admin Endpoints (Require `X-Admin-Key` header)
# ---------------------------------------------------------
@app.get(
    "/api/admin/stats",
    response_model=AdminStatsOut,
    tags=["Admin"],
    dependencies=[Depends(verify_admin_key)],
)
def admin_stats(conn: pymysql.connections.Connection = Depends(get_db)) -> dict[str, Any]:
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS total FROM page_views")
        total_views = int(cursor.fetchone()["total"])

        cursor.execute("SELECT COUNT(*) AS total FROM page_views WHERE DATE(created_at) = CURDATE()")
        today_views = int(cursor.fetchone()["total"])

        cursor.execute("SELECT COUNT(*) AS total FROM contact_messages")
        total_messages = int(cursor.fetchone()["total"])

        cursor.execute("SELECT COUNT(*) AS total FROM contact_messages WHERE status = 'new'")
        unread_messages = int(cursor.fetchone()["total"])

        cursor.execute("SELECT COALESCE(SUM(click_count), 0) AS total FROM projects")
        total_clicks = int(cursor.fetchone()["total"])

        cursor.execute(
            """
            SELECT slug AS id, title, click_count AS clickCount
            FROM projects
            ORDER BY click_count DESC, display_order ASC
            LIMIT 5
            """
        )
        top_projects = list(cursor.fetchall())

    return {
        "total_page_views": total_views,
        "today_page_views": today_views,
        "total_messages": total_messages,
        "unread_messages": unread_messages,
        "total_project_clicks": total_clicks,
        "top_projects": top_projects,
    }


@app.get(
    "/api/admin/messages",
    response_model=list[ContactMessageOut],
    tags=["Admin"],
    dependencies=[Depends(verify_admin_key)],
)
def admin_list_messages(
    status_filter: MessageStatus | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    conn: pymysql.connections.Connection = Depends(get_db),
) -> list[dict[str, Any]]:
    with conn.cursor() as cursor:
        if status_filter:
            cursor.execute(
                """
                SELECT id, name, email, message, status, email_sent, email_error, emailed_at, created_at, updated_at
                FROM contact_messages
                WHERE status = %s
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
                """,
                (status_filter, limit, offset),
            )
        else:
            cursor.execute(
                """
                SELECT id, name, email, message, status, email_sent, email_error, emailed_at, created_at, updated_at
                FROM contact_messages
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
                """,
                (limit, offset),
            )
        return list(cursor.fetchall())


@app.patch(
    "/api/admin/messages/{message_id}",
    response_model=ContactMessageOut,
    tags=["Admin"],
    dependencies=[Depends(verify_admin_key)],
)
def admin_update_message_status(
    message_id: int,
    payload: ContactStatusUpdate,
    conn: pymysql.connections.Connection = Depends(get_db),
) -> dict[str, Any]:
    with conn.cursor() as cursor:
        cursor.execute(
            "UPDATE contact_messages SET status = %s WHERE id = %s",
            (payload.status, message_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found.")
        cursor.execute(
            """
            SELECT id, name, email, message, status, email_sent, email_error, emailed_at, created_at, updated_at
            FROM contact_messages
            WHERE id = %s
            """,
            (message_id,),
        )
        return cursor.fetchone()


@app.post(
    "/api/admin/messages/{message_id}/resend-email",
    tags=["Admin"],
    dependencies=[Depends(verify_admin_key)],
)
def admin_resend_message_email(
    message_id: int,
    conn: pymysql.connections.Connection = Depends(get_db),
) -> dict[str, Any]:
    """Retry forwarding a saved contact message to CONTACT_NOTIFY_EMAIL."""
    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT id, name, email, message, created_at FROM contact_messages WHERE id = %s",
            (message_id,),
        )
        row = cursor.fetchone()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found.")

    result = _deliver_and_record_email(
        message_id=row["id"],
        sender_name=row["name"],
        sender_email=row["email"],
        message_body=row["message"],
        submitted_at=row["created_at"],
    )
    if not result["email_sent"]:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=result["email_error"] or "Failed to send email.",
        )
    return {
        "id": row["id"],
        "sent_to": settings.contact_notify_email,
        "email_sent": True,
    }


@app.post(
    "/api/admin/test-email",
    tags=["Admin"],
    dependencies=[Depends(verify_admin_key)],
)
def admin_send_test_email() -> dict[str, Any]:
    """Verify Gmail SMTP settings by sending a test message to CONTACT_NOTIFY_EMAIL."""
    result = send_test_email()
    if not result.sent:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=result.error or "Failed to send test email.",
        )
    return {"sent_to": settings.contact_notify_email, "email_sent": True}


@app.delete(
    "/api/admin/messages/{message_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Admin"],
    dependencies=[Depends(verify_admin_key)],
)
def admin_delete_message(
    message_id: int,
    conn: pymysql.connections.Connection = Depends(get_db),
) -> None:
    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM contact_messages WHERE id = %s", (message_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found.")


@app.post(
    "/api/admin/projects",
    response_model=ProjectOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Admin"],
    dependencies=[Depends(verify_admin_key)],
)
def admin_create_project(
    payload: ProjectCreate,
    conn: pymysql.connections.Connection = Depends(get_db),
) -> dict[str, Any]:
    with conn.cursor() as cursor:
        try:
            cursor.execute(
                """
                INSERT INTO projects (
                    slug, title, category, icon, gradient, description,
                    live_url, repo_url, is_featured, display_order
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    payload.id,
                    payload.title,
                    payload.category,
                    payload.icon,
                    payload.gradient,
                    payload.description,
                    payload.liveUrl or None,
                    payload.repoUrl or None,
                    payload.isFeatured,
                    payload.displayOrder,
                ),
            )
        except pymysql.err.IntegrityError as exc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Project '{payload.id}' already exists.",
            ) from exc

        project_id = cursor.lastrowid
        for tag in dict.fromkeys(t.strip() for t in payload.tags if t.strip()):
            cursor.execute(
                "INSERT IGNORE INTO project_tags (project_id, tag) VALUES (%s, %s)",
                (project_id, tag),
            )

        projects = _fetch_projects(cursor, featured_only=False)
    for project in projects:
        if project["id"] == payload.id:
            return project
    raise HTTPException(status_code=500, detail="Created project could not be reloaded.")


@app.put(
    "/api/admin/projects/{slug}",
    response_model=ProjectOut,
    tags=["Admin"],
    dependencies=[Depends(verify_admin_key)],
)
def admin_update_project(
    slug: str,
    payload: ProjectUpdate,
    conn: pymysql.connections.Connection = Depends(get_db),
) -> dict[str, Any]:
    column_map = {
        "title": "title",
        "category": "category",
        "icon": "icon",
        "gradient": "gradient",
        "description": "description",
        "liveUrl": "live_url",
        "repoUrl": "repo_url",
        "isFeatured": "is_featured",
        "displayOrder": "display_order",
    }
    updates = payload.model_dump(exclude_unset=True)
    tags = updates.pop("tags", None)

    with conn.cursor() as cursor:
        cursor.execute("SELECT id FROM projects WHERE slug = %s", (slug,))
        existing = cursor.fetchone()
        if not existing:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
        project_id = existing["id"]

        if updates:
            set_clauses = []
            params = []
            for key, value in updates.items():
                col = column_map[key]
                set_clauses.append(f"{col} = %s")
                params.append(value or None if key in ("liveUrl", "repoUrl") else value)
            params.append(slug)
            cursor.execute(
                f"UPDATE projects SET {', '.join(set_clauses)} WHERE slug = %s",
                tuple(params),
            )

        if tags is not None:
            cursor.execute("DELETE FROM project_tags WHERE project_id = %s", (project_id,))
            for tag in dict.fromkeys(t.strip() for t in tags if t.strip()):
                cursor.execute(
                    "INSERT IGNORE INTO project_tags (project_id, tag) VALUES (%s, %s)",
                    (project_id, tag),
                )

        projects = _fetch_projects(cursor, featured_only=False)
    for project in projects:
        if project["id"] == slug:
            return project
    raise HTTPException(status_code=404, detail="Project not found.")


@app.delete(
    "/api/admin/projects/{slug}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Admin"],
    dependencies=[Depends(verify_admin_key)],
)
def admin_delete_project(
    slug: str,
    conn: pymysql.connections.Connection = Depends(get_db),
) -> None:
    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM projects WHERE slug = %s", (slug,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")


@app.post(
    "/api/admin/skills",
    status_code=status.HTTP_201_CREATED,
    tags=["Admin"],
    dependencies=[Depends(verify_admin_key)],
)
def admin_create_skill(
    payload: SkillCreate,
    conn: pymysql.connections.Connection = Depends(get_db),
) -> dict[str, Any]:
    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT id FROM skill_categories WHERE slug = %s",
            (payload.categorySlug,),
        )
        cat = cursor.fetchone()
        if not cat:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Skill category '{payload.categorySlug}' not found.",
            )
        try:
            cursor.execute(
                """
                INSERT INTO skills (category_id, name, icon, level, tone, accent, description, display_order)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    cat["id"],
                    payload.name,
                    payload.icon,
                    payload.level,
                    payload.tone,
                    payload.accent,
                    payload.description,
                    payload.displayOrder,
                ),
            )
        except pymysql.err.IntegrityError as exc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Skill '{payload.name}' already exists in '{payload.categorySlug}'.",
            ) from exc
        return {"id": cursor.lastrowid, "name": payload.name, "category": payload.categorySlug}


@app.delete(
    "/api/admin/skills/{skill_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Admin"],
    dependencies=[Depends(verify_admin_key)],
)
def admin_delete_skill(
    skill_id: int,
    conn: pymysql.connections.Connection = Depends(get_db),
) -> None:
    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM skills WHERE id = %s", (skill_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found.")


# ---------------------------------------------------------
# Static Frontend Serving (Single-Origin Local Experience)
# ---------------------------------------------------------
ALLOWED_STATIC_FILES = {
    "index.html": BASE_DIR / "index.html",
    "styles.css": BASE_DIR / "styles.css",
    "data.js": BASE_DIR / "data.js",
    "profile-pic.jpeg": BASE_DIR / "profile-pic.jpeg",
}


@app.get("/", include_in_schema=False)
def serve_index() -> FileResponse:
    index_path: Path = ALLOWED_STATIC_FILES["index.html"]
    return FileResponse(index_path)


@app.get("/{filename}", include_in_schema=False)
def serve_static_asset(filename: str) -> FileResponse:
    target = ALLOWED_STATIC_FILES.get(filename)
    if target is None or not target.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found.")
    return FileResponse(target)
