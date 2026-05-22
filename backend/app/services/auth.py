from datetime import datetime, timedelta
from typing import Optional
import random
import os
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.config import settings
from app.models.user import User

if settings.USE_EMAIL_OTP:
    from app.services.email_otp import email_otp_service
elif settings.USE_MOCK_SMS:
    from app.services.mock_sms import mock_sms_service
else:
    from twilio.rest import Client


class AuthService:
    def __init__(self):
        if settings.USE_EMAIL_OTP:
            self.otp_service = email_otp_service
            self.use_email = True
        elif settings.USE_MOCK_SMS:
            self.otp_service = mock_sms_service
            self.use_email = False
        else:
            self.twilio_client = Client(settings.TWILIO_SID, settings.TWILIO_TOKEN)
            self.otp_service = None
            self.use_email = False
    
    def generate_otp(self) -> str:
        return str(random.randint(100000, 999999))
    
    async def send_otp(self, identifier: str, otp: str) -> bool:
        if self.use_email or settings.USE_EMAIL_OTP:
            return await self.otp_service.send_otp(identifier, otp)
        
        elif settings.USE_MOCK_SMS:
            return await self.otp_service.send_otp(identifier, otp)
        
        else:
            try:
                message = self.twilio_client.messages.create(
                    body=f"Your LokālNiti verification code is: {otp}. Valid for 10 minutes.",
                    from_=settings.TWILIO_PHONE,
                    to=identifier
                )
                return message.sid is not None
            except Exception as e:
                print(f"Error sending SMS: {e}")
                return False
    
    async def store_otp(self, db: AsyncSession, phone: str, otp: str) -> bool:
        from sqlalchemy import text
        
        expires_at = datetime.utcnow() + timedelta(minutes=10)
        
        query = text("""
            INSERT INTO otp_verifications (phone, otp_code, expires_at)
            VALUES (:phone, :otp, :expires_at)
        """)
        
        try:
            await db.execute(query, {"phone": phone, "otp": otp, "expires_at": expires_at})
            await db.commit()
            return True
        except Exception as e:
            print(f"Failed to store OTP: {e}")
            await db.rollback()
            return False
    
    async def verify_otp(self, db: AsyncSession, phone: str, otp: str) -> bool:
        from sqlalchemy import text
        
        query = text("""
            SELECT id FROM otp_verifications
            WHERE phone = :phone 
            AND otp_code = :otp 
            AND expires_at > :now
            AND verified = false
            ORDER BY created_at DESC
            LIMIT 1
        """)
        
        result = await db.execute(query, {
            "phone": phone,
            "otp": otp,
            "now": datetime.utcnow()
        })
        
        otp_record = result.fetchone()
        
        if otp_record:
            update_query = text("""
                UPDATE otp_verifications
                SET verified = true
                WHERE id = :id
            """)
            await db.execute(update_query, {"id": otp_record[0]})
            await db.commit()
            return True
        
        return False
    
    def create_access_token(self, user_id: str, phone: str) -> str:
        expire = datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRATION_HOURS)
        
        to_encode = {
            "sub": user_id,
            "phone": phone,
            "exp": expire
        }
        
        encoded_jwt = jwt.encode(
            to_encode,
            settings.JWT_SECRET,
            algorithm=settings.JWT_ALGORITHM
        )
        
        return encoded_jwt
    
    async def get_current_user(self, token: str, db: AsyncSession) -> Optional[User]:
        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET,
                algorithms=[settings.JWT_ALGORITHM]
            )
            
            user_id: str = payload.get("sub")
            if user_id is None:
                return None
            
            result = await db.execute(
                select(User).where(User.id == user_id)
            )
            user = result.scalar_one_or_none()
            
            return user
        except JWTError:
            return None


auth_service = AuthService()
