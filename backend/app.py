"""TravelMate AI - FastAPI Backend Server."""

from typing import Any, Dict, List, Optional
from fastapi import FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from config import Config
from database import (
    authenticate_user,
    create_token,
    create_user,
    delete_trip,
    get_chat_history,
    get_trip,
    init_db,
    list_trips,
    save_chat_message,
    save_trip,
    update_trip,
    verify_token,
)
from ai_service import generate_chat_reply
from travel_service import build_structured_itinerary_fallback, find_destination, list_destinations
from budget import estimate_budget
from weather_service import get_weather
from maps_service import get_map_data

DB_ENGINE = init_db()

app = FastAPI(title=Config.APP_NAME, version=Config.APP_VERSION)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _current_user(authorization: Optional[str]) -> Optional[Dict[str, Any]]:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ", 1)[1].strip()
    return verify_token(token)


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=191)
    password: str = Field(..., min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: str = "default"
    context: Optional[Dict[str, Any]] = None


class PlanRequest(BaseModel):
    destination: str
    starting_location: str = "Chennai"
    duration: int = Field(default=3, ge=1, le=10)
    travellers: int = Field(default=2, ge=1, le=30)
    budget: float = Field(default=15000, ge=500)
    travel_date: str = ""
    interests: List[str] = Field(default_factory=list)
    accommodation_preference: str = "Budget Hotel"
    transportation_preference: str = "Bus"


class SaveTripRequest(BaseModel):
    trip: Dict[str, Any]


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "app": Config.APP_NAME,
        "version": Config.APP_VERSION,
        "db_engine": DB_ENGINE,
        "gemini_configured": bool(Config.GEMINI_API_KEY),
        "openweather_configured": bool(Config.OPENWEATHER_API_KEY),
        "google_maps_configured": bool(Config.GOOGLE_MAPS_API_KEY),
    }


@app.post("/api/auth/register")
def register(req: RegisterRequest):
    user = create_user(req.name, req.email, req.password)
    if not user:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")
    token = create_token(user["user_id"], user["email"], user["name"])
    return {"user": user, "token": token}


@app.post("/api/auth/login")
def login(req: LoginRequest):
    user = authenticate_user(req.email, req.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    token = create_token(user["user_id"], user["email"], user["name"])
    return {"user": user, "token": token}


@app.get("/api/destinations")
def destinations(
    budget: Optional[float] = Query(default=None),
    category: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None),
    days: Optional[int] = Query(default=None),
):
    return {"destinations": list_destinations(budget=budget, category=category, state=state, max_days=days)}


@app.get("/api/destinations/{name}")
def destination_detail(name: str):
    d = find_destination(name)
    if not d:
        raise HTTPException(status_code=404, detail="Destination not found in local catalog.")
    return {
        "destination": d,
        "weather": get_weather(d["name"]),
        "map": get_map_data(d["name"]),
    }


@app.post("/api/chat")
def chat(req: ChatRequest, authorization: Optional[str] = Header(default=None)):
    user = _current_user(authorization)
    history = get_chat_history(req.session_id, limit=12)
    reply, updated_ctx, plan = generate_chat_reply(req.message, history, req.context)
    save_chat_message(
        session_id=req.session_id,
        user_message=req.message,
        ai_response=reply,
        user_id=user["uid"] if user else None,
    )
    map_data = None
    if plan:
        all_acts = [a for day in plan.get("days", []) for a in day.get("activities", [])]
        map_data = get_map_data(plan["destination"], all_acts)
    return {
        "reply": reply,
        "context": updated_ctx,
        "plan": plan,
        "map": map_data,
        "mode": "gemini_rag" if (plan and plan.get("source") == "gemini_rag") else "rag_assistant",
    }


@app.get("/api/chat/history")
def chat_history(session_id: str = Query(default="default")):
    return {"history": get_chat_history(session_id, limit=50)}


@app.post("/api/plan")
def generate_plan(req: PlanRequest):
    plan = build_structured_itinerary_fallback(
        destination_name=req.destination,
        duration=req.duration,
        budget=req.budget,
        travellers=req.travellers,
        starting_location=req.starting_location,
        interests=req.interests,
        accommodation_pref=req.accommodation_preference,
        transportation_pref=req.transportation_preference,
    )
    plan["travel_date"] = req.travel_date
    plan["budget"] = estimate_budget(
        destination=req.destination,
        duration=req.duration,
        travellers=req.travellers,
        target_budget=req.budget,
        accommodation_preference=req.accommodation_preference,
        transportation_preference=req.transportation_preference,
        itinerary_days=plan["days"],
    )
    plan["weather"] = get_weather(req.destination)
    all_acts = [a for day in plan["days"] for a in day["activities"]]
    plan["map"] = get_map_data(req.destination, all_acts)
    return {"plan": plan}


@app.post("/api/budget")
def calculate_budget(req: PlanRequest):
    return {
        "budget": estimate_budget(
            destination=req.destination,
            duration=req.duration,
            travellers=req.travellers,
            target_budget=req.budget,
            accommodation_preference=req.accommodation_preference,
            transportation_preference=req.transportation_preference,
        )
    }


@app.get("/api/weather/{city}")
def weather(city: str):
    return {"weather": get_weather(city)}


@app.get("/api/maps/{destination}")
def maps(destination: str):
    return {"map": get_map_data(destination)}


@app.get("/api/trips")
def get_trips(authorization: Optional[str] = Header(default=None)):
    user = _current_user(authorization)
    return {"trips": list_trips(user_id=user["uid"] if user else None)}


@app.post("/api/trips")
def create_trip(req: SaveTripRequest, authorization: Optional[str] = Header(default=None)):
    user = _current_user(authorization)
    saved = save_trip(req.trip, user_id=user["uid"] if user else None)
    return {"trip": saved}


@app.get("/api/trips/{trip_id}")
def single_trip(trip_id: int):
    t = get_trip(trip_id)
    if not t:
        raise HTTPException(status_code=404, detail="Trip not found")
    return {"trip": t}


@app.put("/api/trips/{trip_id}")
def modify_trip(trip_id: int, updates: Dict[str, Any]):
    t = update_trip(trip_id, updates)
    if not t:
        raise HTTPException(status_code=404, detail="Trip not found")
    return {"trip": t}


@app.delete("/api/trips/{trip_id}")
def remove_trip(trip_id: int):
    ok = delete_trip(trip_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Trip not found")
    return {"deleted": True, "trip_id": trip_id}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
