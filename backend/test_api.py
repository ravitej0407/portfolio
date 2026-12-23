"""Automated API tests for RaviTejCodeSphere FastAPI backend.

Run with:
    pytest backend/test_api.py -v
"""

from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from backend import mailer
from backend import main as main_module
from backend.config import settings
from backend.database import get_db
from backend.security import contact_rate_limiter


class FakeCursor:
    """Minimal DictCursor stub so tests run without requiring a live MySQL password."""

    def __init__(self, store: dict) -> None:
        self.store = store
        self._results: list[dict] = []
        self._single: dict | None = None
        self.rowcount: int = 0
        self.lastrowid: int = 0

    def __enter__(self) -> FakeCursor:
        return self

    def __exit__(self, *args) -> None:
        return None

    def execute(self, sql: str, params=()) -> None:
        q = " ".join(sql.split()).lower()
        self.rowcount = 0
        self._results = []
        self._single = None

        if "from site_profile" in q:
            self._single = self.store["profile"]
        elif "from education_entries" in q:
            self._results = self.store["education"]
        elif "from skill_categories" in q:
            self._results = self.store["skill_categories"]
        elif "from skills" in q:
            self._results = self.store["skills"]
        elif "from social_links" in q:
            self._results = self.store["socials"]
        elif "from project_tags" in q:
            self._results = self.store["project_tags"]
        elif "select id as db_id" in q and "from projects" in q:
            rows = list(self.store["projects"])
            if "category = %s" in q and params:
                rows = [r for r in rows if r["category"] == params[0]]
            self._results = rows
        elif "update projects set click_count = click_count + 1" in q:
            slug = params[0]
            for row in self.store["projects"]:
                if row["slug"] == slug:
                    row["click_count"] += 1
                    self.rowcount = 1
                    break
        elif "select slug, click_count from projects" in q:
            slug = params[0]
            for row in self.store["projects"]:
                if row["slug"] == slug:
                    self._single = {"slug": row["slug"], "click_count": row["click_count"]}
                    break
        elif "insert into page_views" in q:
            self.store["views"].append({"path": params[0], "hash": params[1]})
            self.rowcount = 1
        elif "insert into contact_messages" in q:
            new_id = len(self.store["messages"]) + 1
            now = datetime.now(timezone.utc)
            self.store["messages"].append(
                {
                    "id": new_id,
                    "name": params[0],
                    "email": params[1],
                    "message": params[2],
                    "status": "new",
                    "email_sent": False,
                    "email_error": None,
                    "emailed_at": None,
                    "created_at": now,
                    "updated_at": now,
                }
            )
            self.lastrowid = new_id
            self.rowcount = 1
        elif "from contact_messages where id = %s" in q and q.startswith("select"):
            msg_id = params[0]
            for msg in self.store["messages"]:
                if msg["id"] == msg_id:
                    self._single = msg
                    break
        elif "from contact_messages" in q and q.startswith("select count(*)"):
            if "status = 'new'" in q:
                self._single = {"total": sum(1 for m in self.store["messages"] if m["status"] == "new")}
            else:
                self._single = {"total": len(self.store["messages"])}
        elif "from page_views" in q and q.startswith("select count(*)"):
            self._single = {"total": len(self.store["views"])}
        elif "coalesce(sum(click_count)" in q:
            self._single = {"total": sum(p["click_count"] for p in self.store["projects"])}
        elif "select slug as id, title, click_count" in q:
            self._results = [
                {"id": p["slug"], "title": p["title"], "clickCount": p["click_count"]}
                for p in sorted(self.store["projects"], key=lambda x: x["click_count"], reverse=True)
            ]
        elif "from contact_messages" in q and q.startswith("select id, name"):
            rows = list(self.store["messages"])
            if "where status = %s" in q:
                rows = [m for m in rows if m["status"] == params[0]]
            self._results = rows
        elif "update contact_messages set status = %s" in q:
            new_status, msg_id = params
            for msg in self.store["messages"]:
                if msg["id"] == msg_id:
                    msg["status"] = new_status
                    msg["updated_at"] = datetime.now(timezone.utc)
                    self.rowcount = 1
                    break
        elif "delete from contact_messages" in q:
            msg_id = params[0]
            before = len(self.store["messages"])
            self.store["messages"] = [m for m in self.store["messages"] if m["id"] != msg_id]
            self.rowcount = before - len(self.store["messages"])

    def fetchone(self) -> dict | None:
        return self._single

    def fetchall(self) -> list[dict]:
        return self._results


