"""initial foundation

Revision ID: 20260314_0001
Revises:
Create Date: 2026-03-14 00:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "20260314_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "whitelisted_emails",
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("role", sa.String(length=64), nullable=False),
        sa.Column("invited_by", sa.String(length=255), nullable=True),
        sa.Column("invite_accepted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.UniqueConstraint("email", name="uq_whitelisted_emails_email"),
    )
    op.create_index("ix_whitelisted_emails_email", "whitelisted_emails", ["email"])

    op.create_table(
        "users",
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("default_workspace_id", sa.String(length=36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "workspaces",
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("description", sa.String(length=1000), nullable=True),
        sa.Column("created_by_user_id", sa.String(length=36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["created_by_user_id"], ["users.id"], ondelete="SET NULL"),
        sa.UniqueConstraint("slug", name="uq_workspaces_slug"),
    )
    op.create_index("ix_workspaces_slug", "workspaces", ["slug"])

    op.create_foreign_key(
        "fk_users_default_workspace_id_workspaces",
        "users",
        "workspaces",
        ["default_workspace_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_table(
        "workspace_memberships",
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("role", sa.String(length=64), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("workspace_id", "user_id", name="uq_workspace_memberships_workspace_user"),
    )
    op.create_index("ix_workspace_memberships_workspace_id", "workspace_memberships", ["workspace_id"])
    op.create_index("ix_workspace_memberships_user_id", "workspace_memberships", ["user_id"])

    op.create_table(
        "projects",
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("slug", sa.String(length=255), nullable=False),
        sa.Column("description", sa.String(length=1000), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("source_type", sa.String(length=50), nullable=False),
        sa.Column("lifecycle_stage", sa.String(length=50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("workspace_id", "slug", name="uq_projects_workspace_slug"),
    )
    op.create_index("ix_projects_workspace_id", "projects", ["workspace_id"])

    op.create_table(
        "project_wizard_drafts",
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=False),
        sa.Column("current_step", sa.Integer(), nullable=False),
        sa.Column("source_payload", sa.JSON(), nullable=True),
        sa.Column("media_payload", sa.JSON(), nullable=True),
        sa.Column("google_payload", sa.JSON(), nullable=True),
        sa.Column("ai_payload", sa.JSON(), nullable=True),
        sa.Column("completed_steps", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("project_id", name="uq_project_wizard_drafts_project_id"),
    )
    op.create_index("ix_project_wizard_drafts_workspace_id", "project_wizard_drafts", ["workspace_id"])
    op.create_index("ix_project_wizard_drafts_project_id", "project_wizard_drafts", ["project_id"])

    op.create_table(
        "project_source_configs",
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=False),
        sa.Column("source_type", sa.String(length=50), nullable=False),
        sa.Column("access_mode", sa.String(length=50), nullable=False),
        sa.Column("source_url", sa.String(length=1000), nullable=True),
        sa.Column("sync_strategy", sa.String(length=50), nullable=False),
        sa.Column("config_json", sa.JSON(), nullable=True),
        sa.Column("requires_user_reauth", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("project_id", name="uq_project_source_configs_project_id"),
    )
    op.create_index("ix_project_source_configs_workspace_id", "project_source_configs", ["workspace_id"])
    op.create_index("ix_project_source_configs_project_id", "project_source_configs", ["project_id"])

    op.create_table(
        "project_google_configs",
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=False),
        sa.Column("drive_root_folder_id", sa.String(length=255), nullable=True),
        sa.Column("classroom_course_id", sa.String(length=255), nullable=True),
        sa.Column("classroom_topic_id", sa.String(length=255), nullable=True),
        sa.Column("publish_mode", sa.String(length=50), nullable=False),
        sa.Column("sharing_mode", sa.String(length=50), nullable=False),
        sa.Column("scopes_json", sa.JSON(), nullable=True),
        sa.Column("is_connected", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("project_id", name="uq_project_google_configs_project_id"),
    )
    op.create_index("ix_project_google_configs_workspace_id", "project_google_configs", ["workspace_id"])
    op.create_index("ix_project_google_configs_project_id", "project_google_configs", ["project_id"])

    op.create_table(
        "project_ai_tutor_configs",
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=False),
        sa.Column("embedding_model", sa.String(length=255), nullable=False),
        sa.Column("chat_model", sa.String(length=255), nullable=False),
        sa.Column("chunk_strategy", sa.String(length=100), nullable=False),
        sa.Column("retrieval_settings", sa.JSON(), nullable=True),
        sa.Column("system_prompt_profile", sa.String(length=100), nullable=False),
        sa.Column("widget_theme", sa.String(length=100), nullable=False),
        sa.Column("allowed_answer_style", sa.String(length=100), nullable=False),
        sa.Column("citation_behavior", sa.String(length=100), nullable=False),
        sa.Column("strict_mode", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("project_id", name="uq_project_ai_tutor_configs_project_id"),
    )
    op.create_index("ix_project_ai_tutor_configs_workspace_id", "project_ai_tutor_configs", ["workspace_id"])
    op.create_index("ix_project_ai_tutor_configs_project_id", "project_ai_tutor_configs", ["project_id"])

    op.create_table(
        "encrypted_secrets",
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=True),
        sa.Column("provider", sa.String(length=100), nullable=False),
        sa.Column("secret_name", sa.String(length=150), nullable=False),
        sa.Column("encrypted_value", sa.String(), nullable=False),
        sa.Column("key_version", sa.String(length=50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_encrypted_secrets_workspace_id", "encrypted_secrets", ["workspace_id"])
    op.create_index("ix_encrypted_secrets_project_id", "encrypted_secrets", ["project_id"])

    op.create_table(
        "source_sessions",
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=True),
        sa.Column("provider", sa.String(length=100), nullable=False),
        sa.Column("external_account_label", sa.String(length=255), nullable=True),
        sa.Column("session_status", sa.String(length=50), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("metadata_json", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_source_sessions_workspace_id", "source_sessions", ["workspace_id"])
    op.create_index("ix_source_sessions_project_id", "source_sessions", ["project_id"])

    op.create_table(
        "source_modules",
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=False),
        sa.Column("external_id", sa.String(length=255), nullable=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("mapping_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_source_modules_workspace_id", "source_modules", ["workspace_id"])
    op.create_index("ix_source_modules_project_id", "source_modules", ["project_id"])
    op.create_index("ix_source_modules_external_id", "source_modules", ["external_id"])

    op.create_table(
        "source_items",
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=False),
        sa.Column("module_id", sa.String(length=36), nullable=True),
        sa.Column("external_id", sa.String(length=255), nullable=True),
        sa.Column("canonical_url", sa.String(length=1000), nullable=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.String(), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("fingerprint", sa.String(length=255), nullable=True),
        sa.Column("metadata_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["module_id"], ["source_modules.id"], ondelete="SET NULL"),
        sa.UniqueConstraint("project_id", "canonical_url", name="uq_source_items_project_canonical_url"),
    )
    op.create_index("ix_source_items_workspace_id", "source_items", ["workspace_id"])
    op.create_index("ix_source_items_project_id", "source_items", ["project_id"])
    op.create_index("ix_source_items_module_id", "source_items", ["module_id"])

    op.create_table(
        "sync_runs",
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=False),
        sa.Column("trigger_mode", sa.String(length=50), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("summary_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_sync_runs_workspace_id", "sync_runs", ["workspace_id"])
    op.create_index("ix_sync_runs_project_id", "sync_runs", ["project_id"])

    op.create_table(
        "sync_run_items",
        sa.Column("sync_run_id", sa.String(length=36), nullable=False),
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=False),
        sa.Column("source_item_id", sa.String(length=36), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("action", sa.String(length=50), nullable=False),
        sa.Column("details_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["sync_run_id"], ["sync_runs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_item_id"], ["source_items.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_sync_run_items_sync_run_id", "sync_run_items", ["sync_run_id"])
    op.create_index("ix_sync_run_items_workspace_id", "sync_run_items", ["workspace_id"])
    op.create_index("ix_sync_run_items_project_id", "sync_run_items", ["project_id"])
    op.create_index("ix_sync_run_items_source_item_id", "sync_run_items", ["source_item_id"])

    op.create_table(
        "scheduled_jobs",
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=False),
        sa.Column("job_type", sa.String(length=100), nullable=False),
        sa.Column("schedule_type", sa.String(length=50), nullable=False),
        sa.Column("cron_expression", sa.String(length=100), nullable=True),
        sa.Column("timezone", sa.String(length=100), nullable=False),
        sa.Column("is_enabled", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("last_run_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("next_run_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_scheduled_jobs_workspace_id", "scheduled_jobs", ["workspace_id"])
    op.create_index("ix_scheduled_jobs_project_id", "scheduled_jobs", ["project_id"])

    op.create_table(
        "notification_channels",
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=True),
        sa.Column("channel_type", sa.String(length=50), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("destination", sa.String(length=500), nullable=False),
        sa.Column("is_enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("config_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_notification_channels_workspace_id", "notification_channels", ["workspace_id"])
    op.create_index("ix_notification_channels_project_id", "notification_channels", ["project_id"])

    op.create_table(
        "audit_logs",
        sa.Column("workspace_id", sa.String(length=36), nullable=True),
        sa.Column("project_id", sa.String(length=36), nullable=True),
        sa.Column("user_id", sa.String(length=36), nullable=True),
        sa.Column("action", sa.String(length=150), nullable=False),
        sa.Column("resource_type", sa.String(length=100), nullable=False),
        sa.Column("resource_id", sa.String(length=36), nullable=True),
        sa.Column("details_json", sa.JSON(), nullable=True),
        sa.Column("ip_address", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_audit_logs_workspace_id", "audit_logs", ["workspace_id"])
    op.create_index("ix_audit_logs_project_id", "audit_logs", ["project_id"])
    op.create_index("ix_audit_logs_user_id", "audit_logs", ["user_id"])
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])


def downgrade() -> None:
    op.drop_index("ix_audit_logs_action", table_name="audit_logs")
    op.drop_index("ix_audit_logs_user_id", table_name="audit_logs")
    op.drop_index("ix_audit_logs_project_id", table_name="audit_logs")
    op.drop_index("ix_audit_logs_workspace_id", table_name="audit_logs")
    op.drop_table("audit_logs")
    op.drop_index("ix_notification_channels_project_id", table_name="notification_channels")
    op.drop_index("ix_notification_channels_workspace_id", table_name="notification_channels")
    op.drop_table("notification_channels")
    op.drop_index("ix_scheduled_jobs_project_id", table_name="scheduled_jobs")
    op.drop_index("ix_scheduled_jobs_workspace_id", table_name="scheduled_jobs")
    op.drop_table("scheduled_jobs")
    op.drop_index("ix_sync_run_items_source_item_id", table_name="sync_run_items")
    op.drop_index("ix_sync_run_items_project_id", table_name="sync_run_items")
    op.drop_index("ix_sync_run_items_workspace_id", table_name="sync_run_items")
    op.drop_index("ix_sync_run_items_sync_run_id", table_name="sync_run_items")
    op.drop_table("sync_run_items")
    op.drop_index("ix_sync_runs_project_id", table_name="sync_runs")
    op.drop_index("ix_sync_runs_workspace_id", table_name="sync_runs")
    op.drop_table("sync_runs")
    op.drop_index("ix_source_items_module_id", table_name="source_items")
    op.drop_index("ix_source_items_project_id", table_name="source_items")
    op.drop_index("ix_source_items_workspace_id", table_name="source_items")
    op.drop_table("source_items")
    op.drop_index("ix_source_modules_external_id", table_name="source_modules")
    op.drop_index("ix_source_modules_project_id", table_name="source_modules")
    op.drop_index("ix_source_modules_workspace_id", table_name="source_modules")
    op.drop_table("source_modules")
    op.drop_index("ix_source_sessions_project_id", table_name="source_sessions")
    op.drop_index("ix_source_sessions_workspace_id", table_name="source_sessions")
    op.drop_table("source_sessions")
    op.drop_index("ix_encrypted_secrets_project_id", table_name="encrypted_secrets")
    op.drop_index("ix_encrypted_secrets_workspace_id", table_name="encrypted_secrets")
    op.drop_table("encrypted_secrets")
    op.drop_index("ix_project_ai_tutor_configs_project_id", table_name="project_ai_tutor_configs")
    op.drop_index("ix_project_ai_tutor_configs_workspace_id", table_name="project_ai_tutor_configs")
    op.drop_table("project_ai_tutor_configs")
    op.drop_index("ix_project_google_configs_project_id", table_name="project_google_configs")
    op.drop_index("ix_project_google_configs_workspace_id", table_name="project_google_configs")
    op.drop_table("project_google_configs")
    op.drop_index("ix_project_source_configs_project_id", table_name="project_source_configs")
    op.drop_index("ix_project_source_configs_workspace_id", table_name="project_source_configs")
    op.drop_table("project_source_configs")
    op.drop_index("ix_project_wizard_drafts_project_id", table_name="project_wizard_drafts")
    op.drop_index("ix_project_wizard_drafts_workspace_id", table_name="project_wizard_drafts")
    op.drop_table("project_wizard_drafts")
    op.drop_index("ix_projects_workspace_id", table_name="projects")
    op.drop_table("projects")
    op.drop_index("ix_workspace_memberships_user_id", table_name="workspace_memberships")
    op.drop_index("ix_workspace_memberships_workspace_id", table_name="workspace_memberships")
    op.drop_table("workspace_memberships")
    op.drop_constraint("fk_users_default_workspace_id_workspaces", "users", type_="foreignkey")
    op.drop_index("ix_workspaces_slug", table_name="workspaces")
    op.drop_table("workspaces")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
    op.drop_index("ix_whitelisted_emails_email", table_name="whitelisted_emails")
    op.drop_table("whitelisted_emails")
