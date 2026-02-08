# app/pre_signal_intelligence/detector.py
# ==========================================================
# Pre-Signal Intelligence: demand formation BEFORE tenders
# EPC awards, boiler installations, captive power, road phases,
# port/shipping activity.
# ==========================================================

import re
from dataclasses import dataclass
from typing import Optional

from app.fuel_behavior_engine import infer_fuel_from_signals


# Trigger events → typical days to procurement
TRIGGER_TO_DAYS = {
    "epc_contract_award": 45,
    "epc_phase_completion": 30,
    "boiler_installation_detected": 30,
    "boiler_commissioning": 14,
    "furnace_installation": 30,
    "genset_installation": 21,
    "captive_power_setup": 45,
    "road_phase_transition": 60,
    "hot_mix_plant_commissioning": 21,
    "port_activity_detected": 30,
    "shipping_expansion": 45,
    "dredging_activity": 30,
}

# Pattern → trigger event
PATTERNS = [
    (r"\bepc\s+contract\s+(?:award|won|bagged)\b", "epc_contract_award"),
    (r"\bepc\s+phase\s+(?:completion|completed)\b", "epc_phase_completion"),
    (r"\bboiler\s+(?:installation|installed|commissioned)\b", "boiler_installation_detected"),
    (r"\bboiler\s+commissioning\b", "boiler_commissioning"),
    (r"\bfurnace\s+(?:installation|commissioned)\b", "furnace_installation"),
    (r"\b(?:genset|dg\s+set)\s+(?:installation|added|commissioned)\b", "genset_installation"),
    (r"\bcaptive\s+power\s+(?:plant|setup|project)\b", "captive_power_setup"),
    (r"\broad\s+(?:construction|project)\s+(?:phase|enters)\b", "road_phase_transition"),
    (r"\bhot\s+mix\s+plant\s+(?:commissioned|installation)\b", "hot_mix_plant_commissioning"),
    (r"\bport\s+(?:expansion|development|activity)\b", "port_activity_detected"),
    (r"\bshipping\s+(?:expansion|fleet|vessel)\b", "shipping_expansion"),
    (r"\bdredging\s+(?:project|activity|awarded)\b", "dredging_activity"),
]


@dataclass
class PreSignalResult:
    company_id: Optional[str]
    signal_type: str
    fuel_behavior_hint: list[str]
    trigger_event: str
    estimated_time_to_procurement_days: int
    confidence: float


def detect_pre_signals(
    text: str,
    company_id: Optional[str] = None,
    industry: Optional[str] = None,
) -> list[PreSignalResult]:
    """
    Detect pre-signals: fuel demand formation before explicit procurement.
    Returns list of PreSignalResult.
    """
    if not text or not text.strip():
        return []
    
    t = (text or "").lower()
    results = []
    seen_events = set()
    
    for pattern, trigger in PATTERNS:
        if re.search(pattern, t, re.IGNORECASE) and trigger not in seen_events:
            seen_events.add(trigger)
            fuel_result = infer_fuel_from_signals(text, industry=industry, top_k=3)
            products = [p["product"] for p in fuel_result.get("top_products", [])]
            if not products:
                products = ["FO", "LSHS"]  # Default thermal when equipment detected
            conf = fuel_result.get("confidence", 0.7) if fuel_result else 0.78
            days = TRIGGER_TO_DAYS.get(trigger, 30)
            
            results.append(PreSignalResult(
                company_id=company_id,
                signal_type="pre_signal",
                fuel_behavior_hint=products[:3],
                trigger_event=trigger,
                estimated_time_to_procurement_days=days,
                confidence=round(conf, 2),
            ))
    
    return results
