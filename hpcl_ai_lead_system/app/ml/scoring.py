# app/scoring.py
# ==========================================================
# Rule-based scoring and trust evaluation (NON-AI)
# Layer 6: Lead Scoring Engine - score + Hot/Warm/Cold + why_now
# ==========================================================

import re
from typing import Optional

from app.config import LEAD_SCORE_HOT, LEAD_SCORE_WARM


# Why-now triggers: maintenance, regulatory, seasonality, EPC phase
WHY_NOW_PATTERNS = [
    (r"\bboiler\s+commissioning\s+(?:in|scheduled)\s*(\d+)", "Boiler commissioning scheduled in {0} days"),
    (r"\bepc\s+phase\s+(?:completion|complete)\s+(?:in|by)\s*(\d+)", "EPC phase completion in {0} days"),
    (r"\bmaintenance\s+(?:scheduled|planned|cycle)\b", "Maintenance cycle approaching"),
    (r"\bregulatory\s+deadline\b", "Regulatory deadline driving procurement"),
    (r"\broad\s+season\b", "Road construction season (Bitumen)"),
    (r"\bmonsoon\s+(?:post|after)\b", "Post-monsoon construction push"),
    (r"\bsummer\s+power\b", "Summer power demand (HSD/LDO)"),
]


def _extract_why_now(text: Optional[str], signal_type: Optional[str]) -> tuple[str, int]:
    """
    Extract why_now explanation and urgency_window_days.
    Returns (why_now_string, urgency_days).
    """
    t = (text or "") + " " + (signal_type or "")
    for pattern, template in WHY_NOW_PATTERNS:
        m = re.search(pattern, t, re.IGNORECASE)
        if m:
            days = int(m.group(1)) if m.lastindex and m.group(1).isdigit() else 21
            why = template.format(days) if "{0}" in template else template
            return why, days
    
    # Default from signal_type
    if signal_type and "tender" in (signal_type or "").lower():
        return "Tender active; procurement imminent", 14
    if signal_type and "pre_signal" in (signal_type or "").lower():
        return "Pre-signal: early demand formation", 30
    return "Signal detected; verify urgency", 21


def score_lead(lead):
    """
    Priority score: how important this lead is (0-100).
    """
    score = 0

    # Source importance
    if lead.source_type == "tender":
        score += 40
    elif lead.source_type == "news":
        score += 25
    else:
        score += 10

    # Freshness
    if lead.days_since_signal <= 3:
        score += 30
    elif lead.days_since_signal <= 7:
        score += 15
    else:
        score += 5

    # Explicit product hint
    if lead.product_hint:
        score += 20

    return min(100, score)


def score_lead_with_why_now(lead, raw_signal_text: Optional[str] = None) -> dict:
    """
    Extended scoring: lead_score + why_now + urgency_window_days.
    """
    score = score_lead(lead)
    why_now, urgency_days = _extract_why_now(raw_signal_text, getattr(lead, "signal_type", None))
    return {
        "lead_score": score,
        "why_now": why_now,
        "urgency_window_days": urgency_days,
    }


def priority_bucket(score: float) -> str:
    """Map lead score to Hot / Warm / Cold bucket."""
    if score >= LEAD_SCORE_HOT:
        return "Hot"
    if score >= LEAD_SCORE_WARM:
        return "Warm"
    return "Cold"


def trust_evaluation(lead):
    """
    Trust score answers: should a sales agent act on this?
    This is NOT AI. This is business logic.
    """

    trust_score = 0
    reasons = []

    # Source credibility
    if lead.source_type == "tender":
        trust_score += 40
        reasons.append("Official tender source")
    elif lead.source_type == "news":
        trust_score += 25
        reasons.append("Recognized news source")
    else:
        trust_score += 10
        reasons.append("Low credibility source")

    # Data completeness
    if lead.product_hint:
        trust_score += 30
        reasons.append("Explicit product mentioned")
    else:
        reasons.append("Product inferred indirectly")

    # Freshness
    if lead.days_since_signal <= 5:
        trust_score += 20
        reasons.append("Recent signal")

    # Bucket trust
    if trust_score >= 70:
        trust_level = "High"
    elif trust_score >= 40:
        trust_level = "Medium"
    else:
        trust_level = "Low"

    return trust_level, trust_score, reasons