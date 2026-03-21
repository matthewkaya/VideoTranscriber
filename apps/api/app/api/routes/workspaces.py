from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.workspace import Workspace, WorkspaceMembership
from app.schemas.dashboard import DashboardSummary
from app.schemas.workspace import WorkspaceCreate, WorkspaceMembershipResponse, WorkspaceResponse, WorkspaceSwitchRequest
from app.services.audit import write_audit_log
from app.services.workspaces import get_membership, workspace_summary

router = APIRouter(prefix="/workspaces", tags=["workspaces"])


def _serialize_workspace(workspace: Workspace, membership: WorkspaceMembership) -> WorkspaceResponse:
    return WorkspaceResponse(
        id=workspace.id,
        created_at=workspace.created_at,
        updated_at=workspace.updated_at,
        name=workspace.name,
        slug=workspace.slug,
        description=workspace.description,
        membership=WorkspaceMembershipResponse(role=membership.role, is_active=membership.is_active),
    )


@router.get("", response_model=list[WorkspaceResponse])
def list_workspaces(user=Depends(get_current_user), db: Session = Depends(get_db)) -> list[WorkspaceResponse]:
    memberships = db.query(WorkspaceMembership).filter_by(user_id=user.id, is_active=True).all()
    workspace_ids = [membership.workspace_id for membership in memberships]
    if not workspace_ids:
        return []
    workspaces = db.query(Workspace).filter(Workspace.id.in_(workspace_ids)).all()
    membership_map = {membership.workspace_id: membership for membership in memberships}
    return [_serialize_workspace(workspace, membership_map[workspace.id]) for workspace in workspaces]


@router.post("", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED)
def create_workspace(
    payload: WorkspaceCreate,
    request: Request,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WorkspaceResponse:
    existing = db.query(Workspace).filter_by(slug=payload.slug).one_or_none()
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Workspace slug already exists.")
    workspace = Workspace(
        name=payload.name,
        slug=payload.slug,
        description=payload.description,
        created_by_user_id=user.id,
    )
    db.add(workspace)
    db.flush()

    membership = WorkspaceMembership(
        workspace_id=workspace.id,
        user_id=user.id,
        role="workspace_admin",
    )
    db.add(membership)
    user.default_workspace_id = workspace.id

    write_audit_log(
        db,
        action="workspace.create",
        resource_type="workspace",
        resource_id=workspace.id,
        workspace_id=workspace.id,
        user_id=user.id,
        ip_address=request.client.host if request.client else None,
        details={"slug": workspace.slug},
    )
    db.commit()
    db.refresh(workspace)
    db.refresh(membership)
    return _serialize_workspace(workspace, membership)


@router.post("/switch", response_model=DashboardSummary)
def switch_workspace(
    payload: WorkspaceSwitchRequest,
    request: Request,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DashboardSummary:
    membership = get_membership(db, user_id=user.id, workspace_id=payload.workspace_id)
    user.default_workspace_id = membership.workspace_id
    write_audit_log(
        db,
        action="workspace.switch",
        resource_type="workspace",
        resource_id=membership.workspace_id,
        workspace_id=membership.workspace_id,
        user_id=user.id,
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    return DashboardSummary.model_validate(workspace_summary(db, workspace_id=membership.workspace_id))


@router.get("/{workspace_id}/summary", response_model=DashboardSummary)
def get_workspace_summary(
    workspace_id: str,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DashboardSummary:
    get_membership(db, user_id=user.id, workspace_id=workspace_id)
    return DashboardSummary.model_validate(workspace_summary(db, workspace_id=workspace_id))
