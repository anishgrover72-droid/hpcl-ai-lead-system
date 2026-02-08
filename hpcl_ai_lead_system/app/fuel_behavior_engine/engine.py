# app/fuel_behavior_engine/engine.py
# ==========================================================
# Fuel Behavior Intelligence Engine (CORE DIFFERENTIATOR)
# Domain rules: equipment + process → HPCL products
# No fuel keywords required in text.
# ==========================================================

import re
from typing import Optional

# Equipment / process → HPCL fuel mapping (domain rules)
EQUIPMENT_TO_FUEL = {
    # Boiler / thermal
    "boiler": {"products": ["FO", "LSHS"], "reason": "Boiler typically uses FO/LSHS"},
    "boilers": {"products": ["FO", "LSHS"], "reason": "Boiler typically uses FO/LSHS"},
    "furnace": {"products": ["FO"], "reason": "Furnace typically uses FO"},
    "furnaces": {"products": ["FO"], "reason": "Furnace typically uses FO"},
    "lsps": {"products": ["FO", "LSHS"], "reason": "LSPS (low sulphur) compatible with FO/LSHS"},
    "hsfo": {"products": ["FO"], "reason": "Heavy sulphur fuel oil"},
    
    # Power / gensets
    "genset": {"products": ["HSD", "LDO"], "reason": "Gensets use HSD/LDO"},
    "gensets": {"products": ["HSD", "LDO"], "reason": "Gensets use HSD/LDO"},
    "dg set": {"products": ["HSD", "LDO"], "reason": "DG sets use HSD/LDO"},
    "diesel generator": {"products": ["HSD", "LDO"], "reason": "Diesel generators use HSD/LDO"},
    "captive power": {"products": ["LDO", "FO"], "reason": "Captive power uses LDO/FO"},
    "captive plant": {"products": ["LDO", "FO"], "reason": "Captive power plant uses LDO/FO"},
    
    # Road / infra
    "hot mix plant": {"products": ["Bitumen"], "reason": "Hot mix plant for roads uses Bitumen"},
    "hmp": {"products": ["Bitumen"], "reason": "HMP = Hot mix plant, Bitumen"},
    "road project": {"products": ["Bitumen"], "reason": "Road construction requires Bitumen"},
    "road construction": {"products": ["Bitumen"], "reason": "Road construction requires Bitumen"},
    "asphalt": {"products": ["Bitumen"], "reason": "Asphalt production uses Bitumen"},
    
    # Marine / bunker
    "shipping": {"products": ["Marine Bunker", "HSFO"], "reason": "Shipping uses marine bunker fuels"},
    "vessel": {"products": ["Marine Bunker"], "reason": "Vessels use marine bunker"},
    "port": {"products": ["Marine Bunker"], "reason": "Port operations involve bunker fuels"},
    "dredging": {"products": ["Marine Bunker", "MDO"], "reason": "Dredging vessels use bunker/MDO"},
    
    # Chemicals / specialty
    "jute mill": {"products": ["JBO"], "reason": "Jute processing uses JBO"},
    "jute processing": {"products": ["JBO"], "reason": "Jute industry uses JBO"},
    "solvent extraction": {"products": ["Hexane", "Solvent 1425"], "reason": "Solvent extraction uses Hexane/Solvent"},
    "paint": {"products": ["Hexane", "Solvent 1425"], "reason": "Paint industry uses solvents"},
    "pharma": {"products": ["Hexane", "Solvent 1425"], "reason": "Pharma uses solvents"},
}

# Industry → likely fuels (fallback when equipment not detected)
INDUSTRY_TO_FUEL = {
    "infrastructure": {"products": ["Bitumen"], "reason": "Infrastructure sector"},
    "cement": {"products": ["FO", "LSHS", "HSD"], "reason": "Cement is energy-intensive"},
    "steel": {"products": ["FO", "LSHS", "HSD"], "reason": "Steel manufacturing uses thermal fuels"},
    "power": {"products": ["FO", "LDO", "HSD"], "reason": "Power sector thermal fuels"},
    "manufacturing": {"products": ["HSD", "LDO", "FO"], "reason": "Manufacturing uses multiple fuels"},
    "chemicals": {"products": ["Hexane", "Solvent 1425"], "reason": "Chemical processing"},
    "shipping": {"products": ["Marine Bunker"], "reason": "Shipping uses bunker fuels"},
    "textile": {"products": ["HSD", "LDO", "FO"], "reason": "Textile mills use thermal"},
    "jute": {"products": ["JBO"], "reason": "Jute sector uses JBO"},
}


def _normalize(text: str) -> str:
    return (text or "").lower().strip()


def infer_fuel_from_equipment(text: str) -> list[dict]:
    """
    Infer HPCL products from equipment/process mentions.
    Returns list of {product, confidence, reason_code, uncertainty}.
    """
    if not text:
        return []
    t = _normalize(text)
    seen = set()
    results = []
    for phrase, mapping in EQUIPMENT_TO_FUEL.items():
        if phrase in t or re.search(rf"\b{re.escape(phrase)}\b", t):
            for prod in mapping["products"]:
                if prod not in seen:
                    seen.add(prod)
                    results.append({
                        "product": prod,
                        "confidence": 0.82,
                        "reason_code": mapping["reason"],
                        "uncertainty": False,
                    })
    return results


def infer_fuel_from_industry(industry: str) -> list[dict]:
    """Fallback: infer from industry when no equipment detected."""
    if not industry:
        return []
    ind = _normalize(industry)
    for key, mapping in INDUSTRY_TO_FUEL.items():
        if key in ind:
            return [
                {"product": p, "confidence": 0.65, "reason_code": mapping["reason"], "uncertainty": True}
                for p in mapping["products"]
            ]
    return []


def infer_fuel_from_signals(
    text: str,
    industry: Optional[str] = None,
    top_k: int = 3,
) -> dict:
    """
    Full inference: equipment first, then industry fallback.
    Output: top products, reason codes, confidence, uncertainty flag.
    """
    by_equip = infer_fuel_from_equipment(text)
    if by_equip:
        # Dedupe by product, keep highest confidence
        by_prod = {}
        for r in by_equip:
            p = r["product"]
            if p not in by_prod or r["confidence"] > by_prod[p]["confidence"]:
                by_prod[p] = r
        results = list(by_prod.values())[:top_k]
        uncertainty = all(r.get("uncertainty", False) for r in results)
        return {
            "top_products": results,
            "reason_codes": [r["reason_code"] for r in results],
            "confidence": results[0]["confidence"] if results else 0,
            "uncertainty": uncertainty,
            "source": "equipment",
        }
    
    by_ind = infer_fuel_from_industry(industry or "")
    if by_ind:
        return {
            "top_products": by_ind[:top_k],
            "reason_codes": [r["reason_code"] for r in by_ind[:top_k]],
            "confidence": by_ind[0]["confidence"] if by_ind else 0,
            "uncertainty": True,
            "source": "industry",
        }
    
    return {
        "top_products": [],
        "reason_codes": [],
        "confidence": 0,
        "uncertainty": True,
        "source": "none",
    }
