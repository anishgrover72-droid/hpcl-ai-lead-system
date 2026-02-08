# app/negative_signal_detection/detector.py
# ==========================================================
# Negative Signal & Exclusion Engine
# Detect: fuel switching, decommissioning, electrification,
# environmental shutdowns. Suppress low-probability leads.
# ==========================================================

import re
from dataclasses import dataclass
from typing import Optional

# Negative signal → affected products
NEGATIVE_SIGNALS = {
    "fuel_switching_detected": {"products": ["FO", "LSHS", "HSD", "LDO"], "severity": "high"},
    "renewable_switch": {"products": ["FO", "LSHS", "HSD", "LDO"], "severity": "high"},
    "gas_conversion": {"products": ["FO", "LSHS"], "severity": "high"},
    "decommissioning": {"products": ["FO", "LSHS", "HSD", "LDO"], "severity": "high"},
    "electrification": {"products": ["HSD", "LDO", "FO"], "severity": "medium"},
    "environmental_shutdown": {"products": ["FO", "LSHS"], "severity": "high"},
    "plant_closure": {"products": ["FO", "LSHS", "HSD", "LDO", "Bitumen"], "severity": "high"},
}

# Pattern → signal type
PATTERNS = [
    (r"\bswitching\s+to\s+(?:renewable|solar|wind)\b", "renewable_switch"),
    (r"\bswitching\s+to\s+gas\b", "gas_conversion"),
    (r"\bfuel\s+switching\b", "fuel_switching_detected"),
    (r"\bconverting\s+to\s+(?:gas|renewable)\b", "fuel_switching_detected"),
    (r"\bdecommissioning\b", "decommissioning"),
    (r"\bdecommissioned\b", "decommissioning"),
    (r"\belectrification\s+(?:of|project)\b", "electrification"),
    (r"\belectric\s+(?:conversion|migration)\b", "electrification"),
    (r"\benvironmental\s+shutdown\b", "environmental_shutdown"),
    (r"\bclosure\s+(?:of|announced)\b", "plant_closure"),
    (r"\bplant\s+closure\b", "plant_closure"),
    (r"\bshutting\s+down\s+(?:boiler|plant)\b", "decommissioning"),
]


@dataclass
class NegativeSignalResult:
    company_id: Optional[str]
    negative_signal: str
    affected_products: list[str]
    severity: str


def detect_negative_signals(
    text: str,
    company_id: Optional[str] = None,
) -> list[NegativeSignalResult]:
    """
    Detect negative signals that should suppress the lead.
    Returns list of NegativeSignalResult.
    """
    if not text or not text.strip():
        return []
    
    t = (text or "").lower()
    results = []
    seen = set()
    
    for pattern, signal_type in PATTERNS:
        if re.search(pattern, t) and signal_type not in seen:
            seen.add(signal_type)
            info = NEGATIVE_SIGNALS.get(signal_type, {"products": [], "severity": "medium"})
            results.append(NegativeSignalResult(
                company_id=company_id,
                negative_signal=signal_type,
                affected_products=info.get("products", []),
                severity=info.get("severity", "medium"),
            ))
    
    return results
