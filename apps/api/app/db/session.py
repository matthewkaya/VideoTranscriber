from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


class DatabaseSessionManager:
    def __init__(self, database_url: str) -> None:
        self._database_url = database_url
        self.engine = None
        self.SessionLocal = None
        self.configure(database_url)

    def configure(self, database_url: str) -> None:
        connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
        self.engine = create_engine(database_url, pool_pre_ping=True, connect_args=connect_args)
        self.SessionLocal = sessionmaker(bind=self.engine, autoflush=False, autocommit=False, expire_on_commit=False)
        self._database_url = database_url

    def get_db(self) -> Generator[Session, None, None]:
        if self.SessionLocal is None:
            raise RuntimeError("Database session manager is not configured")
        session = self.SessionLocal()
        try:
            yield session
        finally:
            session.close()


settings = get_settings()
session_manager = DatabaseSessionManager(settings.database_url)
SessionLocal = session_manager.SessionLocal
engine = session_manager.engine


def get_db() -> Generator[Session, None, None]:
    yield from session_manager.get_db()
