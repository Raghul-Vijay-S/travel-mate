# TravelMate AI – Intelligent Travel Planner Chatbot

A full-stack Generative AI travel planning web application built with **React + Vite + Tailwind CSS**, **Python FastAPI**, **Google Gemini API** (with built-in RAG fallback), **OpenWeather API**, **OpenStreetMap / Google Maps deep links**, and **SQLite / MySQL**.

## Quick Start

### 1. Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

### 2. Frontend
```powershell
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** in your browser. Backend API docs are available at **http://127.0.0.1:8000/docs**.

## Optional Live API Configuration

Edit `.env` at the project root:
- `GEMINI_API_KEY`: Enables live Google Gemini responses grounded by the local RAG knowledge base.
- `OPENWEATHER_API_KEY`: Enables live OpenWeather current conditions.
- `DB_TYPE=mysql`: Switch from zero-setup SQLite (`database/travelmate.db`) to MySQL after importing `database/schema.sql`.
