"""Generative AI Service for TravelMate AI.

Priority 1: Live Google Gemini multi-turn conversation (handles ANY destination
worldwide, recommendations, budgets, hotels, weather, and follow-up edits).
Priority 2: Free live web fallback (Wikipedia REST API + Open-Meteo weather) so
asking about Japan, Paris, Bali, Tokyo, etc. returns real destination information
even before a GEMINI_API_KEY is configured — never hardcoded Tamil Nadu defaults.
"""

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

SYSTEM_PROMPT = """You are TravelMate AI, an intelligent, real-time global travel planning assistant — similar to Gemini, specialized in travel.

Your capabilities:
1. Recommend destinations anywhere in the world (countries, cities, hill stations, beaches, hidden gems) tailored to the user's request.
2. Generate realistic, well-structured day-wise travel itineraries for ANY destination worldwide.
3. Estimate transportation, accommodation, food, and sightseeing expenses in the appropriate currency (default INR ₹ for Indian users unless another currency makes sense).
4. Suggest hotels/stays, local food, cultural etiquette, best seasons, and transport options.
5. Answer follow-up questions seamlessly using conversation history (e.g., "reduce budget", "change Day 2", "add nightlife").

Rules:
- ALWAYS directly answer the exact place, country, or question the user asked about. Never substitute a different destination.
- Clearly mark estimated costs and sample hotel names as estimates — never claim live room availability or confirmed ticket prices.
- Use any provided live weather or local RAG context naturally.
- Use crisp, readable markdown (bold titles, bullet points, ### Day headings).
- Ask concise follow-up questions only when genuinely needed."""

STOP_WORDS = {
    "a", "an", "the", "me", "my", "to", "in", "for", "of", "on", "at", "from",
    "with", "about", "place", "places", "trip", "travel", "visit", "plan",
    "suggest", "recommend", "best", "good", "top", "nice", "cheap", "budget",
    "under", "days", "day", "week", "hotels", "hotel", "stay", "weather",
    "temperature", "climate", "itinerary", "friends", "family", "solo",
    "couple", "some", "any", "somewhere", "near", "around", "this", "that",
    "it", "is", "are", "what", "where", "which", "how", "can", "you", "i",
    "want", "go", "going", "need", "please", "tell", "give", "show", "create",
    "reduce", "change", "modify", "update", "replace", "revise", "second",
    "first", "third", "food", "eat", "things", "do", "see", "tourist",
    "attractions", "destinations", "destination", "vacation", "holiday",
}


