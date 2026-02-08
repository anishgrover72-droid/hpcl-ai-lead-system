# app/trust.py
# ==========================================================
# Trust & reliability model: aggregates ML confidence,
# source credibility, freshness. Outputs trust level and
# reasons so the action policy can decide act / defer / abstain.
#
# Uses config for all thresholds so human-in-the-loop can
# tune behavior WITHOUT retraining or code changes.
# ==========================================================

from app.config import (
    TRUST_HIGH_THRESHOLD,
    TRUST_MEDIUM_THRESHOLD,
    FRESH_SIGNAL_DAYS,
)


def compute_trust(lead, confidence):
    """
    Compute trust score and level from ML confidence, source, and freshness.
    All thresholds come from config for operational tuning.
    """
    reasons = []
    uncertainty = []

    # Additive components; thresholds and freshness from config
    trust_score = confidence * 50
    reasons.append("ML confidence considered")

    if lead.source_type == "tender":
        trust_score += 30
        reasons.append("High credibility source")
    elif lead.source_type == "news":
        trust_score += 15
        reasons.append("Medium credibility source")
    else:
        uncertainty.append("Low credibility source")

    if lead.days_since_signal <= FRESH_SIGNAL_DAYS:
        trust_score += 20
        reasons.append("Recent signal")
    else:
        uncertainty.append("Signal may be stale")

    # Thresholds from config (human-tunable without retraining)
    if trust_score >= TRUST_HIGH_THRESHOLD:
        level = "High"
    elif trust_score >= TRUST_MEDIUM_THRESHOLD:
        level = "Medium"
    else:
        level = "Low"

    return level, round(min(100, max(0, trust_score))), reasons, uncertainty