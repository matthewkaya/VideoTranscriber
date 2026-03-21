from __future__ import annotations

from datetime import UTC, datetime

from worker.celery_app import celery_app


@celery_app.task(name="worker.tasks.sync.validate_source_connection", autoretry_for=(Exception,), retry_backoff=True)
def validate_source_connection(workspace_id: str, project_id: str) -> dict:
    return {
        "workspace_id": workspace_id,
        "project_id": project_id,
        "status": "pending_user_authorization",
        "checked_at": datetime.now(UTC).isoformat(),
    }


@celery_app.task(name="worker.tasks.sync.scan_project", autoretry_for=(Exception,), retry_backoff=True)
def scan_project(workspace_id: str, project_id: str) -> dict:
    return {
        "workspace_id": workspace_id,
        "project_id": project_id,
        "status": "queued",
        "scan_mode": "compliant_preview",
        "checked_at": datetime.now(UTC).isoformat(),
    }


@celery_app.task(name="worker.tasks.sync.run_scheduled_sync", autoretry_for=(Exception,), retry_backoff=True)
def run_scheduled_sync(workspace_id: str, project_id: str) -> dict:
    return {
        "workspace_id": workspace_id,
        "project_id": project_id,
        "status": "scheduled",
        "checked_at": datetime.now(UTC).isoformat(),
    }
