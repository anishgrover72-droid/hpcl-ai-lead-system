# app/sales_feedback/
# Treat feedback as signal input: notes NLP, objection trends, competitor intel

from app.sales_feedback.signal_extractor import (
    extract_signals_from_feedback,
    FeedbackSignalResult,
)

__all__ = ["extract_signals_from_feedback", "FeedbackSignalResult"]
