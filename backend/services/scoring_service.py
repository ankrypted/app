from typing import Dict, List
from datetime import datetime
import math
from services.location_service import calculate_distance

def calculate_suggestion_score(
    place_or_event: Dict,
    user_lat: float,
    user_lon: float,
    current_hour: int,
    user_preferences: Dict,
    feedback_history: List[Dict] = []
) -> float:
    """Calculate comprehensive score for a place or event"""
    
    score = 0.0
    
    # 1. Proximity score (0-25 points)
    distance = calculate_distance(user_lat, user_lon, place_or_event['latitude'], place_or_event['longitude'])
    if distance < 1:
        score += 25
    elif distance < 3:
        score += 20
    elif distance < 5:
        score += 15
    elif distance < 10:
        score += 10
    else:
        score += 5
    
    # 2. Time-of-day suitability (0-25 points)
    time_of_day = get_time_of_day(current_hour)
    if 'best_time_of_day' in place_or_event:
        if time_of_day in place_or_event.get('best_time_of_day', []):
            score += 25
        else:
            score += 10
    else:
        # For events, check if it's currently happening
        if 'start_time' in place_or_event and 'end_time' in place_or_event:
            now = datetime.now()
            start = datetime.fromisoformat(place_or_event['start_time'].replace('Z', '+00:00'))
            end = datetime.fromisoformat(place_or_event['end_time'].replace('Z', '+00:00'))
            if start <= now <= end:
                score += 25
            elif start > now:
                # Upcoming event
                hours_until = (start - now).total_seconds() / 3600
                if hours_until < 2:
                    score += 20
                elif hours_until < 6:
                    score += 15
    
    # 3. User preference match (0-20 points)
    interests = user_preferences.get('interests', [])
    tags = place_or_event.get('tags', [])
    category = place_or_event.get('category', '')
    
    matches = 0
    for interest in interests:
        if interest.lower() in [tag.lower() for tag in tags]:
            matches += 1
        if interest.lower() in category.lower():
            matches += 1
    
    score += min(matches * 5, 20)
    
    # 4. Budget match (0-10 points)
    budget = user_preferences.get('budget', 'medium')
    price_level = place_or_event.get('price_level', 'medium')
    if budget == price_level:
        score += 10
    elif (budget == 'low' and price_level == 'medium') or (budget == 'high' and price_level == 'medium'):
        score += 5
    
    # 5. Rating/popularity (0-10 points)
    rating = place_or_event.get('rating', 4.0)
    score += (rating / 5.0) * 10
    
    # 6. Novelty score (0-10 points) - prefer unvisited places
    item_id = place_or_event.get('place_id') or place_or_event.get('event_id')
    visited = any(f.get('item_id') == item_id and f.get('feedback') == 'visited' for f in feedback_history)
    if not visited:
        score += 10
    else:
        score += 2  # Small bonus for revisiting liked places
    
    return min(score, 100.0)

def get_time_of_day(hour: int) -> str:
    """Convert hour to time of day label"""
    if 5 <= hour < 12:
        return "morning"
    elif 12 <= hour < 17:
        return "afternoon"
    elif 17 <= hour < 21:
        return "evening"
    else:
        return "night"

def calculate_similarity(text1: str, text2: str) -> float:
    """Simple text similarity without embeddings - using word overlap"""
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    if not words1 or not words2:
        return 0.0
    
    intersection = len(words1.intersection(words2))
    union = len(words1.union(words2))
    
    return intersection / union if union > 0 else 0.0