# app/api/router.py - Assembles all route modules

from fastapi import APIRouter
from app.api.routes import lead, feedback, sources, analytics, notifications, intelligence

api_router = APIRouter()

# Include all route modules (no prefix; they define full paths)
api_router.include_router(lead.router)
api_router.include_router(feedback.router)
api_router.include_router(sources.router)
api_router.include_router(analytics.router)
api_router.include_router(notifications.router)
api_router.include_router(intelligence.router)
