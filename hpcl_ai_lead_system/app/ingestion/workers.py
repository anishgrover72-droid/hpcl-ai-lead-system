# app/ingestion/workers.py
# ==========================================================
# Ingestion Workers: scheduled fetch from registered sources.
# Uses httpx for fetching; APScheduler for cron-like scheduling.
# ==========================================================

import logging
from typing import Optional

import httpx
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.db import get_db, Source
from app.ingestion.provenance import log_raw_signal

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def fetch_url(url: str, method: str = "GET", timeout: float = 30.0) -> Optional[str]:
    """Fetch content from URL. Returns raw text/HTML or None on failure."""
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            r = client.request(method, url)
            r.raise_for_status()
            return r.text
    except Exception as e:
        logger.warning("Fetch failed for %s: %s", url, e)
        return None


def ingest_source(source: Source) -> int:
    """
    Ingest one source. Returns count of new signals stored.
    Supports RSS, API, and simple crawl via config.
    """
    config = source.config or {}
    url = config.get("url") or config.get("rss_url") or config.get("endpoint")
    if not url:
        logger.warning("No URL in config for source %s", source.domain)
        return 0

    raw = fetch_url(url)
    if not raw:
        return 0

    rid = log_raw_signal(
        source_id=source.id,
        url=url,
        crawl_method=source.access_method,
        raw_content=raw,
        metadata={"domain": source.domain, "source_type": source.source_type},
        clean_html=source.access_method == "crawl",
    )
    return 1 if rid else 0


def run_ingestion_job():
    """Scheduled job: ingest all active sources."""
    with get_db() as db:
        sources = db.query(Source).filter(Source.is_active == True).all()

    total = 0
    for s in sources:
        try:
            total += ingest_source(s)
        except Exception as e:
            logger.error("Ingestion failed for source %s: %s", s.domain, e)

    logger.info("Ingestion complete: %d new signals from %d sources", total, len(sources))
    return total


def start_scheduler(interval_minutes: int = 60):
    """Start background ingestion scheduler."""
    scheduler.add_job(
        run_ingestion_job,
        trigger=IntervalTrigger(minutes=interval_minutes),
        id="ingestion",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Ingestion scheduler started (interval=%d min)", interval_minutes)


def stop_scheduler():
    """Stop background scheduler."""
    scheduler.shutdown()
