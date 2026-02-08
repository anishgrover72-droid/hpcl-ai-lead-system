# Industrial Fuel Demand Intelligence Layers

HPCL Direct Sales / Bulk Fuels & Specialties — demand foresight before procurement.

---

## 1. Pre-Signal Intelligence (`app/pre_signal_intelligence/`)

**Purpose:** Detect fuel demand formation BEFORE explicit tenders/news.

**Triggers:** EPC awards, boiler installations, captive power, road phase transitions, port/shipping activity.

**Output schema:**
```json
{
  "signal_type": "pre_signal",
  "fuel_behavior_hint": ["FO", "LSHS"],
  "trigger_event": "boiler_installation_detected",
  "estimated_time_to_procurement_days": 30,
  "confidence": 0.78
}
```

**Endpoint:** `POST /pre-signal/detect?text=...`

---

## 2. Fuel Behavior Engine (`app/fuel_behavior_engine/`)

**Purpose:** Map equipment + industrial process → HPCL products (domain rules). Works when no fuel keywords exist.

**Examples:** Boiler→FO/LSHS, Gensets→HSD/LDO, Road project→Bitumen, Jute mill→JBO.

**Output:** Top 3 products, reason codes, confidence, uncertainty flag.

---

## 3. Product-First Discovery (`app/product_demand_forecast/`)

**Purpose:** Start from products, not companies.

**Queries:**
- "Where will Bitumen demand rise in 60–90 days?" → `GET /product/forecast?product=Bitumen`
- "Which districts show upcoming LSHS demand?" → `GET /product/forecast/region?region=...`

**Output:** Region → product → confidence, candidate companies.

---

## 4. Negative Signal Detection (`app/negative_signal_detection/`)

**Purpose:** Suppress leads: fuel switching, decommissioning, electrification, environmental shutdowns.

**Output:** negative_signal, affected_products, severity. High severity → lead suppressed.

---

## 5. Lead Scoring: Why Now

**Extended:** `score_lead_with_why_now()` outputs:
- `why_now`: "Boiler commissioning scheduled in 18 days"
- `urgency_window_days`: 21

---

## 6. HPCL-Native Dossier Explainability

Each dossier includes:
- **Why this company** — signal + industry
- **Why this product** — equipment/industry mapping
- **Why HPCL positioned** — depot, PSU trust, existing relationship
- **Nearest depot** — DSRO → depot mapping

---

## 7. Sales Feedback as Signal

Notes → NLP extraction. Objection trends (competitor, already sourcing) → market intelligence. Feeds fuel behavior and scoring.

**Endpoint:** `POST /feedback` returns `extracted_signals`.

---

## 8. Simplified UX: One Insight per Officer

**Endpoint:** `GET /insight/officer?officer_id=...`

Returns 1 high-confidence, action-oriented line:
> "XYZ Chemicals likely to require LSHS in 21–30 days due to boiler installation + EPC award."

---

## New API Summary

| Endpoint | Purpose |
|----------|---------|
| `POST /lead/analyse` | Full analyse with raw_signal_text, pre-signal, negative, HPCL explainability |
| `GET /insight/officer` | 1 insight per officer per day |
| `GET /product/forecast` | Product-first demand forecast |
| `GET /product/forecast/region` | Region-based product forecast |
| `POST /pre-signal/detect` | Pre-signal detection on raw text |
| `POST /feedback` | Feedback + extracted signals |
