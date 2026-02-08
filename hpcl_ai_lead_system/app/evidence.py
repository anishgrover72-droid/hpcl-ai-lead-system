# app/evidence.py
# ==========================================================
# Evidence tracing & provenance
#
# Purpose: Link every decision to concrete signals so that
# auditors and operators can trace WHY a recommendation was
# made. Reduces decision risk by making the system auditable.
#
# This is NOT a full knowledge graph. It is a lightweight
# evidence list attached to each decision output.
# ==========================================================

from typing import List
from app.models import Lead, EvidenceItem


def build_decision_evidence(
    lead: Lead,
    calibrated_confidence: float,
    trust_reasons: List[str],
    uncertainty_flags: List[str],
    ml_product: str,
) -> tuple[List[EvidenceItem], List[EvidenceItem]]:
    """
    Build supporting and uncertainty evidence from the current decision context.
    Used to make every decision evidence-traceable without changing ML outputs.

    Returns:
        (supporting_evidence, uncertainty_evidence)
    """
    supporting: List[EvidenceItem] = []
    uncertainty: List[EvidenceItem] = []

    # --- Source (traceable signal) ---
    supporting.append(EvidenceItem(
        evidence_type="source",
        description=f"Signal source: {lead.source_type}",
        value=lead.source_type,
    ))
    if lead.source_type == "tender":
        supporting.append(EvidenceItem(
            evidence_type="source_reliability",
            description="Official tender source; high credibility",
            value="high",
        ))
    elif lead.source_type == "news":
        supporting.append(EvidenceItem(
            evidence_type="source_reliability",
            description="News source; medium credibility",
            value="medium",
        ))
    else:
        uncertainty.append(EvidenceItem(
            evidence_type="source_reliability",
            description="Low credibility source; reduces trust",
            value="low",
        ))

    # --- Freshness (temporal signal) ---
    supporting.append(EvidenceItem(
        evidence_type="freshness",
        description=f"Signal age: {lead.days_since_signal} days",
        value=lead.days_since_signal,
    ))
    if lead.days_since_signal <= 3:
        supporting.append(EvidenceItem(
            evidence_type="freshness_effect",
            description="Recent signal; supports acting now",
            value="recent",
        ))
    else:
        uncertainty.append(EvidenceItem(
            evidence_type="freshness_effect",
            description="Signal may be stale; reduces urgency",
            value="stale",
        ))

    # --- ML output (inference, not decision) ---
    supporting.append(EvidenceItem(
        evidence_type="ml_inference",
        description=f"ML product suggestion: {ml_product}",
        value=ml_product,
    ))
    supporting.append(EvidenceItem(
        evidence_type="ml_confidence",
        description=f"Calibrated confidence: {calibrated_confidence:.2f}",
        value=round(calibrated_confidence, 2),
    ))

    # --- Trust reasons (already computed) ---
    for reason in trust_reasons:
        supporting.append(EvidenceItem(
            evidence_type="trust_reason",
            description=reason,
            value=None,
        ))

    # --- Uncertainty flags (from trust layer) ---
    for flag in uncertainty_flags:
        uncertainty.append(EvidenceItem(
            evidence_type="uncertainty",
            description=flag,
            value=None,
        ))

    return supporting, uncertainty
