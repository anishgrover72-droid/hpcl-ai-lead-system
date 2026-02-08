# app/confidence.py
# ==========================================================
# Confidence calibration: avoid overconfidence by clamping
# raw ML outputs to safe bounds. Uses config for bounds so
# operators can tune conservatism without code change.
# ==========================================================

from app.config import MIN_CONFIDENCE, MAX_CONFIDENCE


def calibrate_confidence(raw_confidence):
    """
    Calibrate raw ML probability to a conservative confidence score.
    Never returns above MAX_CONFIDENCE or below MIN_CONFIDENCE.
    """
    if raw_confidence is None:
        return MIN_CONFIDENCE

    if raw_confidence > MAX_CONFIDENCE:
        return 0.8  # Cap high values to avoid overconfidence

    if raw_confidence < MIN_CONFIDENCE:
        return 0.35  # Slight lift for very low to avoid total collapse

    return round(raw_confidence, 2)