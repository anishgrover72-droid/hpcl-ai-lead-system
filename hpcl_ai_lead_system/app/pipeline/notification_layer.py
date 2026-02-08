import logging
from typing import List
from datetime import datetime

from common.schemas import LeadDossier, NotificationPayload

logger = logging.getLogger(__name__)


def create_notifications(dossiers: List[LeadDossier]) -> List[NotificationPayload]:
    """
    Print notification payload to console
    Do NOT require real WhatsApp / email integration
    """
    try:
        notifications = []
        
        for dossier in dossiers:
            try:
                # Create notification payload
                notification = create_notification_payload(dossier)
                notifications.append(notification)
                
                # Print to console (requirement)
                print_notification_to_console(notification)
                
            except Exception as e:
                logger.error(f"Error creating notification for dossier {dossier.company_id}: {str(e)}")
                # Create fallback notification
                fallback_notification = NotificationPayload(
                    dossier_id=dossier.company_id,
                    company_id=dossier.company_id,
                    company_name=dossier.company.company_name,
                    score=40.0,
                    priority="medium",
                    message="Fallback notification due to processing error",
                    channels=["console"]
                )
                notifications.append(fallback_notification)
                print_notification_to_console(fallback_notification)
        
        logger.info(f"Successfully created {len(notifications)} notifications")
        return notifications
        
    except Exception as e:
        logger.error(f"Critical error in notification layer: {str(e)}")
        # Return minimal fallback notification
        fallback_notification = NotificationPayload(
            dossier_id="critical_fallback",
            company_id="critical_fallback",
            company_name="Critical Fallback Company",
            score=30.0,
            priority="low",
            message="Critical fallback notification due to system error",
            channels=["console"]
        )
        print_notification_to_console(fallback_notification)
        return [fallback_notification]


def create_notification_payload(dossier: LeadDossier) -> NotificationPayload:
    """Create notification payload from lead dossier"""
    
    # Determine priority based on score
    if dossier.score.score >= 80:
        priority = "high"
    elif dossier.score.score >= 60:
        priority = "medium"
    else:
        priority = "low"
    
    # Create notification message
    message = create_notification_message(dossier)
    
    # Determine channels (console only for now)
    channels = ["console"]
    
    # Get sales officer if assigned
    sales_officer = dossier.metadata.get("assigned_sales_officer") if dossier.metadata else None
    
    return NotificationPayload(
        dossier_id=dossier.company_id,
        company_id=dossier.company_id,
        company_name=dossier.company.company_name,
        score=dossier.score.score,
        priority=priority,
        message=message,
        channels=channels,
        sales_officer=sales_officer,
        created_at=datetime.now(),
        metadata={
            "industry": dossier.company.industry,
            "product_count": len(dossier.products),
            "signal_count": len(dossier.signals),
            "notification_version": "1.0"
        }
    )


def create_notification_message(dossier: LeadDossier) -> str:
    """Create notification message from dossier"""
    
    message_parts = []
    
    # Lead alert
    message_parts.append(f"🔥 LEAD ALERT: {dossier.company.company_name}")
    
    # Score and priority
    message_parts.append(f"Score: {dossier.score.score:.1f}/100 | Priority: {get_priority_emoji(dossier.score.score)}")
    
    # Key information
    message_parts.append(f"Industry: {dossier.company.industry}")
    message_parts.append(f"Products: {', '.join(dossier.products[:3])}")
    
    # Key signals
    if dossier.score.key_signals:
        message_parts.append(f"Signals: {', '.join(dossier.score.key_signals[:2])}")
    
    # Why now
    message_parts.append(f"Why Now: {dossier.score.why_now}")
    
    # Sales officer assignment
    sales_officer = dossier.metadata.get("assigned_sales_officer") if dossier.metadata else None
    if sales_officer:
        message_parts.append(f"Assigned to: {sales_officer}")
    
    # Recommendation
    message_parts.append(f"Action: {dossier.score.recommendation}")
    
    return " | ".join(message_parts)


def get_priority_emoji(score: float) -> str:
    """Get priority emoji based on score"""
    if score >= 80:
        return "🔴 HIGH"
    elif score >= 60:
        return "🟡 MEDIUM"
    else:
        return "🟢 LOW"


def print_notification_to_console(notification: NotificationPayload):
    """Print notification to console as required"""
    
    print("\n" + "="*80)
    print("📢 NOTIFICATION PAYLOAD")
    print("="*80)
    print(f"Timestamp: {notification.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Dossier ID: {notification.dossier_id}")
    print(f"Company: {notification.company_name}")
    print(f"Score: {notification.score:.1f}/100")
    print(f"Priority: {notification.priority.upper()}")
    print(f"Sales Officer: {notification.sales_officer or 'Unassigned'}")
    print(f"Channels: {', '.join(notification.channels)}")
    print("-"*80)
    print("MESSAGE:")
    print(notification.message)
    print("-"*80)
    
    if notification.metadata:
        print("METADATA:")
        for key, value in notification.metadata.items():
            print(f"  {key}: {value}")
    
    print("="*80)
    print()


def create_notification_summary(notifications: List[NotificationPayload]) -> dict:
    """Create summary of all notifications"""
    
    priority_counts = {"high": 0, "medium": 0, "low": 0}
    channel_counts = {}
    
    for notification in notifications:
        priority_counts[notification.priority] = priority_counts.get(notification.priority, 0) + 1
        
        for channel in notification.channels:
            channel_counts[channel] = channel_counts.get(channel, 0) + 1
    
    return {
        "total_notifications": len(notifications),
        "priority_distribution": priority_counts,
        "channel_distribution": channel_counts,
        "average_score": sum(n.score for n in notifications) / len(notifications) if notifications else 0,
        "notification_timestamp": datetime.now().isoformat()
    }
