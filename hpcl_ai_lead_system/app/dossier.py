# app/dossier.py
# ==========================================================
# Layer 7: Lead Dossier Generation
# Assembles full dossier + HPCL-native explainability
# ==========================================================

from typing import Optional
from datetime import datetime

from app.db import get_db, LeadDossier
from app.models import Lead
from app.routing import route_lead
from app.scoring import score_lead, score_lead_with_why_now, priority_bucket
from app.dossier_explainability import build_hpcl_explainability


def build_and_store_dossier(
    lead: Lead,
    ml_product: str,
    top_products: list,
    raw_conf: float,
    calibrated_conf: float,
    trust_level: str,
    trust_score: float,
    abstained: bool,
    decision_justification: str,
    supporting_evidence: list,
    uncertainty_evidence: list,
    raw_signal_id: Optional[int] = None,
    company_id: Optional[int] = None,
    raw_signal_text: Optional[str] = None,
    existing_hpcl_relationship: bool = False,
    company_locations: Optional[list] = None,
) -> int:
    """
    Build full Lead Dossier and persist. Returns dossier id.
    """
    score_result = score_lead_with_why_now(lead, raw_signal_text)
    score = score_result["lead_score"]
    why_now = score_result["why_now"]
    urgency_days = score_result["urgency_window_days"]
    bucket = priority_bucket(score)
    dsro, officer_id = route_lead(lead.company_name, locations=company_locations, industry=lead.industry)

    hpcl_explain = build_hpcl_explainability(
        company_name=lead.company_name,
        industry=lead.industry,
        ml_product=ml_product,
        signal_type=lead.signal_type,
        top_products=top_products,
        existing_hpcl_relationship=existing_hpcl_relationship,
        locations=company_locations,
    )

    full = {
        "company": lead.company_name,
        "industry": lead.industry,
        "signal_type": lead.signal_type,
        "source_type": lead.source_type,
        "days_since_signal": lead.days_since_signal,
        "ml_product": ml_product,
        "top_products": top_products,
        "lead_score": score,
        "priority_bucket": bucket,
        "trust_level": trust_level,
        "trust_score": trust_score,
        "abstained": abstained,
        "decision_justification": decision_justification,
        "supporting_evidence": supporting_evidence,
        "uncertainty_evidence": uncertainty_evidence,
        "why_now": why_now,
        "urgency_window_days": urgency_days,
        "hpcl_explainability": hpcl_explain,
        "evaluated_at": datetime.utcnow().isoformat(),
    }

    with get_db() as db:
        d = LeadDossier(
            company_id=company_id,
            company_name=lead.company_name,
            industry=lead.industry,
            signal_type=lead.signal_type,
            source_type=lead.source_type,
            days_since_signal=lead.days_since_signal,
            raw_signal_id=raw_signal_id,
            ml_product=ml_product,
            top_products=top_products,
            lead_score=score,
            priority_bucket=bucket,
            trust_level=trust_level,
            trust_score=trust_score,
            abstained=abstained,
            decision_justification=decision_justification,
            supporting_evidence=supporting_evidence,
            uncertainty_evidence=uncertainty_evidence,
            assigned_dsro=dsro,
            assigned_officer_id=officer_id,
            routed_at=datetime.utcnow(),
            full_dossier=full,
        )
        db.add(d)
        db.flush()
        return d.id
