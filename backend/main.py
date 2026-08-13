# backend/main.py — FastAPI chat API for Agent One

from __future__ import annotations

import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types
from pydantic import BaseModel, Field

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=ROOT_DIR / ".env")

APP_NAME = "agent_one"


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, description="Customer message")
    session_id: str | None = None
    user_id: str | None = None


class ChatResponse(BaseModel):
    reply: str
    session_id: str


class HealthResponse(BaseModel):
    status: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not os.getenv("GOOGLE_API_KEY"):
        raise RuntimeError("Missing GOOGLE_API_KEY in .env")

    # Import after env load so the agent module sees the key
    from root_agent import all_toolsets, root_agent

    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )
    app.state.session_service = session_service
    app.state.runner = runner
    try:
        yield
    finally:
        for toolset in all_toolsets:
            await toolset.close()


app = FastAPI(title="Agent One API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[],
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/api/chat")
async def chat(body: ChatRequest) -> ChatResponse:
    runner: Runner = app.state.runner
    session_service: InMemorySessionService = app.state.session_service

    user_id = body.user_id or "web-user"
    session_id = body.session_id or str(uuid.uuid4())

    session = await session_service.get_session(
        app_name=APP_NAME,
        user_id=user_id,
        session_id=session_id,
    )
    if session is None:
        await session_service.create_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id,
        )

    reply_parts: list[str] = []
    try:
        print("body.message", body.message)
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=genai_types.Content(
                role="user",
                parts=[genai_types.Part(text=body.message)],
            ),
        ):
            if event.is_final_response() and event.content and event.content.parts:
                for part in event.content.parts:
                    text = getattr(part, "text", None)
                    if text:
                        reply_parts.append(text)
    except BaseException as exc:
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            raise
        if isinstance(exc, BaseExceptionGroup):
            detail = "; ".join(str(e) for e in exc.exceptions)
        else:
            detail = str(exc)
        raise HTTPException(
            status_code=502,
            detail=f"Agent failed: {detail}",
        ) from exc

    reply = "\n".join(reply_parts).strip()
    if not reply:
        raise HTTPException(
            status_code=502,
            detail="The agent returned an empty response.",
        )

    return ChatResponse(reply=reply, session_id=session_id)


_frontend_dist = ROOT_DIR / "frontend" / "dist"
if _frontend_dist.is_dir():
    app.frontend("/", directory=str(_frontend_dist))
