"""
Ollama AI Service - 100% Free Local AI
Uses Llama 3 model running locally via Ollama
No API key required, completely free!
"""

from typing import Dict, Any, List, AsyncGenerator
import json
import httpx
from app.schemas.chat import IntentExtraction


class OllamaAIService:
    """Free AI service using Ollama (local Llama 3 model)"""
    
    def __init__(self):
        self.base_url = "http://localhost:11434"  # Ollama default port
        self.model = "llama3"  # Free Llama 3 model
        self.timeout = 30.0
    
    async def extract_intent(self, query: str) -> IntentExtraction:
        """Extract intent and entities from user query using Llama 3"""
        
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
"""
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": f"{system_prompt}\n\nQuery: {query}\n\nJSON:",
                        "stream": False,
                        "format": "json"
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    content = result.get("response", "{}")
                    
                    # Parse JSON response
                    try:
                        intent_data = json.loads(content)
                        return IntentExtraction(**intent_data)
                    except json.JSONDecodeError:
                        # Fallback if JSON parsing fails
                        return self._fallback_intent(query)
                else:
                    return self._fallback_intent(query)
        
        except Exception as e:
            print(f"Ollama intent extraction error: {e}")
            return self._fallback_intent(query)
    
    def _fallback_intent(self, query: str) -> IntentExtraction:
        """Fallback intent extraction using simple keyword matching"""
        query_lower = query.lower()
        
        # Detect language
        hindi_chars = len([c for c in query if '\u0900' <= c <= '\u097F'])
        language = 'hi' if hindi_chars > 3 else 'en'
        
        # Detect category
        category = None
        if any(word in query_lower for word in ['medical', 'medicine', 'pharmacy', 'दवाई', 'मेडिकल']):
            category = 'medical'
        elif any(word in query_lower for word in ['grocery', 'vegetables', 'किराना', 'सब्जी']):
            category = 'grocery'
        elif any(word in query_lower for word in ['restaurant', 'food', 'खाना', 'रेस्टोरेंट']):
            category = 'food'
        elif any(word in query_lower for word in ['service', 'repair', 'salon', 'सेवा']):
            category = 'service'
        
        # Detect intent
        intent = 'shop_search' if any(word in query_lower for word in ['find', 'where', 'कहाँ', 'खोजो']) else 'general_query'
        
        # Detect urgency
        urgency = 'urgent' if any(word in query_lower for word in ['urgent', 'emergency', 'तुरंत']) else 'normal'
        
        return IntentExtraction(
            intent=intent,
            category=category,
            item=None,
            urgency=urgency,
            language=language,
            keywords=query.split()[:5]
        )
    
    async def generate_response(
        self,
        query: str,
        intent: IntentExtraction,
        shops: List[Dict[str, Any]] = None,
        context: Dict[str, Any] = None
    ) -> str:
        """Generate natural language response using Llama 3"""
        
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
        
        if shops and len(shops) > 0:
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
        
        context_msg += "\nProvide a helpful response to the user."
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": f"{system_prompt}\n\n{context_msg}",
                        "stream": False
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result.get("response", "Sorry, I couldn't generate a response.")
                else:
                    return self._fallback_response(language, shops)
        
        except Exception as e:
            print(f"Ollama response generation error: {e}")
            return self._fallback_response(language, shops)
    
    def _fallback_response(self, language: str, shops: List[Dict[str, Any]] = None) -> str:
        """Fallback response if Ollama is not available"""
        if language == 'hi':
            if shops and len(shops) > 0:
                response = f"मैंने आपके पास {len(shops)} दुकानें खोजी हैं:\n\n"
                for i, shop in enumerate(shops[:5], 1):
                    distance = shop.get('distance_km', 0)
                    response += f"{i}. {shop['name']} - {distance:.1f} किमी दूर\n"
                return response
            else:
                return "क्षमा करें, मुझे आपके पास कोई दुकान नहीं मिली।"
        else:
            if shops and len(shops) > 0:
                response = f"I found {len(shops)} shops near you:\n\n"
                for i, shop in enumerate(shops[:5], 1):
                    distance = shop.get('distance_km', 0)
                    response += f"{i}. {shop['name']} - {distance:.1f} km away\n"
                return response
            else:
                return "Sorry, I couldn't find any shops near you."
    
    async def stream_response(
        self,
        query: str,
        intent: IntentExtraction,
        shops: List[Dict[str, Any]] = None
    ) -> AsyncGenerator[str, None]:
        """Stream response using Ollama"""
        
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
            async with httpx.AsyncClient(timeout=60.0) as client:
                async with client.stream(
                    "POST",
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": f"{system_prompt}\n\n{context_msg}",
                        "stream": True
                    }
                ) as response:
                    async for line in response.aiter_lines():
                        if line:
                            try:
                                data = json.loads(line)
                                if "response" in data:
                                    yield data["response"]
                            except json.JSONDecodeError:
                                continue
        
        except Exception as e:
            print(f"Ollama streaming error: {e}")
            yield self._fallback_response(language, shops)
    
    async def verify_post_content(self, content: str) -> bool:
        """Use Ollama to verify if post content is genuine or spam"""
        
        prompt = f"""Is this post genuine local information or spam?
Post: "{content}"

Answer with only "genuine" or "spam"."""
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    answer = result.get("response", "").lower()
                    return "genuine" in answer
                else:
                    return True  # Default to genuine if check fails
        
        except Exception as e:
            print(f"Ollama content verification error: {e}")
            return True  # Default to genuine if check fails


# Create singleton instance
ollama_ai_service = OllamaAIService()
