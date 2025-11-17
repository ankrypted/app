from pydantic import BaseModel, Field
from typing import List, Optional
import uuid

class Event(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    city: str
    area: str
    venue: str
    latitude: float
    longitude: float
    start_time: str  # ISO datetime
    end_time: str  # ISO datetime
    category: str  # concert, market, exhibition, workshop, festival, popup
    tags: List[str] = Field(default_factory=list)
    price: str = "Free"
    source: str = "manual"  # manual, scraped, api

class EventCreate(BaseModel):
    name: str
    description: str
    city: str
    area: str
    venue: str
    latitude: float
    longitude: float
    start_time: str
    end_time: str
    category: str
    tags: List[str] = []
    price: str = "Free"
    source: str = "manual"