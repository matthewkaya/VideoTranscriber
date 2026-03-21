from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.common import APIModel, Timestamps


class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    slug: str = Field(min_length=2, max_length=255)
    description: str | None = Field(default=None, max_length=1000)


class WorkspaceSwitchRequest(BaseModel):
    workspace_id: str


class WorkspaceMembershipResponse(APIModel):
    role: str
    is_active: bool


class WorkspaceResponse(Timestamps):
    name: str
    slug: str
    description: str | None
    membership: WorkspaceMembershipResponse
