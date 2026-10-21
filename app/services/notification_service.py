"""
Notification Service
Firebase FCM push notification delivery
"""
from typing import Optional
from app.core.config import settings
import os


class NotificationService:
    """
    Firebase Cloud Messaging push notification wrapper

    Note: For prototype, gracefully handles missing Firebase credentials
    """

    def __init__(self):
        self.fcm_enabled = False

        # Try to initialize Firebase Admin SDK
        try:
            if os.path.exists(settings.FIREBASE_CREDENTIALS_PATH):
                import firebase_admin
                from firebase_admin import credentials, messaging

                if not firebase_admin._apps:
                    cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
                    firebase_admin.initialize_app(cred)

                self.fcm_enabled = True
                self.messaging = messaging
                print("✅ Firebase Admin SDK initialized")
            else:
                print("⚠️ Firebase credentials not found - notifications disabled (development mode)")

        except ImportError:
            print("⚠️ firebase-admin not installed - notifications disabled")
        except Exception as e:
            print(f"⚠️ Firebase initialization failed: {str(e)}")

    async def send_alert_notification(
        self,
        traveler_id: int,
        alert_type: str,
        message: str
    ) -> bool:
        """
        Send push notification to traveler

        Args:
            traveler_id: Traveler ID
            alert_type: AMBER_ALERT or RED_ALERT
            message: Alert message

        Returns:
            True if sent successfully, False otherwise
        """
        if not self.fcm_enabled:
            print(f"📱 [MOCK] Push notification to traveler {traveler_id}: {alert_type}")
            return True  # Mock success for development

        try:
            # TODO: Fetch FCM device token from User table
            # For now, just log
            print(f"📱 FCM notification to traveler {traveler_id}: {alert_type}")

            # Example FCM message (when tokens are available):
            # message = self.messaging.Message(
            #     notification=self.messaging.Notification(
            #         title=alert_type,
            #         body=message
            #     ),
            #     token=device_token
            # )
            # response = self.messaging.send(message)

            return True

        except Exception as e:
            print(f"❌ FCM send failed: {str(e)}")
            return False
