# app/document_cleaning.py
# ==========================================================
# Layer 2: Document Cleaning & Normalization
# HTML → clean text, boilerplate removal, basic normalization.
# ==========================================================

import re
from typing import Optional

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None


# Common boilerplate patterns to strip
BOILERPLATE_TAGS = ["script", "style", "nav", "footer", "header", "aside", "form"]


def html_to_text(html: str) -> str:
    """Extract clean text from HTML. Requires beautifulsoup4."""
    if not html or not html.strip():
        return ""
    if BeautifulSoup is None:
        # Fallback: crude regex strip
        return re.sub(r"<[^>]+>", " ", html)
    soup = BeautifulSoup(html, "html.parser")
    for tag in BOILERPLATE_TAGS:
        for el in soup.find_all(tag):
            el.decompose()
    text = soup.get_text(separator=" ", strip=True)
    return normalize_text(text)


def normalize_text(text: str) -> str:
    """Normalize whitespace and clean up artifacts."""
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\n{2,}", "\n\n", text)
    return text.strip()


def segment_sentences(text: str) -> list[str]:
    """Simple sentence segmentation for further NLP."""
    if not text:
        return []
    # Split on sentence boundaries
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]
