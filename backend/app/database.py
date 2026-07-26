"""Database engine, session factory and FastAPI dependency."""
from __future__ import annotations

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

from .config import DATABASE_URL

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_db():
    """Yield a database session, closing it when the request finishes."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ensure_schema() -> None:
    """Add columns introduced after the first release, for an existing DB file.

    ``Base.metadata.create_all()`` only creates tables that don't exist yet;
    on a fresh install the ``parents`` table doesn't exist either, so it's
    created straight from ``models.py`` with the final shape and this is a
    no-op. Only a database created before ``email_verified``/``token_version``
    existed needs the columns added in place. Call this *before*
    ``create_all()``.
    """
    inspector = inspect(engine)
    if "parents" not in inspector.get_table_names():
        return
    existing = {c["name"] for c in inspector.get_columns("parents")}
    if {"email_verified", "token_version"} <= existing:
        return
    if engine.dialect.name != "sqlite":
        return  # other backends: run the equivalent ALTER TABLE manually
    with engine.begin() as conn:
        if "email_verified" not in existing:
            conn.execute(text("ALTER TABLE parents ADD COLUMN email_verified BOOLEAN NOT NULL DEFAULT 0"))
            # Accounts registered before email verification existed already
            # have a real password: grandfather them in as verified.
            conn.execute(text("UPDATE parents SET email_verified = 1 WHERE password_hash != ''"))
        if "token_version" not in existing:
            conn.execute(text("ALTER TABLE parents ADD COLUMN token_version INTEGER NOT NULL DEFAULT 0"))
