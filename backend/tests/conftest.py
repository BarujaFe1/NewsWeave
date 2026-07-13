"""Shared pytest fixtures for the NewsWeave backend.

Uses an in-memory SQLite database to keep tests hermetic and never touches
backend/newsweave.db. The FastAPI app is recreated per test via a dependency
override so create_all runs against the in-memory engine.
"""
import os
import sys
from datetime import datetime, timedelta

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

_BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _BACKEND not in sys.path:
    sys.path.insert(0, _BACKEND)

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.models.article import Article  # noqa: F401  (register table on Base)
from app.models.briefing import Briefing  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.ingest_run import IngestRun  # noqa: F401
from app.main import app


@pytest.fixture()
def engine():
    # StaticPool is required so every connection shares the same in-memory DB.
    # Without it, create_all and the session see different empty databases.
    eng = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=eng)
    yield eng
    Base.metadata.drop_all(bind=eng)
    eng.dispose()


@pytest.fixture()
def db_session(engine):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def make_article(
    *,
    title="Stocks rally on dovish signals",
    link=None,
    source="InfoMoney (DEMO)",
    summary="Markets closed higher after the central bank signaled patience.",
    category="economia",
    hours_ago=2,
):
    import hashlib
    return Article(
        title=title,
        link=link or f"https://demo.newsweave.local/{hashlib.md5(title.encode()).hexdigest()[:8]}.html",
        source=source,
        summary=summary,
        category=category,
        published_at=datetime.now() - timedelta(hours=hours_ago),
        content_hash=hashlib.md5((title + summary[:200]).encode()).hexdigest()[:16],
    )


def make_user(**overrides):
    defaults = dict(
        name="Tester",
        follow_ai=False,
        follow_crypto=False,
        follow_stocks=False,
        follow_macro=False,
        follow_economy=False,
        follow_football=False,
        football_team=None,
        follow_stf=False,
        follow_brasilia=False,
        tech_enthusiast=False,
        follows_gta=False,
        follows_lol=False,
        follows_fps=False,
        follows_rpg=False,
        follow_longevity=False,
        biohacker=False,
        follow_tennis=False,
        follow_formula1=False,
        follow_esports=False,
        follow_us_sports=False,
        follow_biotech=False,
        follow_reits=False,
        stoic_quotes=False,
    )
    defaults.update(overrides)
    return User(**defaults)
