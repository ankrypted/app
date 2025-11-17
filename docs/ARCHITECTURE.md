# Stay Area Helper - Architecture Documentation

## System Overview

```
┌────────────────────┐
│  React Frontend      │
│  (Port 3000)         │
└────────┬───────────┘
         │
         │ HTTPS/JSON
         │
┌────────┴───────────┐
│  FastAPI Backend     │
│  (Port 8001)         │
│                      │
│  ┌───────────────┐│
│  │ Auth Service   ││
│  │ Location Svc   ││
│  │ Scoring Svc    ││
│  │ LLM Reasoner   ││
│  └───────────────┘│
└────────┬───────────┘
         │
    ┌────┼────┐
    │         │
┌───┴───┐ ┌──┴──────────┐
│ MongoDB │ │ OpenAI GPT-5 │
│         │ │ (via Emergent)│
└─────────┘ └─────────────┘
```

## Service Modules

### 1. UserService (Auth + Profile)
**Responsibility**: User authentication, preferences, stay management

**Endpoints**:
- `POST /api/auth/register` - Create account
- `POST /api/auth/login` - JWT token generation
- `GET /api/auth/me` - Get current user
- `POST /api/user/stay` - Set current stay details
- `PUT /api/user/preferences` - Update interests/budget/pace

**Data Models**:
```python
User:
  - user_id: UUID
  - email: EmailStr
  - name: str
  - password_hash: str (bcrypt)
  - preferences: UserPreferences
  - current_stay: Stay | None
  - created_at: datetime

UserPreferences:
  - interests: List[str]  # Food, Culture, etc.
  - budget: str  # low/medium/high
  - pace: str  # relaxed/moderate/fast
  - dietary: List[str]

Stay:
  - city: str
  - area: str  # neighborhood
  - check_in/check_out: date
  - latitude/longitude: float
```

**Security**:
- JWT tokens (HS256)
- 72-hour expiry
- Bearer token in Authorization header

---

### 2. LocationService
**Responsibility**: Geographic calculations, neighborhood mapping, safety checks

**Key Functions**:
```python
calculate_distance(lat1, lon1, lat2, lon2) -> float
  # Haversine formula, returns km

estimate_travel_time(distance_km) -> int
  # Returns minutes, assumes 20 km/h avg speed

get_neighborhood_from_coordinates(lat, lon, city) -> str
  # Maps coords to neighborhood
  # Production: use Google Maps Geocoding API

is_safe_time_and_area(city, area, hour) -> dict
  # Returns risk_flags:
  # - late_night (22:00-05:00)
  # - heavy_traffic (08:00-10:00, 17:00-20:00)
  # - hot_weather (12:00-15:00)
```

**Future**: Integrate real-time traffic APIs (Google Maps, TomTom)

---

### 3. PlacesIndexer (Implicit in DB)
**Responsibility**: Places database, search, tagging

**Data Model**:
```python
Place:
  - place_id: UUID
  - name: str
  - description: str
  - city/area: str
  - category: str  # restaurant, cafe, park, monument, etc.
  - latitude/longitude: float
  - best_time_of_day: List[str]  # morning, afternoon, evening, night
  - typical_duration: int  # minutes
  - price_level: str  # low/medium/high
  - tags: List[str]
  - rating: float (0-5)
  - timings: str  # "10:00-22:00"
  - popular_with: List[str]  # families, solo, couples, groups
```

**Search**: MongoDB text index on name, description, tags

**Vector embeddings** (future):
- Generate with `sentence-transformers`
- Store in `embeddings` field
- Use for semantic similarity ("romantic spots" → finds Hauz Khas Village)

---

### 4. EventIngestionService
**Responsibility**: Scrape, normalize, store events

**Data Model**:
```python
Event:
  - event_id: UUID
  - name: str
  - city/area/venue: str
  - start_time/end_time: datetime
  - category: str  # concert, market, exhibition, workshop, festival
  - tags: List[str]
  - price: str  # "Free", "₹500", etc.
  - source: str  # bookmyshow, instagram, manual
```

