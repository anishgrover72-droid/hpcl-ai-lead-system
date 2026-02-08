# app/ingestion/provenance.py
# ==========================================================
# Provenance Logger: every extracted document tagged with
# source, timestamp, URL, crawl method, hash for deduplication.
# ==========================================================

import hashlib
from datetime import datetime
from typing import Optional

from app.db import get_db, RawSignal, Source
from app.document_cleaning import html_to_text


def content_hash(content: str) -> str:
    """SHA256 hash for deduplication."""
    if not content:
        return ""
    return hashlib.sha256(content.encode("utf-8", errors="ignore")).hexdigest()


def log_raw_signal(
    source_id: Optional[int],
    url: Optional[str],
    crawl_method: str,
    raw_content: str,
    metadata: Optional[dict] = None,
    clean_html: bool = True,
) -> Optional[int]:
    """
    Store raw signal with full provenance. Returns RawSignal id.
    Skips if content_hash already exists (dedup).
    """
    cleaned = html_to_text(raw_content) if clean_html and raw_content else raw_content
    ch = content_hash(cleaned)
    if not ch:
        return None

    with get_db() as db:
        existing = db.query(RawSignal).filter(RawSignal.content_hash == ch).first()
        if existing:
            return existing.id

        rs = RawSignal(
            source_id=source_id,
            url=url,
            crawl_method=crawl_method,
            content_hash=ch,
            raw_content=raw_content[:50000] if raw_content else None,  # Limit size
            cleaned_content=cleaned[:50000] if cleaned else None,
            metadata_=metadata or {},
        )
        db.add(rs)
        db.flush()
        return rs.id
