# app/api/routes/notifications.py

from fastapi import APIRouter, HTTPException, Query
from app.db import get_db, LeadDossier
from app.api.dependencies import notification_service
from app.notifications import NotificationPayload

router = APIRouter(prefix="", tags=["notifications"])


@router.post("/notify/lead")
def notify_lead(
    recipient: str = Query(...),
    dossier_id: int = Query(...),
):
    with get_db() as db:
        d = db.query(LeadDossier).filter(LeadDossier.id == dossier_id).first()
    if not d:
        raise HTTPException(404, "Dossier not found")
    payload = NotificationPayload(
        company_name=d.company_name,
        product_recommendation=d.ml_product or "",
        urgency=d.priority_bucket or "Cold",
        trust_level=d.trust_level,
    )
    ok = notification_service.send_lead_alert(recipient, payload)
    return {"sent": ok}
