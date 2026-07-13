import json
import os
import hashlib
import time
import feedparser
import httpx
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.article import Article
from app.models.ingest_run import IngestRun

USER_AGENT = "NewsWeave/1.0 (+https://newsweave.vercel.app; portfolio-demo)"
FEED_TIMEOUT = 8.0
MAX_ENTRIES_PER_FEED = 20


def _resolve_sources_path() -> str:
    here = os.path.dirname(__file__)
    candidates = [
        # Local monorepo: <repo>/data/sources.json
        os.path.join(here, "..", "..", "..", "data", "sources.json"),
        # Vercel backend service root: <backend>/data/sources.json
        os.path.join(here, "..", "..", "data", "sources.json"),
        os.path.join(os.getcwd(), "data", "sources.json"),
    ]
    for candidate in candidates:
        path = os.path.abspath(candidate)
        if os.path.isfile(path):
            return path
    return os.path.abspath(candidates[0])


SOURCES_PATH = _resolve_sources_path()


def load_sources():
    with open(SOURCES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def content_hash(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()[:16]


def normalize_link(link: str) -> str:
    """Strip common tracking query params for stabler idempotency."""
    if not link:
        return link
    base = link.split("#", 1)[0]
    if "?" not in base:
        return base
    path, query = base.split("?", 1)
    drop = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "fbclid", "gclid"}
    kept = []
    for part in query.split("&"):
        if not part:
            continue
        key = part.split("=", 1)[0].lower()
        if key in drop:
            continue
        kept.append(part)
    return path if not kept else f"{path}?{'&'.join(kept)}"


def fetch_feed(url: str, category: str) -> list[dict]:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/rss+xml, application/xml, text/xml, */*"}
    with httpx.Client(timeout=FEED_TIMEOUT, follow_redirects=True, headers=headers) as client:
        resp = client.get(url)
        resp.raise_for_status()
        feed = feedparser.parse(resp.content)

    articles = []
    for entry in feed.entries[:MAX_ENTRIES_PER_FEED]:
        title = entry.get("title", "")
        link = normalize_link(entry.get("link", ""))
        if not title or not link:
            continue
        summary = entry.get("summary", "") or entry.get("description", "") or ""
        published = entry.get("published_parsed")
        pub_date = datetime(*published[:6]) if published else datetime.now(timezone.utc).replace(tzinfo=None)
        articles.append({
            "title": title,
            "link": link,
            "summary": summary[:500],
            "category": category,
            "source": feed.feed.get("title", url),
            "published_at": pub_date,
            "content_hash": content_hash(title + summary[:200]),
        })
    return articles


def catalog_stats() -> dict:
    sources = load_sources()
    feed_count = sum(len(urls) for urls in sources.values())
    return {
        "categories": list(sources.keys()),
        "category_count": len(sources),
        "feed_count": feed_count,
        "sources_path": SOURCES_PATH,
    }


def ingest_all_sources(db: Session, *, note: str | None = None) -> dict:
    sources = load_sources()
    started = datetime.now(timezone.utc).replace(tzinfo=None)
    t0 = time.perf_counter()
    total = 0
    feeds_ok = 0
    feeds_failed: list[dict] = []
    feeds_total = sum(len(urls) for urls in sources.values())

    for category, urls in sources.items():
        for url in urls:
            try:
                articles = fetch_feed(url, category)
                for art in articles:
                    existing = db.query(Article).filter(Article.link == art["link"]).first()
                    if not existing:
                        db.add(Article(**art))
                        total += 1
                db.commit()
                feeds_ok += 1
            except Exception as e:
                db.rollback()
                feeds_failed.append({"url": url, "category": category, "error": str(e)[:200]})

    finished = datetime.now(timezone.utc).replace(tzinfo=None)
    duration_ms = int((time.perf_counter() - t0) * 1000)

    run = IngestRun(
        started_at=started,
        finished_at=finished,
        duration_ms=duration_ms,
        articles_added=total,
        feeds_ok=feeds_ok,
        feeds_failed_count=len(feeds_failed),
        feeds_failed=feeds_failed,
        feeds_total=feeds_total,
        note=note,
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    return {
        "articles": total,
        "feeds_ok": feeds_ok,
        "feeds_failed": feeds_failed,
        "feeds_total": feeds_total,
        "duration_ms": duration_ms,
        "run_id": run.id,
        "started_at": started.isoformat(),
        "finished_at": finished.isoformat(),
    }
