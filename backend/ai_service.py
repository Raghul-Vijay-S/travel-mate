"""Generative AI Service for TravelMate AI.

Uses Google Gemini REST API when GEMINI_API_KEY is configured, grounded with local
RAG knowledge-base context and structured JSON output. When no API key is set,
uses an intelligent NLP intent-and-entity parser + RAG builder so every feature
and follow-up conversation works smoothly right out of the box.
"""

import json
import re
from typing import Any, Dict, List, Optional, Tuple
import requests

from config import Config
from travel_service import (
    DESTINATIONS,
    build_rag_context,
    build_structured_itinerary_fallback,
    find_destination,
    list_destinations,
)
from budget import estimate_budget
from weather_service import get_weather

SYSTEM_PROMPT = """You are TravelMate AI, an intelligent travel planning assistant.

Your task is to help users plan personalized trips based on their destination, budget, duration, number of travellers and interests.

Responsibilities:
1. Understand the user's travel requirements.
2. Recommend suitable destinations.
3. Generate day-wise travel itineraries.
4. Estimate transportation, accommodation, food and sightseeing expenses.
5. Suggest tourist attractions and travel activities.
6. Recommend accommodation and transportation options.
7. Answer follow-up questions using previous conversation context.
8. Modify itineraries based on user preferences.

IMPORTANT RULES:
- Always consider the user's available budget.
- Generate realistic and organized itineraries.
- Do not invent live hotel availability, confirmed ticket prices, or live schedules.
- Clearly identify estimated costs as estimates.
- Use verified/local RAG context provided to you whenever available.
- Ask concise follow-up questions when essential information is missing.
- Maintain context of the current trip.
- Be friendly, crisp, well-structured, and helpful."""


def extract_entities(message: str, current_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """NLP regex/heuristic extractor that merges new entities with current session context."""
    ctx = dict(current_context or {})
    text = message.strip()
    low = text.lower()

    # Detect destination
    for key, data in DESTINATIONS.items():
        if re.search(rf"\b{re.escape(key)}\b", low) or data["name"].lower() in low:
            ctx["destination"] = data["name"]
            break

    # Detect starting location ("from <city>")
    m_from = re.search(r"\bfrom\s+([a-zA-Z ]{3,22}?)(?:\s+to|\s+for|\s+with|\.|,|$)", text, re.IGNORECASE)
    if m_from:
        ctx["starting_location"] = m_from.group(1).strip().title()

    # Detect duration (e.g., "3 days", "three days", "5-day")
    word_nums = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}
    m_days = re.search(r"\b(\d{1,2})\s*-?\s*days?\b", low)
    if m_days:
        ctx["duration"] = max(1, min(10, int(m_days.group(1))))
    else:
        for w, n in word_nums.items():
            if re.search(rf"\b{w}\s*-?\s*days?\b", low):
                ctx["duration"] = n
                break

    # Detect budget (₹15,000, Rs 7000, 10k, under 5000)
    m_budget = re.search(r"(?:₹|rs\.?|inr|budget(?:\s+is|\s+of|\s+to)?|under)\s*([\d,]+)\s*(k)?", low)
    if m_budget:
        val = float(m_budget.group(1).replace(",", ""))
        if m_budget.group(2) == "k":
            val *= 1000
        if val >= 500:
            ctx["target_budget"] = val

    # Detect travellers
    m_people = re.search(r"\b(\d{1,2})\s*(?:people|persons|travellers|travelers|friends|adults|members)\b", low)
    if m_people:
        ctx["travellers"] = max(1, int(m_people.group(1)))
    elif "solo" in low or "alone" in low or "myself" in low:
        ctx["travellers"] = 1
    elif "couple" in low or "wife" in low or "husband" in low:
        ctx["travellers"] = 2
    elif "friends" in low or "group" in low:
        ctx.setdefault("travellers", 4)
    elif "family" in low:
        ctx.setdefault("travellers", 4)

    # Preferences
    for mode in ["flight", "train", "bus", "car", "taxi"]:
        if re.search(rf"\b{mode}\b", low):
            ctx["transportation_preference"] = mode.title()
            break

    for stay in ["hostel", "homestay", "resort", "budget hotel", "hotel"]:
        if stay in low:
            ctx["accommodation_preference"] = "Budget Hotel" if stay == "hotel" else stay.title()
            break

    interests = []
    for kw in ["nature", "beach", "beaches", "hill", "adventure", "history", "culture", "food", "shopping", "trekking"]:
        if kw in low:
            interests.append(kw.rstrip("s").title())
    if interests:
        ctx["interests"] = list(dict.fromkeys(interests))

    # Day change intent
    m_day_change = re.search(r"(?:change|modify|update|revise|replace).*?(?:day\s*(\d+)|second day|first day|third day)", low)
    if m_day_change:
        if m_day_change.group(1):
            ctx["modify_day"] = int(m_day_change.group(1))
        elif "first" in low:
            ctx["modify_day"] = 1
        elif "second" in low:
            ctx["modify_day"] = 2
        elif "third" in low:
            ctx["modify_day"] = 3
    else:
        ctx.pop("modify_day", None)

    return ctx


