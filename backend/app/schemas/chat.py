from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000, description="User query in Hindi or English")
    pincode: str = Field(..., description="User's pincode")
    lat: float = Field(..., ge=-90, le=90, description="User's latitude")
    lng: float = Field(..., ge=-180, le=180, description="User's longitude")
    user_id: Optional[str] = None


class IntentExtraction(BaseModel):
    intent: str = Field(..., description="shop_search, availability_check, community_post, general_query")
    category: Optional[str] = Field(None, description="Shop category if applicable")
    item: Optional[str] = Field(None, description="Specific item/product if mentioned")
    urgency: str = Field(default="normal", description="urgent, normal, low")
    language: str = Field(default="en", description="en or hi")
    keywords: List[str] = Field(default_factory=list, description="Extracted keywords")


class ChatResponse(BaseModel):
    response: str = Field(..., description="Natural language response")
    intent: str
    shops: Optional[List[Dict[str, Any]]] = None
    language: str = "en"
    metadata: Optional[Dict[str, Any]] = None
