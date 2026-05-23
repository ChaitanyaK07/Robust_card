"""SQLModel + DB engine + session helpers."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime
from typing import Generator, Optional

from sqlmodel import Field, Session, SQLModel, create_engine

from robustcard_api.config import settings


class ScanRow(SQLModel, table=True):
    __tablename__ = "scans"

    id: str = Field(primary_key=True)
    target_model: str
    coordinator: str
    status: str = "pending"  # pending | running | completed | failed
    budget: int
    progress: float = 0.0
    encrypted_api_key: bytes
    base_url: Optional[str] = None
    categories: Optional[str] = None  # comma-separated, optional
    report_json: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


_engine = None


def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(settings.database_url, echo=False)
    return _engine


def init_db() -> None:
    SQLModel.metadata.create_all(get_engine())


@contextmanager
def get_session() -> Generator[Session, None, None]:
    with Session(get_engine()) as session:
        yield session
