from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = f"sqlite+pysqlite:///{Path(__file__).resolve().parent / 'test.db'}"
os.environ["APP_SECRET_KEY"] = "test-secret-key-0123456789abcdefghijklmnop"

from app.db.base import Base  # noqa: E402
from app.db.session import session_manager  # noqa: E402
from app.main import app  # noqa: E402
from app.models import load_all_models  # noqa: E402
from app.models.user import WhitelistedEmail  # noqa: E402
from app.security.passwords import hash_password  # noqa: E402


@pytest.fixture(autouse=True)
def reset_database() -> None:
    load_all_models()
    Base.metadata.drop_all(bind=session_manager.engine)
    Base.metadata.create_all(bind=session_manager.engine)
    yield
    Base.metadata.drop_all(bind=session_manager.engine)


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture()
def whitelisted_email() -> str:
    with next(session_manager.get_db()) as db:
        entry = WhitelistedEmail(email="admin@example.com", role="super_admin", invited_by="test")
        db.add(entry)
        db.commit()
    return "admin@example.com"


@pytest.fixture()
def activated_token(client: TestClient, whitelisted_email: str) -> str:
    response = client.post(
        "/api/v1/auth/activate",
        json={
            "email": whitelisted_email,
            "full_name": "Admin User",
            "password": "ChangeMe123!",
        },
    )
    assert response.status_code == 201
    return response.json()["access_token"]
