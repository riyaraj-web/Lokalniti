from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.schemas.shop import NearbyShopsRequest, ShopResponse, ShopCreate
from app.services.geo_service import geo_service
from app.models.shop import Shop
from geoalchemy2.elements import WKTElement

router = APIRouter(prefix="/shops", tags=["Locality"])


@router.post("/nearby", response_model=List[ShopResponse])
async def get_nearby_shops(
    request: NearbyShopsRequest,
    db: AsyncSession = Depends(get_db)
):
    """Get shops near a location"""
    
    shops = await geo_service.find_nearby_shops(
        db=db,
        lat=request.lat,
        lng=request.lng,
        category=request.category,
        radius_km=request.radius_km,
        pincode=request.pincode
    )
    
    # Convert to response models
    return [ShopResponse(**shop) for shop in shops]


@router.get("/pincode/{pincode}", response_model=List[ShopResponse])
async def get_shops_by_pincode(
    pincode: str,
    category: str = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all shops in a pincode"""
    
    shops = await geo_service.get_shops_by_pincode(
        db=db,
        pincode=pincode,
        category=category
    )
    
    return [ShopResponse(**shop) for shop in shops]


@router.post("/", response_model=ShopResponse, status_code=status.HTTP_201_CREATED)
async def create_shop(
    shop_data: ShopCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new shop (admin/verified users only in production)"""
    
    # Create location point
    location = WKTElement(f'POINT({shop_data.lng} {shop_data.lat})', srid=4326)
    
    new_shop = Shop(
        name=shop_data.name,
        category=shop_data.category,
        location=location,
        address=shop_data.address,
        pincode=shop_data.pincode,
        phone=shop_data.phone,
        is_open=shop_data.is_open,
        verified=shop_data.verified
    )
    
    db.add(new_shop)
    await db.commit()
    await db.refresh(new_shop)
    
    return ShopResponse.model_validate(new_shop)


@router.get("/{shop_id}", response_model=ShopResponse)
async def get_shop(
    shop_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get shop by ID"""
    from sqlalchemy import select
    
    result = await db.execute(
        select(Shop).where(Shop.id == shop_id)
    )
    shop = result.scalar_one_or_none()
    
    if not shop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found"
        )
    
    return ShopResponse.model_validate(shop)