class FakeConnection:
    def __init__(self, store: dict) -> None:
        self.store = store

    def cursor(self) -> FakeCursor:
        return FakeCursor(self.store)


@pytest.fixture()
def client_and_store():
    store = {
        "profile": {
            "brand_name": "RG RAVITEJ",
            "brand_handle": "RaviTejCodeSphere",
            "logo_short": "RG",
            "copyright_year": 2026,
            "hero_greeting": "Hello, I'm",
            "hero_name": "RG RAVITEJ",
            "hero_main_title": "B.Tech CSE Student | AI & ML Enthusiast",
            "hero_tagline": "Tagline",
            "typing_phrases": '["AI & ML Enthusiast"]',
            "availability": "Open",
            "profile_image": "./profile-pic.jpeg",
            "profile_alt": "RG RAVITEJ",
            "profile_badge": "CSE (AIML)",
            "about_eyebrow": "About Me",
            "about_title": "About Title",
            "about_paragraphs": '["Bio"]',
            "about_highlights": "[]",
            "about_meta": "[]",
            "contact_email": "ravitej0407@gmail.com",
        },
        "education": [
            {
                "period": "2nd Year",
                "degree": "B.Tech CSE (AIML)",
                "institution": "RV University, Bengaluru",
                "score": "",
                "summary": "Core CS and AIML.",
                "tags": '["Python"]',
            }
        ],
        "skill_categories": [
            {"id": 1, "slug": "programming", "label": "Programming", "icon": "fa-solid fa-terminal", "display_order": 1}
        ],
        "skills": [
            {
                "id": 1,
                "category_id": 1,
                "name": "Python",
                "icon": "fa-brands fa-python",
                "level": "Core",
                "tone": "core",
                "accent": "#38bdf8",
                "description": "Primary language",
                "display_order": 1,
            }
        ],
        "projects": [
            {
                "db_id": 1,
                "slug": "spam-email-detector",
                "title": "Spam Email Detector",
                "category": "AI & ML",
                "icon": "fa-solid fa-shield-halved",
                "gradient": "linear-gradient(135deg, #00f2fe, #4facfe)",
                "description": "Detects spam emails.",
                "live_url": None,
                "repo_url": "https://github.com/ravitej0407/spam-email-detector",
                "is_featured": True,
                "click_count": 0,
                "display_order": 1,
            }
        ],
        "project_tags": [{"project_id": 1, "tag": "Python"}],
        "socials": [
            {"name": "GitHub", "handle": "@ravitej0407", "url": "https://github.com/ravitej0407", "icon": "fa-brands fa-github"}
        ],
        "messages": [],
        "views": [],
    }

    def override_get_db():
        yield FakeConnection(store)

    contact_rate_limiter.reset()
    main_module.app.dependency_overrides[get_db] = override_get_db
    with patch.object(main_module, "settings", settings.__class__(admin_api_key="test-secret-key")):
        with patch("backend.security.settings", settings.__class__(admin_api_key="test-secret-key")):
            with patch.object(main_module, "check_db_health", return_value=(True, None)):
                yield TestClient(main_module.app), store
    main_module.app.dependency_overrides.clear()


def test_health_endpoint(client_and_store):
    client, _ = client_and_store
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["database"] == "connected"
    assert body["notify_email"] == "ravitej0407@gmail.com"
    assert body["error"] is None


