"""
Mock AI Service - Free alternative to Anthropic Claude API
Uses keyword matching and rule-based logic for intent extraction and responses
"""

from typing import Dict, Any, List, AsyncGenerator
import re
from app.schemas.chat import IntentExtraction


class MockAIService:
    """Mock AI service that doesn't require any paid API"""
    
    def __init__(self):
        # Keywords for intent detection
        self.shop_keywords = {
            'en': ['find', 'where', 'show', 'locate', 'search', 'near', 'nearby', 'shop', 'store'],
            'hi': ['कहाँ', 'दिखाओ', 'खोजो', 'पास', 'दुकान', 'स्टोर']
        }
        
        self.availability_keywords = {
            'en': ['available', 'have', 'stock', 'get', 'need', 'want'],
            'hi': ['उपलब्ध', 'मिलेगा', 'चाहिए', 'है']
        }
        
        self.category_keywords = {
            'medical': {
                'en': ['medical', 'medicine', 'pharmacy', 'drug', 'tablet', 'doctor', 'hospital', 'clinic'],
                'hi': ['दवाई', 'दवा', 'मेडिकल', 'फार्मेसी', 'डॉक्टर', 'अस्पताल']
            },
            'grocery': {
                'en': ['grocery', 'vegetables', 'fruits', 'food', 'supermarket', 'kirana'],
                'hi': ['किराना', 'सब्जी', 'फल', 'खाना', 'राशन']
            },
            'food': {
                'en': ['restaurant', 'food', 'eat', 'pizza', 'burger', 'cafe', 'sweet'],
                'hi': ['रेस्टोरेंट', 'खाना', 'पिज्जा', 'मिठाई', 'कैफे']
            },
            'service': {
                'en': ['service', 'repair', 'salon', 'gym', 'laundry', 'plumber'],
                'hi': ['सेवा', 'रिपेयर', 'सैलून', 'जिम', 'धोबी']
            }
        }
        
        self.urgency_keywords = {
            'urgent': ['urgent', 'emergency', 'asap', 'immediately', 'now', 'तुरंत', 'जल्दी'],
            'low': ['maybe', 'sometime', 'later', 'शायद', 'बाद में']
        }
    
    def detect_language(self, text: str) -> str:
        """Detect if text is in Hindi or English"""
        # Check for Devanagari script
        hindi_chars = re.findall(r'[\u0900-\u097F]', text)
        if len(hindi_chars) > 3:
            return 'hi'
        return 'en'
    
    def detect_category(self, text: str, language: str) -> str:
        """Detect category from text"""
        text_lower = text.lower()
        
        for category, keywords in self.category_keywords.items():
            lang_keywords = keywords.get(language, []) + keywords.get('en', [])
            for keyword in lang_keywords:
                if keyword.lower() in text_lower:
                    return category
        
        return None
    
    def detect_urgency(self, text: str) -> str:
        """Detect urgency level"""
        text_lower = text.lower()
        
        for keyword in self.urgency_keywords['urgent']:
            if keyword in text_lower:
                return 'urgent'
        
        for keyword in self.urgency_keywords['low']:
            if keyword in text_lower:
                return 'low'
        
        return 'normal'
    
    def detect_intent(self, text: str, language: str) -> str:
        """Detect user intent"""
        text_lower = text.lower()
        
        # Check for shop search intent
        shop_kw = self.shop_keywords.get(language, []) + self.shop_keywords.get('en', [])
        for keyword in shop_kw:
            if keyword.lower() in text_lower:
                return 'shop_search'
        
        # Check for availability intent
        avail_kw = self.availability_keywords.get(language, []) + self.availability_keywords.get('en', [])
        for keyword in avail_kw:
            if keyword.lower() in text_lower:
                return 'availability_check'
        
        return 'general_query'
    
    async def extract_intent(self, query: str) -> IntentExtraction:
        """Extract intent and entities from user query using keyword matching"""
        
        language = self.detect_language(query)
        category = self.detect_category(query, language)
        intent = self.detect_intent(query, language)
        urgency = self.detect_urgency(query)
        
        # Extract potential item names (simple word extraction)
        words = query.split()
        keywords = [w for w in words if len(w) > 2][:5]  # Top 5 meaningful words
        
        # Try to extract item name (words after category keywords)
        item = None
        if category:
            for cat_keywords in self.category_keywords[category].values():
                for kw in cat_keywords:
                    if kw.lower() in query.lower():
                        # Get words after the keyword
                        parts = query.lower().split(kw.lower())
                        if len(parts) > 1:
                            potential_item = parts[1].strip().split()[0:3]
                            if potential_item:
                                item = ' '.join(potential_item)
                        break
        
        return IntentExtraction(
            intent=intent,
            category=category,
            item=item,
            urgency=urgency,
            language=language,
            keywords=keywords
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
        
        # If shops found, generate response with shop details
        if shops and len(shops) > 0:
            if language == 'hi':
                response = f"मैंने आपके पास {len(shops)} दुकानें खोजी हैं:\n\n"
                for i, shop in enumerate(shops[:5], 1):
                    distance = shop.get('distance_km', 0)
                    response += f"{i}. **{shop['name']}**\n"
                    response += f"   📍 {distance:.1f} किमी दूर\n"
                    if shop.get('address'):
                        response += f"   📫 {shop['address']}\n"
                    if shop.get('phone'):
                        response += f"   📞 {shop['phone']}\n"
                    response += "\n"
                
                if intent.urgency == 'urgent':
                    response += "⚡ ये सबसे नज़दीकी दुकानें हैं। जल्दी पहुँच सकते हैं!"
                else:
                    response += "क्या मैं और कुछ मदद कर सकता हूँ?"
            else:
                response = f"I found {len(shops)} shops near you:\n\n"
                for i, shop in enumerate(shops[:5], 1):
                    distance = shop.get('distance_km', 0)
                    response += f"{i}. **{shop['name']}**\n"
                    response += f"   📍 {distance:.1f} km away\n"
                    if shop.get('address'):
                        response += f"   📫 {shop['address']}\n"
                    if shop.get('phone'):
                        response += f"   📞 {shop['phone']}\n"
                    response += "\n"
                
                if intent.urgency == 'urgent':
                    response += "⚡ These are the closest shops. You can reach quickly!"
                else:
                    response += "Can I help you with anything else?"
            
            return response
        
        # No shops found
        else:
            if language == 'hi':
                if intent.category:
                    return f"😔 क्षमा करें, मुझे आपके पास कोई {intent.category} दुकान नहीं मिली। क्या मैं किसी और चीज़ में मदद कर सकता हूँ?"
                else:
                    return "मुझे आपके सवाल का जवाब देने में थोड़ी मुश्किल हो रही है। क्या आप थोड़ा और बता सकते हैं?"
            else:
                if intent.category:
                    return f"😔 Sorry, I couldn't find any {intent.category} shops near you. Can I help you with something else?"
                else:
                    return "I'm having trouble understanding your question. Could you please provide more details?"
    
    async def stream_response(
        self,
        query: str,
        intent: IntentExtraction,
        shops: List[Dict[str, Any]] = None
    ) -> AsyncGenerator[str, None]:
        """Stream response (mock streaming by yielding chunks)"""
        
        response = await self.generate_response(query, intent, shops)
        
        # Simulate streaming by yielding words
        words = response.split()
        for i, word in enumerate(words):
            if i > 0:
                yield " "
            yield word
    
    async def verify_post_content(self, content: str) -> bool:
        """Simple rule-based content verification"""
        
        content_lower = content.lower()
        
        # Spam keywords
        spam_keywords = [
            'click here', 'win', 'prize', 'lottery', 'free money',
            'www.', 'http', '.com', 'buy now', 'limited offer'
        ]
        
        for keyword in spam_keywords:
            if keyword in content_lower:
                return False
        
        # If content is too short or too long
        if len(content) < 10 or len(content) > 500:
            return False
        
        return True


# Create singleton instance
mock_ai_service = MockAIService()
