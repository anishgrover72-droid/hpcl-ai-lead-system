# app/feedback.py
# ==========================================================
# Layer 10: Feedback Loop & Learning
# Sales officer outcomes → persisted → retrain weights
# ==========================================================

from app.db import get_db, Feedback
from app.models import FeedbackCreate


def record_feedback(feedback: FeedbackCreate) -> int:
    """Persist feedback to DB. Returns feedback id."""
    with get_db() as db:
        fb = Feedback(
            company_name=feedback.company_name,
            outcome=feedback.outcome,
            notes=feedback.notes,
            lead_dossier_id=feedback.lead_dossier_id,
        )
        db.add(fb)
        db.flush()
        return fb.id


def feedback_summary() -> dict:
    """Aggregated feedback outcomes from DB."""
    with get_db() as db:
        rows = db.query(Feedback).all()
    summary = {"accepted": 0, "rejected": 0, "converted": 0}
    for r in rows:
        k = r.outcome.lower() if r.outcome else None
        if k in summary:
            summary[k] += 1
    return summary