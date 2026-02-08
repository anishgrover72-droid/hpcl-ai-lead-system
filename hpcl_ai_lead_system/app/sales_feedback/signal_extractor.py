# app/sales_feedback/signal_extractor.py
# ==========================================================
# Sales Officer Feedback as Signal Input
# Notes → NLP extraction; objections → competitor presence
# Feeds into fuel behavior engine and scoring weights
# ==========================================================

import re
from dataclasses import dataclass
from typing import Optional

# Objection / note patterns → signal type
OBJECTION_PATTERNS = {
    "already_sourcing_elsewhere": r"\b(?:already|currently)\s+sourcing\s+(?:from|with)\b",
    "competitor_present": r"\b(?:iopl|bharat petroleum|reliance|shell|total)\b",
    "price_sensitivity": r"\b(?:price|cost)\s+(?:high|issue|concern)\b",
    "contract_locked": r"\b(?:contract|agreement)\s+(?:locked|signed|existing)\b",
    "renewable_switch": r"\b(?:switching|converting)\s+to\s+(?:solar|renewable)\b",
}


@dataclass
class FeedbackSignalResult:
    company_name: str
    outcome: str
    signal_type: str
    extracted_insight: str
    affects_products: list[str]
    market_intel: Optional[str]


def extract_signals_from_feedback(
    company_name: str,
    outcome: str,
    notes: Optional[str] = None,
) -> list[FeedbackSignalResult]:
    """
    Extract signals from sales feedback notes.
    Feeds into fuel behavior engine and scoring.
    """
    if not notes and not outcome:
        return []
    
    text = (notes or "") + " " + (outcome or "")
    t = text.lower()
    results = []
    seen = set()
    
    for signal_type, pattern in OBJECTION_PATTERNS.items():
        if re.search(pattern, t, re.IGNORECASE) and signal_type not in seen:
            seen.add(signal_type)
            insight = _insight_for_signal(signal_type, notes)
            affects = _affected_products(signal_type)
            market = _market_intel(signal_type, notes)
            results.append(FeedbackSignalResult(
                company_name=company_name,
                outcome=outcome,
                signal_type=signal_type,
                extracted_insight=insight,
                affects_products=affects,
                market_intel=market,
            ))
    
    return results


def _insight_for_signal(signal_type: str, notes: Optional[str]) -> str:
    mapping = {
        "already_sourcing_elsewhere": "Market intel: company already has fuel supplier",
        "competitor_present": "Competitor presence detected; price/value differentiation needed",
        "price_sensitivity": "Price-sensitive account; consider volume/value proposition",
        "contract_locked": "Existing contract; track renewal window",
        "renewable_switch": "Negative signal: renewable migration; deprioritize",
    }
    return mapping.get(signal_type, notes or "Feedback signal extracted")


def _affected_products(signal_type: str) -> list[str]:
    if signal_type == "renewable_switch":
        return ["FO", "LSHS", "HSD", "LDO"]
    return []  # General; affects scoring weights


def _market_intel(signal_type: str, notes: Optional[str]) -> Optional[str]:
    if signal_type == "competitor_present" and notes:
        return f"Competitor intel from notes: {notes[:200]}"
    if signal_type == "already_sourcing_elsewhere":
        return "Existing supplier relationship; nurture for switch opportunity"
    return None
