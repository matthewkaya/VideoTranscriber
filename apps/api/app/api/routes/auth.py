from __future__ import annotations

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.schemas.auth import ActivationRequest, CurrentUser, LoginRequest, TokenResponse
from app.security.tokens import create_access_token
from app.services.audit import write_audit_log
from app.services.auth import activate_user, authenticate_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/activate", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def activate_account(payload: ActivationRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    user = activate_user(
        db,
        email=payload.email,
        full_name=payload.full_name,
        password=payload.password,
    )
    write_audit_log(
        db,
        action="auth.activate",
        resource_type="user",
        resource_id=user.id,
        user_id=user.id,
        ip_address=request.client.host if request.client else None,
        details={"email": user.email},
    )
    db.commit()
    return TokenResponse(access_token=create_access_token(user.id))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    user = authenticate_user(db, email=payload.email, password=payload.password)
    write_audit_log(
        db,
        action="auth.login",
        resource_type="user",
        resource_id=user.id,
        user_id=user.id,
        ip_address=request.client.host if request.client else None,
        details={"email": user.email},
    )
    db.commit()
    return TokenResponse(access_token=create_access_token(user.id))


@router.get("/me", response_model=CurrentUser)
def current_user(user=Depends(get_current_user)) -> CurrentUser:
    return CurrentUser.model_validate(user)
