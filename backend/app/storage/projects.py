"""Storage for JSON project files.

Projects live as ``<id>.json`` files under ``settings.projects_dir``. Each
file holds one project object with its nested actions. See /docs/SCHEMA.md
for the on-disk shape.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from app.config import get_settings
from app.models import Action, ActionStatus, Project
from app.storage._io import atomic_write_text
from app.storage.ids import unique_slug

# Fields on an Action that update_action is allowed to modify.
_UPDATABLE_ACTION_FIELDS = {"status", "timeframe", "done_statement", "action"}


def _projects_dir() -> Path:
    return get_settings().projects_dir


def _project_path(project_id: str) -> Path:
    return _projects_dir() / f"{project_id}.json"


def list_project_ids() -> list[str]:
    """Return the ids (file stems) of all stored projects."""
    directory = _projects_dir()
    if not directory.exists():
        return []
    return sorted(p.stem for p in directory.glob("*.json"))


def read_project(project_id: str) -> Project:
    """Load a single project (with its embedded actions) by id.

    Args:
        project_id: Identifier matching the file stem (``<project_id>.json``).

    Returns:
        The parsed :class:`Project`.

    Raises:
        FileNotFoundError: If no matching project file exists.
    """
    path = _project_path(project_id)
    if not path.exists():
        raise FileNotFoundError(f"Project not found: {project_id}")
    return Project.model_validate_json(path.read_text(encoding="utf-8"))


def write_project(project: Project) -> None:
    """Persist a project (with its actions) to disk as JSON (atomic write)."""
    atomic_write_text(
        _project_path(project.id), project.model_dump_json(indent=2) + "\n"
    )


def list_projects(status: Optional[str] = None) -> list[Project]:
    """List all projects, optionally filtered by status.

    Args:
        status: If given, only return projects whose status matches
            (``draft``/``active``/``done``).

    Returns:
        Projects sorted by creation time (newest first).
    """
    projects = [read_project(pid) for pid in list_project_ids()]
    if status is not None:
        projects = [p for p in projects if p.status.value == status]
    projects.sort(key=lambda p: p.created_at, reverse=True)
    return projects


def create_project(name: str, description: str = "", goal: str = "") -> Project:
    """Create and persist a new project.

    Args:
        name: Project name (becomes the title; its slug becomes the id).
        description: Optional longer context.
        goal: Optional desired outcome.

    Returns:
        The created :class:`Project`.
    """
    now = datetime.now(timezone.utc)
    project = Project(
        id=unique_slug(name, list_project_ids()),
        title=name,
        description=description,
        goal=goal,
        created_at=now,
        updated_at=now,
    )
    write_project(project)
    return project


def _next_action_id(project: Project) -> str:
    """Return the next ``<project_id>-aNN`` action id for a project."""
    return f"{project.id}-a{len(project.actions) + 1:02d}"


def create_action_in_project(
    project_id: str,
    action: str,
    done_statement: str,
    timeframe: str,
) -> Action:
    """Create a draft action inside a project and persist it.

    Args:
        project_id: Owning project id.
        action: What to do (non-empty).
        done_statement: Observable completion condition (non-empty).
        timeframe: Human time estimate/window (non-empty).

    Returns:
        The created :class:`Action` (status defaults to ``draft``).

    Raises:
        FileNotFoundError: If the project does not exist.
        pydantic.ValidationError: If any required field is empty.
    """
    project = read_project(project_id)
    now = datetime.now(timezone.utc)
    new_action = Action(
        id=_next_action_id(project),
        project_id=project_id,
        action=action,
        done_statement=done_statement,
        timeframe=timeframe,
        status=ActionStatus.DRAFT,
        created_at=now,
        updated_at=now,
    )
    project.actions.append(new_action)
    project.updated_at = now
    write_project(project)
    return new_action


def update_action_in_project(action_id: str, fields: dict[str, Any]) -> Action:
    """Update an existing action by id, scanning projects to locate it.

    Only ``status``, ``timeframe``, ``done_statement`` and ``action`` may be
    updated; any other key is rejected. The full action is re-validated after
    applying changes so model invariants (e.g. non-empty fields, valid
    status) continue to hold.

    Args:
        action_id: Id of the action to update.
        fields: Partial field updates.

    Returns:
        The updated :class:`Action`.

    Raises:
        KeyError: If no action with ``action_id`` exists.
        ValueError: If ``fields`` contains a non-updatable key.
        pydantic.ValidationError: If the resulting action is invalid.
    """
    unknown = set(fields) - _UPDATABLE_ACTION_FIELDS
    if unknown:
        raise ValueError(
            f"Cannot update field(s): {', '.join(sorted(unknown))}. "
            f"Allowed: {', '.join(sorted(_UPDATABLE_ACTION_FIELDS))}."
        )

    for project_id in list_project_ids():
        project = read_project(project_id)
        for idx, existing in enumerate(project.actions):
            if existing.id == action_id:
                now = datetime.now(timezone.utc)
                # Merge onto a dump and re-validate so the whole action is
                # checked (non-empty fields, valid status) before writing.
                data = existing.model_dump()
                data.update(fields)
                data["updated_at"] = now
                updated = Action.model_validate(data)
                project.actions[idx] = updated
                project.updated_at = now
                write_project(project)
                return updated

    raise KeyError(f"Action not found: {action_id}")
