from fastapi import FastAPI, APIRouter, HTTPException, Depends, Header
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from datetime import datetime, timezone
from typing import List, Optional

# Import models
from models.user import User, UserCreate, UserLogin, UserResponse, Stay, StayCreate, UserPreferences
from models.place import Place, PlaceCreate
from models.event import Event, EventCreate
from models.suggestion import Suggestion, SuggestionRequest, DayPlan, FeedbackCreate

# Import services
from services.auth_service import hash_password, verify_password, create_access_token, verify_token
from services.location_service import calculate_distance, estimate_travel_time, is_safe_time_and_area
from services.scoring_service import calculate_suggestion_score, get_time_of_day
from services.llm_reasoner import LLMReasoner

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Initialize LLM Reasoner
llm_reasoner = LLMReasoner()

# Create the main app
app = FastAPI(title="Stay Area Helper API")
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Auth dependency
async def get_current_user(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    try:
        token = authorization.replace('Bearer ', '')
        payload = verify_token(token)
        if not payload:
            raise HTTPException(status_code=401, detail="Invalid token")
        return payload
    except:
        raise HTTPException(status_code=401, detail="Invalid token")

# ==================== AUTH ROUTES ====================

@api_router.post("/auth/register", response_model=dict)
async def register(user_data: UserCreate):
    # Check if user exists
    existing = await db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user = User(
        email=user_data.email,
        name=user_data.name,
        password_hash=hash_password(user_data.password)
    )
    
    user_dict = user.model_dump()
    await db.users.insert_one(user_dict)
    
    # Generate token
    token = create_access_token({"user_id": user.user_id, "email": user.email})
    
    return {
        "token": token,
        "user": UserResponse(
            user_id=user.user_id,
            email=user.email,
            name=user.name,
            preferences=user.preferences,
            current_stay=user.current_stay
        )
    }

@api_router.post("/auth/login", response_model=dict)
async def login(credentials: UserLogin):
    user = await db.users.find_one({"email": credentials.email})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not verify_password(credentials.password, user['password_hash']):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token({"user_id": user['user_id'], "email": user['email']})
    
    return {
        "token": token,
        "user": UserResponse(
            user_id=user['user_id'],
            email=user['email'],
            name=user['name'],
            preferences=UserPreferences(**user.get('preferences', {})),
            current_stay=user.get('current_stay')
        )
    }

@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    user = await db.users.find_one({"user_id": current_user['user_id']})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(
        user_id=user['user_id'],
        email=user['email'],
        name=user['name'],
        preferences=UserPreferences(**user.get('preferences', {})),
        current_stay=user.get('current_stay')
    )

# ==================== USER & STAY ROUTES ====================

@api_router.post("/user/stay")
async def create_stay(stay_data: StayCreate, current_user: dict = Depends(get_current_user)):
    stay = Stay(**stay_data.model_dump())
    
    # Update user's current stay
    await db.users.update_one(
        {"user_id": current_user['user_id']},
        {"$set": {"current_stay": stay.model_dump()}}
    )
    
    return {"message": "Stay created", "stay": stay}

@api_router.put("/user/preferences")
async def update_preferences(preferences: UserPreferences, current_user: dict = Depends(get_current_user)):
    await db.users.update_one(
        {"user_id": current_user['user_id']},
        {"$set": {"preferences": preferences.model_dump()}}
    )
    return {"message": "Preferences updated", "preferences": preferences}

# ==================== SUGGESTION ROUTES ====================

@api_router.post("/suggestion/now", response_model=List[Suggestion])
async def get_now_suggestions(request: SuggestionRequest, current_user: dict = Depends(get_current_user)):
    """Get top 5 suggestions for what to do right now"""
    
    # Get user
    user = await db.users.find_one({"user_id": request.user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get current time info
    try:
        current_time = datetime.fromisoformat(request.timestamp.replace('Z', '+00:00'))
    except:
        current_time = datetime.now(timezone.utc)
    
    current_hour = current_time.hour
    time_of_day = get_time_of_day(current_hour)
    
    # Get nearby places
    places = await db.places.find({
        "city": {"$regex": request.city, "$options": "i"}
    }).to_list(100)
    
    # Get current/upcoming events
    events = await db.events.find({
        "city": {"$regex": request.city, "$options": "i"},
        "start_time": {"$gte": (current_time.isoformat())}
    }).to_list(50)
    
    # Get user feedback history
    feedback_history = await db.feedback.find({"user_id": request.user_id}).to_list(100)
    
    # Score all items
    scored_items = []
    
    for place in places:
        distance = calculate_distance(request.latitude, request.longitude, place['latitude'], place['longitude'])
        if distance > 10:  # Skip places > 10km away
            continue
        
        score = calculate_suggestion_score(
            place,
            request.latitude,
            request.longitude,
            current_hour,
            user.get('preferences', {}),
            feedback_history
        )
        
        travel_time = estimate_travel_time(distance)
        safety_info = is_safe_time_and_area(request.city, request.area, current_hour)
        
        scored_items.append({
            "type": "place",
            "item": place,
            "score": score,
            "distance": distance,
            "travel_time": travel_time,
            "risk_flags": safety_info['risk_flags']
        })
    
    for event in events:
        distance = calculate_distance(request.latitude, request.longitude, event['latitude'], event['longitude'])
        if distance > 10:
            continue
        
        score = calculate_suggestion_score(
            event,
            request.latitude,
            request.longitude,
            current_hour,
            user.get('preferences', {}),
            feedback_history
        )
        
        travel_time = estimate_travel_time(distance)
        safety_info = is_safe_time_and_area(request.city, request.area, current_hour)
        
        scored_items.append({
            "type": "event",
            "item": event,
            "score": score,
            "distance": distance,
            "travel_time": travel_time,
            "risk_flags": safety_info['risk_flags']
        })
    
    # Sort by score
    scored_items.sort(key=lambda x: x['score'], reverse=True)
    
    # Get LLM reasoning for top items
    top_items = scored_items[:5]
    
    if top_items:
        context = {
            "user_id": request.user_id,
            "city": request.city,
            "area": request.area,
            "time_of_day": time_of_day,
            "hour": current_hour,
            "interests": user.get('preferences', {}).get('interests', []),
            "budget": user.get('preferences', {}).get('budget', 'medium')
        }
        
        items_for_llm = []
        for item in top_items:
            items_for_llm.append({
                "name": item['item']['name'],
                "description": item['item']['description'],
                "category": item['item']['category'],
                "distance": f"{item['distance']:.1f}km",
                "score": f"{item['score']:.1f}"
            })
        
        try:
            reasoning = await llm_reasoner.generate_now_suggestion(context, items_for_llm)
        except Exception as e:
            logger.error(f"LLM reasoning failed: {e}")
            reasoning = f"Great choice for {time_of_day}! This is highly rated and nearby."
    else:
        reasoning = "No suggestions available at this time."
    
    # Create suggestion objects
    suggestions = []
    for idx, item in enumerate(top_items):
        item_data = item['item']
        suggestion = Suggestion(
            type=item['type'],
            item_id=item_data.get('place_id') or item_data.get('event_id'),
            name=item_data['name'],
            description=item_data['description'],
            reasoning=reasoning if idx == 0 else f"Highly rated {item_data['category']} nearby",
            score=item['score'],
            travel_time_minutes=item['travel_time'],
            best_for_time=time_of_day,
            risk_flags=item['risk_flags'],
            latitude=item_data['latitude'],
            longitude=item_data['longitude'],
            category=item_data['category']
        )
        suggestions.append(suggestion)
    
    # Log suggestion
    if suggestions:
        await db.suggestions_log.insert_one({
            "user_id": request.user_id,
            "timestamp": current_time.isoformat(),
            "suggestions": [s.model_dump() for s in suggestions]
        })
    
    return suggestions

@api_router.get("/suggestion/day")
async def get_day_plan(user_id: str, date: str, current_user: dict = Depends(get_current_user)):
    """Generate a full day plan"""
    
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user.get('current_stay'):
        raise HTTPException(status_code=400, detail="No active stay found")
    
    stay = user['current_stay']
    
    # Get places and events for the city
    places = await db.places.find({"city": {"$regex": stay['city'], "$options": "i"}}).to_list(100)
    events = await db.events.find({"city": {"$regex": stay['city'], "$options": "i"}}).to_list(50)
    
    # Prepare items for LLM
    available_items = []
    for place in places:
        available_items.append({
            "name": place['name'],
            "category": place['category'],
            "best_time_of_day": place.get('best_time_of_day', []),
            "item_id": place['place_id']
        })
    
    for event in events:
        available_items.append({
            "name": event['name'],
            "category": event['category'],
            "best_time_of_day": [],
            "item_id": event['event_id']
        })
    
    context = {
        "user_id": user_id,
        "city": stay['city'],
        "area": stay['area'],
        "date": date,
        "interests": user.get('preferences', {}).get('interests', []),
        "budget": user.get('preferences', {}).get('budget', 'medium'),
        "pace": user.get('preferences', {}).get('pace', 'moderate')
    }
    
    try:
        plan = await llm_reasoner.generate_day_plan(context, available_items)
        return plan
    except Exception as e:
        logger.error(f"Day plan generation failed: {e}")
        return {"slots": [], "error": str(e)}

# ==================== EVENTS ROUTES ====================

@api_router.get("/events", response_model=List[Event])
async def get_events(city: str, limit: int = 50):
    """Get events for a city"""
    events = await db.events.find({
        "city": {"$regex": city, "$options": "i"}
    }).to_list(limit)
    return events

@api_router.post("/events/ingest")
async def ingest_event(event_data: EventCreate):
    """Admin endpoint to add events"""
    event = Event(**event_data.model_dump())
    await db.events.insert_one(event.model_dump())
    return {"message": "Event created", "event_id": event.event_id}

# ==================== PLACES ROUTES ====================

@api_router.get("/places", response_model=List[Place])
async def get_places(city: str, area: Optional[str] = None, limit: int = 50):
    """Get places for a city/area"""
    query = {"city": {"$regex": city, "$options": "i"}}
    if area:
        query["area"] = {"$regex": area, "$options": "i"}
    
    places = await db.places.find(query).to_list(limit)
    return places

@api_router.post("/places/ingest")
async def ingest_place(place_data: PlaceCreate):
    """Admin endpoint to add places"""
    place = Place(**place_data.model_dump())
    await db.places.insert_one(place.model_dump())
    return {"message": "Place created", "place_id": place.place_id}

# ==================== FEEDBACK & ANALYTICS ROUTES ====================

@api_router.post("/feedback")
async def submit_feedback(feedback: FeedbackCreate, current_user: dict = Depends(get_current_user)):
    """Submit user feedback on suggestions"""
    feedback_dict = feedback.model_dump()
    feedback_dict['timestamp'] = datetime.now(timezone.utc).isoformat()
    
    await db.feedback.insert_one(feedback_dict)
    return {"message": "Feedback recorded"}

@api_router.get("/analytics/popular")
async def get_popular_places(city: str, limit: int = 10):
    """Get most liked/visited places"""
    pipeline = [
        {"$match": {"feedback": {"$in": ["like", "visited"]}}},
        {"$group": {"_id": "$item_id", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": limit}
    ]
    
    popular = await db.feedback.aggregate(pipeline).to_list(limit)
    return popular

# ==================== ROOT ROUTE ====================

@api_router.get("/")
async def root():
    return {"message": "Stay Area Helper API", "status": "running"}

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()