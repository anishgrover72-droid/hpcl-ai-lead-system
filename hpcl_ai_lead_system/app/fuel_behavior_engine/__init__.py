# app/fuel_behavior_engine/
# Maps equipment + industrial process → HPCL fuel products (domain rules).
# Works even when no fuel keywords exist in text.

from app.fuel_behavior_engine.engine import (
    infer_fuel_from_equipment,
    infer_fuel_from_industry,
    infer_fuel_from_signals,
    EQUIPMENT_TO_FUEL,
)

__all__ = [
    "infer_fuel_from_equipment",
    "infer_fuel_from_industry",
    "infer_fuel_from_signals",
    "EQUIPMENT_TO_FUEL",
]
