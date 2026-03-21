from app.models.audit import AuditLog
from app.models.project import (
    Project,
    ProjectAITutorConfig,
    ProjectGoogleConfig,
    ProjectSourceConfig,
    ProjectWizardDraft,
)
from app.models.sync import NotificationChannel, ScheduledJob, SyncRun, SyncRunItem
from app.models.user import EncryptedSecret, SourceSession, User, WhitelistedEmail
from app.models.workspace import SourceItem, SourceModule, Workspace, WorkspaceMembership


def load_all_models() -> None:
    """Import models for metadata side effects."""