**Ingestion Sources** (future):
1. **BookMyShow API**: Events, concerts
2. **Paytm Insider**: Experiences, workshops
3. **Instagram scraping**: 
   - Hashtags: #BangaloreEvents, #DelhiToday
   - Location tags
4. **Municipal calendars**: Heritage walks, public festivals
5. **College event boards**: University activities

**Normalization**:
- Extract datetime from various formats
- Map venue to neighborhood (using LocationService)
- Deduplicate by name+date+venue

---

### 5. LLMReasoner
**Responsibility**: Generate natural language suggestions using GPT-5

**Integration**: `emergentintegrations` library
```python
from emergentintegrations.llm.chat import LlmChat, UserMessage

chat = LlmChat(
    api_key=EMERGENT_LLM_KEY,
    session_id="now_suggestion_<user_id>",
    system_message="You are a local travel expert..."
).with_model("openai", "gpt-5")

response = await chat.send_message(UserMessage(text=prompt))
```

**Prompt Templates**:

1. **now_suggestion**:
```
User is in {area}, {city} at {time_of_day} ({hour}:00).
Interests: {interests}
Budget: {budget}

Top nearby options:
1. {place_name} ({category}) - {description}
   Distance: {distance}, Score: {score}
...

Provide a brief (2-3 sentences) recommendation for #1, 
explaining WHY it's perfect right now.
```

2. **day_plan**:
```
Create a day plan for {city} on {date}.
User interests: {interests}, Budget: {budget}, Pace: {pace}

Available places:
1. {place} - {category} ({best_time})
...

Return JSON:
{
  "slots": [
    {"time": "09:00", "activity": "...", "duration": 60, "item_id": "..."}
  ]
}
```

3. **explain_choice**:
```
Explain why '{place}' is great for someone who likes {interests}.

Details:
- Category: {category}
- Best time: {best_time}
- Description: {description}
```

**Optimization**:
- Cache LLM responses for 10 minutes (Redis)
- Pre-generate reasoning for top 50 places per city
- Fallback to template if LLM fails

---

### 6. SuggestionAPI (Core Logic)
**Responsibility**: Aggregate data, score, rank, call LLM

**Flow for `/api/suggestion/now`**:
```
1. Receive request (user_id, lat, lon, city, area, timestamp)
2. Fetch user preferences from DB
3. Get nearby places (city match, distance < 10km)
4. Get current/upcoming events (city match, time check)
5. Calculate scores for each item:
   - Proximity (25 pts)
   - Time-of-day match (25 pts)
   - Preference match (20 pts)
   - Budget match (10 pts)
   - Rating (10 pts)
   - Novelty (10 pts)
6. Sort by score, take top 5
7. Call LLMReasoner for top item
8. Return suggestions with reasoning
9. Log to suggestions_log collection
```

**Scoring Function** (see `scoring_service.py`):
```python
def calculate_suggestion_score(
    item: Dict,
    user_lat: float,
    user_lon: float,
    current_hour: int,
    user_preferences: Dict,
    feedback_history: List[Dict]
) -> float:
    score = 0.0
    
    # Proximity (0-25)
    distance = calculate_distance(...)
    if distance < 1: score += 25
    elif distance < 3: score += 20
    ...
    
    # Time-of-day (0-25)
    if time_of_day in item['best_time_of_day']:
        score += 25
    
    # Preference match (0-20)
    matches = len(set(user_interests) & set(item['tags']))
    score += min(matches * 5, 20)
    
    # Budget (0-10)
    if user_budget == item['price_level']:
        score += 10
    
    # Rating (0-10)
    score += (item['rating'] / 5.0) * 10
    
    # Novelty (0-10)
    if not visited(item_id, feedback_history):
        score += 10
    
    return min(score, 100.0)
```

---

### 7. AnalyticsService
**Responsibility**: Feedback collection, popularity tracking, personalization loop

**Endpoints**:
- `POST /api/feedback` - User feedback (like/dislike/visited)
- `GET /api/analytics/popular` - Most liked places

