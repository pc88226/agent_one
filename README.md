# Agent One — Customer Support Web App

React chat UI + FastAPI backend powered by a Google ADK customer-support agent. The original blog **ContentAssistant** in `agent.py` is unchanged and still available for ADK CLI.

## Prerequisites

- Python 3.11+ with dependencies from `requirements.txt` (use `agent_env` if present)
- Node.js 20+
- `GOOGLE_API_KEY` set in `.env` at the repo root

Start order: MCP server → backend → frontend.

## MCP server

The support tools live in an MCP server that the agent talks to over Streamable HTTP. Start it before the backend, since the agent discovers its tools at request time:

```bash
python support_mcp_server.py
```

It listens on `http://127.0.0.1:8765/mcp` (override with `SUPPORT_MCP_HOST` / `SUPPORT_MCP_PORT`). The agent reads `SUPPORT_MCP_URL` from `.env` and defaults to that same URL. Any MCP client — Cursor, MCP Inspector, another agent — can connect to the same endpoint.

`google-adk` requires `mcp>=1.24,<2`, so `requirements.txt` pins `mcp==1.29.0`. Do not upgrade to `mcp` 2.x: it renames `FastMCP` to `MCPServer` and removes `mcp.server.fastmcp`, which breaks both this server and the ADK toolset.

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
| `support_agent.py` | Customer support agent used by the web app; loads its tools from the MCP server |
| `support_mcp_server.py` | MCP server exposing `lookup_order_status` and `search_faq` |
| `support_db.py` | SQLite store for orders and FAQ articles (`data/support.db`) |

The support agent reads orders and FAQ articles from SQLite through the MCP server. The database is created and seeded on first run. Demo order IDs: `ORD-1001`, `ORD-1002`, `ORD-1003`, `ORD-1004`.

## Production-style serving

Build the frontend, then run FastAPI (serves `frontend/dist` when present). The MCP server still runs as its own process:

```bash
cd frontend && npm run build && cd ..
python support_mcp_server.py    # in a separate terminal
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
