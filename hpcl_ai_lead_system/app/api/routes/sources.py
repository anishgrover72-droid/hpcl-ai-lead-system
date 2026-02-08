# app/api/routes/sources.py - Source registry and ingestion

from fastapi import APIRouter
from app.models import SourceCreate
from app.db import get_db, Source, RawSignal
from app.ingestion.workers import run_ingestion_job

router = APIRouter(prefix="", tags=["sources"])


@router.post("/sources")
def create_source(source: SourceCreate):
    with get_db() as db:
        s = Source(
            domain=source.domain,
            source_type=source.source_type,
            access_method=source.access_method,
            crawl_frequency_minutes=source.crawl_frequency_minutes,
            trust_score=source.trust_score,
            config={"url": source.url} if source.url else {},
        )
        db.add(s)
        db.flush()
        return {"id": s.id, "domain": s.domain}


@router.get("/sources")
def list_sources():
    with get_db() as db:
        sources = db.query(Source).all()
    return [
        {"id": s.id, "domain": s.domain, "source_type": s.source_type, "is_active": s.is_active}
        for s in sources
    ]


@router.post("/ingestion/run")
def trigger_ingestion():
    count = run_ingestion_job()
    return {"status": "complete", "new_signals": count}


@router.get("/signals")
def list_signals(limit: int = 50):
    with get_db() as db:
        signals = db.query(RawSignal).order_by(RawSignal.fetched_at.desc()).limit(limit).all()
    return [
        {"id": s.id, "url": s.url, "fetched_at": s.fetched_at.isoformat() if s.fetched_at else None}
        for s in signals
    ]
