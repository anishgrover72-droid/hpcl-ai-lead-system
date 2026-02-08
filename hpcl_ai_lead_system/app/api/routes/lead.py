# app/api/routes/lead.py - Lead analysis and dossier endpoints

from datetime import datetime
from fastapi import APIRouter
from app.models import Lead
from app.api.dependencies import lead_service, feature_builder, classifier
from app.weak_supervision import generate_weak_label
from app.dossier import build_and_store_dossier

router = APIRouter(prefix="", tags=["lead"])


@router.post("/ml/train")
def train(leads: list[Lead]):
    feature_builder.fit(leads)
    X = feature_builder.transform(leads)
    y = [generate_weak_label(l) for l in leads]
    classifier.train(X, y)
    return {"status": "trained", "samples": len(leads)}


@router.post("/lead/analyse")
def analyse(lead: Lead):
    result = lead_service.analyse(lead)
    # Persist dossier (infrastructure concern)
    dossier_id = build_and_store_dossier(
        lead=lead,
        ml_product=result["ml_product"],
        top_products=result["top_products"],
        raw_conf=result["raw_conf"],
        calibrated_conf=result["calibrated_conf"],
        trust_level=result["trust_level"],
        trust_score=result["trust_score"],
        abstained=result["abstained"],
        decision_justification=result["decision_justification"],
        supporting_evidence=result["supporting_evidence"],
        uncertainty_evidence=result["uncertainty_evidence"],
        company_id=result["company_id"],
        raw_signal_text=getattr(lead, "raw_signal_text", None) or lead.product_hint or None,
        existing_hpcl_relationship=result["existing_hpcl_relationship"],
        company_locations=result["company_locations"],
    )
    return {
        **result,
        "dossier_id": dossier_id,
        "raw_ml_confidence": round(result["raw_conf"], 2),
        "negative_signals": [
            {"signal": n.negative_signal, "severity": n.severity}
            for n in result["negative_signals"]
        ],
        "evaluated_at": datetime.now().isoformat(),
    }
