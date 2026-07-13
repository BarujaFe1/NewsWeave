"""RSS ingest endpoint with a lightweight in-process cooldown.

Public demo APIs are intentionally unauthenticated; this cooldown reduces
accidental abuse (hammering upstream RSS feeds) without adding auth complexity.
Optional INGEST_TOKEN env var can require a shared secret header.
"""
import os
import time

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.ingestor import ingest_all_sources

router = APIRouter()

_LAST_INGEST_AT = 0.0
_COOLDOWN_SECONDS = 20


@router.post("/ingest")
def trigger_ingest(
    db: Session = Depends(get_db),
    x_ingest_token: str | None = Header(default=None),
):
    expected = os.getenv("INGEST_TOKEN", "").strip()
    if expected and x_ingest_token != expected:
        raise HTTPException(status_code=401, detail="Token de ingestão inválido")

    global _LAST_INGEST_AT
    now = time.monotonic()
    elapsed = now - _LAST_INGEST_AT
    if _LAST_INGEST_AT and elapsed < _COOLDOWN_SECONDS:
        raise HTTPException(
            status_code=429,
            detail=f"Aguarde {int(_COOLDOWN_SECONDS - elapsed)}s antes de ingerir novamente",
        )

    result = ingest_all_sources(db)
    _LAST_INGEST_AT = time.monotonic()
    return {
        "message": "Ingestão concluída",
        "articles": result["articles"],
        "feeds_ok": result["feeds_ok"],
        "feeds_failed": result["feeds_failed"],
    }
