from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.schemas.common import Timestamps


class ProjectCreate(BaseModel):
    workspace_id: str
    name: str = Field(min_length=2, max_length=255)
    slug: str = Field(min_length=2, max_length=255)
    description: str | None = Field(default=None, max_length=1000)
    source_type: str = Field(default="youtube", max_length=50)


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = Field(default=None, max_length=1000)
    status: str | None = Field(default=None, max_length=50)
    lifecycle_stage: str | None = Field(default=None, max_length=50)


class ProjectResponse(Timestamps):
    workspace_id: str
    name: str
    slug: str
    description: str | None
    status: str
    source_type: str
    lifecycle_stage: str


class WizardStateUpdate(BaseModel):
    current_step: int = Field(ge=1, le=4)
    source_payload: dict[str, Any] | None = None
    media_payload: dict[str, Any] | None = None
    google_payload: dict[str, Any] | None = None
    ai_payload: dict[str, Any] | None = None
    completed_steps: list[str] | None = None


class WizardStateResponse(Timestamps):
    workspace_id: str
    project_id: str
    current_step: int
    source_payload: dict[str, Any] | None
    media_payload: dict[str, Any] | None
    google_payload: dict[str, Any] | None
    ai_payload: dict[str, Any] | None
    completed_steps: list[str] | None