def _extract_place_phrase(text: str) -> Optional[str]:
    """Extracts any freeform global destination name (e.g. 'Japan', 'Paris', 'New York')."""
    patterns = [
        r"\b(?:trip|travel|visit|plan|going|go|fly|head)\s+(?:to|in|for|around)\s+([a-zA-Z][a-zA-Z\s\-]{1,35}?)(?:\s+(?:for|with|from|under|in\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)|budget|on|this|next)|[.,?!]|$)",
        r"\b(?:places?|attractions?|things\s+to\s+do|hotels?|stays?|resorts?|hostels?|weather|climate|temperature|food)\s+(?:in|at|for|around|near)\s+([a-zA-Z][a-zA-Z\s\-]{1,35}?)(?:\s+(?:for|with|from|under|budget|this|next)|[.,?!]|$)",
        r"\b(?:about|explore|discover)\s+([a-zA-Z][a-zA-Z\s\-]{1,35}?)(?:\s+(?:for|with|under)|[.,?!]|$)",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            candidate = m.group(1).strip(" .?!,-")
            words = [w for w in candidate.split() if w.lower() not in {"a", "the", "my", "some", "any", "nice", "good", "best"}]
            cleaned = " ".join(words).strip()
            if cleaned and cleaned.lower() not in STOP_WORDS and len(cleaned) >= 2:
                return cleaned.title()
    return None


def extract_entities(message: str, current_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """NLP entity extractor that recognizes BOTH local catalog places and any global destination."""
    ctx = dict(current_context or {})
    text = message.strip()
    low = text.lower()

    # 1. Check local catalog first
    matched_local = None
    for key, data in DESTINATIONS.items():
        if re.search(rf"\b{re.escape(key)}\b", low) or data["name"].lower() in low:
            matched_local = data["name"]
            break

    if matched_local:
        ctx["destination"] = matched_local
    else:
        # 2. Detect ANY international/global destination phrase (Japan, Paris, Bali, etc.)
        global_place = _extract_place_phrase(text)
        if global_place:
            ctx["destination"] = global_place

    # Detect starting location ("from <city>")
    m_from = re.search(r"\bfrom\s+([a-zA-Z ]{3,22}?)(?:\s+to|\s+for|\s+with|\.|,|$)", text, re.IGNORECASE)
    if m_from:
        ctx["starting_location"] = m_from.group(1).strip().title()

    # Detect duration
    word_nums = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}
    m_days = re.search(r"\b(\d{1,2})\s*-?\s*days?\b", low)
    if m_days:
        ctx["duration"] = max(1, min(14, int(m_days.group(1))))
    else:
        for w, n in word_nums.items():
            if re.search(rf"\b{w}\s*-?\s*days?\b", low):
                ctx["duration"] = n
                break

    # Detect budget
    m_budget = re.search(r"(?:₹|rs\.?|inr|\$|usd|budget(?:\s+is|\s+of|\s+to)?|under)\s*([\d,]+)\s*(k)?", low)
    if m_budget:
        val = float(m_budget.group(1).replace(",", ""))
        if m_budget.group(2) == "k":
            val *= 1000
        if val >= 50:
            ctx["target_budget"] = val

    # Detect travellers
    m_people = re.search(r"\b(\d{1,2})\s*(?:people|persons|travellers|travelers|friends|adults|members)\b", low)
    if m_people:
        ctx["travellers"] = max(1, int(m_people.group(1)))
    elif "solo" in low or "alone" in low or "myself" in low:
        ctx["travellers"] = 1
    elif "couple" in low or "wife" in low or "husband" in low:
        ctx["travellers"] = 2
    elif "friends" in low or "group" in low or "family" in low:
        ctx.setdefault("travellers", 4)

    for mode in ["flight", "train", "bus", "car", "taxi"]:
        if re.search(rf"\b{mode}\b", low):
            ctx["transportation_preference"] = mode.title()
            break

    for stay in ["hostel", "homestay", "resort", "budget hotel", "hotel"]:
        if stay in low:
            ctx["accommodation_preference"] = "Budget Hotel" if stay == "hotel" else stay.title()
            break

    interests = []
    for kw in ["nature", "beach", "beaches", "hill", "adventure", "history", "culture", "food", "shopping", "trekking", "anime", "temple", "nightlife"]:
        if kw in low:
            interests.append(kw.rstrip("s").title())
    if interests:
        ctx["interests"] = list(dict.fromkeys(interests))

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


def _call_gemini(
    message: str,
    history: List[Dict[str, str]],
    extra_context: str = "",
) -> Tuple[Optional[str], Optional[str]]:
    """Calls Gemini REST API with full multi-turn history and automatic model fallback."""
    if not Config.GEMINI_API_KEY:
        return None, "missing_key"

    contents = []
    for h in history[-10:]:
        if h.get("user_message"):
            contents.append({"role": "user", "parts": [{"text": h["user_message"]}]})
        if h.get("ai_response"):
            contents.append({"role": "model", "parts": [{"text": h["ai_response"][:1800]}]})

    user_prompt = message if not extra_context else f"{message}\n\n[Live Reference Context]\n{extra_context}"
    contents.append({"role": "user", "parts": [{"text": user_prompt}]})

    models_to_try = list(dict.fromkeys([Config.GEMINI_MODEL, "gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]))
    last_error = None

    for model in models_to_try:
        if not model:
            continue
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            resp = requests.post(
                url,
                params={"key": Config.GEMINI_API_KEY},
                json={
                    "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                    "contents": contents,
                    "generationConfig": {"temperature": 0.7, "maxOutputTokens": 1500},
                },
                timeout=22,
            )
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get("candidates") or []
                if candidates:
                    text = candidates[0]["content"]["parts"][0]["text"]
                    return text, None
            else:
                try:
                    err_msg = resp.json().get("error", {}).get("message", resp.text[:200])
                except Exception:
                    err_msg = resp.text[:200]
                last_error = f"{model} ({resp.status_code}): {err_msg}"
                if resp.status_code in (400, 403):
                    # Likely invalid API key — stop retrying
                    break
        except Exception as exc:
            last_error = f"{model}: {exc}"

    return None, last_error or "Unknown Gemini API error"


def _fetch_live_destination_info(query: str) -> Dict[str, Any]:
    """Fetches real-time factual travel info from Wikipedia REST API (free, no key needed)."""
    headers = {"User-Agent": "TravelMateAI/1.0 (Educational Travel Planner)"}
    result = {"summary": None, "title": query.title(), "related": [], "url": None}

    try:
        # Summary of the destination itself
        slug = requests.utils.quote(query.replace(" ", "_"))
        s_resp = requests.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}",
            headers=headers,
            timeout=6,
        )
        if s_resp.status_code == 200:
            s_data = s_resp.json()
            if s_data.get("type") != "disambiguation" and s_data.get("extract"):
                result["title"] = s_data.get("title", result["title"])
                result["summary"] = s_data.get("extract")
                result["url"] = s_data.get("content_urls", {}).get("desktop", {}).get("page")

        # Search for real tourist attractions/places in that destination
        sr = requests.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "list": "search",
                "srsearch": f"best tourist attractions places to visit in {query}",
                "format": "json",
                "srlimit": 5,
            },
            headers=headers,
            timeout=6,
        )
        if sr.status_code == 200:
            hits = sr.json().get("query", {}).get("search", [])
            for h in hits:
                title = h.get("title", "")
                snippet = re.sub(r"<[^>]+>", "", h.get("snippet", "")).strip()
                if title and title.lower() != result["title"].lower():
                    result["related"].append({"title": title, "snippet": snippet})
    except Exception:
        pass

    return result


