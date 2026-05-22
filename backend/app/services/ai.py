from typing import Dict, Any, List, AsyncGenerator
import json
from anthropic import AsyncAnthropic

from app.config import settings
from app.schemas.chat import IntentExtraction

# Check which AI service to use
if settings.USE_OLLAMA_AI:
    print("🆓 Using Ollama AI Service (100% FREE - Local AI)")
    from app.services.ollama_ai import ollama_ai_service
    ai_service = ollama_ai_service
elif settings.USE_MOCK_AI:
    print("🎭 Using Mock AI Service (FREE MODE)")
    from app.services.mock_ai import mock_ai_service
    ai_service = mock_ai_service
else:
    print("🤖 Using Real Anthropic AI Service (PAID)")
    
    class AIService:
        def __init__(self):
            self.client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
            self.model = settings.ANTHROPIC_MODEL
    
    async def extract_intent(self, query: str) -> IntentExtraction:
        """Extract intent and entities from user query"""
        
        system_prompt = """You are an intent extraction system for a hyperlocal Indian neighborhood assistant.
Extract the following from user queries in Hindi or English:
- intent: shop_search, availability_check, community_post, general_query
- category: medical, grocery, service, food, or null
- item: specific product/medicine name if mentioned
- urgency: urgent, normal, low
- language: en or hi
- keywords: list of important search terms

Return ONLY valid JSON matching this schema:
{
  "intent": "string",
  "category": "string or null",
  "item": "string or null",
  "urgency": "string",
  "language": "string",
  "keywords": ["string"]
}

Examples:
Query: "मुझे पास में दवाई की दुकान चाहिए"
{"intent": "shop_search", "category": "medical", "item": null, "urgency": "normal", "language": "hi", "keywords": ["दवाई", "दुकान"]}

Query: "Where can I find fresh vegetables nearby?"
{"intent": "shop_search", "category": "grocery", "item": "vegetables", "urgency": "normal", "language": "en", "keywords": ["vegetables", "fresh"]}

Query: "Urgent! Need Dolo 650 tablet"
{"intent": "availability_check", "category": "medical", "item": "Dolo 650", "urgency": "urgent", "language": "en", "keywords": ["Dolo 650", "tablet"]}
"""
        
        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=500,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": query}
                ]
            )
            
            content = response.content[0].text.strip()
            
            # Parse JSON response
            intent_data = json.loads(content)
            
            return IntentExtraction(**intent_data)
        
        except Exception as e:
            print(f"Intent extraction error: {e}")
            # Fallback to general query
            return IntentExtraction(
                intent="general_query",
                category=None,
                item=None,
                urgency="normal",
                language="en",
                keywords=[]
            )
    
    async def generate_response(
        self,
        query: str,
        intent: IntentExtraction,
        shops: List[Dict[str, Any]] = None,
        context: Dict[str, Any] = None
    ) -> str:
        """Generate natural language response based on intent and data"""
        
        language = intent.language
        
        system_prompt = f"""You are LokālNiti, a friendly hyperlocal AI assistant for Indian neighborhoods.
Respond in {"Hindi (Devanagari script)" if language == "hi" else "English"}.
Be concise, helpful, and use local context.

User's intent: {intent.intent}
Category: {intent.category or "N/A"}
Item: {intent.item or "N/A"}
"""
        
        # Build context message
        context_msg = f"User query: {query}\n\n"
        
        if shops:
            context_msg += f"Found {len(shops)} nearby shops:\n"
            for i, shop in enumerate(shops[:5], 1):
                distance = shop.get('distance_km', 0)
                context_msg += f"{i}. {shop['name']} - {shop['category']} ({distance:.1f} km away)\n"
                if shop.get('address'):
                    context_msg += f"   Address: {shop['address']}\n"
                if shop.get('phone'):
                    context_msg += f"   Phone: {shop['phone']}\n"
        else:
            context_msg += "No shops found nearby.\n"
        
        if context:
            context_msg += f"\nAdditional context: {json.dumps(context)}\n"
        
        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": context_msg}
                ]
            )
            
            return response.content[0].text.strip()
        
        except Exception as e:
            print(f"Response generation error: {e}")
            if language == "hi":
                return "क्षमा करें, मुझे आपकी मदद करने में समस्या हो रही है। कृपया फिर से प्रयास करें।"
            else:
                return "Sorry, I'm having trouble helping you right now. Please try again."
    
    async def stream_response(
        self,
        query: str,
        intent: IntentExtraction,
        shops: List[Dict[str, Any]] = None
    ) -> AsyncGenerator[str, None]:
        """Stream response using Server-Sent Events"""
        
        language = intent.language
        
        system_prompt = f"""You are LokālNiti, a friendly hyperlocal AI assistant.
Respond in {"Hindi" if language == "hi" else "English"}.
Be concise and helpful."""
        
        context_msg = f"User query: {query}\n\n"
        
        if shops:
            context_msg += f"Found {len(shops)} shops:\n"
            for i, shop in enumerate(shops[:5], 1):
                context_msg += f"{i}. {shop['name']} ({shop.get('distance_km', 0):.1f} km)\n"
        
        try:
            async with self.client.messages.stream(
                model=self.model,
                max_tokens=1000,
                system=system_prompt,
                messages=[{"role": "user", "content": context_msg}]
            ) as stream:
                async for text in stream.text_stream:
                    yield text
        
        except Exception as e:
            print(f"Streaming error: {e}")
            yield "Error generating response."
    
    async def verify_post_content(self, content: str) -> bool:
        """Use AI to verify if post content is genuine local information or spam"""
        
        system_prompt = """You are a content moderation system for a local community app.
Determine if the post is genuine local information (shop updates, availability, community news) or spam/inappropriate.

Return ONLY "true" for genuine content or "false" for spam/inappropriate content.

Examples:
"Dolo 650 available at Sharma Medical Store" -> true
"Click here to win iPhone!!!" -> false
"New grocery shop opened near park" -> true
"Buy cheap medicines online www.spam.com" -> false
"""
        
        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=10,
                system=system_prompt,
                messages=[{"role": "user", "content": content}]
            )
            
            result = response.content[0].text.strip().lower()
            return result == "true"
        
        except Exception as e:
            print(f"Content verification error: {e}")
            # Default to false for safety
            return False

    # Create instance only if not using free alternatives
    if not settings.USE_OLLAMA_AI and not settings.USE_MOCK_AI:
        ai_service = AIService()


