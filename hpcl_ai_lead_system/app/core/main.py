# app/main.py
# ==========================================================
# FastAPI application factory - thin composition layer.
# All business logic in domain/; routes in api/.
# ==========================================================

import os
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI

from app.api.router import api_router
from app.db import init_db
from app.ingestion.workers import start_scheduler, stop_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: init DB, optionally start ingestion scheduler."""
    init_db()
    if os.getenv("ENABLE_INGESTION_SCHEDULER", "false").lower() == "true":
        start_scheduler(int(os.getenv("INGESTION_INTERVAL_MINUTES", "60")))
    yield
    stop_scheduler()


def create_app() -> FastAPI:
    """Application factory."""
    app = FastAPI(
        title="Trust-Aware B2B Lead Intelligence System",
        lifespan=lifespan,
    )
    app.include_router(api_router)

    @app.get("/")
    def health():
        return {"status": "running", "time": datetime.now().isoformat()}

    return app


app = create_app()
