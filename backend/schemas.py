"""Pydantic v2 request and response schemas."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
SLUG_REGEX = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

MessageStatus = Literal["new", "read", "replied", "archived"]
SkillTone = Literal["core", "working", "project", "next"]


# ---------------------------------------------------------
# Contact Form Schemas
# ---------------------------------------------------------
class ContactCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=160)
    message: str = Field(..., min_length=10, max_length=3000)

    @field_validator("name", "message")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty or whitespace only.")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Please enter a valid email address.")
        return cleaned


class ContactCreateResponse(BaseModel):
    id: int
    status: MessageStatus
    email_sent: bool = False
    email_queued: bool = False
    message: str
    created_at: datetime


class ContactMessageOut(BaseModel):
    id: int
    name: str
    email: str
    message: str
    status: MessageStatus
    email_sent: bool = False
    email_error: str | None = None
    emailed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class ContactStatusUpdate(BaseModel):
    status: MessageStatus


# ---------------------------------------------------------
# Project Schemas
# ---------------------------------------------------------
class ProjectBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=160)
    category: str = Field(..., min_length=2, max_length=80)
    icon: str = Field(default="fa-solid fa-code", max_length=80)
    gradient: str = Field(
        default="linear-gradient(135deg, rgba(0, 242, 254, 0.24), rgba(59, 130, 246, 0.22))",
        max_length=255,
    )
    description: str = Field(..., min_length=10, max_length=1500)
    liveUrl: str = Field(default="", max_length=255)
    repoUrl: str = Field(default="", max_length=255)
    tags: list[str] = Field(default_factory=list, max_length=10)
    isFeatured: bool = True
    displayOrder: int = Field(default=0, ge=0, le=999)


class ProjectCreate(ProjectBase):
    id: str = Field(..., min_length=2, max_length=100, description="URL-safe slug")

    @field_validator("id")
    @classmethod
    def validate_slug(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not SLUG_REGEX.match(cleaned):
            raise ValueError("Project id must be a lowercase hyphenated slug (e.g. my-app).")
        return cleaned


class ProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=160)
    category: str | None = Field(default=None, min_length=2, max_length=80)
    icon: str | None = Field(default=None, max_length=80)
    gradient: str | None = Field(default=None, max_length=255)
    description: str | None = Field(default=None, min_length=10, max_length=1500)
    liveUrl: str | None = Field(default=None, max_length=255)
    repoUrl: str | None = Field(default=None, max_length=255)
    tags: list[str] | None = Field(default=None, max_length=10)
    isFeatured: bool | None = None
    displayOrder: int | None = Field(default=None, ge=0, le=999)


class ProjectOut(ProjectBase):
    id: str
    clickCount: int = 0


# ---------------------------------------------------------
# Skill Schemas
# ---------------------------------------------------------
class SkillCreate(BaseModel):
    categorySlug: str = Field(..., min_length=2, max_length=60)
    name: str = Field(..., min_length=1, max_length=100)
    icon: str = Field(default="fa-solid fa-code", max_length=80)
    level: str = Field(default="Working Knowledge", max_length=50)
    tone: SkillTone = "working"
    accent: str = Field(default="#00f2fe", max_length=20)
    description: str = Field(..., min_length=4, max_length=255)
    displayOrder: int = Field(default=0, ge=0, le=999)


# ---------------------------------------------------------
# Analytics Schemas
# ---------------------------------------------------------
class PageViewCreate(BaseModel):
    page_path: str = Field(default="/", max_length=160)


class ProjectClickResponse(BaseModel):
    id: str
    clickCount: int


class AdminStatsOut(BaseModel):
    total_page_views: int
    today_page_views: int
    total_messages: int
    unread_messages: int
    total_project_clicks: int
    top_projects: list[dict]
