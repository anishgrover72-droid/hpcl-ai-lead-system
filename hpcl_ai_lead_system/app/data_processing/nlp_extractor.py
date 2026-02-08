# app/nlp_extractor.py
# ==========================================================
# NLP Signal Extraction Layer
#
# Purpose:
# Convert raw unstructured text (news, tenders, PDFs)
# into structured business signals.
#
# This is NOT keyword matching.
# We use:
# - spaCy NER
# - domain phrase matching
# - light heuristics with confidence scoring
# ==========================================================

import spacy
from spacy.matcher import PhraseMatcher

# Load spaCy model once
nlp = spacy.load("en_core_web_sm")

# ----------------------------------------------------------
# Domain-specific phrases (can be expanded later)
# ----------------------------------------------------------

EVENT_PHRASES = [
    "road construction",
    "infrastructure development",
    "plant expansion",
    "capacity expansion",
    "tender issued",
    "project awarded",
    "boiler installation",
    "hot mix plant"
]

PRODUCT_KEYWORDS = [
    "bitumen",
    "fuel oil",
    "fo",
    "hsd",
    "ldo",
    "hexane",
    "solvent"
]

# Build phrase matchers
event_matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
product_matcher = PhraseMatcher(nlp.vocab, attr="LOWER")

event_matcher.add(
    "EVENTS",
    [nlp(text) for text in EVENT_PHRASES]
)

product_matcher.add(
    "PRODUCTS",
    [nlp(text) for text in PRODUCT_KEYWORDS]
)


# ----------------------------------------------------------
# Core NLP extraction function
# ----------------------------------------------------------

def extract_signals(raw_text: str):
    """
    Extract structured business signals from raw text.

    Returns:
    - structured signals
    - extraction confidence
    - uncertainty flags
    """

    doc = nlp(raw_text)

    companies = set()
    locations = set()
    events = set()
    products = set()

    uncertainty = []
    confidence = 0.0

    # -----------------------------
    # Named Entity Recognition
    # -----------------------------
    for ent in doc.ents:
        if ent.label_ == "ORG":
            companies.add(ent.text)
            confidence += 0.2

        if ent.label_ in ["GPE", "LOC"]:
            locations.add(ent.text)
            confidence += 0.1

    # -----------------------------
    # Event phrase detection
    # -----------------------------
    for match_id, start, end in event_matcher(doc):
        events.add(doc[start:end].text)
        confidence += 0.2

    # -----------------------------
    # Product keyword detection
    # -----------------------------
    for match_id, start, end in product_matcher(doc):
        products.add(doc[start:end].text)
        confidence += 0.2

    # -----------------------------
    # Uncertainty handling
    # -----------------------------
    if not companies:
        uncertainty.append("Company name not clearly detected")

    if not events:
        uncertainty.append("Event type not clearly detected")

    if not products:
        uncertainty.append("Product not explicitly mentioned")

    # Cap confidence to 1.0
    confidence = min(confidence, 1.0)

    return {
        "companies": list(companies),
        "locations": list(locations),
        "events": list(events),
        "products": list(products),
        "confidence": round(confidence, 2),
        "uncertainty_flags": uncertainty
    }