def generate_chat_reply(
    message: str,
    history: List[Dict[str, str]],
    trip_context: Optional[Dict[str, Any]] = None,
) -> Tuple[str, Dict[str, Any], Optional[Dict[str, Any]]]:
    """Returns (assistant_markdown, updated_context, structured_plan_or_none)."""
    low = message.lower()
    updated_ctx = extract_entities(message, trip_context)

    dest_name = updated_ctx.get("destination")
    local_dest = find_destination(dest_name) if dest_name else None
    duration = int(updated_ctx.get("duration", 3))
    travellers = int(updated_ctx.get("travellers", 2))
    budget_val = float(updated_ctx.get("target_budget", 15000))
    start_loc = updated_ctx.get("starting_location", "Chennai")
    stay_pref = updated_ctx.get("accommodation_preference", "Budget Hotel")
    trans_pref = updated_ctx.get("transportation_preference", "Bus")

    # Build optional structured plan only when the destination matches our local RAG catalog
    # (so Dashboard/Budget/Map still populate nicely without overwriting foreign places with Ooty!)
    plan = None
    extra_ctx_parts = []
    if dest_name:
        if any(k in low for k in ["weather", "climate", "temperature"]):
            w = get_weather(dest_name)
            extra_ctx_parts.append(
                f"Live Weather for {w['city']}: {w['temp_c']}°C, {w['condition']}, "
                f"Humidity {w['humidity']}%, Wind {w['wind_kmh']} km/h (source: {w['source']})."
            )
        if local_dest:
            extra_ctx_parts.append(build_rag_context(dest_name))
            is_trip_req = any(k in low for k in ["plan", "itinerary", "trip", "days", "day", "budget", "reduce", "change", "modify"])
            if is_trip_req:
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
                plan["budget"] = estimate_budget(
                    destination=dest_name,
                    duration=duration,
                    travellers=travellers,
                    target_budget=budget_val,
                    accommodation_preference=stay_pref,
                    transportation_preference=trans_pref,
                    itinerary_days=plan["days"],
                )
                plan["weather"] = get_weather(dest_name)
                extra_ctx_parts.append(
                    f"Deterministic Local Budget Estimate: Total ₹{plan['budget']['estimated_total']:,.0f} "
                    f"vs Target ₹{plan['budget']['target_budget']:,.0f} ({plan['budget']['status']})."
                )

    # 1. ALWAYS try live Gemini first when configured!
    if Config.GEMINI_API_KEY:
        gemini_text, gemini_err = _call_gemini(message, history, "\n\n".join(extra_ctx_parts))
        if gemini_text:
            if plan:
                plan["source"] = "gemini_live"
            return gemini_text, updated_ctx, plan
        # If key is set but call failed, tell the user clearly instead of returning wrong place data!
        return (
            f"I couldn't reach **Google Gemini** right now (`{gemini_err}`).\n\n"
            f"Please check that your `GEMINI_API_KEY` in `.env` is valid and restart the backend server.",
            updated_ctx,
            None,
        )

    # 2. NO GEMINI KEY — Intelligent Real-Time Free Fallback (Open-Meteo + Wikipedia + Local RAG)

    # Weather questions work live for ANY city worldwide via Open-Meteo!
    if any(k in low for k in ["weather", "climate", "temperature"]):
        target = dest_name or "Ooty"
        w = get_weather(target)
        label = (
            "Live OpenWeather" if w["source"] == "openweather_live"
            else "Live Open-Meteo" if w["source"] == "openmeteo_live"
            else "Seasonal Estimate"
        )
        reply = (
            f"**Weather in {w['city']}** (*{label}*):\n\n"
            f"- **Temperature:** {w['temp_c']}°C (feels like {w.get('feels_like_c', w['temp_c'])}°C)\n"
            f"- **Condition:** {w['condition']}\n"
            f"- **Humidity:** {w['humidity']}% | **Wind:** {w['wind_kmh']} km/h\n\n"
            f"**Packing tip:** {w['packing_tip']}"
        )
        return reply, updated_ctx, None

    # Local Tamil Nadu / India catalog recommendation ONLY when user didn't ask about another global place
    if (
        not dest_name
        and any(k in low for k in ["suggest", "recommend", "where to go", "places to visit", "under ₹", "under rs"])
        and ("tamil nadu" in low or "india" in low or "under" in low or not any(c.isalpha() for c in low.replace("suggest", "").replace("place", "")))
    ):
        state_filter = "Tamil Nadu" if "tamil nadu" in low else None
        per_person = budget_val / max(1, travellers) if "group" in low or "friends" in low else budget_val
        matches = (
            list_destinations(budget=per_person, state=state_filter)
            if "under" in low and per_person < 12000
            else list_destinations(state=state_filter)
        )
        if not matches:
            matches = list_destinations()[:4]
        lines = ["Here are great destinations matching your preferences (estimated costs):"]
        for m in matches[:4]:
            lines.append(
                f"\n**{m['name']}** ({m['state']}) — *{m['tagline']}*\n"
                f"- Ideal duration: {m['ideal_days']} days | Est. minimum: **₹{m['min_budget_per_person']:,.0f}/person**\n"
                f"- Best time: {m['best_season']} | Vibe: {', '.join(m['category'])}"
            )
        lines.append("\n> *Want suggestions for anywhere in the world (like Japan, Europe, or Bali)? Just ask, or add `GEMINI_API_KEY` in `.env` for full Gemini AI replies!*")
        return "\n".join(lines), updated_ctx, None

    # Hotel query for local catalog destinations
    if local_dest and any(k in low for k in ["hotel", "stay", "accommodation", "resort", "hostel", "homestay"]) and "plan" not in low:
        lines = [
            f"Here are sample accommodation options in **{local_dest['name']}** (*reference suggestions — verify live availability & pricing before booking*):\n"
        ]
        for h in local_dest["accommodations"]:
            lines.append(f"- **{h['name']}** ({h['type']}, {h['area']}) — est. {h['price_range']} (★ {h['rating']})")
        return "\n".join(lines), updated_ctx, None

    # If user asked about a destination in our local RAG catalog -> structured itinerary!
    if local_dest and plan:
        modify_day = updated_ctx.get("modify_day")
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
        bi = plan["budget"]
        lines.append("### Estimated Budget Summary *(approx. estimates)*")
        for c in bi["categories"]:
            lines.append(f"- **{c['name']}:** ₹{c['amount']:,.0f}")
        lines.append(f"- **Estimated Total:** **₹{bi['estimated_total']:,.0f}** *(₹{bi['per_person_estimate']:,.0f}/person)*")
        lines.append("\n> *Add `GEMINI_API_KEY` to `.env` for full conversational Gemini AI replies & custom global planning.*")
        return "\n".join(lines), updated_ctx, plan

    # If user asked about ANY OTHER PLACE worldwide (Japan, Tokyo, Paris, Bali, Dubai, etc.) -> Live Wikipedia + Open-Meteo!
    if dest_name and not local_dest:
        info = _fetch_live_destination_info(dest_name)
        wx = get_weather(dest_name)
        lines = [f"### Explore {info['title']} *(Live Web Travel Lookup)*", ""]
        if info["summary"]:
            lines.append(info["summary"])
            lines.append("")
        if wx.get("source") == "openmeteo_live":
            lines.append(
                f"**Current Weather in {wx['city']}:** {wx['temp_c']}°C, {wx['condition']} "
                f"(Humidity {wx['humidity']}%, Wind {wx['wind_kmh']} km/h) — *{wx['packing_tip']}*"
            )
            lines.append("")
        if info["related"]:
            lines.append(f"### Popular Places & Guides for {info['title']}")
            for r in info["related"][:4]:
                snippet = r["snippet"][:180] + ("..." if len(r["snippet"]) > 180 else "")
                lines.append(f"- **{r['title']}** — {snippet}")
            lines.append("")
        if info["url"]:
            lines.append(f"More background: {info['url']}")
            lines.append("")
        lines.append(
            "> **Note:** You're currently in *Live Web Fallback* mode (no `GEMINI_API_KEY` set). "
            "Add your free Gemini API key in `.env` and restart the backend for full day-by-day Gemini AI itineraries, budgets, and follow-up chats for any destination worldwide!"
        )
        return "\n".join(lines), updated_ctx, None

    # Friendly prompt if truly no destination or request was detected
    return (
        "Tell me any destination in the world you want to explore — for example:\n\n"
        "- *\"Suggest places to visit in Japan\"*\n"
        "- *\"Plan a 3-day trip to Ooty under ₹15,000\"*\n"
        "- *\"What is the weather in Tokyo?\"*\n\n"
        "> *Tip: Add your `GEMINI_API_KEY` in `.env` to unlock full Gemini Live Mode!*",
        updated_ctx,
        None,
    )
