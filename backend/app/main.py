"""FastAPI application entry point.

Serves the JSON API under ``/api`` and the static frontend at ``/``.
Run with::

    uvicorn app.main:app --reload
"""
from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from . import models  # noqa: F401 (ensure models are imported for create_all)
from .config import FRONTEND_DIR
from .database import Base, engine, ensure_schema
from .routers import auth, games, profiles

# Without this, INFO records (e.g. mailer.py logging an email that couldn't
# be sent because no SMTP is configured) are silently dropped: the logging
# module's own default only surfaces WARNING and above.
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")

ensure_schema()
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Papparapa", description="Logic games for kids")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(profiles.router, prefix="/api")
app.include_router(games.router, prefix="/api")


@app.get("/api/health")
def health():
    return {"status": "ok"}


# The frontend is mounted last so that /api/* routes take precedence.
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
