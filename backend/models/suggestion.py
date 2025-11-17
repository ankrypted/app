from pydantic import BaseModel, Field
from typing import List, Optional
import uuid

class Suggestion(BaseModel):
    suggestion_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: str  # place, event
    item_id: str  # place_id or event_id
    name: str
    description: str
    reasoning: str
    score: float
    travel_time_minutes: int
    best_for_time: str  # now, morning, afternoon, evening, night
    risk_flags: List[str] = Field(default_factory=list)  # crowded, weather, closed, etc
    latitude: float
    longitude: float
    category: str

class SuggestionRequest(BaseModel):
    user_id: str
    latitude: float
    longitude: float
    city: str
    area: str
    timestamp: str  # ISO datetime

class DayPlan(BaseModel):
    date: str
    time_slots: List[dict]  # [{time, suggestion, duration}]
    
class FeedbackCreate(BaseModel):
    user_id: str
    suggestion_id: str
    item_id: str
    feedback: str  # like, dislike, visited
    comment: Optional[str] = None