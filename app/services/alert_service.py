"""
Alert Service
Triggers and manages risk alerts for AMBER/RED cases
"""
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.db_models import Alert
from app.services.notification_service import NotificationService
from datetime import datetime
import redis.asyncio as redis
from app.core.redis_client import RedisKeys
import json


class AlertService:
    """Alert triggering and management"""

    def __init__(self, db: AsyncSession, redis_conn: redis.Redis):
        self.db = db
        self.redis = redis_conn
        self.notification_service = NotificationService()

    async def trigger_alert(
        self,
        traveler_id: int,
        health_record_id: int,
        alert_type: str,
        severity: int,
        message: str
    ) -> Alert:
        """
        Trigger a health alert

        Args:
            traveler_id: Traveler ID
            health_record_id: Health record ID
            alert_type: AMBER_ALERT or RED_ALERT
            severity: 1-5 (5 = critical)
            message: Alert message

        Returns:
            Created Alert object
        """
        # Create alert record
        alert = Alert(
            traveler_id=traveler_id,
            health_record_id=health_record_id,
            alert_type=alert_type,
            severity=severity,
            message=message,
            notified_checkpoint_ids=[],  # Will be populated based on journey
            notification_status="PENDING"
        )

        self.db.add(alert)
        await self.db.commit()
        await self.db.refresh(alert)

        # Store in Redis for quick access
        alert_key = f"alerts:traveler:{traveler_id}"
        alert_data = {
            "alert_id": alert.id,
            "alert_type": alert_type,
            "severity": severity,
            "message": message,
            "created_at": datetime.utcnow().isoformat()
        }
        await self.redis.setex(alert_key, 86400, json.dumps(alert_data))  # 24 hours

        # Send push notification
        try:
            notification_sent = await self.notification_service.send_alert_notification(
                traveler_id=traveler_id,
                alert_type=alert_type,
                message=message
            )

            if notification_sent:
                alert.notification_status = "SENT"
                alert.notification_sent_at = datetime.utcnow()
            else:
                alert.notification_status = "FAILED"

            await self.db.commit()

        except Exception as e:
            print(f"⚠️ Notification failed: {str(e)}")
            alert.notification_status = "FAILED"
            await self.db.commit()

        # Auto-escalate RED alerts to ICMR (stub)
        if alert_type == "RED_ALERT":
            print(f"🚨 RED ALERT: Auto-escalating to ICMR for traveler {traveler_id}")
            # TODO: Implement ICMR API integration

        return alert
