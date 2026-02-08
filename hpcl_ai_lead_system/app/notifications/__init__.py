# app/notifications/__init__.py
# Notification microservice: WhatsApp, Teams, SMS, Email

from app.notifications.service import NotificationService, NotificationPayload

__all__ = ["NotificationService", "NotificationPayload"]
