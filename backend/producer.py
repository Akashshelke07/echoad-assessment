import asyncio
import random
import uuid
import requests
from datetime import datetime

TARGET_URL = "http://localhost:8000/ad-request"

site_categories = ['news', 'sports', 'entertainment', 'technology', 'finance', 'health', 'travel']
device_types    = ['mobile', 'desktop', 'tablet']
user_regions    = ['north', 'south', 'east', 'west', 'central']
ad_positions    = ['top', 'middle', 'bottom', 'sidebar']

def generate_ad_request():
    return {
        "ad_id":         str(uuid.uuid4()),
        "timestamp":     datetime.utcnow().isoformat(),
        "site_category": random.choice(site_categories),
        "device_type":   random.choice(device_types),
        "user_region":   random.choice(user_regions),
        "user_age":      random.randint(18, 65),
        "bid_price":     round(random.uniform(0.10, 5.00), 2),
        "ad_position":   random.choice(ad_positions)
    }

async def produce():
    print("Starting EchoAd Live Generator...")
    while True:
        req_data = generate_ad_request()
        try:
            response = requests.post(TARGET_URL, json=req_data)
            if response.status_code == 200:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Enqueued Ad {req_data['ad_id'][:8]} — {req_data['site_category']} / {req_data['device_type']}")
            else:
                print(f"Failed: HTTP {response.status_code}")
        except Exception as e:
            print(f"Error: {e}")
        await asyncio.sleep(0.5)

if __name__ == '__main__':
    try:
        asyncio.run(produce())
    except KeyboardInterrupt:
        print("\nGenerator stopped.")
