from sqlalchemy import Column, Integer, String, DateTime, JSON, func
from app.database import Base


class IngestRun(Base):
    """Persisted snapshot of one RSS ingest pass (observability for demos/CI)."""

    __tablename__ = "ingest_runs"

    id = Column(Integer, primary_key=True, index=True)
    started_at = Column(DateTime, nullable=False)
    finished_at = Column(DateTime, server_default=func.now())
    duration_ms = Column(Integer, default=0)
    articles_added = Column(Integer, default=0)
    feeds_ok = Column(Integer, default=0)
    feeds_failed_count = Column(Integer, default=0)
    feeds_failed = Column(JSON, default=list)
    feeds_total = Column(Integer, default=0)
    note = Column(String, nullable=True)
