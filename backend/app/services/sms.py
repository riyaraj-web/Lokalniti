import os
from twilio.rest import Client
from app.config import settings

# Check if we should use mock SMS
USE_MOCK_SMS = os.getenv("USE_MOCK_SMS", "false").lower() == "true"


class SMSService:
    def __init__(self):
        if not USE_MOCK_SMS:
            self.client = Client(settings.TWILIO_SID, settings.TWILIO_TOKEN)
            self.from_phone = settings.TWILIO_PHONE
        else:
            self.client = None
            self.from_phone = "+1234567890"
    
    async def send_alert_sms(self, to_phone: str, message: str) -> bool:
        """Send alert SMS to user"""
        if USE_MOCK_SMS:
            # Mock mode - just log
            print(f"\n{'='*60}")
            print(f"📱 MOCK SMS SENT")
            print(f"{'='*60}")
            print(f"To: {to_phone}")
            print(f"From: {self.from_phone}")
            print(f"Message: {message}")
            print(f"{'='*60}\n")
            return True
        
        try:
            msg = self.client.messages.create(
                body=message,
                from_=self.from_phone,
                to=to_phone
            )
            return msg.sid is not None
        except Exception as e:
            print(f"Failed to send SMS: {e}")
            return False


sms_service = SMSService()
