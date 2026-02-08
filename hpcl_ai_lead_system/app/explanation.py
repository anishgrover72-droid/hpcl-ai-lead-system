# app/explanation.py
# ==========================================================
# Decision-grade explanation layer
#
# Purpose: Produce a structured, auditable justification for
# every decision AFTER the decision is made. This is NOT
# chat RAG; the LLM (if added later) must never override
# ML or trust outputs. Here we use templates only for
# safety and determinism.
# ==========================================================

from typing import List
from app.models import EvidenceItem


def build_decision_justification(
    trust_level: str,
    trust_reasons: List[str],
    uncertainty_flags: List[str],
    supporting_evidence: List[EvidenceItem],
    ml_product: str,
    abstained: bool,
) -> str:
    """
    Build a short, consistent justification for the decision.
    Template-based so behavior is deterministic and auditable.
    """
    if abstained:
        return (
            "System abstained: insufficient evidence to recommend action. "
            "Trust level is Low and confidence is below the abstention threshold. "
            "Suggested action: gather more signals or defer to human review."
        )

    parts = [
        f"Recommendation: {ml_product}. "
        f"Trust level: {trust_level}.",
    ]

    if trust_reasons:
        parts.append(" Supporting factors: " + "; ".join(trust_reasons[:3]) + ".")

    if uncertainty_flags:
        parts.append(
            " Uncertainty: " + "; ".join(uncertainty_flags[:3])
            + ". Consider human review if material."
        )

    return " ".join(parts)
