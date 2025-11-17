import requests
import sys
import json
from datetime import datetime, timedelta

class StayAreaHelperAPITester:
    def __init__(self, base_url="https://stay-area-helper.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.user_data = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
        
        result = {
            "test": name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
        if details:
            print(f"    Details: {details}")

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
        
        if headers:
            test_headers.update(headers)

        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers, timeout=30)

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}, Expected: {expected_status}"
            
            if not success:
                try:
                    error_detail = response.json()
                    details += f", Response: {error_detail}"
                except:
                    details += f", Response: {response.text[:200]}"
            
            self.log_test(name, success, details)
            
            if success:
                try:
                    return True, response.json()
                except:
                    return True, {}
            else:
                return False, {}

        except Exception as e:
            self.log_test(name, False, f"Exception: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API Endpoint", "GET", "", 200)

    def test_user_registration(self):
        """Test user registration"""
        test_email = f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}@example.com"
        test_data = {
            "email": test_email,
            "name": "Test User",
            "password": "TestPass123!"
        }
        
        success, response = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data=test_data
        )
        
        if success and 'token' in response:
            self.token = response['token']
            self.user_data = response['user']
            return True
        return False

    def test_user_login(self):
        """Test user login with existing credentials"""
        if not self.user_data:
            return False
            
        login_data = {
            "email": self.user_data['email'],
            "password": "TestPass123!"
        }
        
        success, response = self.run_test(
            "User Login",
            "POST", 
            "auth/login",
            200,
            data=login_data
        )
        
        if success and 'token' in response:
            self.token = response['token']
            return True
        return False

    def test_get_user_profile(self):
        """Test getting user profile"""
        return self.run_test("Get User Profile", "GET", "auth/me", 200)

    def test_create_stay(self):
        """Test creating a stay"""
        stay_data = {
            "city": "Bangalore",
            "area": "Indiranagar", 
            "check_in": (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d'),
            "check_out": (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d'),
            "latitude": 12.9716,
            "longitude": 77.5946
        }
        
        return self.run_test(
            "Create Stay",
            "POST",
            "user/stay",
            200,
            data=stay_data
        )

    def test_update_preferences(self):
        """Test updating user preferences"""
        preferences_data = {
            "interests": ["Food", "Culture", "Nature"],
            "budget": "medium",
            "pace": "moderate",
            "dietary": []
        }
        
        return self.run_test(
            "Update Preferences",
            "PUT",
            "user/preferences", 
            200,
            data=preferences_data
        )

    def test_get_now_suggestions(self):
        """Test getting now suggestions"""
        if not self.user_data:
            return False
            
        suggestion_data = {
            "user_id": self.user_data['user_id'],
            "latitude": 12.9716,
            "longitude": 77.5946,
            "city": "Bangalore",
            "area": "Indiranagar",
            "timestamp": datetime.now().isoformat()
        }
        
        return self.run_test(
            "Get Now Suggestions",
            "POST",
            "suggestion/now",
            200,
            data=suggestion_data
        )

    def test_get_day_plan(self):
        """Test getting day plan"""
        if not self.user_data:
            return False
            
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        
        return self.run_test(
            "Get Day Plan",
            "GET",
            f"suggestion/day?user_id={self.user_data['user_id']}&date={tomorrow}",
            200
        )

    def test_get_events(self):
        """Test getting events"""
        return self.run_test(
            "Get Events",
            "GET",
            "events?city=Bangalore",
            200
        )

    def test_get_places(self):
        """Test getting places"""
        return self.run_test(
            "Get Places",
            "GET", 
            "places?city=Bangalore&area=Indiranagar",
            200
        )

    def test_submit_feedback(self):
        """Test submitting feedback"""
        if not self.user_data:
            return False
            
        feedback_data = {
            "user_id": self.user_data['user_id'],
            "suggestion_id": "test_suggestion_id",
            "item_id": "test_item_id", 
            "feedback": "like"
        }
        
        return self.run_test(
            "Submit Feedback",
            "POST",
            "feedback",
            200,
            data=feedback_data
        )

    def test_get_popular_places(self):
        """Test getting popular places analytics"""
        return self.run_test(
            "Get Popular Places",
            "GET",
            "analytics/popular?city=Bangalore",
            200
        )

    def run_all_tests(self):
        """Run all API tests in sequence"""
        print("🚀 Starting Stay Area Helper API Tests")
        print("=" * 50)
        
        # Test basic connectivity
        self.test_root_endpoint()
        
        # Test authentication flow
        if self.test_user_registration():
            self.test_get_user_profile()
            
            # Test user data operations
            self.test_create_stay()
            self.test_update_preferences()
            
            # Test suggestion endpoints (these require LLM integration)
            self.test_get_now_suggestions()
            self.test_get_day_plan()
            
            # Test data retrieval endpoints
            self.test_get_events()
            self.test_get_places()
            
            # Test feedback system
            self.test_submit_feedback()
            self.test_get_popular_places()
            
            # Test login with existing user
            self.test_user_login()
        
        # Print summary
        print("\n" + "=" * 50)
        print(f"📊 Test Summary: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return 0
        else:
            print("⚠️  Some tests failed. Check details above.")
            return 1

def main():
    tester = StayAreaHelperAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())