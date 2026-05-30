"""Actionable FastAPI application entrypoint."""

from __future__ import annotations

from fastapi import FastAPI

from app.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Local-first, AI-powered personal dashboard.",
    version="0.0.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe. Returns a simple OK status."""
    return {"status": "ok"}


# The storage layer (app.storage) is exposed to Claude via the standalone
# actionable-mcp server — run with `python -m app.mcp` (stdio). See README.
# TODO: Phase 3+ — add HTTP routes here if/when the frontend needs them.
