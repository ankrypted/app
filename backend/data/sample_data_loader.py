import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from pathlib import Path
import json

ROOT_DIR = Path(__file__).parent.parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

async def load_sample_data():
    print("Loading sample data...")
    
    # Clear existing data
    await db.places.delete_many({})
    await db.events.delete_many({})
    
    # Load places
    places_file = Path(__file__).parent / 'places.json'
    with open(places_file, 'r', encoding='utf-8') as f:
        places = json.load(f)
        if places:
            await db.places.insert_many(places)
            print(f"Loaded {len(places)} places")
    
    # Load events
    events_file = Path(__file__).parent / 'events.json'
    with open(events_file, 'r', encoding='utf-8') as f:
        events = json.load(f)
        if events:
            await db.events.insert_many(events)
            print(f"Loaded {len(events)} events")
    
    print("Sample data loaded successfully!")
    client.close()

if __name__ == "__main__":
    asyncio.run(load_sample_data())