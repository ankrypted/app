from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime, timezone
import uuid

class UserPreferences(BaseModel):
    interests: List[str] = Field(default_factory=list)  # food, culture, nightlife, nature, shopping, sports
    budget: str = "medium"  # low, medium, high
    pace: str = "moderate"  # relaxed, moderate, fast
    dietary: List[str] = Field(default_factory=list)  # vegetarian, vegan, halal, etc

class Stay(BaseModel):
    stay_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    city: str
    area: str  # neighborhood
    check_in: str  # ISO date
    check_out: str  # ISO date
    latitude: float
    longitude: float

class User(BaseModel):
    user_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    name: str
    password_hash: str
    preferences: UserPreferences = Field(default_factory=UserPreferences)
    current_stay: Optional[Stay] = None
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class UserCreate(BaseModel):
    email: EmailStr
    name: str
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    user_id: str
    email: str
    name: str
    preferences: UserPreferences
    current_stay: Optional[Stay] = None

class StayCreate(BaseModel):
    city: str
    area: str
    check_in: str
    check_out: str
    latitude: float
    longitude: float