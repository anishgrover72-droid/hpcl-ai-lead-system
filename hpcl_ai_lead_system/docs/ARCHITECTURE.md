# Backend Architecture: Implementation Map

Signal → Intelligence → Lead → Action → Feedback → Learning

## Layered Structure (Refactored)

```
app/
├── api/                    # HTTP layer
│   ├── dependencies.py     # Shared instances (service, classifier)
│   ├── router.py           # Route assembly
│   └── routes/
│       ├── lead.py         # /lead/analyse, /ml/train
│       ├── feedback.py
│       ├── sources.py      # Ingestion, signals
│       ├── analytics.py
│       ├── notifications.py
│       └── intelligence.py # Product forecast, pre-signal, dossiers
├── domain/
│   └── lead/
│       └── service.py      # LeadAnalysisService (orchestration)
├── core/                   # Config (app.config)
├── intelligence/           # Facade for intelligence modules
├── infrastructure/         # Facade for db, ingestion, notifications
├── config.py
├── models.py               # Pydantic schemas
├── db/                     # Persistence
├── ingestion/
├── notifications/
├── fuel_behavior_engine/
├── pre_signal_intelligence/
├── negative_signal_detection/
├── product_demand_forecast/
└── [scoring, trust, evidence, ...]  # Decision pipeline
```

## Industrial Fuel Demand Intelligence (HPCL)

Pre-signal detection, fuel behavior engine, product-first discovery, negative signals.

---

## Layer 1: Source Ingestion & Web Intelligence

| Component | Implementation |
|-----------|----------------|
| Source Registry | `app/db/models.Source` + `POST/GET /sources` |
| Ingestion Workers | `app/ingestion/workers.py` (APScheduler, httpx) |
| Provenance Logger | `app/ingestion/provenance.py` (content hash, source, URL) |
| Raw Signal Store | `app/db/models.RawSignal` |

**Endpoints:** `POST /sources`, `GET /sources`, `POST /ingestion/run`, `GET /signals`

**Config:** `ENABLE_INGESTION_SCHEDULER=true`, `INGESTION_INTERVAL_MINUTES=60`

---

## Layer 2: Document Cleaning & Normalization

| Component | Implementation |
|-----------|----------------|
| HTML → text | `app/document_cleaning.html_to_text()` (BeautifulSoup) |
| Boilerplate removal | Strips script, style, nav, footer, etc. |
| Normalization | `normalize_text()`, `segment_sentences()` |

Used inside `provenance.log_raw_signal()` during ingestion.

---

## Layer 3: Entity Resolution & Company Profile

| Component | Implementation |
|-----------|----------------|
| Company Entity Resolver | `app/entity_resolution.resolve_or_create_company()` |
| Name similarity | Token overlap (Jaccard-like) |
| Company Master | `app/db/models.Company` |

**Endpoint:** `POST /companies/resolve?name=...&industry=...`

---

## Layer 4: Signal Extraction Engine

| Component | Implementation |
|-----------|----------------|
| NLP extraction | `app/nlp_extractor.extract_signals()` (spaCy NER, phrase matcher) |
| Explicit keywords | PRODUCT_KEYWORDS, EVENT_PHRASES |

---

## Layer 5: Product-Need Inference Engine

| Component | Implementation |
|-----------|----------------|
| ML inference | `app/ml_classifier.ProductClassifier` (LogisticRegression) |
| Top-3 products | `predict_top_k(X, k=3)` with reason codes |
| Weak supervision | `app/weak_supervision.generate_weak_label()` |
| Confidence | `app/confidence.calibrate_confidence()` |

---

## Layer 6: Lead Scoring Engine

| Component | Implementation |
|-----------|----------------|
| Scoring | `app/scoring.score_lead()` |
| Priority buckets | `priority_bucket()` → Hot / Warm / Cold |
| Trust | `app/trust.compute_trust()` |

---

## Layer 7: Lead Dossier Generation

| Component | Implementation |
|-----------|----------------|
| Dossier builder | `app/dossier.build_and_store_dossier()` |
| Storage | `app/db/models.LeadDossier` |

**Endpoint:** `GET /dossiers`

---

## Layer 8: Lead Routing & Territory Mapping

| Component | Implementation |
|-----------|----------------|
| DSRO mapping | `app/routing.route_lead()` |
| Location → DSRO | `LOCATION_TO_DSRO` (extend with real data) |

---

## Layer 9: Notification & Alert Service

| Component | Implementation |
|-----------|----------------|
| Service | `app/notifications/NotificationService` |
| Backend | `LoggingBackend` (dev); plug in WhatsApp/Teams/SMS |
| Payload | `NotificationPayload` (company, product, urgency) |

**Endpoint:** `POST /notify/lead?recipient=...&dossier_id=...`

---

## Layer 10: Feedback Loop & Learning

| Component | Implementation |
|-----------|----------------|
| Persistence | `app/db.models.Feedback`, `app/feedback.record_feedback()` |
| Summary | `feedback_summary()` |

**Endpoints:** `POST /feedback`, `GET /feedback/summary`

---

## Analytics & Monitoring

| Component | Implementation |
|-----------|----------------|
| Health metrics | `app/analytics.get_health_metrics()` |
| Lead funnel | `get_lead_funnel_stats()` |
| Feedback | `get_feedback_summary()` |

**Endpoints:** `GET /analytics/health`, `GET /analytics/funnel`

---

## Database

- **SQLite** (default): `./hpcl_lead_intel.db`
- **PostgreSQL**: set `DATABASE_URL` env var
- Tables: `sources`, `raw_signals`, `companies`, `lead_dossiers`, `feedback`