**Feedback Loop**:
```
User feedback → Store in DB → Influence future scoring

- Liked items: Boost similar tags in future
- Disliked items: Reduce weight of category
- Visited items: Lower novelty score (but still suggest occasionally)
```

**Cold Start Problem**:
- New users: Use neighborhood defaults + high-rated places
- New cities: Use general interest tags ("food" → restaurants)

**Metrics to Track**:
- Click-through rate on suggestions
- Feedback ratio (like/dislike/ignore)
- Average session duration
- Suggestions per user per day

---

## Data Flow Diagram

### "Now Suggestions" Request
```
User (Frontend)
  │
  │ POST /api/suggestion/now
  │ {user_id, lat, lon, city, area, timestamp}
  │
  ↓
SuggestionAPI
  │
  ├──> MongoDB: Fetch user, places, events
  │
  ├──> LocationService: Calculate distances
  │
  ├──> ScoringService: Score all items
  │
  ├──> Sort by score, take top 5
  │
  ├──> LLMReasoner: Generate reasoning for #1
  │    │
  │    └──> OpenAI GPT-5 (via Emergent key)
  │
  ├──> MongoDB: Log suggestions
  │
  ↓
Return JSON (suggestions + reasoning)
```

---

## Scalability Recommendations

### Phase 1: MVP (Current)
- Single FastAPI instance
- MongoDB single node
- No caching
- Handles: ~100 concurrent users

### Phase 2: Growth (1k-10k users)
```
Load Balancer (nginx)
  │
  ├──> FastAPI instance 1
  ├──> FastAPI instance 2
  └──> FastAPI instance 3
  │
  ├──> Redis (cache LLM responses, user sessions)
  │
  └──> MongoDB Replica Set (3 nodes)
```

**Caching Strategy**:
- Suggestion results: TTL 10 minutes
- User profile: TTL 1 hour
- LLM reasoning: TTL 15 minutes (per place+time combo)

### Phase 3: Scale (10k-100k users)
```
CDN (Cloudflare) → Static assets
  │
  ↓
API Gateway (Kong/AWS)
  │
  ├──> Microservice: Auth (3 instances)
  ├──> Microservice: Suggestions (5 instances)
  ├──> Microservice: Events (2 instances)
  ├──> Microservice: Analytics (2 instances)
  │
  ├──> Redis Cluster (sharded)
  ├──> MongoDB Atlas (sharded by city)
  └──> Kafka (event streaming for feedback)
```

**LLM Optimization**:
- Batch requests (10 at a time)
- Pre-generate reasoning nightly for top places
- Use cheaper model (GPT-4) for non-critical paths

**Database Sharding**:
- Shard key: `city`
- Cities with > 10k users get dedicated shard

---

## Deployment (Kubernetes)

**Helm Chart** (future):
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: stay-helper-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: stay-helper
  template:
    spec:
      containers:
      - name: api
        image: stay-helper:latest
        ports:
        - containerPort: 8001
        env:
        - name: MONGO_URL
          valueFrom:
            secretKeyRef:
              name: db-secrets
              key: mongo-url
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: stay-helper-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: stay-helper-api
  minReplicas: 3
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

---

## Monitoring Setup

**Prometheus Metrics**:
```python
from prometheus_client import Counter, Histogram

suggestion_requests = Counter('suggestion_requests_total', 'Total suggestions requested')
suggestion_latency = Histogram('suggestion_latency_seconds', 'Suggestion API latency')
llm_calls = Counter('llm_calls_total', 'LLM API calls')
llm_tokens = Counter('llm_tokens_total', 'LLM tokens used')
```

**Grafana Dashboard**:
- API health: Request rate, error rate, p95 latency
- User engagement: Active users, suggestions/user
- LLM costs: Calls/day, tokens/request
- Database: Query time, connection pool
- Cache: Hit rate, evictions

**Alerts**:
- Error rate > 5% for 5 min
- p95 latency > 2s for 10 min
- Database connection pool exhausted
- LLM API failures > 10 in 5 min