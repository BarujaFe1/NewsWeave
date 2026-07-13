import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.pool import NullPool


def _default_database_url() -> str:
    # Vercel serverless filesystem is read-only except /tmp.
    # Prefer DATABASE_URL (Postgres) in production; SQLite /tmp is only a fallback.
    if os.getenv("VERCEL"):
        return "sqlite:////tmp/newsweave.db"
    return "sqlite:///./newsweave.db"


def _normalize_database_url(url: str) -> str:
    # Neon / Vercel often provide postgres://; SQLAlchemy 2 prefers postgresql+psycopg://
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://") :]
    if url.startswith("postgresql://") and "+psycopg" not in url:
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


DATABASE_URL = _normalize_database_url(os.getenv("DATABASE_URL", _default_database_url()))
IS_SQLITE = DATABASE_URL.startswith("sqlite")
IS_POSTGRES = "postgresql" in DATABASE_URL


def _build_engine():
    if IS_SQLITE:
        return create_engine(
            DATABASE_URL,
            connect_args={"check_same_thread": False},
        )
    # Serverless-friendly: no persistent pool across invocations.
    return create_engine(
        DATABASE_URL,
        poolclass=NullPool,
        pool_pre_ping=True,
    )


engine = _build_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def ensure_schema() -> None:
    """Create missing tables and apply tiny additive migrations for SQLite/Postgres."""
    Base.metadata.create_all(bind=engine)
    additive_bools = ("follow_us_sports",)
    if IS_SQLITE:
        with engine.begin() as conn:
            cols = {row[1] for row in conn.execute(text("PRAGMA table_info(users)")).fetchall()}
            if "enabled_categories" not in cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN enabled_categories JSON"))
            for col in additive_bools:
                if col not in cols:
                    conn.execute(text(f"ALTER TABLE users ADD COLUMN {col} BOOLEAN DEFAULT 0"))
    elif IS_POSTGRES:
        with engine.begin() as conn:
            conn.execute(
                text(
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS enabled_categories JSONB"
                )
            )
            for col in additive_bools:
                conn.execute(
                    text(f"ALTER TABLE users ADD COLUMN IF NOT EXISTS {col} BOOLEAN DEFAULT FALSE")
                )


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
