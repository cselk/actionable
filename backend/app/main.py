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


# TODO: Phase 1 — mount knowledge/project read & write routes here.
# TODO: Phase 2+ — mount the MCP server so Claude can access this data.
