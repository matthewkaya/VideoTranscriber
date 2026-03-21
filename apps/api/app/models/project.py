from __future__ import annotations

from sqlalchemy import Boolean, ForeignKey, JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class Project(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "projects"
    __table_args__ = (UniqueConstraint("workspace_id", "slug", name="uq_projects_workspace_slug"),)

    workspace_id: Mapped[str] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="draft", nullable=False)
    source_type: Mapped[str] = mapped_column(String(50), default="youtube", nullable=False)
    lifecycle_stage: Mapped[str] = mapped_column(String(50), default="wizard", nullable=False)

    workspace = relationship("Workspace", back_populates="projects")
    wizard_draft = relationship("ProjectWizardDraft", back_populates="project", uselist=False, cascade="all, delete-orphan")
    source_config = relationship("ProjectSourceConfig", back_populates="project", uselist=False, cascade="all, delete-orphan")
    google_config = relationship("ProjectGoogleConfig", back_populates="project", uselist=False, cascade="all, delete-orphan")
    ai_tutor_config = relationship("ProjectAITutorConfig", back_populates="project", uselist=False, cascade="all, delete-orphan")


class ProjectWizardDraft(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "project_wizard_drafts"
    __table_args__ = (UniqueConstraint("project_id", name="uq_project_wizard_drafts_project_id"),)

    workspace_id: Mapped[str] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    current_step: Mapped[int] = mapped_column(default=1, nullable=False)
    source_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    media_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    google_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    ai_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    completed_steps: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)

    project = relationship("Project", back_populates="wizard_draft")


class ProjectSourceConfig(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "project_source_configs"
    __table_args__ = (UniqueConstraint("project_id", name="uq_project_source_configs_project_id"),)

    workspace_id: Mapped[str] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    source_type: Mapped[str] = mapped_column(String(50), nullable=False)
    access_mode: Mapped[str] = mapped_column(String(50), default="official_api", nullable=False)
    source_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    sync_strategy: Mapped[str] = mapped_column(String(50), default="metadata_only", nullable=False)
    config_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    requires_user_reauth: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    project = relationship("Project", back_populates="source_config")


class ProjectGoogleConfig(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "project_google_configs"
    __table_args__ = (UniqueConstraint("project_id", name="uq_project_google_configs_project_id"),)

    workspace_id: Mapped[str] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    drive_root_folder_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    classroom_course_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    classroom_topic_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    publish_mode: Mapped[str] = mapped_column(String(50), default="draft_review", nullable=False)
    sharing_mode: Mapped[str] = mapped_column(String(50), default="least_privilege", nullable=False)
    scopes_json: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    is_connected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    project = relationship("Project", back_populates="google_config")


class ProjectAITutorConfig(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "project_ai_tutor_configs"
    __table_args__ = (UniqueConstraint("project_id", name="uq_project_ai_tutor_configs_project_id"),)

    workspace_id: Mapped[str] = mapped_column(ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    embedding_model: Mapped[str] = mapped_column(String(255), default="text-embedding-3-small", nullable=False)
    chat_model: Mapped[str] = mapped_column(String(255), default="gpt-4o-mini", nullable=False)
    chunk_strategy: Mapped[str] = mapped_column(String(100), default="semantic_medium", nullable=False)
    retrieval_settings: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    system_prompt_profile: Mapped[str] = mapped_column(String(100), default="strict_tutor", nullable=False)
    widget_theme: Mapped[str] = mapped_column(String(100), default="sunrise", nullable=False)
    allowed_answer_style: Mapped[str] = mapped_column(String(100), default="grounded", nullable=False)
    citation_behavior: Mapped[str] = mapped_column(String(100), default="required", nullable=False)
    strict_mode: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    project = relationship("Project", back_populates="ai_tutor_config")
