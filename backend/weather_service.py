"""Weather Service with OpenWeather API integration and seasonal fallback."""

import requests
from typing import Dict, Any
from config import Config
from travel_service import find_destination


def get_weather(city: str) -> Dict[str, Any]:
    city_clean = (city or "Ooty").strip()
    if Config.OPENWEATHER_API_KEY:
        try:
            resp = requests.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={"q": city_clean, "appid": Config.OPENWEATHER_API_KEY, "units": "metric"},
                timeout=6,
            )
            if resp.status_code == 200:
                data = resp.json()
                temp = round(data["main"]["temp"])
                cond = data["weather"][0]["description"].title()
                return {
                    "city": data.get("name", city_clean),
                    "temp_c": temp,
                    "feels_like_c": round(data["main"].get("feels_like", temp)),
                    "condition": cond,
                    "humidity": data["main"]["humidity"],
                    "wind_kmh": round(data.get("wind", {}).get("speed", 0) * 3.6),
                    "source": "openweather_live",
                    "packing_tip": _packing_tip(temp, cond),
                }
        except Exception:
            pass

    d = find_destination(city_clean)
    if d:
        w = d["typical_weather"]
        return {
            "city": d["name"],
            "temp_c": w["temp_c"],
            "feels_like_c": w["temp_c"] - 1,
            "condition": w["condition"],
            "humidity": w["humidity"],
            "wind_kmh": w["wind_kmh"],
            "source": "seasonal_estimate",
            "note": "Seasonal sample data — add OPENWEATHER_API_KEY in .env for live weather.",
            "packing_tip": _packing_tip(w["temp_c"], w["condition"]),
        }

    return {
        "city": city_clean.title(),
        "temp_c": 26,
        "feels_like_c": 27,
        "condition": "Pleasant (Estimated)",
        "humidity": 60,
        "wind_kmh": 12,
        "source": "seasonal_estimate",
        "note": "Add OPENWEATHER_API_KEY in .env for live forecasts.",
        "packing_tip": "Pack light layers, comfortable walking shoes, and a reusable water bottle.",
    }


def _packing_tip(temp_c: int, condition: str) -> str:
    low_cond = condition.lower()
    tips = []
    if temp_c <= 18:
        tips.append("Pack warm layers or a light jacket for cool mornings and evenings.")
    elif temp_c >= 29:
        tips.append("Carry breathable cotton clothes, sunscreen, and sunglasses.")
    else:
        tips.append("Comfortable casual wear with one light evening layer works great.")
    if "rain" in low_cond or "drizzle" in low_cond or "storm" in low_cond:
        tips.append("Bring an umbrella or waterproof poncho.")
    return " ".join(tips)
