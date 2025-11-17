# Stay Area Helper - API Examples

## Base URL
```
https://stay-area-helper.preview.emergentagent.com/api
```

## Authentication Flow

### 1. Register
```bash
curl -X POST https://stay-area-helper.preview.emergentagent.com/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "traveler@example.com",
    "name": "John Doe",
    "password": "securepass123"
  }'
```

**Response**:
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "user_id": "uuid-here",
    "email": "traveler@example.com",
    "name": "John Doe",
    "preferences": {
      "interests": [],
      "budget": "medium",
      "pace": "moderate",
      "dietary": []
    },
    "current_stay": null
  }
}
```

### 2. Login
```bash
curl -X POST https://stay-area-helper.preview.emergentagent.com/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "traveler@example.com",
    "password": "securepass123"
  }'
```

### 3. Get Current User
```bash
curl https://stay-area-helper.preview.emergentagent.com/api/auth/me \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

---

## Setup Stay

```bash
curl -X POST https://stay-area-helper.preview.emergentagent.com/api/user/stay \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "city": "Bangalore",
    "area": "Indiranagar",
    "check_in": "2025-02-01",
    "check_out": "2025-02-07",
    "latitude": 12.9716,
    "longitude": 77.6412
  }'
```

**Response**:
```json
{
  "message": "Stay created",
  "stay": {
    "stay_id": "uuid",
    "city": "Bangalore",
    "area": "Indiranagar",
    "check_in": "2025-02-01",
    "check_out": "2025-02-07",
    "latitude": 12.9716,
    "longitude": 77.6412
  }
}
```

---

## Update Preferences

```bash
curl -X PUT https://stay-area-helper.preview.emergentagent.com/api/user/preferences \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "interests": ["Food", "Culture", "Nightlife"],
    "budget": "medium",
    "pace": "moderate",
    "dietary": ["vegetarian"]
  }'
```

---

## Get "Now" Suggestions

```bash
curl -X POST https://stay-area-helper.preview.emergentagent.com/api/suggestion/now \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "your-user-id",
    "latitude": 12.9716,
    "longitude": 77.6412,
    "city": "Bangalore",
    "area": "Indiranagar",
    "timestamp": "2025-02-01T14:30:00Z"
  }'
```

**Response**:
```json
[
  {
    "suggestion_id": "uuid",
    "type": "place",
    "item_id": "p_blr_003",
    "name": "Toit Brewpub",
    "description": "Craft brewery with rooftop seating, excellent pizzas and house-brewed beers.",
    "reasoning": "Perfect for your afternoon! Toit is buzzing with the lunch crowd right now, and their craft beers pair wonderfully with wood-fired pizzas. Just a 5-minute walk from your location, it's an ideal spot to relax and soak in Indiranagar's vibrant vibe.",
    "score": 87.5,
    "travel_time_minutes": 5,
    "best_for_time": "afternoon",
    "risk_flags": [],
    "latitude": 12.9716,
    "longitude": 77.6412,
    "category": "restaurant"
  },
  {
    "suggestion_id": "uuid2",
    "type": "place",
    "item_id": "p_blr_005",
    "name": "Church Street Social",
    "description": "Trendy all-day cafe with eclectic decor, board games, and fusion menu.",
    "reasoning": "Highly rated restaurant nearby",
    "score": 78.2,
    "travel_time_minutes": 15,
    "best_for_time": "afternoon",
    "risk_flags": ["heavy_traffic"],
    "latitude": 12.9759,
    "longitude": 77.6061,
    "category": "cafe"
  }
]
```

---

## Get Day Plan

```bash
curl "https://stay-area-helper.preview.emergentagent.com/api/suggestion/day?user_id=YOUR_USER_ID&date=2025-02-05" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response**:
```json
{
  "slots": [
    {
      "time": "09:00",
      "activity": "Breakfast at Veena Stores",
      "duration": 45,
      "item_id": "p_blr_001",
      "description": "Start your day with iconic masala dosas and filter coffee"
    },
    {
      "time": "10:30",
      "activity": "Morning walk at Cubbon Park",
      "duration": 90,
      "item_id": "p_blr_002",
      "description": "Peaceful stroll through 300 acres of greenery"
    },
    {
      "time": "13:00",
      "activity": "Lunch at Church Street Social",
      "duration": 90,
      "item_id": "p_blr_005"
    },
    {
      "time": "15:30",
      "activity": "Explore Lalbagh Botanical Garden",
      "duration": 120,
      "item_id": "p_blr_004"
    },
    {
      "time": "19:00",
      "activity": "Dinner and drinks at Toit Brewpub",
      "duration": 120,
      "item_id": "p_blr_003"
    }
  ]
}
```

---

## Get Events

```bash
curl "https://stay-area-helper.preview.emergentagent.com/api/events?city=Bangalore&limit=10" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response**:
```json
[
  {
    "event_id": "e_blr_001",
    "name": "Sunday Soul Sante",
    "description": "Weekly Sunday brunch market with live music, artisan food stalls, and organic produce.",
    "city": "Bangalore",
    "area": "Indiranagar",
    "venue": "Soul Sante Wellness Center",
    "latitude": 12.9716,
    "longitude": 77.6412,
    "start_time": "2025-02-02T09:00:00Z",
    "end_time": "2025-02-02T15:00:00Z",
    "category": "market",
    "tags": ["food", "organic", "music", "family"],
    "price": "Free entry",
    "source": "manual"
  }
]
```

---

## Submit Feedback

```bash
curl -X POST https://stay-area-helper.preview.emergentagent.com/api/feedback \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "your-user-id",
    "suggestion_id": "suggestion-uuid",
    "item_id": "p_blr_003",
    "feedback": "like",
    "comment": "Great recommendation! Had an amazing time."
  }'
```

**Feedback types**:
- `"like"` - User liked the suggestion
- `"dislike"` - User didn't like it
- `"visited"` - User actually went there

---

## Get Popular Places

```bash
curl "https://stay-area-helper.preview.emergentagent.com/api/analytics/popular?city=Bangalore&limit=10" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response**:
```json
[
  {
    "_id": "p_blr_003",
    "count": 47
  },
  {
    "_id": "p_blr_002",
    "count": 38
  }
]
```

---

## Complete User Journey Example

```bash
#!/bin/bash
API="https://stay-area-helper.preview.emergentagent.com/api"

# 1. Register
TOKEN=$(curl -s -X POST "$API/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","name":"Test User","password":"pass123"}' \
  | python3 -c "import sys,json;print(json.load(sys.stdin)['token'])")

echo "Token: $TOKEN"

# 2. Get user ID
USER_ID=$(curl -s "$API/auth/me" \
  -H "Authorization: Bearer $TOKEN" \
  | python3 -c "import sys,json;print(json.load(sys.stdin)['user_id'])")

echo "User ID: $USER_ID"

# 3. Create stay
curl -s -X POST "$API/user/stay" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"city":"Bangalore","area":"Indiranagar","check_in":"2025-02-01","check_out":"2025-02-07","latitude":12.9716,"longitude":77.6412}'

# 4. Set preferences
curl -s -X PUT "$API/user/preferences" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"interests":["Food","Culture"],"budget":"medium","pace":"moderate","dietary":[]}'

# 5. Get suggestions
curl -s -X POST "$API/suggestion/now" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"user_id\":\"$USER_ID\",\"latitude\":12.9716,\"longitude\":77.6412,\"city\":\"Bangalore\",\"area\":\"Indiranagar\",\"timestamp\":\"$(date -u +%Y-%m-%dT%H:%M:%SZ)\"}" \
  | python3 -m json.tool
```