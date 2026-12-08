# PATH FINDER — Plan • Explore • Travel Smarter

Modern, responsive React.js + Vite + Tailwind CSS frontend for **PATH FINDER** (Agentic AI Personalized Travel Planner), integrated with the Python (`http.server`) + SQLite3 + Groq + RAG backend.

---

## Tech Stack

- **React 18** (functional components & Hooks)
- **Vite 5**
- **Tailwind CSS 3**
- **React Router DOM 6**
- **Lucide React** icons
- **Browser Fetch API** with `credentials: "include"` (`HttpOnly` session cookies; zero tokens or passwords stored in `localStorage`)

---

## Folder Structure

```text
frontend/
├── src/
│   ├── components/       # Reusable UI, layout, form, results, and history components
│   ├── context/          # AuthContext.jsx & TravelContext.jsx
│   ├── hooks/            # useAuth.js
│   ├── pages/            # Home, LoginPage, RegisterPage, Dashboard, PlanTrip, TravelResults, TravelHistoryPage, TripDetailsPage, ProfilePage
│   ├── services/         # api.js, authService.js, travelService.js, tripService.js, userService.js
│   ├── utils/            # validators.js, formatters.js
│   ├── App.jsx
│   ├── main.jsx
│   └── index.css
├── .env.example
├── package.json
├── tailwind.config.js
├── postcss.config.js
├── vite.config.js
└── README.md
```

---

## Setup & Development Commands

1. **Ensure the Python backend is running** (`http://127.0.0.1:8000`):
   ```bash
   cd ../backend
   python main.py
   ```
2. **Install frontend dependencies and start Vite dev server:**
   ```bash
   cd ../frontend
   npm install
   npm run dev
   ```
   Open `http://localhost:5173`. Vite proxies `/api/*` requests directly to `http://127.0.0.1:8000` so `HttpOnly` session cookies work cleanly on same-origin.
3. **Production build:**
   ```bash
   npm run build
   ```

---

## Environment Configuration

Copy `.env.example` to `.env` if deploying behind a separate origin:
- `VITE_API_BASE_URL`: Leave unset/empty in local Vite dev to use the `/api` proxy, or set to `http://localhost:8000` (matching `CORS_ALLOWED_ORIGINS` in `backend/.env`).

---

## Backend Endpoints Consumed

- **Auth**: `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/me`, `GET /api/health`
- **User**: `GET /api/user/profile`, `PUT /api/user/profile`, `GET /api/user/history`
- **Travel AI**: `POST /api/travel/generate`, `/destinations`, `/itinerary`, `/budget`, `/transport`, `/hotels`, `/events`, `/weather`, `/news`, `/rentals`, `/api/rag/query`
- **Saved Trips & Versions**: `POST /api/trips`, `GET /api/trips`, `GET /api/trips/{trip_id}`, `PUT /api/trips/{trip_id}`, `POST /api/trips/{trip_id}/duplicate`, `DELETE /api/trips/{trip_id}`, `GET /api/trips/{trip_id}/versions`, `GET /api/trips/{trip_id}/versions/{version_id}`
