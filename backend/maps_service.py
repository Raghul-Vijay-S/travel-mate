"""Maps & Location Service with route distance calculations & Google Maps deep links."""

import math
from urllib.parse import quote_plus
from typing import Dict, Any, List
from travel_service import find_destination, DESTINATIONS


def _haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 1)


def get_map_data(destination: str, places: List[Dict[str, Any]] = None) -> Dict[str, Any]:
    d = find_destination(destination)
    center = d["coordinates"] if d else {"lat": 11.4102, "lng": 76.6950}
    markers = []
    source_list = places if places else (d["attractions"] if d else [])

    for idx, p in enumerate(source_list):
        lat = p.get("lat")
        lng = p.get("lng")
        if lat is None or lng is None:
            continue
        name = p.get("name") or p.get("place") or f"Stop {idx + 1}"
        markers.append(
            {
                "order": idx + 1,
                "name": name,
                "area": p.get("area", destination),
                "type": p.get("type", "Attraction"),
                "lat": lat,
                "lng": lng,
                "maps_url": f"https://www.google.com/maps/search/?api=1&query={quote_plus(name + ' ' + destination)}",
            }
        )

    total_distance_km = 0.0
    legs = []
    for i in range(len(markers) - 1):
        a, b = markers[i], markers[i + 1]
        dist = _haversine_km(a["lat"], a["lng"], b["lat"], b["lng"])
        total_distance_km += dist
        legs.append({"from": a["name"], "to": b["name"], "approx_km": dist})

    directions_url = (
        f"https://www.google.com/maps/dir/?api=1&destination={quote_plus(destination)}"
    )
    if len(markers) >= 2:
        origin = f"{markers[0]['lat']},{markers[0]['lng']}"
        dest = f"{markers[-1]['lat']},{markers[-1]['lng']}"
        directions_url = f"https://www.google.com/maps/dir/?api=1&origin={origin}&destination={dest}&travelmode=driving"

    bbox_pad = 0.08
    osm_embed = (
        f"https://www.openstreetmap.org/export/embed.html"
        f"?bbox={center['lng']-bbox_pad:.4f},{center['lat']-bbox_pad:.4f},"
        f"{center['lng']+bbox_pad:.4f},{center['lat']+bbox_pad:.4f}"
        f"&layer=mapnik&marker={center['lat']:.4f},{center['lng']:.4f}"
    )

    return {
        "destination": d["name"] if d else destination.title(),
        "center": center,
        "markers": markers,
        "route_legs": legs,
        "total_route_km": round(total_distance_km, 1),
        "google_maps_directions_url": directions_url,
        "google_maps_search_url": f"https://www.google.com/maps/search/?api=1&query={quote_plus('tourist attractions in ' + destination)}",
        "osm_embed_url": osm_embed,
    }
