"""Weather Service with OpenWeather API, free live Open-Meteo API, and seasonal fallback."""

import requests
from typing import Dict, Any
from config import Config
from travel_service import find_destination

WMO_CODES = {
    0: "Clear Sky",
    1: "Mainly Clear",
    2: "Partly Cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Rime Fog",
    51: "Light Drizzle",
    53: "Drizzle",
    55: "Heavy Drizzle",
    61: "Light Rain",
    63: "Moderate Rain",
    65: "Heavy Rain",
    71: "Light Snow",
    73: "Snow",
    75: "Heavy Snow",
    80: "Rain Showers",
    81: "Moderate Showers",
    82: "Heavy Showers",
    95: "Thunderstorm",
}


def get_weather(city: str) -> Dict[str, Any]:
    city_clean = (city or "Ooty").strip()

    # 1. OpenWeather (if key configured)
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

    # 2. Free live Open-Meteo API (works worldwide, no API key required)
    try:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city_clean, "count": 1, "language": "en", "format": "json"},
            timeout=5,
        )
        if geo.status_code == 200:
            results = geo.json().get("results") or []
            if results:
                loc = results[0]
                lat, lon = loc["latitude"], loc["longitude"]
                wx = requests.get(
                    "https://api.open-meteo.com/v1/forecast",
                    params={
                        "latitude": lat,
                        "longitude": lon,
                        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
                    },
                    timeout=5,
                )
                if wx.status_code == 200:
                    cur = wx.json().get("current", {})
                    temp = round(cur.get("temperature_2m", 24))
                    cond = WMO_CODES.get(cur.get("weather_code", 0), "Partly Cloudy")
                    display_name = loc.get("name", city_clean)
                    if loc.get("country"):
                        display_name = f"{display_name}, {loc['country']}"
                    return {
                        "city": display_name,
                        "temp_c": temp,
                        "feels_like_c": round(cur.get("apparent_temperature", temp)),
                        "condition": cond,
                        "humidity": round(cur.get("relative_humidity_2m", 60)),
                        "wind_kmh": round(cur.get("wind_speed_10m", 10)),
                        "source": "openmeteo_live",
                        "packing_tip": _packing_tip(temp, cond),
                    }
    except Exception:
        pass

    # 3. Local seasonal fallback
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
            "note": "Seasonal sample data — live weather lookup was unavailable.",
            "packing_tip": _packing_tip(w["temp_c"], w["condition"]),
        }

    return {
        "city": city_clean.title(),
        "temp_c": 24,
        "feels_like_c": 24,
        "condition": "Unavailable (Offline)",
        "humidity": 60,
        "wind_kmh": 10,
        "source": "seasonal_estimate",
        "note": "Live weather lookup unavailable right now.",
        "packing_tip": "Check a local forecast before departure and pack comfortable layers.",
    }


def _packing_tip(temp_c: int, condition: str) -> str:
    low_cond = condition.lower()
    tips = []
    if temp_c <= 8:
        tips.append("Pack heavy winter wear, thermal layers, gloves, and warm boots.")
    elif temp_c <= 18:
        tips.append("Pack warm layers or a light jacket for cool mornings and evenings.")
    elif temp_c >= 29:
        tips.append("Carry breathable cotton clothes, sunscreen, and sunglasses.")
    else:
        tips.append("Comfortable casual wear with one light evening layer works great.")
    if any(k in low_cond for k in ["rain", "drizzle", "shower", "storm"]):
        tips.append("Bring an umbrella or waterproof poncho.")
    if "snow" in low_cond:
        tips.append("Carry waterproof snow boots and a warm beanie.")
    return " ".join(tips)
