# Stay Area Helper - India Travel Companion MVP

> An intelligent, time-aware travel assistant for Indian cities. Get personalized suggestions for what to do right now, AI-powered daily itineraries, and discover local events and hidden gems.

## 🎯 Overview

**Problem**: Travelers in Indian cities often struggle with "what should I do right now?" - a decision complicated by time of day, weather, traffic, local events, and unfamiliar neighborhoods.

**Solution**: Stay Area Helper provides real-time, context-aware recommendations using:
- Current location & neighborhood
- Time of day & local patterns
- User preferences & past feedback
- Live events & pop-up experiences
- AI reasoning (OpenAI GPT-5) for personalized suggestions

## ✨ Key Features

### 1. **Now Suggestions** - What to do right now
- Top 5 time-aware recommendations
- Proximity-based scoring (travel time estimates)
- Safety flags (late night, traffic, weather)
- LLM-generated reasoning for top pick
- Like/dislike feedback loop

### 2. **Day Planner** - AI-generated itineraries
- Full day schedules with optimal timing
- Accounts for meal breaks, travel time, heat patterns
- Personalized to user interests & pace
- Generated using GPT-5

### 3. **Events Discovery**
- Concerts, festivals, markets, workshops
- Time-filtered (current & upcoming)
- Venue details with directions

### 4. **User Profile & Preferences**
- Interest tags (Food, Culture, Nightlife, etc.)
- Budget levels (Low, Medium, High)
- Travel pace (Relaxed, Moderate, Fast)
- Persistent across sessions

## 🛠️ Tech Stack

### Backend (Python FastAPI)
```
/backend/
  ├── server.py              # Main API with all endpoints
  ├── models/               # Pydantic models
  │   ├── user.py
  │   ├── place.py
  │   ├── event.py
  │   └── suggestion.py
  ├── services/            # Business logic modules
  │   ├── auth_service.py      # JWT authentication
  │   ├── location_service.py  # Distance, travel time, safety
  │   ├── scoring_service.py   # Recommendation scoring
  │   └── llm_reasoner.py      # GPT-5 integration
  └── data/                # Sample data & loader
      ├── places.json          # 17 places across 4 cities
      ├── events.json          # 11 events
      └── sample_data_loader.py
```

**Key Dependencies**:
- FastAPI + Motor (async MongoDB)
- emergentintegrations (OpenAI GPT-5 via Emergent LLM Key)
- scikit-learn (similarity scoring)
- JWT auth with bcrypt

### Frontend (React)
```
/frontend/src/
  ├── App.js                  # Main router & auth wrapper
  ├── components/
  │   ├── Auth.jsx            # Login/Register
  │   ├── Onboarding.jsx      # Stay setup wizard
  │   ├── Navigation.jsx      # Top nav bar
  │   ├── NowSuggestions.jsx  # Main recommendation view
  │   ├── DayPlanner.jsx      # AI itinerary generator
  │   ├── Events.jsx          # Events browser
  │   └── Profile.jsx         # User preferences
  └── App.css                # Custom styles (Space Grotesk + Inter)
```

**Design**: 
- Glassmorphism cards with backdrop blur
- Blue-to-green gradients (avoid dark gradients)
- Space Grotesk (headings) + Inter (body)
- Responsive, mobile-first

### Database (MongoDB)
Collections:
- `users` - User accounts, preferences, current stay
- `places` - POIs with timing, category, tags
- `events` - Time-bound events
- `feedback` - User feedback for personalization
- `suggestions_log` - Audit trail

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+
- MongoDB 4.4+

### Installation

1. **Backend setup**:
```bash
cd /app/backend
pip install -r requirements.txt

# Load sample data (17 places, 11 events)
python data/sample_data_loader.py

# Start server
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

2. **Frontend setup**:
```bash
cd /app/frontend
yarn install
yarn start
```

3. **Environment variables**:

`.env` (backend):
```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=stay_area_helper
EMERGENT_LLM_KEY=sk-emergent-XXXXXXX
JWT_SECRET=your-secret-key
```

`.env` (frontend):
```env
REACT_APP_BACKEND_URL=http://localhost:8001
```

### Sample Cities & Data

**Cities** (with sample neighborhoods):
- **Bangalore**: Indiranagar, Koramangala, MG Road, Whitefield
- **Delhi**: Connaught Place, Hauz Khas, Chandni Chowk
- **Mumbai**: Bandra, Colaba, Juhu
- **Jaipur**: Pink City, C-Scheme

**Sample places** (17 total):
- Veena Stores (Bangalore) - Iconic breakfast spot
- Cubbon Park (Bangalore) - Morning walks
- Paranthe Wali Gali (Delhi) - Street food
- Marine Drive (Mumbai) - Sunset walks
- Hawa Mahal (Jaipur) - Historic monument

**Sample events** (11 total):
- Sunday Soul Sante (Bangalore market)
- Kala Ghoda Arts Festival (Mumbai)
- Jaipur Literature Festival

## 📊 API Endpoints

### Authentication
```
POST /api/auth/register
POST /api/auth/login
GET  /api/auth/me
```

### User & Stay Management
```
POST /api/user/stay
PUT  /api/user/preferences
```

### Suggestions (Core)
```
POST /api/suggestion/now
  Body: { user_id, latitude, longitude, city, area, timestamp }
  Returns: Top 5 suggestions with reasoning, scores, travel time, risk flags

