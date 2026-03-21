from __future__ import annotations

from pydantic import BaseModel


class DashboardSummary(BaseModel):
    workspace_id: str
    project_count: int
    pending_projects: int
    active_schedules: int
    last_sync_count: int
