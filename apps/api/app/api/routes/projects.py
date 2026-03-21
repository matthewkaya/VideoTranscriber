from __future__ import annotations

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.project import Project, ProjectWizardDraft
from app.schemas.project import ProjectCreate, ProjectResponse, ProjectUpdate, WizardStateResponse, WizardStateUpdate
from app.services.audit import write_audit_log
from app.services.workspaces import get_membership, get_project_in_workspace

router = APIRouter(prefix="/projects", tags=["projects"])


def _serialize_project(project: Project) -> ProjectResponse:
    return ProjectResponse.model_validate(project)


@router.get("/{workspace_id}", response_model=list[ProjectResponse])
def list_projects(workspace_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)) -> list[ProjectResponse]:
    get_membership(db, user_id=user.id, workspace_id=workspace_id)
    projects = db.query(Project).filter_by(workspace_id=workspace_id).order_by(Project.created_at.desc()).all()
    return [_serialize_project(project) for project in projects]


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    request: Request,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    get_membership(db, user_id=user.id, workspace_id=payload.workspace_id)
    project = Project(
        workspace_id=payload.workspace_id,
        name=payload.name,
        slug=payload.slug,
        description=payload.description,
        source_type=payload.source_type,
    )
    db.add(project)
    db.flush()

    wizard = ProjectWizardDraft(
        workspace_id=payload.workspace_id,
        project_id=project.id,
        current_step=1,
        completed_steps=[],
    )
    db.add(wizard)
    write_audit_log(
        db,
        action="project.create",
        resource_type="project",
        resource_id=project.id,
        workspace_id=payload.workspace_id,
        project_id=project.id,
        user_id=user.id,
        ip_address=request.client.host if request.client else None,
        details={"source_type": project.source_type},
    )
    db.commit()
    db.refresh(project)
    return _serialize_project(project)


@router.get("/{workspace_id}/{project_id}", response_model=ProjectResponse)
def get_project(
    workspace_id: str,
    project_id: str,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    get_membership(db, user_id=user.id, workspace_id=workspace_id)
    project = get_project_in_workspace(db, workspace_id=workspace_id, project_id=project_id)
    return _serialize_project(project)


@router.put("/{workspace_id}/{project_id}", response_model=ProjectResponse)
def update_project(
    workspace_id: str,
    project_id: str,
    payload: ProjectUpdate,
    request: Request,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    get_membership(db, user_id=user.id, workspace_id=workspace_id)
    project = get_project_in_workspace(db, workspace_id=workspace_id, project_id=project_id)
    for field_name, value in payload.model_dump(exclude_none=True).items():
        setattr(project, field_name, value)
    write_audit_log(
        db,
        action="project.update",
        resource_type="project",
        resource_id=project.id,
        workspace_id=workspace_id,
        project_id=project.id,
        user_id=user.id,
        ip_address=request.client.host if request.client else None,
        details=payload.model_dump(exclude_none=True),
    )
    db.commit()
    db.refresh(project)
    return _serialize_project(project)


@router.get("/{workspace_id}/{project_id}/wizard", response_model=WizardStateResponse)
def get_wizard_state(
    workspace_id: str,
    project_id: str,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WizardStateResponse:
    get_membership(db, user_id=user.id, workspace_id=workspace_id)
    project = get_project_in_workspace(db, workspace_id=workspace_id, project_id=project_id)
    if project.wizard_draft is None:
        project.wizard_draft = ProjectWizardDraft(workspace_id=workspace_id, project_id=project.id, current_step=1)
        db.add(project.wizard_draft)
        db.commit()
        db.refresh(project)
    return WizardStateResponse.model_validate(project.wizard_draft)


@router.put("/{workspace_id}/{project_id}/wizard", response_model=WizardStateResponse)
def save_wizard_state(
    workspace_id: str,
    project_id: str,
    payload: WizardStateUpdate,
    request: Request,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WizardStateResponse:
    get_membership(db, user_id=user.id, workspace_id=workspace_id)
    project = get_project_in_workspace(db, workspace_id=workspace_id, project_id=project_id)
    wizard = project.wizard_draft
    if wizard is None:
        wizard = ProjectWizardDraft(workspace_id=workspace_id, project_id=project.id)
        db.add(wizard)
        db.flush()
    for field_name, value in payload.model_dump(exclude_none=True).items():
        setattr(wizard, field_name, value)
    project.lifecycle_stage = f"wizard_step_{payload.current_step}"
    write_audit_log(
        db,
        action="wizard.save",
        resource_type="project_wizard",
        resource_id=wizard.id,
        workspace_id=workspace_id,
        project_id=project.id,
        user_id=user.id,
        ip_address=request.client.host if request.client else None,
        details={"current_step": payload.current_step},
    )
    db.commit()
    db.refresh(wizard)
    return WizardStateResponse.model_validate(wizard)
