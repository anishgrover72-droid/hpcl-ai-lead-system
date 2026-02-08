# app/pre_signal_intelligence/
# Detect fuel demand BEFORE explicit tenders/news.

from app.pre_signal_intelligence.detector import (
    detect_pre_signals,
    PreSignalResult,
)

__all__ = ["detect_pre_signals", "PreSignalResult"]
