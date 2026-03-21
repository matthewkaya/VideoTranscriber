from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class WhitelistedEmail(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "whitelisted_emails"
    __table_args__ = (UniqueConstraint("email", name="uq_whitelisted_emails_email"),)

    email: Mapped[str] = mapped_column(String(320), nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(64), default="workspace_user", nullable=False)
    invited_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    invite_accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class User(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("email", name="uq_users_email"),)

    email: Mapped[str] = mapped_column(String(320), nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    default_workspace_id: Mapped[str | None] = mapped_column(
        ForeignKey(
            "workspaces.id",
            ondelete="SET NULL",
            use_alter=True,
            name="fk_users_default_workspace_id_workspaces",
        ),
        nullable=True,
    )

    memberships = relationship("WorkspaceMembership", back_populates="user", cascade="all, delete-orphan")


class EncryptedSecret(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "encrypted_secrets"

    workspace_id: Mapped[str] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id: Mapped[str | None] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True)
    provider: Mapped[str] = mapped_column(String(100), nullable=False)
    secret_name: Mapped[str] = mapped_column(String(150), nullable=False)
    encrypted_value: Mapped[str] = mapped_column(String, nullable=False)
    key_version: Mapped[str] = mapped_column(String(50), default="v1", nullable=False)


class SourceSession(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "source_sessions"

    workspace_id: Mapped[str] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id: Mapped[str | None] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True)
    provider: Mapped[str] = mapped_column(String(100), nullable=False)
    external_account_label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    session_status: Mapped[str] = mapped_column(String(50), default="reauthorization_required", nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    metadata_json: Mapped[str | None] = mapped_column(String, nullable=True)
