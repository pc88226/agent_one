# Agent One — Customer Support Web App

React chat UI + FastAPI backend powered by a Google ADK customer-support agent. The original blog **ContentAssistant** in `agent.py` is unchanged and still available for ADK CLI.

## Prerequisites

- Python 3.11+ with dependencies from `requirements.txt` (use `agent_env` if present)
- Node.js 20+
- `GOOGLE_API_KEY` set in `.env` at the repo root

## Backend

From the repo root:

```bash
# Activate your venv first, e.g. on Windows:
# .\agent_env\Scripts\activate

uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

API:

- `GET /api/health` — health check
- `POST /api/chat` — `{ "message": "...", "session_id": null, "user_id": "web-user" }` → `{ "reply": "...", "session_id": "..." }`

Default URL: http://127.0.0.1:8000

## Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5174. The UI calls `VITE_API_BASE_URL` (defaults to `http://localhost:8000`).

## Agents

| Module | Purpose |
|--------|---------|
| `agent.py` | Blog ContentAssistant (ideas → draft → format) for ADK CLI |
| `support_agent.py` | Customer support agent used by the web app |
| `support_db.py` | SQLite store for orders and FAQ articles (`data/support.db`) |

The support agent reads orders and FAQ articles from SQLite. The database is created and seeded on first run. Demo order IDs: `ORD-1001`, `ORD-1002`, `ORD-1003`, `ORD-1004`.

## Production-style single process

Build the frontend, then run FastAPI (serves `frontend/dist` when present):

```bash
cd frontend && npm run build && cd ..
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
