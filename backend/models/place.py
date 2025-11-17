from pydantic import BaseModel, Field
from typing import List, Optional
import uuid

class Place(BaseModel):
    place_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    city: str
    area: str  # neighborhood
    category: str  # restaurant, cafe, attraction, market, temple, park, etc
    latitude: float
    longitude: float
    best_time_of_day: List[str] = Field(default_factory=list)  # morning, afternoon, evening, night
    typical_duration: int = 60  # minutes
    price_level: str = "medium"  # low, medium, high
    tags: List[str] = Field(default_factory=list)
    rating: float = 4.0
    timings: str = "10:00-22:00"
    popular_with: List[str] = Field(default_factory=list)  # families, solo, couples, groups

class PlaceCreate(BaseModel):
    name: str
    description: str
    city: str
    area: str
    category: str
    latitude: float
    longitude: float
    best_time_of_day: List[str] = []
    typical_duration: int = 60
    price_level: str = "medium"
    tags: List[str] = []
    rating: float = 4.0
    timings: str = "10:00-22:00"
    popular_with: List[str] = []