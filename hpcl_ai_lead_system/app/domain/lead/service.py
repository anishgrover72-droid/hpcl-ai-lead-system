# app/domain/lead/service.py
# ==========================================================
# Lead Analysis Service - orchestrates the full analysis pipeline.
# Single responsibility: coordinate inference, scoring, evidence,
# dossier. No HTTP, no persistence details.
# ==========================================================

from datetime import datetime
from typing import Any

from app.models import Lead
from app.config import ABSTAIN_CONFIDENCE_THRESHOLD
from app.features import FeatureBuilder
from app.weak_supervision import generate_weak_label
from app.ml_classifier import ProductClassifier
from app.confidence import calibrate_confidence
from app.trust import compute_trust
from app.evidence import build_decision_evidence
from app.explanation import build_decision_justification
from app.scoring import score_lead_with_why_now, priority_bucket
from app.fuel_behavior_engine import infer_fuel_from_signals
from app.negative_signal_detection import detect_negative_signals
from app.pre_signal_intelligence import detect_pre_signals
from app.dossier_explainability import build_hpcl_explainability


class LeadAnalysisService:
    """
    Orchestrates lead analysis: inference → trust → evidence → scoring.
    Stateless; dependencies injected for testability.
    """

    def __init__(
        self,
        feature_builder: FeatureBuilder,
        classifier: ProductClassifier,
    ):
        self.feature_builder = feature_builder
        self.classifier = classifier

    def analyse(self, lead: Lead) -> dict[str, Any]:
        """Run full analysis pipeline. Returns structured result dict."""
        raw_text = getattr(lead, "raw_signal_text", None) or lead.product_hint or ""
        X = self.feature_builder.transform([lead])

        # 1. Fuel behavior inference (equipment → products)
        fuel_result = infer_fuel_from_signals(raw_text, industry=lead.industry, top_k=3)
        fuel_products = fuel_result.get("top_products", [])

        # 2. Negative signal detection
        negative_signals = detect_negative_signals(raw_text) if raw_text else []
        suppressed = any(n.severity == "high" for n in negative_signals)

        # 3. Product inference: merge fuel behavior + ML
        top_products_raw, product, raw_conf = self._resolve_products(
            lead, X, fuel_products, fuel_result
        )

        # 4. Trust and abstention
        if suppressed:
            trust_level, trust_score, trust_reasons, uncertainty = (
                "Low", 30,
                ["Lead suppressed: negative signal detected"],
                ["High-severity negative signal"],
            )
            abstained = True
            calibrated_conf = 0.3
        else:
            calibrated_conf = calibrate_confidence(raw_conf)
            trust_level, trust_score, trust_reasons, uncertainty = compute_trust(
                lead, calibrated_conf
            )
            abstained = (
                trust_level == "Low"
                and calibrated_conf < ABSTAIN_CONFIDENCE_THRESHOLD
            )

        # 5. Evidence and justification
        supporting_evidence, uncertainty_evidence = build_decision_evidence(
            lead, calibrated_conf, trust_reasons, uncertainty, product
        )
        decision_justification = build_decision_justification(
            trust_level, trust_reasons, uncertainty,
            supporting_evidence, product, abstained,
        )

        # 6. Decision hint
        decision_hint = self._decision_hint(abstained, suppressed, trust_level)

        # 7. Scoring with why_now
        score_result = score_lead_with_why_now(lead, raw_text)
        lead_score = score_result["lead_score"]
        why_now = score_result["why_now"]
        urgency_days = score_result["urgency_window_days"]
        bucket = priority_bucket(lead_score)

        # 8. Pre-signal detection
        pre_signals = self._collect_pre_signals(raw_text, lead.industry)

        # 9. Entity resolution (company profile)
        company_id, existing_hpcl, company_locations = self._resolve_company(lead)

        # 10. HPCL explainability
        hpcl_explain = build_hpcl_explainability(
            company_name=lead.company_name,
            industry=lead.industry,
            ml_product=product,
            signal_type=lead.signal_type,
            top_products=top_products_raw,
            existing_hpcl_relationship=existing_hpcl,
            locations=company_locations,
        )

        # 11. Serialize evidence
        supp_dump = [e.model_dump() for e in supporting_evidence]
        unce_dump = [e.model_dump() for e in uncertainty_evidence]

        return {
            "company": lead.company_name,
            "ml_product": product,
            "top_products": top_products_raw,
            "raw_conf": raw_conf,
            "calibrated_conf": calibrated_conf,
            "trust_level": trust_level,
            "trust_score": trust_score,
            "trust_reasons": trust_reasons,
            "uncertainty_flags": uncertainty,
            "abstained": abstained,
            "decision_hint": decision_hint,
            "decision_justification": decision_justification,
            "supporting_evidence": supp_dump,
            "uncertainty_evidence": unce_dump,
            "lead_score": lead_score,
            "priority_bucket": bucket,
            "why_now": why_now,
            "urgency_window_days": urgency_days,
            "hpcl_explainability": hpcl_explain,
            "pre_signals": pre_signals,
            "negative_signals": negative_signals,
            "company_id": company_id,
            "existing_hpcl_relationship": existing_hpcl,
            "company_locations": company_locations,
            "one_line_insight": (
                f"{lead.company_name} likely to require {product} in "
                f"{urgency_days}-{urgency_days + 9} days due to {why_now}."
            ),
        }

    def _resolve_products(
        self,
        lead: Lead,
        X,
        fuel_products: list,
        fuel_result: dict,
    ) -> tuple[list, str, float]:
        """Resolve top products from fuel behavior + ML."""
        ml_products = self.classifier.predict_top_k(X, k=3)
        if fuel_products and fuel_result.get("confidence", 0) >= 0.65:
            top = fuel_products
            product = top[0]["product"] if isinstance(top[0], dict) else str(top[0])
            raw_conf = top[0].get("confidence", 0.7) if isinstance(top[0], dict) else 0.7
        elif not ml_products:
            product = generate_weak_label(lead)
            raw_conf = 0.3
            top = [{"product": product, "confidence": raw_conf, "reason_code": "weak_signal"}]
        else:
            product = ml_products[0]["product"]
            raw_conf = ml_products[0]["confidence"]
            top = ml_products
        return top, product, raw_conf

    def _decision_hint(
        self,
        abstained: bool,
        suppressed: bool,
        trust_level: str,
    ) -> str:
        if abstained:
            return "System abstained: insufficient evidence"
        if suppressed:
            return "Suppressed: negative signal detected"
        if trust_level == "High":
            return "Call immediately"
        if trust_level == "Medium":
            return "Call if time permits"
        return "Do not contact yet"

    def _collect_pre_signals(self, raw_text: str, industry: str | None) -> list[dict]:
        if not raw_text:
            return []
        results = []
        for ps in detect_pre_signals(raw_text, industry=industry):
            results.append({
                "signal_type": ps.signal_type,
                "fuel_behavior_hint": ps.fuel_behavior_hint,
                "trigger_event": ps.trigger_event,
                "estimated_time_to_procurement_days": ps.estimated_time_to_procurement_days,
                "confidence": ps.confidence,
            })
        return results

    def _resolve_company(self, lead: Lead) -> tuple[int | None, bool, list | None]:
        try:
            from app.entity_resolution import resolve_or_create_company
            company = resolve_or_create_company(lead.company_name, industry=lead.industry)
            return (
                company.id,
                company.existing_hpcl_relationship or False,
                company.locations or [],
            )
        except Exception:
            return None, False, None
