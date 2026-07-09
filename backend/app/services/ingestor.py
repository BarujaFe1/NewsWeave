import json
import os
import hashlib
import feedparser
import httpx
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.article import Article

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


def fetch_feed(url: str, category: str) -> list[dict]:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/rss+xml, application/xml, text/xml, */*"}
    with httpx.Client(timeout=FEED_TIMEOUT, follow_redirects=True, headers=headers) as client:
        resp = client.get(url)
        resp.raise_for_status()
        feed = feedparser.parse(resp.content)

    articles = []
    for entry in feed.entries[:MAX_ENTRIES_PER_FEED]:
        title = entry.get("title", "")
        link = entry.get("link", "")
        if not title or not link:
            continue
        summary = entry.get("summary", "") or entry.get("description", "") or ""
        published = entry.get("published_parsed")
        pub_date = datetime(*published[:6]) if published else datetime.now()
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


def ingest_all_sources(db: Session) -> dict:
    sources = load_sources()
    total = 0
    feeds_ok = 0
    feeds_failed: list[dict] = []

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
                print(f"Erro ao ingerir {url}: {e}")

    return {
        "articles": total,
        "feeds_ok": feeds_ok,
        "feeds_failed": feeds_failed,
    }
