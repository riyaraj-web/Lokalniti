from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid


class PostCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    shop_id: Optional[uuid.UUID] = None
    category: Optional[str] = None
    pincode: str = Field(..., description="Pincode for locality targeting")


class PostUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=2000)
    category: Optional[str] = None


class PostResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    shop_id: Optional[uuid.UUID]
    content: str
    category: Optional[str]
    upvotes: int
    ai_verified: bool
    created_at: datetime
    distance_km: Optional[float] = None  # For location-based queries
    
    model_config = {"from_attributes": True}


class PostUpvote(BaseModel):
    post_id: uuid.UUID
