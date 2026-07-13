"""Pipeline / ingest observability endpoints."""
from collections import Counter
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db, IS_SQLITE, IS_POSTGRES
from app.models.article import Article
from app.models.briefing import Briefing
from app.models.ingest_run import IngestRun
from app.models.user import User
from app.services.ingestor import catalog_stats

router = APIRouter()


def _serialize_run(run: IngestRun | None) -> dict | None:
    if not run:
        return None
    return {
        "id": run.id,
        "started_at": run.started_at.isoformat() if run.started_at else None,
        "finished_at": run.finished_at.isoformat() if run.finished_at else None,
        "duration_ms": run.duration_ms,
        "articles_added": run.articles_added,
        "feeds_ok": run.feeds_ok,
        "feeds_failed_count": run.feeds_failed_count,
        "feeds_failed": run.feeds_failed or [],
        "feeds_total": run.feeds_total,
        "note": run.note,
        "success_rate": (
            round(run.feeds_ok / run.feeds_total, 3) if run.feeds_total else None
        ),
    }


@router.get("/pipeline/health")
def pipeline_health(db: Session = Depends(get_db)):
    catalog = catalog_stats()
    total_articles = db.query(Article).count()
    by_cat_rows = db.query(Article.category).all()
    by_category = dict(Counter((c or "unknown") for (c,) in by_cat_rows))

    latest = (
        db.query(IngestRun)
        .order_by(IngestRun.id.desc())
        .first()
    )
    recent_runs = (
        db.query(IngestRun)
        .order_by(IngestRun.id.desc())
        .limit(5)
        .all()
    )

    status = "ok"
    if latest and latest.feeds_total and latest.feeds_failed_count:
        fail_ratio = latest.feeds_failed_count / max(latest.feeds_total, 1)
        if fail_ratio >= 0.5:
            status = "degraded"
        elif fail_ratio > 0:
            status = "partial"
    if total_articles == 0:
        status = "empty"

    return {
        "status": status,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "db": "sqlite" if IS_SQLITE else ("postgres" if IS_POSTGRES else "unknown"),
        "catalog": {
            "category_count": catalog["category_count"],
            "feed_count": catalog["feed_count"],
            "categories": catalog["categories"],
        },
        "articles": {
            "total": total_articles,
            "by_category": by_category,
        },
        "users": db.query(User).count(),
        "briefings": db.query(Briefing).count(),
        "last_ingest": _serialize_run(latest),
        "recent_ingests": [_serialize_run(r) for r in recent_runs],
    }
