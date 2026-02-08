# app/analytics.py
# ==========================================================
# Analytics & Monitoring Layer
# Metrics for system health, lead funnel, feedback outcomes
# ==========================================================

from datetime import datetime, timedelta
from typing import Optional

from app.db import get_db, RawSignal, LeadDossier, Feedback


def get_ingestion_stats(hours: int = 24) -> dict:
    """Signals ingested in last N hours."""
    since = datetime.utcnow() - timedelta(hours=hours)
    with get_db() as db:
        count = db.query(RawSignal).filter(RawSignal.fetched_at >= since).count()
    return {"signals_last_24h": count, "window_hours": hours}


def get_lead_funnel_stats() -> dict:
    """Lead counts by priority bucket."""
    with get_db() as db:
        dossiers = db.query(LeadDossier).all()
    hot = sum(1 for d in dossiers if d.priority_bucket == "Hot")
    warm = sum(1 for d in dossiers if d.priority_bucket == "Warm")
    cold = sum(1 for d in dossiers if d.priority_bucket == "Cold")
    other = len(dossiers) - hot - warm - cold
    return {
        "total_leads": len(dossiers),
        "hot": hot,
        "warm": warm,
        "cold": cold,
        "unbucket": other,
    }


def get_feedback_summary() -> dict:
    """Feedback outcomes: accepted, rejected, converted."""
    with get_db() as db:
        rows = db.query(Feedback).all()
    summary = {"accepted": 0, "rejected": 0, "converted": 0, "other": 0}
    for r in rows:
        k = r.outcome.lower() if r.outcome else "other"
        if k in summary:
            summary[k] += 1
        else:
            summary["other"] += 1
    return summary


def get_health_metrics() -> dict:
    """Combined health/metrics snapshot."""
    return {
        "ingestion": get_ingestion_stats(),
        "lead_funnel": get_lead_funnel_stats(),
        "feedback": get_feedback_summary(),
        "timestamp": datetime.utcnow().isoformat(),
    }
