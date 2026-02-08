# app/config.py
# ==========================================================
# Central configuration for the Lead Intelligence System
#
# This file contains:
# - Thresholds
# - Weights
# - Tunable parameters
#
# IMPORTANT:
# No business logic should live here.
# Only values that may evolve over time.
# ==========================================================


# -------------------------------
# NLP Configuration
# -------------------------------

# Minimum NLP confidence required to trust extraction
MIN_NLP_CONFIDENCE = 0.4


# -------------------------------
# Confidence Calibration
# -------------------------------

# Hard bounds to avoid overconfidence
MIN_CONFIDENCE = 0.3
MAX_CONFIDENCE = 0.85


# -------------------------------
# Trust Scoring Weights
# -------------------------------

TRUST_WEIGHTS = {
    "ml_confidence": 0.5,
    "source_reliability": 0.3,
    "freshness": 0.2
}


# -------------------------------
# Freshness Thresholds (days)
# -------------------------------

FRESH_SIGNAL_DAYS = 3
STALE_SIGNAL_DAYS = 7


# -------------------------------
# Action Policy Thresholds
# -------------------------------

TRUST_HIGH_THRESHOLD = 80
TRUST_MEDIUM_THRESHOLD = 50

# When trust is Low AND calibrated confidence is below this,
# the system explicitly abstains (refuses to recommend).
# SoRTa-style: "do nothing" is a valid, engineered output.
ABSTAIN_CONFIDENCE_THRESHOLD = 0.5


# -------------------------------
# Lead Scoring Priority Buckets (Hot / Warm / Cold)
# -------------------------------

LEAD_SCORE_HOT = 70
LEAD_SCORE_WARM = 40