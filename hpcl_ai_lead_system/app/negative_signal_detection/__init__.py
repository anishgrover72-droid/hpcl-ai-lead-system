# app/negative_signal_detection/
# Suppress leads: fuel switching, decommissioning, electrification.

from app.negative_signal_detection.detector import (
    detect_negative_signals,
    NegativeSignalResult,
)

__all__ = ["detect_negative_signals", "NegativeSignalResult"]