GET /api/suggestion/day?user_id=...&date=YYYY-MM-DD
  Returns: AI-generated day plan with time slots
```

### Places & Events
```
GET  /api/places?city=...&area=...
POST /api/places/ingest
GET  /api/events?city=...
POST /api/events/ingest
```

### Analytics
```
POST /api/feedback
GET  /api/analytics/popular?city=...
```

## 🧠 Recommendation Algorithm

**Scoring function** (0-100 points):
1. **Proximity** (25 pts) - Closer is better, travel time weighted
2. **Time-of-day suitability** (25 pts) - Morning/afternoon/evening/night matching
3. **Preference match** (20 pts) - Tags vs user interests
4. **Budget match** (10 pts) - Low/medium/high alignment
5. **Rating** (10 pts) - Popularity/quality score
6. **Novelty** (10 pts) - Prefer unvisited places

**LLM Integration**:
- Context: user location, time, preferences, top scored items
- Prompt: "Explain why [top item] is perfect right now"
- Model: OpenAI GPT-5 via Emergent LLM Key
- Fallback: Generic reasoning if LLM fails

## 📊 Load Testing

### Test Scenario
```bash
cd /app/tests
pip install locust
locust -f load_test.py --host=https://your-api-url.com
```

**Configuration**:
- **Users**: 5,000 concurrent
- **Spawn rate**: 100 users/second
- **Duration**: 2 hours
- **Behavior**: "Now suggestions" every 10 minutes

**Target KPIs**:
- 95th percentile latency: < 300ms (cached)
- 95th percentile latency: < 1s (LLM calls)
- Error rate: < 1%
- Throughput: ~500 req/s

### Scalability Strategy

**Current MVP** (single instance):
- MongoDB on single node
- No caching layer
- Synchronous LLM calls

**Production recommendations**:
1. **Caching**: Redis for suggestion results (TTL: 10 min)
2. **Database**: MongoDB Atlas with sharding by city
3. **LLM optimization**: 
   - Batch requests
   - Pre-generate reasoning for popular items
   - Fallback to rule-based for high load
4. **Microservices**: Separate suggestion service from auth/CRUD
5. **CDN**: Static assets on Cloudflare
6. **Kubernetes**: HPA based on CPU/request rate

## 📝 Event Ingestion

**Current**: Manual JSON files  
**Roadmap**: Scrapers for:
- BookMyShow API
- Paytm Insider
- Instagram event pages (hashtag monitoring)
- Municipal calendars
- College event boards

**Normalization**:
```python
{
  "event_id": "uuid",
  "name": str,
  "city": str,
  "area": str,  # Mapped to neighborhoods
  "start_time": ISO datetime,
  "end_time": ISO datetime,
  "category": "concert | market | exhibition | ...",
  "tags": List[str],
  "source": "bookmyshow | instagram | ..."
}
```

## 🔐 Security

- JWT tokens with 72-hour expiry
- Bcrypt password hashing
- CORS middleware
- Rate limiting (recommended for production)

## 📊 Monitoring & Observability

**Recommended setup**:

1. **Prometheus metrics**:
   - Request rate, latency, error rate
   - LLM call duration & token usage
   - Database query time
   - Cache hit rate

2. **Grafana dashboards**:
   - API health (requests/sec, p95 latency)
   - User engagement (suggestions viewed, feedback rate)
   - LLM costs (tokens per request)
   - Event ingestion lag

3. **Alerts**:
   - Error rate > 5% for 5 minutes
   - p95 latency > 2s for 10 minutes
   - Database connection failures
   - LLM API errors

## 🛑 Testing

```bash
# Backend unit tests
pytest tests/

# Load testing
locust -f tests/load_test.py

# Frontend (future)
npm run test
```

## 📚 Future Enhancements

1. **Real-time location tracking** (with user consent)
2. **Voice assistant integration** ("What should I do now?")
3. **Group travel mode** (consensus recommendations)
4. **Offline mode** (pre-cached suggestions)
5. **Multi-language support** (Hindi, Tamil, Bengali, etc.)
6. **Social features** (share itineraries, reviews)
7. **Integration with transport** (Uber/Ola ETA)
8. **Weather-aware suggestions** (avoid outdoor during rain)

## 👥 Team & Contribution

Built as an MVP for India-focused travel intelligence.

**License**: MIT

---

**Questions?** Check the code comments or API documentation at `/api/docs` (FastAPI auto-generated).