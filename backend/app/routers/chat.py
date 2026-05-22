from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.database import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.ai import ai_service
from app.services.geo_service import geo_service

router = APIRouter(prefix="/chat", tags=["Chat"])
limiter = Limiter(key_func=get_remote_address)


@router.post("/", response_model=ChatResponse)
@limiter.limit("10/minute")
async def chat(
    request: Request,
    chat_request: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """Main AI chat endpoint - extract intent and respond"""
    
    # Step 1: Extract intent from query
    intent = await ai_service.extract_intent(chat_request.query)
    
    # Step 2: Based on intent, fetch relevant data
    shops = None
    
    if intent.intent in ["shop_search", "availability_check"]:
        shops = await geo_service.find_nearby_shops(
            db=db,
            lat=chat_request.lat,
            lng=chat_request.lng,
            category=intent.category,
            radius_km=2.0,
            pincode=chat_request.pincode
        )
    
    # Step 3: Generate natural language response
    response_text = await ai_service.generate_response(
        query=chat_request.query,
        intent=intent,
        shops=shops,
        context={"pincode": chat_request.pincode}
    )
    
    return ChatResponse(
        response=response_text,
        intent=intent.intent,
        shops=shops,
        language=intent.language,
        metadata={
            "category": intent.category,
            "item": intent.item,
            "urgency": intent.urgency
        }
    )


@router.post("/stream")
@limiter.limit("10/minute")
async def chat_stream(
    request: Request,
    chat_request: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """Streaming chat endpoint using Server-Sent Events"""
    
    # Extract intent
    intent = await ai_service.extract_intent(chat_request.query)
    
    # Fetch shops if needed
    shops = None
    if intent.intent in ["shop_search", "availability_check"]:
        shops = await geo_service.find_nearby_shops(
            db=db,
            lat=chat_request.lat,
            lng=chat_request.lng,
            category=intent.category,
            radius_km=2.0,
            pincode=chat_request.pincode
        )
    
    # Stream response
    async def generate():
        async for chunk in ai_service.stream_response(chat_request.query, intent, shops):
            yield f"data: {chunk}\n\n"
        yield "data: [DONE]\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream"
    )
