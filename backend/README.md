# Agentic AI Personalized Travel Planner — Python Backend

A modular, multi-agent AI travel planning backend built strictly with **Python (`http.server`)**, **SQLite3**, **Groq Cloud API**, **Hugging Face Embeddings**, and **FAISS Vector Search**, designed to integrate cleanly with an independent **React.js** frontend.

---

## Technology Stack

- **HTTP Server**: Python standard library `http.server.ThreadingHTTPServer` (no FastAPI, Flask, or Django)
- **Database**: Python built-in `sqlite3` with normalized 14-table schema, foreign keys (`PRAGMA foreign_keys = ON`), transactions, and parameterized queries
- **AI / LLM**: Groq Cloud API (`ai/groq_client.py`)
- **Embeddings**: Hugging Face Embeddings via `sentence-transformers` or Hugging Face Inference API (`HF_API_TOKEN`), with deterministic local hash fallback when offline (`ai/embeddings.py`)
- **Vector Store & RAG**: FAISS `IndexFlatIP` (`ai/vector_store.py`, `ai/rag_pipeline.py`)
- **Security**: `bcrypt` password hashing, SHA-256 hashed opaque session tokens, `HttpOnly` cookies + Bearer tokens, session fixation protection, per-IP rate limiting, request-size limits, CORS origin allowlisting, and strict user ownership checks

---

## Folder Structure

```text
backend/
├── main.py                      # ThreadingHTTPServer entry point & CORS handling
├── config.py                    # Centralized environment configuration
├── database.py                  # SQLite3 connection & transaction manager
├── auth.py                      # Registration, login, logout, request auth
├── user_service.py              # User profile & persistent preferences
├── session_manager.py           # Session creation, validation, expiration, revocation
├── travel_history.py            # Per-user travel activity audit trail
├── saved_trips.py               # Saved trips CRUD, immutable versions, ownership checks
├── api_router.py                # REST API routing & centralized error mapping
├── validators.py                # Input & travel preference validation
├── security.py                  # bcrypt, token hashing, cookies, rate limiter, log redaction
├── agents/
│   ├── base_agent.py            # Shared RAG + Groq structured reasoning base
│   ├── coordinator.py           # Central multi-agent orchestrator
│   ├── destination_agent.py     # Destination recommendation
│   ├── itinerary_agent.py       # Day-wise non-overlapping itinerary builder
│   ├── budget_agent.py          # Itemized cost breakdown & verified/estimated flags
│   ├── accommodation_agent.py   # Stay recommendations by tier & budget
│   ├── route_agent.py           # Mode comparison & attraction spatial ordering
│   ├── route_exploration_agent.py # Scenic/historical corridor stopovers
│   ├── climate_agent.py         # Weather forecast & indoor alternatives
│   ├── news_impact_agent.py     # Verified travel disruption news (no fabrication)
│   ├── transport_agent.py       # Scheduled transport comparison (no live tracking)
│   ├── hotel_details_agent.py   # Detailed stay metadata & booking links
│   ├── vehicle_rental_agent.py  # Local vehicle rental guidance
│   └── event_agent.py           # Date-filtered event discovery
├── ai/
│   ├── groq_client.py           # Groq Cloud REST client with retries & JSON validation
│   ├── embeddings.py            # Hugging Face & fallback embeddings
│   ├── vector_store.py          # Persistent FAISS IndexFlatIP store
│   └── rag_pipeline.py          # Chunking, indexing, retrieval & grounded synthesis
├── services/
│   ├── dataset_loader.py        # Cached loader for India travel datasets + Haversine
│   ├── travel_service.py        # Destination/attraction ranking & OSRM/Haversine routing
│   ├── weather_service.py       # Open-Meteo (keyless) & optional OpenWeatherMap
│   ├── news_service.py          # GNews, NewsAPI, & Google News RSS
│   ├── transport_service.py     # Optional Amadeus flights + modelled dataset routes
│   ├── hotel_service.py         # Modelled dataset stays + optional API hooks
│   ├── event_service.py         # Optional Ticketmaster & Eventbrite (date-filtered)
│   └── rental_service.py        # Rental guidance & unverified status reporting
├── database/
│   ├── schema.sql               # Complete 14-table SQLite3 DDL
│   └── travel_planner.db        # Auto-initialized SQLite database
├── knowledge_base/
│   ├── guides/                  # Curated India travel guides (Markdown)
│   ├── datasets/                # Extracted JSON/CSV India travel datasets
│   └── faiss_index/             # Persisted FAISS index & metadata
├── tests/
│   └── test_backend.py          # Isolated end-to-end & unit test suite (20+ cases)
├── requirements.txt
├── .env.example
└── README.md
```

