# app/api/dependencies.py
# ==========================================================
# Shared dependencies for API layer.
# Centralized instantiation for consistency and testability.
# ==========================================================

from app.features import FeatureBuilder
from app.ml_classifier import ProductClassifier
from app.domain.lead.service import LeadAnalysisService
from app.notifications import NotificationService

# Singleton instances (created once at import)
feature_builder = FeatureBuilder()
classifier = ProductClassifier()
lead_service = LeadAnalysisService(feature_builder, classifier)
notification_service = NotificationService()
