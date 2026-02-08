# app/utils.py
# ==========================================================
# Shared utility functions used across the system
#
# Purpose:
# - Avoid duplicate logic
# - Centralize common transformations
# ==========================================================

from datetime import datetime
from app.config import MIN_CONFIDENCE, MAX_CONFIDENCE


def normalize_text(text: str) -> str:
    """
    Normalize text safely.
    """
    if not text:
        return ""
    return text.strip().lower()


def clamp_confidence(value: float) -> float:
    """
    Clamp confidence values to safe bounds.
    """
    if value < MIN_CONFIDENCE:
        return MIN_CONFIDENCE
    if value > MAX_CONFIDENCE:
        return MAX_CONFIDENCE
    return round(value, 2)


def current_timestamp() -> str:
    """
    Returns ISO formatted timestamp.
    """
    return datetime.now().isoformat()


def safe_get(d: dict, key: str, default=None):
    """
    Safe dictionary access.
    """
    if not isinstance(d, dict):
        return default
    return d.get(key, default)