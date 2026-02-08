# app/insight_ux.py
# ==========================================================
# Simplified Output UX: 1 high-confidence insight per officer
# One-line action-oriented explanation
# ==========================================================

from typing import Optional
from datetime import datetime, timedelta

from app.db import get_db, LeadDossier


def build_one_line_insight(dossier: dict) -> str:
    """
    Build one-line action-oriented explanation.
    Example: "XYZ Chemicals likely to require LSHS in 21–30 days due to boiler installation + EPC award."
    """
    company = dossier.get("company_name", "Company")
    product = dossier.get("ml_product", "fuel")
    why_now = dossier.get("why_now", "Signal detected")
    urgency = dossier.get("urgency_window_days", 21)
    
    return f"{company} likely to require {product} in {urgency}-{urgency+9} days due to {why_now}."


def get_top_insight_for_officer(officer_id: Optional[str] = None) -> Optional[dict]:
    """
    Return 1 high-confidence insight per sales officer per day.
    Prioritizes Hot > Warm, highest trust first.
    """
    cutoff = datetime.utcnow() - timedelta(days=1)
    
    with get_db() as db:
        q = (
            db.query(LeadDossier)
            .filter(LeadDossier.created_at >= cutoff)
            .filter(LeadDossier.abstained == False)
        )
        if officer_id:
            q = q.filter(LeadDossier.assigned_officer_id == officer_id)
        dossiers = q.order_by(
            LeadDossier.trust_score.desc(),
            LeadDossier.created_at.desc(),
        ).limit(10).all()
    
    for d in dossiers:
        bucket = d.priority_bucket or ""
        if bucket != "Hot" and (d.trust_score or 0) < 60:
            continue
        full = d.full_dossier or {}
        full["company_name"] = d.company_name
        full["ml_product"] = d.ml_product
        full["why_now"] = full.get("why_now", "Signal detected")
        full["urgency_window_days"] = full.get("urgency_window_days", 21)
        return {
            "insight": build_one_line_insight(full),
            "company": d.company_name,
            "product": d.ml_product,
            "dossier_id": d.id,
            "trust_level": d.trust_level,
        }
    return None
