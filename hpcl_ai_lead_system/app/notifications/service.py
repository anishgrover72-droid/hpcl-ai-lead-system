# app/notifications/service.py
# ==========================================================
# Layer 9: Notification & Alert Service
# WhatsApp (approved template) / Teams / SMS / Email
# Compliance: opt-in, template enforcement, 24-hour rule
# ==========================================================

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class NotificationPayload:
    """Payload for lead alerts. Template-friendly fields."""
    company_name: str
    product_recommendation: str
    urgency: str  # Hot | Warm | Cold
    dossier_link: Optional[str] = None
    trust_level: Optional[str] = None


class NotificationBackend(ABC):
    """Abstract backend. Implement for WhatsApp, Teams, SMS, Email."""

    @abstractmethod
    def send(self, to: str, payload: NotificationPayload) -> bool:
        pass


class LoggingBackend(NotificationBackend):
    """Log-only backend for dev. No external API calls."""

    def send(self, to: str, payload: NotificationPayload) -> bool:
        logger.info(
            "NOTIFICATION [%s] -> %s: %s | %s | %s",
            self.__class__.__name__, to, payload.company_name,
            payload.product_recommendation, payload.urgency,
        )
        return True


class NotificationService:
    """
    Sends lead alerts via configured backend.
    Use env vars to set backend (whatsapp | teams | sms | email | log).
    """
    def __init__(self, backend: Optional[NotificationBackend] = None):
        self.backend = backend or LoggingBackend()

    def send_lead_alert(
        self,
        recipient: str,
        payload: NotificationPayload,
    ) -> bool:
        """Send high-priority lead alert. Returns success."""
        try:
            return self.backend.send(recipient, payload)
        except Exception as e:
            logger.error("Notification failed: %s", e)
            return False
