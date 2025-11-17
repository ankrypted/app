"""Load testing script using Locust for Stay Area Helper API

Simulates:
- 5k concurrent users
- 100 cities (distributed across Bangalore, Delhi, Mumbai, Jaipur)
- Each user requests 'now suggestions' every 10 minutes for 2 hours

Target KPIs:
- 95th percentile latency < 300ms for cached suggestions
- 95th percentile latency < 1s for uncached LLM calls
- Error rate < 1%

Run:
    pip install locust
    locust -f load_test.py --host=https://stay-area-helper.preview.emergentagent.com
"""

from locust import HttpUser, task, between, constant
import random
import json
from datetime import datetime

# Sample test data
CITIES = [
    {"name": "Bangalore", "areas": ["Indiranagar", "Koramangala", "MG Road"], "lat": 12.9716, "lon": 77.5946},
    {"name": "Delhi", "areas": ["Connaught Place", "Hauz Khas", "Chandni Chowk"], "lat": 28.6139, "lon": 77.2090},
    {"name": "Mumbai", "areas": ["Bandra", "Colaba", "Juhu"], "lat": 19.0760, "lon": 72.8777},
    {"name": "Jaipur", "areas": ["Pink City", "C-Scheme"], "lat": 26.9124, "lon": 75.7873}
]

class StayAreaHelperUser(HttpUser):
    wait_time = constant(600)  # 10 minutes = 600 seconds
    
    def on_start(self):
        """Register/login user"""
        self.user_id = f"loadtest_user_{random.randint(1, 100000)}"
        email = f"{self.user_id}@test.com"
        password = "testpass123"
        
        # Register
        response = self.client.post("/api/auth/register", json={
            "email": email,
            "name": f"Test User {self.user_id}",
            "password": password
        }, catch_response=True)
        
        if response.status_code in [200, 400]:  # 400 if already exists
            # Try login
            response = self.client.post("/api/auth/login", json={
                "email": email,
                "password": password
            })
            
            if response.status_code == 200:
                data = response.json()
                self.token = data['token']
                self.user_id = data['user']['user_id']
                
                # Create stay
                city = random.choice(CITIES)
                area = random.choice(city['areas'])
                
                self.city_data = {
                    "city": city['name'],
                    "area": area,
                    "lat": city['lat'] + random.uniform(-0.1, 0.1),
                    "lon": city['lon'] + random.uniform(-0.1, 0.1)
                }
                
                self.client.post("/api/user/stay", json={
                    "city": self.city_data['city'],
                    "area": self.city_data['area'],
                    "check_in": "2025-02-01",
                    "check_out": "2025-02-07",
                    "latitude": self.city_data['lat'],
                    "longitude": self.city_data['lon']
                }, headers={"Authorization": f"Bearer {self.token}"})
                
                # Set preferences
                interests = random.sample(['Food', 'Culture', 'Nightlife', 'Nature', 'Shopping'], k=3)
                self.client.put("/api/user/preferences", json={
                    "interests": interests,
                    "budget": random.choice(['low', 'medium', 'high']),
                    "pace": random.choice(['relaxed', 'moderate', 'fast']),
                    "dietary": []
                }, headers={"Authorization": f"Bearer {self.token}"})
    
    @task(10)  # Weight 10 - most common action
    def get_now_suggestions(self):
        """Get 'what to do now' suggestions"""
        response = self.client.post("/api/suggestion/now", 
            json={
                "user_id": self.user_id,
                "latitude": self.city_data['lat'],
                "longitude": self.city_data['lon'],
                "city": self.city_data['city'],
                "area": self.city_data['area'],
                "timestamp": datetime.now().isoformat()
            },
            headers={"Authorization": f"Bearer {self.token}"},
            name="/api/suggestion/now",
            catch_response=True
        )
        
        if response.status_code == 200:
            data = response.json()
            if len(data) > 0:
                response.success()
            else:
                response.failure("No suggestions returned")
        else:
            response.failure(f"Status {response.status_code}")
    
    @task(3)  # Weight 3 - less frequent
    def get_day_plan(self):
        """Get day plan"""
        self.client.get(
            f"/api/suggestion/day?user_id={self.user_id}&date=2025-02-05",
            headers={"Authorization": f"Bearer {self.token}"},
            name="/api/suggestion/day"
        )
    
    @task(2)  # Weight 2
    def get_events(self):
        """Get events for city"""
        self.client.get(
            f"/api/events?city={self.city_data['city']}",
            headers={"Authorization": f"Bearer {self.token}"},
            name="/api/events"
        )
    
    @task(1)  # Weight 1 - least frequent
    def submit_feedback(self):
        """Submit feedback on suggestion"""
        self.client.post("/api/feedback",
            json={
                "user_id": self.user_id,
                "suggestion_id": f"test_suggestion_{random.randint(1, 1000)}",
                "item_id": f"test_item_{random.randint(1, 100)}",
                "feedback": random.choice(['like', 'dislike', 'visited']),
                "comment": None
            },
            headers={"Authorization": f"Bearer {self.token}"},
            name="/api/feedback"
        )


if __name__ == "__main__":
    print("""
    Stay Area Helper - Load Test
    ============================
    
    To run:
    1. Install: pip install locust
    2. Execute: locust -f load_test.py --host=<YOUR_API_URL>
    3. Open: http://localhost:8089
    4. Configure:
       - Number of users: 5000
       - Spawn rate: 100 users/second
       - Host: https://stay-area-helper.preview.emergentagent.com
    
    Target metrics:
    - 95th percentile < 300ms (cached)
    - 95th percentile < 1s (LLM calls)
    - Error rate < 1%
    - Throughput: ~500 req/s
    """)