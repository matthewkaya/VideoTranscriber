#!/usr/bin/env python3

from pathlib import Path
import os
import sys


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    api_root = repo_root / "apps" / "api"
    sys.path.insert(0, str(api_root))

    os.environ.setdefault(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:postgres@localhost:5432/coursemigrate",
    )
    os.environ.setdefault("APP_SECRET_KEY", "development-secret-key-change-me-0123456789abcdef")

    from app.db.session import SessionLocal  # noqa: WPS433
    from app.models.user import WhitelistedEmail, User
    from app.models.workspace import Workspace, WorkspaceMembership
    from app.security.passwords import hash_password

    session = SessionLocal()
    try:
        email = "admin@example.com"
        whitelist = session.query(WhitelistedEmail).filter_by(email=email).one_or_none()
        if whitelist is None:
            whitelist = WhitelistedEmail(
                email=email,
                role="super_admin",
                invited_by="seed-script",
            )
            session.add(whitelist)
            session.flush()

        user = session.query(User).filter_by(email=email).one_or_none()
        if user is None:
            user = User(
                email=email,
                full_name="Demo Admin",
                password_hash=hash_password("ChangeMe123!"),
                default_workspace_id=None,
            )
            session.add(user)
            session.flush()

        workspace = session.query(Workspace).filter_by(slug="demo-workspace").one_or_none()
        if workspace is None:
            workspace = Workspace(
                name="Demo Workspace",
                slug="demo-workspace",
                description="Seeded development workspace",
                created_by_user_id=user.id,
            )
            session.add(workspace)
            session.flush()

        membership = (
            session.query(WorkspaceMembership)
            .filter_by(user_id=user.id, workspace_id=workspace.id)
            .one_or_none()
        )
        if membership is None:
            membership = WorkspaceMembership(
                user_id=user.id,
                workspace_id=workspace.id,
                role="workspace_admin",
            )
            session.add(membership)

        user.default_workspace_id = workspace.id
        session.commit()
        print("Seeded admin@example.com / ChangeMe123!")
        print("Workspace: demo-workspace")
    finally:
        session.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
