"""Database layer supporting SQLite (zero-setup default) and MySQL (configurable via .env).

Handles password hashing (PBKDF2-HMAC-SHA256) and signed auth tokens without
requiring external C-extension packages.
"""

import base64
import hashlib
import hmac
import json
import os
import sqlite3
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import Config

USE_MYSQL = Config.DB_TYPE == "mysql"
if USE_MYSQL:
    try:
        import mysql.connector
    except ImportError:
        USE_MYSQL = False


def hash_password(password: str) -> str:
    salt = os.urandom(16).hex()
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, expected_hex = stored_hash.split("$", 1)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
        return hmac.compare_digest(dk.hex(), expected_hex)
    except Exception:
        return False


def create_token(user_id: int, email: str, name: str, expires_in: int = 86400 * 7) -> str:
    payload = {"uid": user_id, "email": email, "name": name, "exp": int(time.time()) + expires_in}
    raw = base64.urlsafe_b64encode(json.dumps(payload).encode("utf-8")).decode("utf-8").rstrip("=")
    sig = hmac.new(Config.SECRET_KEY.encode("utf-8"), raw.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{raw}.{sig}"


def verify_token(token: Optional[str]) -> Optional[Dict[str, Any]]:
    if not token:
        return None
    try:
        raw, sig = token.split(".", 1)
        expected = hmac.new(Config.SECRET_KEY.encode("utf-8"), raw.encode("utf-8"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return None
        padded = raw + "=" * (-len(raw) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded.encode("utf-8")).decode("utf-8"))
        if payload.get("exp", 0) < time.time():
            return None
        return payload
    except Exception:
        return None


def _get_conn():
    if USE_MYSQL:
        return mysql.connector.connect(
            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DATABASE,
        )
    Path(Config.SQLITE_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(Config.SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> str:
    conn = _get_conn()
    cur = conn.cursor()
    if not USE_MYSQL:
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS preferences (
                preference_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                travel_interests TEXT,
                accommodation_preference TEXT DEFAULT 'Budget Hotel',
                transportation_preference TEXT DEFAULT 'Bus',
                food_preference TEXT DEFAULT 'No preference',
                FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS trips (
                trip_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NULL,
                starting_location TEXT DEFAULT 'Chennai',
                destination TEXT NOT NULL,
                travel_budget REAL NOT NULL DEFAULT 15000,
                number_of_travellers INTEGER NOT NULL DEFAULT 2,
                duration INTEGER NOT NULL DEFAULT 3,
                travel_date TEXT DEFAULT '',
                title TEXT DEFAULT '',
                summary_json TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
            );
            CREATE TABLE IF NOT EXISTS itineraries (
                itinerary_id INTEGER PRIMARY KEY AUTOINCREMENT,
                trip_id INTEGER NOT NULL,
                day_number INTEGER NOT NULL,
                activities TEXT NOT NULL,
                estimated_expense REAL DEFAULT 0,
                FOREIGN KEY (trip_id) REFERENCES trips(trip_id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS chat_history (
                chat_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NULL,
                trip_id INTEGER NULL,
                session_id TEXT DEFAULT 'default',
                user_message TEXT NOT NULL,
                ai_response TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
                FOREIGN KEY (trip_id) REFERENCES trips(trip_id) ON DELETE SET NULL
            );
            """
        )
    conn.commit()
    conn.close()
    return "mysql" if USE_MYSQL else "sqlite"


def _ph() -> str:
    return "%s" if USE_MYSQL else "?"


def _fetchall(cur) -> List[Dict[str, Any]]:
    if USE_MYSQL:
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]
    return [dict(r) for r in cur.fetchall()]


def create_user(name: str, email: str, password: str) -> Optional[Dict[str, Any]]:
    conn = _get_conn()
    cur = conn.cursor()
    p = _ph()
    try:
        cur.execute(
            f"INSERT INTO users (name, email, password_hash) VALUES ({p}, {p}, {p})",
            (name.strip(), email.strip().lower(), hash_password(password)),
        )
        conn.commit()
        uid = cur.lastrowid
        return {"user_id": uid, "name": name.strip(), "email": email.strip().lower()}
    except Exception:
        return None
    finally:
        conn.close()


def authenticate_user(email: str, password: str) -> Optional[Dict[str, Any]]:
    conn = _get_conn()
    cur = conn.cursor()
    p = _ph()
    cur.execute(f"SELECT user_id, name, email, password_hash FROM users WHERE email = {p}", (email.strip().lower(),))
    rows = _fetchall(cur)
    conn.close()
    if not rows:
        return None
    u = rows[0]
    if verify_password(password, u["password_hash"]):
        return {"user_id": u["user_id"], "name": u["name"], "email": u["email"]}
    return None


def save_trip(trip_data: Dict[str, Any], user_id: Optional[int] = None) -> Dict[str, Any]:
    conn = _get_conn()
    cur = conn.cursor()
    p = _ph()
    summary_str = json.dumps(trip_data)
    title = trip_data.get("title") or f"{trip_data.get('duration', 3)}-Day {trip_data.get('destination', 'Trip')} Plan"
    cur.execute(
        f"""
        INSERT INTO trips (user_id, starting_location, destination, travel_budget, number_of_travellers, duration, travel_date, title, summary_json)
        VALUES ({p}, {p}, {p}, {p}, {p}, {p}, {p}, {p}, {p})
        """,
        (
            user_id,
            trip_data.get("starting_location", "Chennai"),
            trip_data.get("destination", "Ooty"),
            float(trip_data.get("target_budget", trip_data.get("travel_budget", 15000))),
            int(trip_data.get("travellers", trip_data.get("number_of_travellers", 2))),
            int(trip_data.get("duration", 3)),
            trip_data.get("travel_date", ""),
            title,
            summary_str,
        ),
    )
    trip_id = cur.lastrowid
    for day in trip_data.get("days", []):
        cur.execute(
            f"INSERT INTO itineraries (trip_id, day_number, activities, estimated_expense) VALUES ({p}, {p}, {p}, {p})",
            (
                trip_id,
                int(day.get("day_number", 1)),
                json.dumps(day),
                float(day.get("estimated_expense", 0)),
            ),
        )
    conn.commit()
    conn.close()
    return get_trip(trip_id)


def list_trips(user_id: Optional[int] = None) -> List[Dict[str, Any]]:
    conn = _get_conn()
    cur = conn.cursor()
    p = _ph()
    if user_id is not None:
        cur.execute(
            f"SELECT * FROM trips WHERE user_id = {p} OR user_id IS NULL ORDER BY created_at DESC",
            (user_id,),
        )
    else:
        cur.execute("SELECT * FROM trips ORDER BY created_at DESC")
    rows = _fetchall(cur)
    for r in rows:
        try:
            r["summary"] = json.loads(r["summary_json"]) if r.get("summary_json") else {}
        except Exception:
            r["summary"] = {}
        cur.execute(f"SELECT day_number, activities, estimated_expense FROM itineraries WHERE trip_id = {p} ORDER BY day_number", (r["trip_id"],))
        r["itineraries"] = [
            {
                "day_number": i["day_number"],
                "estimated_expense": i["estimated_expense"],
                "data": json.loads(i["activities"]) if isinstance(i["activities"], str) else i["activities"],
            }
            for i in _fetchall(cur)
        ]
    conn.close()
    return rows


def get_trip(trip_id: int) -> Optional[Dict[str, Any]]:
    conn = _get_conn()
    cur = conn.cursor()
    p = _ph()
    cur.execute(f"SELECT * FROM trips WHERE trip_id = {p}", (trip_id,))
    rows = _fetchall(cur)
    if not rows:
        conn.close()
        return None
    r = rows[0]
    try:
        r["summary"] = json.loads(r["summary_json"]) if r.get("summary_json") else {}
    except Exception:
        r["summary"] = {}
    cur.execute(f"SELECT day_number, activities, estimated_expense FROM itineraries WHERE trip_id = {p} ORDER BY day_number", (trip_id,))
    r["itineraries"] = [
        {
            "day_number": i["day_number"],
            "estimated_expense": i["estimated_expense"],
            "data": json.loads(i["activities"]) if isinstance(i["activities"], str) else i["activities"],
        }
        for i in _fetchall(cur)
    ]
    conn.close()
    return r


def update_trip(trip_id: int, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    existing = get_trip(trip_id)
    if not existing:
        return None
    summary = existing.get("summary") or {}
    summary.update(updates)
    conn = _get_conn()
    cur = conn.cursor()
    p = _ph()
    cur.execute(
        f"""
        UPDATE trips SET destination = {p}, travel_budget = {p}, duration = {p},
        number_of_travellers = {p}, title = {p}, summary_json = {p}
        WHERE trip_id = {p}
        """,
        (
            summary.get("destination", existing["destination"]),
            float(summary.get("target_budget", existing["travel_budget"])),
            int(summary.get("duration", existing["duration"])),
            int(summary.get("travellers", existing["number_of_travellers"])),
            updates.get("title", existing.get("title")),
            json.dumps(summary),
            trip_id,
        ),
    )
    if "days" in updates and isinstance(updates["days"], list):
        cur.execute(f"DELETE FROM itineraries WHERE trip_id = {p}", (trip_id,))
        for day in updates["days"]:
            cur.execute(
                f"INSERT INTO itineraries (trip_id, day_number, activities, estimated_expense) VALUES ({p}, {p}, {p}, {p})",
                (trip_id, int(day.get("day_number", 1)), json.dumps(day), float(day.get("estimated_expense", 0))),
            )
    conn.commit()
    conn.close()
    return get_trip(trip_id)


def delete_trip(trip_id: int) -> bool:
    conn = _get_conn()
    cur = conn.cursor()
    p = _ph()
    cur.execute(f"DELETE FROM trips WHERE trip_id = {p}", (trip_id,))
    affected = cur.rowcount
    conn.commit()
    conn.close()
    return affected > 0


def save_chat_message(
    session_id: str,
    user_message: str,
    ai_response: str,
    user_id: Optional[int] = None,
    trip_id: Optional[int] = None,
) -> None:
    conn = _get_conn()
    cur = conn.cursor()
    p = _ph()
    cur.execute(
        f"INSERT INTO chat_history (user_id, trip_id, session_id, user_message, ai_response) VALUES ({p}, {p}, {p}, {p}, {p})",
        (user_id, trip_id, session_id, user_message, ai_response),
    )
    conn.commit()
    conn.close()


def get_chat_history(session_id: str, limit: int = 20) -> List[Dict[str, Any]]:
    conn = _get_conn()
    cur = conn.cursor()
    p = _ph()
    cur.execute(
        f"SELECT chat_id, session_id, user_message, ai_response, created_at FROM chat_history WHERE session_id = {p} ORDER BY chat_id DESC LIMIT {p}",
        (session_id, limit),
    )
    rows = _fetchall(cur)
    conn.close()
    rows.reverse()
    return rows