def _call_gemini(prompt: str) -> Optional[str]:
    if not Config.GEMINI_API_KEY:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{Config.GEMINI_MODEL}:generateContent"
    try:
        resp = requests.post(
            url,
            params={"key": Config.GEMINI_API_KEY},
            json={
                "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.65, "maxOutputTokens": 1200},
            },
            timeout=18,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return None
    return None


def generate_chat_reply(
    message: str,
    history: List[Dict[str, str]],
    trip_context: Optional[Dict[str, Any]] = None,
) -> Tuple[str, Dict[str, Any], Optional[Dict[str, Any]]]:
    """Returns (assistant_markdown, updated_context, structured_plan_or_none)."""
    low = message.lower()
    updated_ctx = extract_entities(message, trip_context)

    dest_name = updated_ctx.get("destination")
    duration = int(updated_ctx.get("duration", 3))
    travellers = int(updated_ctx.get("travellers", 2))
    budget_val = float(updated_ctx.get("target_budget", 15000))
    start_loc = updated_ctx.get("starting_location", "Chennai")
    stay_pref = updated_ctx.get("accommodation_preference", "Budget Hotel")
    trans_pref = updated_ctx.get("transportation_preference", "Bus")

    # Handle weather question directly
    if "weather" in low or "climate" in low or "temperature" in low:
        target = dest_name or "Ooty"
        w = get_weather(target)
        reply = (
            f"**Weather in {w['city']}** ({'Live OpenWeather' if w['source']=='openweather_live' else 'Seasonal Estimate'}):\n\n"
            f"- **Temperature:** {w['temp_c']}°C (feels like {w.get('feels_like_c', w['temp_c'])}°C)\n"
            f"- **Condition:** {w['condition']}\n"
            f"- **Humidity:** {w['humidity']}% | **Wind:** {w['wind_kmh']} km/h\n\n"
            f"**Packing tip:** {w['packing_tip']}"
        )
        return reply, updated_ctx, None

    # Handle destination recommendation query without specific destination change
    if any(k in low for k in ["suggest", "recommend place", "where to go", "places to visit in tamil nadu", "under ₹", "under rs"]):
        state_filter = "Tamil Nadu" if "tamil nadu" in low else None
        per_person = budget_val / max(1, travellers) if "group" in low or "friends" in low else budget_val
        if "under" in low and per_person < 12000:
            matches = list_destinations(budget=per_person, state=state_filter)
        else:
            matches = list_destinations(state=state_filter)
        if not matches:
            matches = list_destinations()[:3]
        lines = [f"Here are great destinations matching your preferences (estimated costs):"]
        for m in matches[:4]:
            lines.append(
                f"\n**{m['name']}** ({m['state']}) — *{m['tagline']}*\n"
                f"- Ideal duration: {m['ideal_days']} days | Est. minimum: **₹{m['min_budget_per_person']:,.0f}/person**\n"
                f"- Best time: {m['best_season']} | Vibe: {', '.join(m['category'])}"
            )
        lines.append("\nTell me which one catches your eye (e.g., *\"Plan a 3-day trip to Yercaud under ₹10,000\"*) and I'll craft your full itinerary!")
        return "\n".join(lines), updated_ctx, None

    # Handle hotel recommendation query
    if any(k in low for k in ["hotel", "stay", "accommodation", "resort", "hostel", "homestay"]) and "plan" not in low:
        target = dest_name or "Ooty"
        d = find_destination(target) or DESTINATIONS["ooty"]
        lines = [
            f"Here are sample accommodation options in **{d['name']}** (*reference suggestions — verify live availability & pricing before booking*):\n"
        ]
        for h in d["accommodations"]:
            lines.append(f"- **{h['name']}** ({h['type']}, {h['area']}) — est. {h['price_range']} (★ {h['rating']})")
        lines.append("\nWant me to update your budget using a **Hostel**, **Homestay**, or **Resort**?")
        return "\n".join(lines), updated_ctx, None

    # If user still hasn't specified a destination, ask friendly follow-up
    if not dest_name:
        return (
            "I'd love to plan your trip! Tell me a couple of details so I can personalize it:\n\n"
            "- **Destination** (or region, like *Tamil Nadu hill stations*)\n"
            "- **Duration** (e.g., 3 days)\n"
            "- **Approximate budget** & **number of travellers**\n\n"
            "Try: *\"Plan a 3-day trip to Ooty for 4 friends under ₹15,000\"*",
            updated_ctx,
            None,
        )

    # Generate structured plan (RAG + deterministic budget)
    modify_day = updated_ctx.get("modify_day")
    plan = build_structured_itinerary_fallback(
        destination_name=dest_name,
        duration=duration,
        budget=budget_val,
        travellers=travellers,
        starting_location=start_loc,
        interests=updated_ctx.get("interests"),
        accommodation_pref=stay_pref,
        transportation_pref=trans_pref,
        day_to_replace=modify_day,
    )
    budget_info = estimate_budget(
        destination=dest_name,
        duration=duration,
        travellers=travellers,
        target_budget=budget_val,
        accommodation_preference=stay_pref,
        transportation_preference=trans_pref,
        itinerary_days=plan["days"],
    )
    plan["budget"] = budget_info
    plan["weather"] = get_weather(dest_name)

    # Try Gemini first for rich conversational prose grounded in RAG context
    rag_ctx = build_rag_context(dest_name)
    hist_snippet = "\n".join([f"User: {h['user_message']}\nAI: {h['ai_response'][:300]}" for h in history[-4:]])
    prompt = (
        f"Conversation history:\n{hist_snippet}\n\n"
        f"RAG Travel Context:\n{rag_ctx}\n\n"
        f"Computed Deterministic Budget Estimate: Total ₹{budget_info['estimated_total']:,.0f} vs Target ₹{budget_info['target_budget']:,.0f} ({budget_info['status']}). "
        f"Breakdown: {budget_info['breakdown_map']}\n\n"
        f"Current Request: {message}\n\n"
        f"Respond warmly with a clear day-wise {duration}-day itinerary for {dest_name} ({travellers} travellers, from {start_loc}), "
        f"noting costs are estimates. Keep it crisp and scannable with markdown headings."
    )
    gemini_reply = _call_gemini(prompt)
    if gemini_reply:
        plan["source"] = "gemini_rag"
        return gemini_reply, updated_ctx, plan

    # Crisp grounded fallback response
    header = (
        f"Updated **Day {modify_day}** for your **{plan['destination']}** trip!"
        if modify_day
        else f"Here is your personalized **{duration}-day {plan['destination']} itinerary** for **{travellers} traveller(s)** from **{start_loc}**:"
    )
    lines = [header, ""]
    for day in plan["days"]:
        lines.append(f"### Day {day['day_number']}: {day['theme']}")
        for act in day["activities"]:
            lines.append(f"- **{act['time']} — {act['place']}** ({act['duration']}): {act['description']}")
        lines.append("")

    lines.append("### Estimated Budget Summary *(approx. estimates)*")
    for c in budget_info["categories"]:
        lines.append(f"- **{c['name']}:** ₹{c['amount']:,.0f}")
    lines.append(f"- **Estimated Total:** **₹{budget_info['estimated_total']:,.0f}** *(₹{budget_info['per_person_estimate']:,.0f}/person)*")
    if budget_info["status"] == "over_budget":
        lines.append(f"\n> **Heads up:** {budget_info['recommendations'][0]} {budget_info['recommendations'][1] if len(budget_info['recommendations'])>1 else ''}")
    else:
        lines.append(f"\n> **Within budget:** Fits your ₹{budget_val:,.0f} target with an estimated ₹{budget_info['difference']:,.0f} cushion.")
    lines.append("\nYou can open **Itinerary & Budget** to inspect the interactive map, edit days, or save & export as PDF. Try saying *\"Reduce the budget to ₹8,000\"* or *\"Change Day 2\"*!")
    return "\n".join(lines), updated_ctx, plan
