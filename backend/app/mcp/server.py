"""actionable-mcp server: MCP tools over the Actionable storage layer.

Each tool is a thin adapter that validates inputs, calls a storage function,
and returns JSON-serialisable data. Built on the official MCP Python SDK's
``FastMCP`` high-level API; typed signatures + docstrings become the tool
schemas Claude sees.
"""

from __future__ import annotations

from typing import Any, Optional

from mcp.server.fastmcp import FastMCP
from pydantic import ValidationError

from app import storage

mcp = FastMCP("actionable")


def _not_found(message: str) -> dict[str, Any]:
    return {"error": "not_found", "message": message}


def _invalid(message: str) -> dict[str, Any]:
    return {"error": "invalid", "message": message}


# --------------------------------------------------------------------------
# Knowledge tools
# --------------------------------------------------------------------------


@mcp.tool()
def search_knowledge(query: str, limit: int = 10) -> list[dict[str, Any]]:
    """Keyword-search knowledge notes by title, tags and body.

    Returns ranked hits, each with ``id``, ``title``, ``tags``, ``score`` and
    a short ``snippet``. Uses simple weighted term matching (no embeddings).
    """
    hits = storage.search_knowledge_notes(query, limit=limit)
    return [hit.model_dump(mode="json") for hit in hits]


@mcp.tool()
def get_knowledge(id: str) -> dict[str, Any]:
    """Fetch a full knowledge note (frontmatter + markdown body) by id."""
    try:
        return storage.read_knowledge_note(id).model_dump(mode="json")
    except FileNotFoundError:
        return _not_found(f"No knowledge note with id '{id}'.")


@mcp.tool()
def write_knowledge(
    title: str, content: str, tags: Optional[list[str]] = None
) -> dict[str, Any]:
    """Create or update a markdown knowledge note.

    The note id is the slug of ``title``; writing the same title overwrites
    the existing note (its original creation time is preserved).
    """
    try:
        note = storage.upsert_knowledge_note(title, content, tags or [])
        return note.model_dump(mode="json")
    except ValidationError as exc:
        return _invalid(str(exc))


# --------------------------------------------------------------------------
# Project & action tools
# --------------------------------------------------------------------------


@mcp.tool()
def list_projects(filter: Optional[str] = None) -> list[dict[str, Any]]:
    """List projects, optionally filtered by status (draft/active/done)."""
    projects = storage.list_projects(status=filter)
    return [p.model_dump(mode="json") for p in projects]


@mcp.tool()
def get_project(id: str) -> dict[str, Any]:
    """Fetch a project together with its linked actions."""
    try:
        return storage.read_project(id).model_dump(mode="json")
    except FileNotFoundError:
        return _not_found(f"No project with id '{id}'.")


@mcp.tool()
def create_project(
    name: str, description: str = "", goal: str = ""
) -> dict[str, Any]:
    """Create a new project with a name, optional description and goal."""
    try:
        project = storage.create_project(name, description=description, goal=goal)
        return project.model_dump(mode="json")
    except ValidationError as exc:
        return _invalid(str(exc))


@mcp.tool()
def create_action(
    project_id: str, action: str, done_statement: str, timeframe: str
) -> dict[str, Any]:
    """Create a draft action inside a project.

    All of ``action``, ``done_statement`` and ``timeframe`` are required and
    must be non-empty; the action starts in ``draft`` status.
    """
    try:
        new_action = storage.create_action_in_project(
            project_id, action, done_statement, timeframe
        )
        return new_action.model_dump(mode="json")
    except FileNotFoundError:
        return _not_found(f"No project with id '{project_id}'.")
    except ValidationError as exc:
        return _invalid(str(exc))


@mcp.tool()
def update_action(id: str, fields: dict[str, Any]) -> dict[str, Any]:
    """Update an action's status, timeframe, done_statement or action text.

    ``fields`` is a partial map of the updatable keys; any other key is
    rejected. ``status`` must be one of draft/active/done.
    """
    try:
        updated = storage.update_action_in_project(id, fields)
        return updated.model_dump(mode="json")
    except KeyError:
        return _not_found(f"No action with id '{id}'.")
    except (ValueError, ValidationError) as exc:
        return _invalid(str(exc))


# --------------------------------------------------------------------------
# Phase 2 stub
# --------------------------------------------------------------------------


@mcp.tool()
def link_idea(*args: Any, **kwargs: Any) -> dict[str, Any]:
    """Link a free-form idea to a project/action. Not implemented yet."""
    # TODO: Phase 2 — relate captured ideas to existing projects/actions.
    return _invalid("link_idea is not implemented until Phase 2.")
