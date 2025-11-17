from typing import List, Dict
import math

# Haversine formula for distance calculation
def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance in kilometers between two coordinates"""
    R = 6371  # Earth's radius in km
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c

def estimate_travel_time(distance_km: float) -> int:
    """Estimate travel time in minutes based on distance"""
    # Assuming average speed of 20 km/h in Indian cities (accounting for traffic)
    if distance_km < 1:
        return 5
    elif distance_km < 3:
        return 15
    elif distance_km < 5:
        return 20
    elif distance_km < 10:
        return 30
    else:
        return 45

def get_neighborhood_from_coordinates(lat: float, lon: float, city: str) -> str:
    """Simple neighborhood detection - in production would use reverse geocoding"""
    # This is simplified - in production use Google Maps API or similar
    neighborhoods = {
        "bangalore": [
            {"name": "Indiranagar", "lat": 12.9716, "lon": 77.6412},
            {"name": "Koramangala", "lat": 12.9352, "lon": 77.6245},
            {"name": "Whitefield", "lat": 12.9698, "lon": 77.7499},
            {"name": "MG Road", "lat": 12.9759, "lon": 77.6061},
        ],
        "delhi": [
            {"name": "Connaught Place", "lat": 28.6315, "lon": 77.2167},
            {"name": "Hauz Khas", "lat": 28.5494, "lon": 77.1926},
            {"name": "Chandni Chowk", "lat": 28.6506, "lon": 77.2303},
        ],
        "mumbai": [
            {"name": "Bandra", "lat": 19.0596, "lon": 72.8295},
            {"name": "Colaba", "lat": 18.9067, "lon": 72.8147},
            {"name": "Andheri", "lat": 19.1136, "lon": 72.8697},
        ],
        "jaipur": [
            {"name": "Pink City", "lat": 26.9124, "lon": 75.7873},
            {"name": "C-Scheme", "lat": 26.9065, "lon": 75.8022},
        ]
    }
    
    city_lower = city.lower()
    if city_lower not in neighborhoods:
        return "Unknown"
    
    min_dist = float('inf')
    closest = "Unknown"
    
    for area in neighborhoods[city_lower]:
        dist = calculate_distance(lat, lon, area["lat"], area["lon"])
        if dist < min_dist:
            min_dist = dist
            closest = area["name"]
    
    return closest

def is_safe_time_and_area(city: str, area: str, hour: int) -> Dict:
    """Check safety based on time and area - simplified logic"""
    risk_flags = []
    
    # Late night safety (10 PM - 5 AM)
    if hour >= 22 or hour < 5:
        risk_flags.append("late_night")
    
    # Peak traffic hours in Indian cities
    if hour in [8, 9, 10, 17, 18, 19, 20]:
        risk_flags.append("heavy_traffic")
    
    # Noon heat warning (12 PM - 3 PM in summer months)
    if hour in [12, 13, 14, 15]:
        risk_flags.append("hot_weather")
    
    return {
        "is_safe": len(risk_flags) == 0,
        "risk_flags": risk_flags
    }