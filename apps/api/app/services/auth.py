from __future__ import annotations

from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User, WhitelistedEmail
from app.security.passwords import hash_password, verify_password


def ensure_whitelisted(db: Session, email: str) -> WhitelistedEmail:
    whitelist_entry = db.query(WhitelistedEmail).filter_by(email=email.lower(), is_active=True).one_or_none()
    if whitelist_entry is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is not whitelisted for CourseMigrate.",
        )
    return whitelist_entry


def activate_user(db: Session, *, email: str, full_name: str, password: str) -> User:
    whitelist_entry = ensure_whitelisted(db, email)
    existing = db.query(User).filter_by(email=email.lower()).one_or_none()
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already activated.")

    user = User(
        email=email.lower(),
        full_name=full_name,
        password_hash=hash_password(password),
    )
    db.add(user)
    whitelist_entry.invite_accepted_at = datetime.now(UTC)
    db.flush()
    return user


def authenticate_user(db: Session, *, email: str, password: str) -> User:
    ensure_whitelisted(db, email)
    user = db.query(User).filter_by(email=email.lower(), is_active=True).one_or_none()
    if user is None or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
    return user
