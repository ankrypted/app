from emergentintegrations.llm.chat import LlmChat, UserMessage
from typing import List, Dict
import os
import json

class LLMReasoner:
    def __init__(self):
        self.api_key = os.getenv('EMERGENT_LLM_KEY')
    
    async def generate_now_suggestion(self, context: Dict, top_items: List[Dict]) -> str:
        """Generate reasoning for 'what to do now' suggestion"""
        
        system_message = """You are a local travel expert for Indian cities. Given a user's current location, 
time, preferences, and nearby places/events, provide smart, contextual recommendations with clear reasoning.
Focus on micro-experiences, local gems, and time-appropriate activities. Consider Indian culture, climate, and travel patterns."""
        
        user_context = f"""
User is currently in {context['area']}, {context['city']} at {context['time_of_day']} ({context['hour']}:00).
User interests: {', '.join(context['interests']) if context['interests'] else 'general exploration'}
Budget: {context['budget']}

Top nearby options:
"""
        
        for idx, item in enumerate(top_items[:5], 1):
            user_context += f"""
{idx}. {item['name']} ({item['category']})
   - {item['description']}
   - Distance: {item.get('distance', 'nearby')}
   - Score: {item.get('score', 'N/A')}
"""
        
        user_context += "\n\nProvide a brief, enthusiastic recommendation (2-3 sentences) for the #1 choice, explaining WHY it's perfect right now."
        
        chat = LlmChat(
            api_key=self.api_key,
            session_id=f"now_suggestion_{context.get('user_id', 'anonymous')}",
            system_message=system_message
        ).with_model("openai", "gpt-5")
        
        message = UserMessage(text=user_context)
        response = await chat.send_message(message)
        
        return response
    
    async def generate_day_plan(self, context: Dict, available_items: List[Dict]) -> Dict:
        """Generate a full day plan"""
        
        system_message = """You are a travel itinerary planner for India. Create a realistic, enjoyable day plan 
that accounts for travel time, meal breaks, heat/weather, and Indian city rhythms. Return ONLY valid JSON."""
        
        user_context = f"""
Plan a day for a traveler staying in {context['area']}, {context['city']} on {context['date']}.
User interests: {', '.join(context['interests']) if context['interests'] else 'general'}
Budget: {context['budget']}
Pace: {context['pace']}

Available places and events:
"""
        
        for idx, item in enumerate(available_items[:15], 1):
            user_context += f"""
{idx}. {item['name']} - {item['category']} ({item.get('best_time_of_day', 'anytime')})
"""
        
        user_context += """\n\nCreate a JSON day plan with this structure:
{
  "slots": [
    {"time": "09:00", "activity": "Breakfast at...", "duration": 60, "item_id": "id"},
    {"time": "10:30", "activity": "Visit...", "duration": 90, "item_id": "id"}
  ]
}

Include 5-7 activities from morning to evening. Return ONLY the JSON, no explanation."""
        
        chat = LlmChat(
            api_key=self.api_key,
            session_id=f"day_plan_{context.get('user_id', 'anonymous')}",
            system_message=system_message
        ).with_model("openai", "gpt-5")
        
        message = UserMessage(text=user_context)
        response = await chat.send_message(message)
        
        try:
            # Extract JSON from response
            response_text = response.strip()
            if '```json' in response_text:
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif '```' in response_text:
                response_text = response_text.split('```')[1].split('```')[0].strip()
            
            plan = json.loads(response_text)
            return plan
        except:
            # Fallback if JSON parsing fails
            return {"slots": [], "error": "Could not generate plan"}
    
    async def explain_choice(self, item: Dict, context: Dict) -> str:
        """Explain why a particular suggestion was made"""
        
        system_message = "You are explaining travel recommendations. Be concise and enthusiastic."
        
        user_context = f"""
Explain in 2-3 sentences why '{item['name']}' in {context['area']} is a great choice right now for someone who likes {', '.join(context['interests'])}.

Place details:
- Category: {item.get('category')}
- Description: {item.get('description')}
- Best time: {item.get('best_time_of_day', 'anytime')}
"""
        
        chat = LlmChat(
            api_key=self.api_key,
            session_id="explanation",
            system_message=system_message
        ).with_model("openai", "gpt-5")
        
        message = UserMessage(text=user_context)
        response = await chat.send_message(message)
        
        return response