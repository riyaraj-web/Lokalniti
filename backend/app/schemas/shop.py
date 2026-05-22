from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid


class ShopCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    category: str = Field(..., description="Category: medical, grocery, service, food, etc.")
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)
    address: Optional[str] = None
    pincode: Optional[str] = None
    phone: Optional[str] = None
    is_open: bool = True
    verified: bool = False


class ShopUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    is_open: Optional[bool] = None
    verified: Optional[bool] = None


class ShopResponse(BaseModel):
    id: uuid.UUID
    name: str
    category: str
    address: Optional[str]
    pincode: Optional[str]
    phone: Optional[str]
    is_open: bool
    verified: bool
    created_at: datetime
    distance_km: Optional[float] = None  # Populated in geo queries
    
    model_config = {"from_attributes": True}


class NearbyShopsRequest(BaseModel):
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)
    category: Optional[str] = None
    radius_km: float = Field(default=2.0, ge=0.1, le=10.0)
    pincode: Optional[str] = None