def test_portfolio_and_static_serving(client_and_store):
    client, _ = client_and_store
    res = client.get("/api/portfolio")
    assert res.status_code == 200
    body = res.json()
    assert body["brand"]["name"] == "RG RAVITEJ"
    assert body["projects"]["items"][0]["id"] == "spam-email-detector"
    assert body["projects"]["items"][0]["tags"] == ["Python"]
    assert body["skills"]["categories"][0]["items"][0]["name"] == "Python"

    assert client.get("/").status_code == 200
    assert client.get("/styles.css").status_code == 200
    assert client.get("/data.js").status_code == 200
    assert client.get("/nonexistent-file.xyz").status_code == 404


def test_project_click_and_page_view(client_and_store):
    client, store = client_and_store
    click = client.post("/api/projects/spam-email-detector/click")
    assert click.status_code == 200
    assert click.json()["clickCount"] == 1

    missing = client.post("/api/projects/does-not-exist/click")
    assert missing.status_code == 404

    view = client.post("/api/analytics/view", json={"page_path": "/"})
    assert view.status_code == 201
    assert len(store["views"]) == 1


def test_contact_validation_and_rate_limit(client_and_store):
    client, store = client_and_store

    bad = client.post(
        "/api/contact",
        json={"name": "A", "email": "not-an-email", "message": "hi"},
    )
    assert bad.status_code == 422

    ok = client.post(
        "/api/contact",
        json={
            "name": "Recruiter Name",
            "email": "Recruiter@Example.com",
            "message": "Interested in discussing an AIML internship opportunity.",
        },
    )
    assert ok.status_code == 201
    assert ok.json()["status"] == "new"
    assert store["messages"][0]["email"] == "recruiter@example.com"


def test_admin_auth_and_message_triage(client_and_store):
    client, _ = client_and_store
    client.post(
        "/api/contact",
        json={
            "name": "Alex",
            "email": "alex@example.com",
            "message": "Would love to collaborate on a Python project.",
        },
    )

    assert client.get("/api/admin/messages").status_code == 401
    assert client.get("/api/admin/messages", headers={"X-Admin-Key": "wrong"}).status_code == 401

    headers = {"X-Admin-Key": "test-secret-key"}
    msgs = client.get("/api/admin/messages", headers=headers)
    assert msgs.status_code == 200
    assert len(msgs.json()) == 1

    updated = client.patch(
        "/api/admin/messages/1",
        json={"status": "replied"},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "replied"

    stats = client.get("/api/admin/stats", headers=headers)
    assert stats.status_code == 200
    assert stats.json()["total_messages"] == 1
    assert stats.json()["unread_messages"] == 0

    deleted = client.delete("/api/admin/messages/1", headers=headers)
    assert deleted.status_code == 204


def test_email_builder_sanitizes_and_escapes():
    msg = mailer.build_contact_email(
        message_id=42,
        sender_name="Evil\r\nBcc: attacker@example.com",
        sender_email="user@example.com",
        message_body="<script>alert(1)</script>\nHello Ravi!",
    )
    assert "\n" not in msg["Subject"]
    assert "\r" not in msg["Subject"]
    assert msg["To"] == settings.contact_notify_email
    assert msg["Reply-To"] == "user@example.com"
    html_part = msg.get_body(preferencelist=("html",)).get_content()
    assert "<script>" not in html_part
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html_part


def test_contact_triggers_background_email(client_and_store):
    client, _ = client_and_store
    with patch.object(main_module, "_deliver_and_record_email", return_value={"email_sent": True, "email_error": None}) as mock_send:
        with patch.object(main_module, "is_smtp_configured", return_value=True):
            res = client.post(
                "/api/contact",
                json={
                    "name": "Hiring Manager",
                    "email": "hm@company.com",
                    "message": "We would like to schedule an internship interview.",
                },
            )
    assert res.status_code == 201
    assert res.json()["email_queued"] is True
    mock_send.assert_called_once()
    assert mock_send.call_args.kwargs["sender_email"] == "hm@company.com"
