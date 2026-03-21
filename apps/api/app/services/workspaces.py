from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.sync import ScheduledJob, SyncRun
from app.models.workspace import Workspace, WorkspaceMembership


def get_membership(db: Session, *, user_id: str, workspace_id: str) -> WorkspaceMembership:
    membership = (
        db.query(WorkspaceMembership)
        .filter_by(user_id=user_id, workspace_id=workspace_id, is_active=True)
        .one_or_none()
    )
    if membership is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found.")
    return membership


def get_project_in_workspace(db: Session, *, workspace_id: str, project_id: str) -> Project:
    project = db.query(Project).filter_by(id=project_id, workspace_id=workspace_id).one_or_none()
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    return project


def workspace_summary(db: Session, *, workspace_id: str) -> dict:
    project_count = db.query(Project).filter_by(workspace_id=workspace_id).count()
    pending_projects = db.query(Project).filter_by(workspace_id=workspace_id, status="draft").count()
    active_schedules = db.query(ScheduledJob).filter_by(workspace_id=workspace_id, is_enabled=True).count()
    last_sync_count = db.query(SyncRun).filter_by(workspace_id=workspace_id).count()
    return {
        "workspace_id": workspace_id,
        "project_count": project_count,
        "pending_projects": pending_projects,
        "active_schedules": active_schedules,
        "last_sync_count": last_sync_count,
    }
