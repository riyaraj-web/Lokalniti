from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
import uuid
import re


class UserCreate(BaseModel):
    name: Optional[str] = None
    phone: str = Field(..., description="Phone number with country code")
    pincode: str = Field(..., min_length=6, max_length=10)
    lat: Optional[float] = Field(None, ge=-90, le=90)
    lng: Optional[float] = Field(None, ge=-180, le=180)
    
    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        # Remove spaces and dashes
        phone = re.sub(r"[\s\-]", "", v)
        if not re.match(r"^\+?[1-9]\d{9,14}$", phone):
            raise ValueError("Invalid phone number format")
        return phone


class UserResponse(BaseModel):
    id: uuid.UUID
    name: Optional[str]
    phone: str
    pincode: str
    created_at: datetime
    
    model_config = {"from_attributes": True}


class UserLogin(BaseModel):
    phone: str


class OTPRequest(BaseModel):
    phone: str = Field(..., description="Phone number with country code")
    
    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        phone = re.sub(r"[\s\-]", "", v)
        if not re.match(r"^\+?[1-9]\d{9,14}$", phone):
            raise ValueError("Invalid phone number format")
        return phone


class OTPVerify(BaseModel):
    phone: str
    otp_code: str = Field(..., min_length=6, max_length=6)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
