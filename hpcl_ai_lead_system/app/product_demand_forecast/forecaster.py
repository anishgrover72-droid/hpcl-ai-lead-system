# app/product_demand_forecast/forecaster.py
# ==========================================================
# Product-First Discovery Mode
# Query: "Where will Bitumen demand rise in 60-90 days?"
# Output: Region → product → confidence, candidate companies
# ==========================================================

from typing import Optional
from datetime import datetime, timedelta

from app.db import get_db, LeadDossier, RawSignal
from app.routing import LOCATION_TO_DSRO


def forecast_by_product(
    product: str,
    horizon_days: int = 90,
) -> dict:
    """
    Where will [product] demand rise in the next horizon_days?
    Returns: regions with confidence, candidate companies per region.
    """
    product_lower = (product or "").lower()
    cutoff = datetime.utcnow() - timedelta(days=horizon_days)
    
    with get_db() as db:
        dossiers = (
            db.query(LeadDossier)
            .filter(LeadDossier.created_at >= cutoff)
            .all()
        )
    
    region_to_companies = {}
    region_to_confidence = {}
    
    for d in dossiers:
        # Check if this dossier recommends the product
        match = False
        if d.ml_product and product_lower in (d.ml_product or "").lower():
            match = True
        if not match and d.top_products:
            for tp in (d.top_products or []):
                p = tp.get("product", "") if isinstance(tp, dict) else ""
                if product_lower in str(p).lower():
                    match = True
                    break
        
        if not match:
            continue
        
        region = d.assigned_dsro or "DSRO_Central"
        conf = d.trust_score or 0.5
        if region not in region_to_companies:
            region_to_companies[region] = []
            region_to_confidence[region] = 0
        region_to_companies[region].append({
            "company_name": d.company_name,
            "confidence": conf / 100.0 if conf > 1 else conf,
            "days_since_signal": d.days_since_signal,
        })
        region_to_confidence[region] = max(region_to_confidence[region], conf)
    
    # Build region → product → confidence
    regions = []
    for reg, companies in region_to_companies.items():
        avg_conf = sum(c["confidence"] for c in companies) / len(companies) if companies else 0
        regions.append({
            "region": reg,
            "product": product,
            "confidence": round(avg_conf, 2),
            "candidate_companies": companies[:10],
            "company_count": len(companies),
        })
    
    return {
        "product": product,
        "horizon_days": horizon_days,
        "regions": regions,
    }


def forecast_by_region(
    region: str,
    products: Optional[list[str]] = None,
) -> dict:
    """
    Which products show upcoming demand in [region]?
    """
    cutoff = datetime.utcnow() - timedelta(days=90)
    
    with get_db() as db:
        q = db.query(LeadDossier).filter(LeadDossier.created_at >= cutoff)
        if region and region != "all":
            q = q.filter(LeadDossier.assigned_dsro == region)
        dossiers = q.all()
    
    product_to_companies = {}
    for d in dossiers:
        prods = [d.ml_product] if d.ml_product else []
        for tp in (d.top_products or []):
            p = tp.get("product", "") if isinstance(tp, dict) else ""
            if p and p not in prods:
                prods.append(p)
        
        for p in prods:
            if not p:
                continue
            if products and p not in products:
                continue
            if p not in product_to_companies:
                product_to_companies[p] = []
            product_to_companies[p].append(d.company_name)
    
    return {
        "region": region or "all",
        "product_forecasts": [
            {
                "product": p,
                "candidate_companies": companies[:10],
                "company_count": len(companies),
            }
            for p, companies in product_to_companies.items()
        ],
    }
