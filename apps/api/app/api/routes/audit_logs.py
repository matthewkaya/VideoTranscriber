from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.audit import AuditLog
from app.services.workspaces import get_membership

router = APIRouter(prefix="/audit-logs", tags=["audit-logs"])


@router.get("/{workspace_id}")
def list_audit_logs(workspace_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)) -> list[dict]:
    get_membership(db, user_id=user.id, workspace_id=workspace_id)
    logs = (
        db.query(AuditLog)
        .filter_by(workspace_id=workspace_id)
        .order_by(AuditLog.created_at.desc())
        .limit(100)
        .all()
    )
    return [
        {
            "id": log.id,
            "action": log.action,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "details": log.details_json,
            "created_at": log.created_at,
        }
        for log in logs
    ]
