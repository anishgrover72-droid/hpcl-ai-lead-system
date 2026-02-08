# app/dossier_explainability.py
# ==========================================================
# HPCL-Native Explainability (no black-box scoring)
# Why this company, why this product, why HPCL, depot, PSU trust
# ==========================================================

from typing import Optional

from app.routing import route_lead, get_nearest_depot


def build_hpcl_explainability(
    company_name: str,
    industry: Optional[str],
    ml_product: str,
    signal_type: Optional[str],
    top_products: list,
    existing_hpcl_relationship: bool = False,
    locations: Optional[list] = None,
) -> dict:
    """
    Build HPCL-native explainability for lead dossier.
    Returns structured explainability block.
    """
    dsro, _ = route_lead(company_name, locations=locations, industry=industry)
    depot = get_nearest_depot(dsro)
    
    why_company = _why_this_company(company_name, industry, signal_type)
    why_product = _why_this_product(ml_product, top_products, industry)
    why_hpcl = _why_hpcl_positioned(depot, existing_hpcl_relationship)
    
    return {
        "why_this_company": why_company,
        "why_this_product": why_product,
        "why_hpcl_positioned": why_hpcl,
        "nearest_depot": depot,
        "psu_trust": "HPCL PSU; procurement compliance and reliability",
        "existing_hpcl_relationship": existing_hpcl_relationship,
        "dsro": dsro,
    }


def _why_this_company(name: str, industry: Optional[str], signal_type: Optional[str]) -> str:
    parts = [f"Signal from {name}"]
    if industry:
        parts.append(f"in {industry} sector")
    if signal_type:
        parts.append(f"({signal_type})")
    return " ".join(parts) + "."


def _why_this_product(product: str, top_products: list, industry: Optional[str]) -> str:
    reasons = []
    for tp in (top_products or [])[:2]:
        r = tp.get("reason_code") if isinstance(tp, dict) else ""
        if r:
            reasons.append(r)
    if reasons:
        return " ".join(reasons)
    if industry:
        return f"Inferred from {industry} industry pattern."
    return f"Product recommendation: {product}."


def _why_hpcl_positioned(depot: str, existing_relationship: bool) -> str:
    parts = [f"Nearest depot: {depot}."]
    if existing_relationship:
        parts.append("Existing HPCL relationship; opportunity to retain/expand.")
    else:
        parts.append("PSU trust; suitable for new account acquisition.")
    return " ".join(parts)
