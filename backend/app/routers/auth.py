from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from geoalchemy2.elements import WKTElement

from app.database import get_db
from app.schemas.user import OTPRequest, OTPVerify, TokenResponse, UserCreate, UserResponse
from app.models.user import User
from app.services.auth import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/request-otp", status_code=status.HTTP_200_OK)
async def request_otp(
    request: OTPRequest,
    db: AsyncSession = Depends(get_db)
):
    """Request OTP for phone number"""
    
    # Generate OTP
    otp = auth_service.generate_otp()
    
    # Store OTP in database
    stored = await auth_service.store_otp(db, request.phone, otp)
    if not stored:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate OTP"
        )
    
    # Send OTP via SMS
    sent = await auth_service.send_otp(request.phone, otp)
    if not sent:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send OTP"
        )
    
    return {"message": "OTP sent successfully", "phone": request.phone}


@router.post("/verify-otp", response_model=TokenResponse)
async def verify_otp(
    request: OTPVerify,
    db: AsyncSession = Depends(get_db)
):
    """Verify OTP and return JWT token"""
    
    # Verify OTP
    verified = await auth_service.verify_otp(db, request.phone, request.otp_code)
    if not verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired OTP"
        )
    
    # Check if user exists
    result = await db.execute(
        select(User).where(User.phone == request.phone)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found. Please register first."
        )
    
    # Create JWT token
    token = auth_service.create_access_token(str(user.id), user.phone)
    
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Register new user"""
    
    # Check if user already exists
    result = await db.execute(
        select(User).where(User.phone == user_data.phone)
    )
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this phone number already exists"
        )
    
    # Create location point if lat/lng provided
    location = None
    if user_data.lat is not None and user_data.lng is not None:
        location = WKTElement(f'POINT({user_data.lng} {user_data.lat})', srid=4326)
    
    # Create new user
    new_user = User(
        name=user_data.name,
        phone=user_data.phone,
        pincode=user_data.pincode,
        location=location
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    # Create JWT token
    token = auth_service.create_access_token(str(new_user.id), new_user.phone)
    
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse.model_validate(new_user)
    )
