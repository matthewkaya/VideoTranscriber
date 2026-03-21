from __future__ import annotations

from app.db.base import Base
from app.db.session import engine
from app.models import load_all_models


def init_db() -> None:
    load_all_models()
    Base.metadata.create_all(bind=engine)
