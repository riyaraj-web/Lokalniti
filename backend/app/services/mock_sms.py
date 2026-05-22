"""
Mock SMS Service - Use this when you don't have Twilio account
Simulates SMS sending by logging to console
"""


class MockSMSService:
    """Mock SMS service that simulates Twilio without making real API calls"""
    
    def __init__(self):
        self.from_phone = "+1234567890"
    
    async def send_alert_sms(self, to_phone: str, message: str) -> bool:
        """Mock SMS sending - just log to console"""
        print(f"\n{'='*60}")
        print(f"📱 MOCK SMS SENT")
        print(f"{'='*60}")
        print(f"To: {to_phone}")
        print(f"From: {self.from_phone}")
        print(f"Message: {message}")
        print(f"{'='*60}\n")
        return True


mock_sms_service = MockSMSService()
