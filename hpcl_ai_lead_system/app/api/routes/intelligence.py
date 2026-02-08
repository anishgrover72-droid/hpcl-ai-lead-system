# app/api/routes/intelligence.py - Product forecast, pre-signal, companies

from fastapi import APIRouter, Query
from app.entity_resolution import resolve_or_create_company
from app.insight_ux import get_top_insight_for_officer
from app.product_demand_forecast import forecast_by_product, forecast_by_region
from app.pre_signal_intelligence import detect_pre_signals

router = APIRouter(prefix="", tags=["intelligence"])


@router.post("/companies/resolve")
def resolve_company(
    name: str = Query(...),
    industry: str | None = Query(None),
):
    company = resolve_or_create_company(name, industry=industry)
    return {"id": company.id, "canonical_name": company.canonical_name, "industry": company.industry}


@router.get("/insight/officer")
def get_officer_insight(officer_id: str | None = Query(None)):
    result = get_top_insight_for_officer(officer_id)
    if not result:
        return {"insight": None, "message": "No high-confidence insight today"}
    return result


@router.get("/product/forecast")
def product_forecast(
    product: str = Query(...),
    horizon_days: int = Query(90, ge=1, le=180),
):
    return forecast_by_product(product, horizon_days)


@router.get("/product/forecast/region")
def region_forecast(region: str = Query("all")):
    return forecast_by_region(region)


@router.post("/pre-signal/detect")
def detect_pre_signal(
    text: str = Query(...),
    company_id: str | None = Query(None),
    industry: str | None = Query(None),
):
    results = detect_pre_signals(text, company_id=company_id, industry=industry)
    return {
        "pre_signals": [
            {
                "company_id": r.company_id,
                "signal_type": r.signal_type,
                "fuel_behavior_hint": r.fuel_behavior_hint,
                "trigger_event": r.trigger_event,
                "estimated_time_to_procurement_days": r.estimated_time_to_procurement_days,
                "confidence": r.confidence,
            }
            for r in results
        ]
    }


@router.get("/dossiers")
def list_dossiers(limit: int = 50):
    from app.db import get_db, LeadDossier
    with get_db() as db:
        dossiers = db.query(LeadDossier).order_by(LeadDossier.created_at.desc()).limit(limit).all()
    return [
        {
            "id": d.id,
            "company_name": d.company_name,
            "priority_bucket": d.priority_bucket,
            "trust_level": d.trust_level,
            "created_at": d.created_at.isoformat() if d.created_at else None,
        }
        for d in dossiers
    ]
