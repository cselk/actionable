"""Storage stubs for JSON project files.

Projects live as `<id>.json` files under ``settings.projects_dir``. Each
file holds a project object with its nested actions. See /docs/SCHEMA.md
for the on-disk shape.
"""

from __future__ import annotations

from app.models import Project


def read_project(project_id: str) -> Project:
    """Load a single project (with its actions) by id.

    Args:
        project_id: Identifier matching the file stem (``<project_id>.json``).

    Returns:
        The parsed :class:`Project`.

    Raises:
        FileNotFoundError: If no matching project file exists.
    """
    # TODO: Phase 1 — read settings.projects_dir / f"{project_id}.json" and
    # validate it into a Project model.
    raise NotImplementedError("read_project is a Phase 1 stub")


def write_project(project: Project) -> None:
    """Persist a project (with its actions) to disk as JSON.

    Args:
        project: The project to write to
            ``settings.projects_dir / f"{project.id}.json"``.
    """
    # TODO: Phase 1 — serialize the model to JSON and write atomically to
    # settings.projects_dir.
    raise NotImplementedError("write_project is a Phase 1 stub")
