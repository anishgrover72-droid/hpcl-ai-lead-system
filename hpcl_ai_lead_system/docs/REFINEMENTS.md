# Decision-Risk Refinements (Production-Grade)

This document describes the **orthogonal refinements** added to the Trust-Aware B2B Intelligence System to reduce decision risk, improve deployability, and increase trust without changing the core pipeline (inference → calibration → trust → action).

---

## 1. Evidence Tracing & Provenance

**Problem:** Decisions were not traceable to concrete signals; auditors could not answer "why did the system say this?"

**Solution:** Every decision now carries structured evidence:

- **`supporting_evidence`**: List of `EvidenceItem` (type, description, value) — source, freshness, ML inference, trust reasons.
- **`uncertainty_evidence`**: List of items that reduce trust (e.g. low credibility source, stale signal).

**Modules:**

- `app/models.py`: `EvidenceItem` Pydantic model.
- `app/evidence.py`: `build_decision_evidence(lead, calibrated_confidence, trust_reasons, uncertainty_flags, ml_product)` → `(supporting_evidence, uncertainty_evidence)`.

**Rationale:** Auditability and enterprise trust; aligns with "every decision must be explainable, traceable, and auditable."

---

## 2. Config-Driven Trust + Explicit Abstention

**Problem:** Trust thresholds were hardcoded, blocking human-in-the-loop tuning. "Do not contact" was a hint, not a first-class refusal.

**Solution:**

- **Trust layer** (`app/trust.py`) now reads from `app/config.py`:
  - `TRUST_HIGH_THRESHOLD`, `TRUST_MEDIUM_THRESHOLD`, `FRESH_SIGNAL_DAYS`
- **Abstention:** When `trust_level == "Low"` and `calibrated_confidence < ABSTAIN_CONFIDENCE_THRESHOLD`, the system **abstains**:
  - `abstained: true`
  - `decision_hint`: "System abstained: insufficient evidence"
  - Justification explains that the system refused to recommend.

**Config addition:**

- `ABSTAIN_CONFIDENCE_THRESHOLD = 0.5` (tunable without code change).

**Rationale:** SoRTa-style selective automation; "do nothing" is a valid, engineered output. Operators can tune thresholds without retraining.

---

## 3. Decision-Grade Explanation Layer

**Problem:** No consistent, auditable "why" for each decision.

**Solution:** Template-based justification **after** the decision is fixed:

- **Module:** `app/explanation.py`
- **Function:** `build_decision_justification(trust_level, trust_reasons, uncertainty_flags, supporting_evidence, ml_product, abstained)` → short narrative string.
- When `abstained`: explains that the system abstained and suggests gathering more signals or human review.
- Otherwise: recommendation + trust level + supporting factors + uncertainty caveats.

**Rationale:** Deterministic, no LLM override; aligns with "decision-grade RAG" where generation = justification, not free-form answers.

---

## Refined End-to-End Flow

1. **NLP / signals** (unchanged) → structured signals.
2. **Features** (unchanged) → decision vector.
3. **ML** (unchanged) → probability only.
4. **Calibration** (unchanged; now uses `MIN_CONFIDENCE` / `MAX_CONFIDENCE` from config where applicable).
5. **Trust** (refined) → uses config thresholds; outputs level, score, reasons, uncertainty.
6. **Abstention** (new) → if Low trust and low confidence, set `abstained = true`.
7. **Evidence** (new) → build supporting and uncertainty evidence from lead + trust + ML output.
8. **Explanation** (new) → build `decision_justification` from templates.
9. **Response** (extended) → includes `abstained`, `decision_justification`, `supporting_evidence`, `uncertainty_evidence`.

---

## API Response Additions (`POST /lead/analyse`)

| Field | Type | Description |
|-------|------|-------------|
| `abstained` | bool | True when the system explicitly refuses to recommend. |
| `decision_justification` | str | Short, auditable explanation. |
| `supporting_evidence` | list[dict] | Evidence items that support the decision. |
| `uncertainty_evidence` | list[dict] | Evidence items that reduce trust. |

---

## Self-Check

**"Would a risk-averse enterprise trust this system to influence real sales decisions tomorrow?"**

- **Evidence:** Every decision is traceable to signals and thresholds.
- **Abstention:** The system can refuse to act when evidence is insufficient.
- **Tuning:** Thresholds and abstention confidence are config-driven; no code change for policy.
- **Explanation:** Deterministic justification; no black-box override.

These refinements are additive and do not collapse layers or remove abstention logic.