---

## Setup Instructions

1. **Navigate to `backend/` and create a virtual environment (recommended):**
   ```bash
   cd backend
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # Linux/macOS:
   source .venv/bin/activate
   ```
2. **Install dependencies:**
   ```bash
   python -m pip install -r requirements.txt
   ```
3. **Configure environment variables:**
   Copy `.env.example` to `.env` and fill in your keys:
   ```bash
   cp .env.example .env
   ```
   - `GROQ_API_KEY`: Required for live Groq LLM reasoning across agents.
   - `HF_API_TOKEN`: Optional for Hugging Face Inference API embeddings (or install `sentence-transformers` for local HF embeddings; otherwise deterministic local hash fallback keeps FAISS operational offline).
   - Optional external APIs: `OPENWEATHER_API_KEY`, `GNEWS_API_KEY`, `NEWSAPI_KEY`, `TICKETMASTER_API_KEY`, `EVENTBRITE_TOKEN`, `AMADEUS_CLIENT_ID`, `AMADEUS_CLIENT_SECRET`, `RAPIDAPI_KEY`. Note that **Open-Meteo** weather and **Google News RSS** work without API keys when internet access is available.

---

## Execution & Testing Commands

- **Run the HTTP server:**
  ```bash
  cd backend
  python main.py
  ```
  Server starts at `http://127.0.0.1:8000` (configurable via `HOST` and `PORT`).

- **Run the full automated test suite (isolated temp DB & FAISS index):**
  ```bash
  cd backend
  python -m unittest discover -s tests -v
  ```

---

## API Endpoint Reference

All endpoints return JSON with `"success": true | false`. Protected endpoints accept either the `travel_session` HttpOnly cookie or `Authorization: Bearer <session_token>`.

### Health
- `GET /api/health` — Returns server status, `groq_configured`, embedding backend status, and FAISS chunk count.

### Authentication
- `POST /api/auth/register` — Body: `{ full_name, email, password, confirm_password }` -> `201 Created`
- `POST /api/auth/login` — Body: `{ email, password }` -> `200 OK`
- `POST /api/auth/logout` *(Auth required)* -> `200 OK`
- `GET /api/auth/me` *(Auth required)* -> `200 OK`

### User Profile & History *(Auth required)*
- `GET /api/user/profile`
- `PUT /api/user/profile` — Body: `{ full_name?, home_city?, preferred_currency?, preferences?: { ... } }`
- `GET /api/user/history?limit=50`

### Travel Planning *(Auth required)*
Common preference fields:
`{ starting_location, destination?, start_date (YYYY-MM-DD), end_date? | duration_days?, budget, travelers?, currency?, travel_type?, accommodation_category?, interests?, transport_preferences?, include_vehicle_rental?, save_plan?, trip_title? }`
- `POST /api/travel/destinations`
- `POST /api/travel/generate` — Runs the Coordinator Agent + all 12 specialized agents
- `POST /api/travel/itinerary`
- `POST /api/travel/budget`
- `POST /api/travel/transport`
- `POST /api/travel/hotels`
- `POST /api/travel/events`
- `POST /api/travel/weather`
- `POST /api/travel/news`
- `POST /api/travel/rentals`
- `POST /api/rag/query` — Body: `{ query, top_k?, city?, category? }`
- `POST /api/rag/documents` — Body: `{ title, content, category?, city?, state? }`

### Saved Trips & Plan Versions *(Auth required + Ownership enforced)*
- `POST /api/trips` — Save a trip (creates v1 + normalized child rows)
- `GET /api/trips` — List trips owned by current user
- `GET /api/trips/{trip_id}` — Fetch trip, active plan, and normalized tables
- `PUT /api/trips/{trip_id}` — Update trip (creates new `Plan_Versions` entry; never overwrites history)
- `POST /api/trips/{trip_id}/duplicate` — Clone an owned trip
- `DELETE /api/trips/{trip_id}` — Requires `{ "confirm": true }` or `?confirm=true`
- `GET /api/trips/{trip_id}/versions` — List all historical versions
- `GET /api/trips/{trip_id}/versions/{version_id}` — Retrieve a specific historical version

---

## React.js Frontend Integration

Configure `CORS_ALLOWED_ORIGINS` in `backend/.env` to match your React dev server (default: `http://localhost:3000,http://localhost:5173`).

```javascript
const API_BASE = "http://127.0.0.1:8000";

export async function apiRequest(path, options = {}) {
  const token = localStorage.getItem("session_token");
  const headers = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
    credentials: "include", // Sends/receives HttpOnly session cookie
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.error || `Request failed (${res.status})`);
  }
  return data;
}
```
