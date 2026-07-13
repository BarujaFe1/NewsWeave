"""Pipeline health + ingest observability tests."""
from datetime import datetime, timedelta

from app.models.ingest_run import IngestRun
from app.services.ingestor import normalize_link
from conftest import make_article


def test_normalize_link_strips_utm():
    raw = "https://example.com/a?utm_source=x&id=1&utm_campaign=y"
    assert normalize_link(raw) == "https://example.com/a?id=1"


def test_pipeline_health_empty_db(client):
    r = client.get("/api/pipeline/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] in {"empty", "ok", "partial", "degraded"}
    assert "catalog" in body
    assert body["catalog"]["feed_count"] >= 1
    assert body["articles"]["total"] == 0
    assert body["last_ingest"] is None


def test_pipeline_health_with_articles_and_run(client, db_session):
    db_session.add(make_article(title="A", category="economia", hours_ago=1))
    db_session.add(make_article(title="B", category="tech", link="https://demo.newsweave.local/b.html", hours_ago=2))
    db_session.add(
        IngestRun(
            started_at=datetime.now() - timedelta(seconds=3),
            finished_at=datetime.now(),
            duration_ms=3000,
            articles_added=2,
            feeds_ok=10,
            feeds_failed_count=1,
            feeds_failed=[{"url": "https://bad.example/rss", "category": "mundo", "error": "timeout"}],
            feeds_total=11,
            note="test",
        )
    )
    db_session.commit()

    r = client.get("/api/pipeline/health")
    assert r.status_code == 200
    body = r.json()
    assert body["articles"]["total"] == 2
    assert body["articles"]["by_category"]["economia"] == 1
    assert body["last_ingest"]["articles_added"] == 2
    assert body["last_ingest"]["feeds_failed_count"] == 1
    assert body["status"] in {"ok", "partial", "degraded"}


def test_health_includes_version(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body.get("version")
    assert body.get("db") in {"sqlite", "postgres"}
