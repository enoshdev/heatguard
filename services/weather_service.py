from dotenv import load_dotenv
load_dotenv()

import os
import sys
from pathlib import Path
from datetime import datetime
import requests

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from services.heat_calculator import calculate_wbgt, get_danger_level

WEATHER_URL = 'https://api.openweathermap.org/data/2.5/weather'
FORECAST_URL = 'https://api.openweathermap.org/data/2.5/forecast'

def get_current_weather(latitude, longitude):
    api_key = os.getenv('OPENWEATHER_API_KEY')
    if not api_key:
        print("API key not configured")
        return None
    try:
        response = requests.get(WEATHER_URL, params={'lat': latitude, 'lon': longitude, 'appid': api_key, 'units': 'metric'}, timeout=10)
        if response.status_code != 200:
            print(f"Weather API status: {response.status_code}")
            return None
        data = response.json()
        return {'temperature': data['main']['temp'], 'humidity': data['main']['humidity'], 'description': data['weather'][0]['description'], 'city': data.get('name', '')}
    except Exception as e:
        print(f"Weather API error: {e}")
        return None

def get_site_heat_status(site):
    weather = get_current_weather(site.latitude, site.longitude)
    if weather is None:
        return None
    wbgt = calculate_wbgt(weather['temperature'], weather['humidity'])
    level = get_danger_level(wbgt)
    return {'temperature': weather['temperature'], 'humidity': weather['humidity'], 'wbgt_score': wbgt, 'danger_level': level, 'city': weather['city']}

if __name__ == '__main__':
    class FakeSite:
        latitude = 17.3850
        longitude = 78.4867
        alert_threshold = 38.0
    result = get_site_heat_status(FakeSite())
    print(result)
