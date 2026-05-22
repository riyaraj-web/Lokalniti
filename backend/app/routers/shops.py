from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.database import get_db
from app.schemas.shop import ShopCreate, ShopResponse
from app.models.shop import Shop
from app.services.auth import verify_token
# Mock dependency for auth
from fastapi.security import OAuth2PasswordBearer
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/verify-otp")

router = APIRouter(prefix="/shops", tags=["shops"])

@router.post("/", response_model=ShopResponse)
async def create_shop(shop: ShopCreate, db: AsyncSession = Depends(get_db), token: str = Depends(oauth2_scheme)):
    # In a real scenario, we extract the user from the token
    # For now, we mock the owner_id
    from uuid import uuid4
    new_shop = Shop(**shop.model_dump(), owner_id=uuid4())
    db.add(new_shop)
    await db.commit()
    await db.refresh(new_shop)
    return new_shop

@router.get("/", response_model=List[ShopResponse])
async def list_shops(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Shop))
    return result.scalars().all()
