# Architecture Refactoring Summary

## Goals

- **Clarity**: Layered structure with clear separation of concerns
- **Extensibility**: Add new routes or intelligence modules without touching core
- **No logic changes**: Core pipeline unchanged; only structural reorganization

---

## What Changed

### 1. Layered Package Structure

| Layer | Path | Purpose |
|-------|------|---------|
| **API** | `app/api/` | HTTP routes, request/response handling |
| **Domain** | `app/domain/` | Business logic orchestration |
| **Core** | `app/core/` | Config facade (config stays at `app.config`) |
| **Intelligence** | `app/intelligence/` | Facade for signal/intelligence modules |
| **Infrastructure** | `app/infrastructure/` | Facade for db, ingestion, notifications |

### 2. Lead Analysis Service

**Before:** 150+ lines of orchestration logic in `main.py` `analyse()` handler.

**After:** `app/domain/lead/service.py` — `LeadAnalysisService.analyse(lead)` encapsulates:
- Fuel behavior inference
- Negative signal detection
- Product resolution (ML + fuel behavior)
- Trust and abstention
- Evidence and justification
- Pre-signal collection
- Company resolution
- HPCL explainability

Route handler is now ~25 lines: call service, persist dossier, return.

### 3. Route Modularization

**Before:** Single `main.py` with 20+ endpoints.

**After:** Routes split by domain:
- `api/routes/lead.py` — `/lead/analyse`, `/ml/train`
- `api/routes/feedback.py`
- `api/routes/sources.py` — sources, ingestion, signals
- `api/routes/analytics.py`
- `api/routes/notifications.py`
- `api/routes/intelligence.py` — product forecast, pre-signal, companies, dossiers

`app/api/router.py` assembles all routers.

### 4. Thin Application Factory

**Before:** `main.py` created app, registered routes inline, held globals.

**After:** `main.py` = `create_app()` that:
- Registers `api_router`
- Defines lifespan (DB init, scheduler)
- Defines `/` health

### 5. Dependency Centralization

`app/api/dependencies.py` holds shared instances:
- `feature_builder`, `classifier`
- `lead_service` (LeadAnalysisService)
- `notification_service`

Routes import from here; enables future DI/testing.

### 6. Cleanup

- Removed `ai_infernce.py` (typo duplicate of `ai_inference.py`)

---

## What Stayed the Same

- All business logic (scoring, trust, confidence, evidence, fuel behavior, etc.)
- Database models and session handling
- Config values and thresholds
- API request/response schemas
- Endpoint paths and behavior

---

## File Map

| Old Location | New / Unchanged |
|--------------|-----------------|
| `main.py` (400+ lines) | `main.py` (~40 lines) + `api/router.py` + `api/routes/*.py` + `domain/lead/service.py` |
| `ai_infernce.py` | Deleted |
| `config.py`, `models.py`, `db/`, etc. | Unchanged (same paths) |
