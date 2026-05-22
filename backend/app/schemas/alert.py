from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid


class AlertCreate(BaseModel):
    keyword: str = Field(..., min_length=1, max_length=100, description="Keyword to monitor")
    radius_km: float = Field(default=2.0, ge=0.1, le=10.0)
    is_active: bool = True


class AlertUpdate(BaseModel):
    keyword: Optional[str] = Field(None, min_length=1, max_length=100)
    radius_km: Optional[float] = Field(None, ge=0.1, le=10.0)
    is_active: Optional[bool] = None


class AlertResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    keyword: str
    radius_km: float
    is_active: bool
    created_at: datetime
    
    model_config = {"from_attributes": True}
