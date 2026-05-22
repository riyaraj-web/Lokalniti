from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.database import get_db
from app.schemas.alert import AlertCreate, AlertResponse, AlertUpdate
from app.models.alert import Alert
from app.models.user import User

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.post("/", response_model=AlertResponse, status_code=status.HTTP_201_CREATED)
async def create_alert(
    alert_data: AlertCreate,
    user_phone: str,  # In production, extract from JWT token
    db: AsyncSession = Depends(get_db)
):
    """Create a new alert subscription"""
    
    # Get user
    result = await db.execute(
        select(User).where(User.phone == user_phone)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Create alert
    new_alert = Alert(
        user_id=user.id,
        keyword=alert_data.keyword,
        radius_km=alert_data.radius_km,
        is_active=alert_data.is_active
    )
    
    db.add(new_alert)
    await db.commit()
    await db.refresh(new_alert)
    
    return AlertResponse.model_validate(new_alert)


@router.get("/", response_model=List[AlertResponse])
async def get_user_alerts(
    user_phone: str,  # In production, extract from JWT
    db: AsyncSession = Depends(get_db)
):
    """Get all alerts for current user"""
    
    # Get user
    result = await db.execute(
        select(User).where(User.phone == user_phone)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get alerts
    alerts_result = await db.execute(
        select(Alert).where(Alert.user_id == user.id)
    )
    alerts = alerts_result.scalars().all()
    
    return [AlertResponse.model_validate(alert) for alert in alerts]


@router.patch("/{alert_id}", response_model=AlertResponse)
async def update_alert(
    alert_id: str,
    alert_data: AlertUpdate,
    user_phone: str,  # In production, extract from JWT
    db: AsyncSession = Depends(get_db)
):
    """Update an alert"""
    
    result = await db.execute(
        select(Alert).where(Alert.id == alert_id)
    )
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    # Verify ownership
    user_result = await db.execute(
        select(User).where(User.phone == user_phone)
    )
    user = user_result.scalar_one_or_none()
    
    if not user or alert.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this alert"
        )
    
    # Update fields
    if alert_data.keyword is not None:
        alert.keyword = alert_data.keyword
    if alert_data.radius_km is not None:
        alert.radius_km = alert_data.radius_km
    if alert_data.is_active is not None:
        alert.is_active = alert_data.is_active
    
    await db.commit()
    await db.refresh(alert)
    
    return AlertResponse.model_validate(alert)


@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_alert(
    alert_id: str,
    user_phone: str,  # In production, extract from JWT
    db: AsyncSession = Depends(get_db)
):
    """Delete an alert"""
    
    result = await db.execute(
        select(Alert).where(Alert.id == alert_id)
    )
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    # Verify ownership
    user_result = await db.execute(
        select(User).where(User.phone == user_phone)
    )
    user = user_result.scalar_one_or_none()
    
    if not user or alert.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this alert"
        )
    
    await db.delete(alert)
    await db.commit()
    
    return None
