"""Dedicated Travel Budget Estimator & Validation Module.

Separates deterministic financial math from LLM text generation so estimates
are always internally consistent and transparently labeled as estimates.
"""

import math
from typing import Dict, Any, List
from travel_service import find_destination, DESTINATIONS


def estimate_budget(
    destination: str,
    duration: int = 3,
    travellers: int = 2,
    target_budget: float = 15000,
    accommodation_preference: str = "Budget Hotel",
    transportation_preference: str = "Bus",
    itinerary_days: List[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    duration = max(1, int(duration or 3))
    travellers = max(1, int(travellers or 1))
    nights = max(1, duration - 1) if duration > 1 else 1
    target_budget = max(0.0, float(target_budget or 0))

    d = find_destination(destination) or DESTINATIONS["ooty"]
    stays = d["avg_stay_per_night"]
    stay_key = next(
        (k for k in stays if k.lower() in (accommodation_preference or "").lower()),
        "Budget Hotel",
    )
    nightly_rate = stays.get(stay_key, 1500)
    rooms = math.ceil(travellers / (4 if stay_key == "Hostel" else 2))
    if stay_key == "Hostel":
        accommodation_cost = nightly_rate * travellers * nights
    else:
        accommodation_cost = nightly_rate * rooms * nights

    # Transport round-trip estimate
    route = d.get("travel_from", {}).get("chennai", {"bus_cost": 800, "train_cost": 600, "car_cost": 6000, "flight_cost": 4200})
    t_pref = (transportation_preference or "bus").lower()
    if "flight" in t_pref:
        per_p = route.get("flight_cost", 4200) or 4200
        transport_cost = per_p * 2 * travellers
    elif "car" in t_pref or "taxi" in t_pref:
        transport_cost = route.get("car_cost", 6000) * 2
    elif "train" in t_pref:
        transport_cost = route.get("train_cost", 600) * 2 * travellers
    else:
        transport_cost = route.get("bus_cost", 800) * 2 * travellers

    food_cost = d["avg_daily_food_per_person"] * travellers * duration

    if itinerary_days:
        sightseeing_cost = sum(
            act.get("estimated_cost", 0)
            for day in itinerary_days
            for act in day.get("activities", [])
        )
    else:
        sightseeing_cost = 150 * travellers * duration

    local_transport_cost = 350 * math.ceil(travellers / 3) * duration
    other_cost = round(0.08 * (transport_cost + accommodation_cost + food_cost + sightseeing_cost + local_transport_cost))

    total = round(
        transport_cost
        + accommodation_cost
        + food_cost
        + sightseeing_cost
        + local_transport_cost
        + other_cost
    )

    # Smart scaling hint if over user's target budget
    status = "within_budget"
    difference = round(target_budget - total) if target_budget > 0 else 0
    recommendations: List[str] = []

    if target_budget > 0 and total > target_budget:
        status = "over_budget"
        recommendations.append(
            f"Estimated total (₹{total:,.0f}) exceeds your target budget (₹{target_budget:,.0f}) by ₹{abs(difference):,.0f}."
        )
        if stay_key != "Hostel":
            recommendations.append("Switch from Hotel/Resort to a Hostel or shared Homestay to cut lodging costs by ~35–55%.")
        if "flight" in t_pref or "car" in t_pref:
            recommendations.append("Use overnight train or state express bus instead of flight/private cab.")
        recommendations.append("Enjoy local mess/tiffin eateries instead of resort dining to save ₹200–₹300/person daily.")
        recommendations.append("Group nearby sights per day to minimize auto/taxi transfers.")
    elif target_budget > 0:
        recommendations.append(
            f"Comfortable buffer of ₹{difference:,.0f} left for souvenirs, cafes, or unexpected expenses."
        )
        recommendations.append("Booking transport 2–3 weeks early usually locks in lower fares.")

    categories = [
        {"name": "Transportation", "amount": round(transport_cost), "color": "#0F3D3E"},
        {"name": "Accommodation", "amount": round(accommodation_cost), "color": "#1E6F72"},
        {"name": "Food", "amount": round(food_cost), "color": "#E06D44"},
        {"name": "Sightseeing", "amount": round(sightseeing_cost), "color": "#F0A25E"},
        {"name": "Local Transport", "amount": round(local_transport_cost), "color": "#4F8A8B"},
        {"name": "Other Expenses", "amount": round(other_cost), "color": "#9BB5B4"},
    ]

    # Transport comparison table
    comparisons = [
        {
            "mode": "Bus",
            "estimated_cost": round(route.get("bus_cost", 800) * 2 * travellers),
            "approx_time": route.get("time", "8–10 hrs"),
            "convenience": "Budget-friendly",
        },
        {
            "mode": "Train",
            "estimated_cost": round(route.get("train_cost", 600) * 2 * travellers),
            "approx_time": route.get("time", "8–10 hrs"),
            "convenience": "Comfortable & scenic",
        },
        {
            "mode": "Car / Taxi",
            "estimated_cost": round(route.get("car_cost", 6000) * 2),
            "approx_time": "Flexible",
            "convenience": "Door-to-door for groups",
        },
    ]
    if route.get("flight_cost", 0) > 0:
        comparisons.append(
            {
                "mode": "Flight",
                "estimated_cost": round(route["flight_cost"] * 2 * travellers),
                "approx_time": "1–2.5 hrs",
                "convenience": "Fastest",
            }
        )

    return {
        "currency": "INR",
        "is_estimate": True,
        "disclaimer": "All amounts are approximate estimates — not confirmed live fares or bookings.",
        "target_budget": round(target_budget),
        "estimated_total": total,
        "per_person_estimate": round(total / travellers),
        "difference": difference,
        "status": status,
        "categories": categories,
        "recommendations": recommendations,
        "transport_comparison": comparisons,
        "breakdown_map": {c["name"]: c["amount"] for c in categories},
        "stay_type_used": stay_key,
        "nights": nights,
    }
