from celery import shared_task
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
import asyncio

from app.config import settings
from app.models.alert import Alert
from app.models.user import User
from app.models.post import Post
from app.services.sms import sms_service


# Create async engine for Celery tasks
engine = create_async_engine(settings.DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@shared_task(name="backend.app.tasks.check_alerts")
def check_alerts():
    """Check active alerts and send SMS notifications for matching posts"""
    asyncio.run(check_alerts_async())


async def check_alerts_async():
    """Async implementation of alert checking"""
    async with AsyncSessionLocal() as db:
        try:
            # Get all active alerts
            result = await db.execute(
                select(Alert).where(Alert.is_active == True)
            )
            alerts = result.scalars().all()
            
            print(f"Checking {len(alerts)} active alerts...")
            
            for alert in alerts:
                # Get user info
                user_result = await db.execute(
                    select(User).where(User.id == alert.user_id)
                )
                user = user_result.scalar_one_or_none()
                
                if not user:
                    continue
                
                # Find recent posts matching keyword in user's locality
                # Get all users in same pincode
                pincode_users_result = await db.execute(
                    select(User.id).where(User.pincode == user.pincode)
                )
                pincode_user_ids = [row[0] for row in pincode_users_result.all()]
                
                # Search for posts with keyword
                posts_result = await db.execute(
                    select(Post).where(
                        and_(
                            Post.user_id.in_(pincode_user_ids),
                            Post.content.ilike(f"%{alert.keyword}%"),
                            Post.ai_verified == True
                        )
                    ).order_by(Post.created_at.desc()).limit(5)
                )
                matching_posts = posts_result.scalars().all()
                
                if matching_posts:
                    # Send SMS notification
                    post_count = len(matching_posts)
                    message = f"LokālNiti Alert: {post_count} new post(s) about '{alert.keyword}' in your area. Check the app for details."
                    
                    await sms_service.send_alert_sms(user.phone, message)
                    print(f"Sent alert to {user.phone} for keyword '{alert.keyword}'")
        
        except Exception as e:
            print(f"Error checking alerts: {e}")
        finally:
            await db.close()


@shared_task(name="backend.app.tasks.cleanup_old_otps")
def cleanup_old_otps():
    """Clean up expired OTP records"""
    asyncio.run(cleanup_old_otps_async())


async def cleanup_old_otps_async():
    """Async implementation of OTP cleanup"""
    from sqlalchemy import text
    from datetime import datetime
    
    async with AsyncSessionLocal() as db:
        try:
            query = text("""
                DELETE FROM otp_verifications
                WHERE expires_at < :now
            """)
            
            result = await db.execute(query, {"now": datetime.utcnow()})
            await db.commit()
            
            print(f"Cleaned up {result.rowcount} expired OTP records")
        
        except Exception as e:
            print(f"Error cleaning up OTPs: {e}")
            await db.rollback()
        finally:
            await db.close()
