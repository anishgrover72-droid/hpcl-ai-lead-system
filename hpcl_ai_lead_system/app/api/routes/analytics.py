# app/api/routes/analytics.py

from fastapi import APIRouter
from app.analytics import get_health_metrics, get_lead_funnel_stats

router = APIRouter(prefix="", tags=["analytics"])


@router.get("/analytics/health")
def analytics_health():
    return get_health_metrics()


@router.get("/analytics/funnel")
def analytics_funnel():
    return get_lead_funnel_stats()
