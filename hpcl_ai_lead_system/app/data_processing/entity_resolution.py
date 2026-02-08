# app/entity_resolution.py
# ==========================================================
# Layer 3: Entity Resolution & Company Profile Builder
# Same company can appear as "ABC Infra Ltd", "ABC Infra", etc.
# Resolves to a unified Company Master Record.
# ==========================================================

import re
from typing import Optional

from app.db import get_db, Company


def normalize_company_name(name: str) -> str:
    """Strip common suffixes and normalize for matching."""
    if not name or not isinstance(name, str):
        return ""
    name = name.strip()
    # Remove common legal suffixes (case insensitive)
    suffixes = [
        r"\s+(Pvt\.?\s*Ltd\.?|Private\s*Limited|Ltd\.?|Limited|Inc\.?|LLC)$",
        r"\s+\([^)]*\)$",  # Trailing parenthetical
    ]
    for pat in suffixes:
        name = re.sub(pat, "", name, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", name).strip()


def name_similarity(a: str, b: str) -> float:
    """Simple Jaccard-like similarity on token overlap. 0-1."""
    if not a or not b:
        return 0.0
    ta = set(normalize_company_name(a).lower().split())
    tb = set(normalize_company_name(b).lower().split())
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def resolve_or_create_company(
    name: str,
    industry: Optional[str] = None,
    locations: Optional[list] = None,
    domain: Optional[str] = None,
    similarity_threshold: float = 0.7,
) -> Company:
    """
    Find existing company by name similarity or create new.
    Returns Company ORM object.
    """
    norm = normalize_company_name(name)
    if not norm:
        norm = name

    with get_db() as db:
        existing = db.query(Company).all()

        for c in existing:
            if name_similarity(c.canonical_name, name) >= similarity_threshold:
                return c
            if domain and c.domain and c.domain.lower() == domain.lower():
                # Add alias if not present
                aliases = list(c.aliases or [])
                if name not in aliases:
                    aliases.append(name)
                    c.aliases = aliases
                return c

        company = Company(
            canonical_name=norm,
            industry=industry,
            locations=locations or [],
            domain=domain,
        )
        db.add(company)
        db.flush()
        db.refresh(company)
        return company
