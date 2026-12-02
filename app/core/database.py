from uuid import uuid4

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings


def uid() -> str:
    """Create a unique string ID for a new database row."""
    return str(uuid4())


class Base(DeclarativeBase):
    """Base class that gives SQLAlchemy models their shared metadata."""


connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, pool_pre_ping=True, connect_args=connect_args)

if settings.database_url.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def enable_sqlite_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = sessionmaker(engine, autoflush=False, expire_on_commit=False)


def get_db():
    """Give a request its own database session and always close it afterward."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
