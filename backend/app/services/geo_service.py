from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from geoalchemy2.functions import ST_DWithin, ST_Distance
from geoalchemy2.elements import WKTElement
import redis.asyncio as redis
import json

from app.models.shop import Shop
from app.config import settings


class GeoService:
    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
    
    async def init_redis(self):
        """Initialize Redis connection"""
        if not self.redis_client:
            self.redis_client = await redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True
            )
    
    async def find_nearby_shops(
        self,
        db: AsyncSession,
        lat: float,
        lng: float,
        category: Optional[str] = None,
        radius_km: float = 2.0,
        pincode: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Find shops near a location using PostGIS"""
        
        # Check cache first
        cache_key = f"shops:{pincode or 'all'}:{category or 'all'}:{lat:.4f}:{lng:.4f}:{radius_km}"
        
        await self.init_redis()
        
        if self.redis_client:
            cached = await self.redis_client.get(cache_key)
            if cached:
                return json.loads(cached)
        
        # Create point from lat/lng
        point = WKTElement(f'POINT({lng} {lat})', srid=4326)
        
        # Build query
        query = select(
            Shop,
            ST_Distance(Shop.location, point).label('distance')
        ).where(
            ST_DWithin(Shop.location, point, radius_km * 1000)  # Convert km to meters
        )
        
        if category:
            query = query.where(Shop.category == category)
        
        if pincode:
            query = query.where(Shop.pincode == pincode)
        
        query = query.order_by(text('distance'))
        
        result = await db.execute(query)
        rows = result.all()
        
        # Format results
        shops = []
        for shop, distance in rows:
            shop_dict = {
                "id": str(shop.id),
                "name": shop.name,
                "category": shop.category,
                "address": shop.address,
                "pincode": shop.pincode,
                "phone": shop.phone,
                "is_open": shop.is_open,
                "verified": shop.verified,
                "distance_km": round(distance / 1000, 2)  # Convert meters to km
            }
            shops.append(shop_dict)
        
        # Cache results
        if self.redis_client:
            await self.redis_client.setex(
                cache_key,
                settings.CACHE_TTL_SHOPS,
                json.dumps(shops)
            )
        
        return shops
    
    async def get_shops_by_pincode(
        self,
        db: AsyncSession,
        pincode: str,
        category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get all shops in a pincode"""
        
        query = select(Shop).where(Shop.pincode == pincode)
        
        if category:
            query = query.where(Shop.category == category)
        
        result = await db.execute(query)
        shops = result.scalars().all()
        
        return [
            {
                "id": str(shop.id),
                "name": shop.name,
                "category": shop.category,
                "address": shop.address,
                "pincode": shop.pincode,
                "phone": shop.phone,
                "is_open": shop.is_open,
                "verified": shop.verified
            }
            for shop in shops
        ]


geo_service = GeoService()
