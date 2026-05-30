"""Tests for the project/action storage layer."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from app.storage import projects


def test_create_and_read_project_persists_goal() -> None:
    project = projects.create_project(
        "Launch v0", description="Ship it", goal="Be live by Friday"
    )
    assert project.id == "launch-v0"
    loaded = projects.read_project(project.id)
    assert loaded.goal == "Be live by Friday"
    assert loaded.description == "Ship it"
    assert loaded.actions == []


def test_create_action_embeds_and_links() -> None:
    project = projects.create_project("Linkage")
    action = projects.create_action_in_project(
        project.id, "Write tests", "Tests pass", "today"
    )
    assert action.project_id == project.id
    assert action.status.value == "draft"
    loaded = projects.read_project(project.id)
    assert len(loaded.actions) == 1
    assert loaded.actions[0].id == action.id


def test_update_action_partial_update() -> None:
    project = projects.create_project("Updates")
    action = projects.create_action_in_project(
        project.id, "Do thing", "Thing done", "today"
    )
    updated = projects.update_action_in_project(
        action.id, {"status": "active", "timeframe": "this week"}
    )
    assert updated.status.value == "active"
    assert updated.timeframe == "this week"
    assert updated.action == "Do thing"  # unchanged
    assert updated.updated_at is not None


def test_update_action_rejects_unknown_field() -> None:
    project = projects.create_project("Reject")
    action = projects.create_action_in_project(
        project.id, "Do thing", "Thing done", "today"
    )
    with pytest.raises(ValueError):
        projects.update_action_in_project(action.id, {"project_id": "other"})


def test_update_action_rejects_invalid_status() -> None:
    project = projects.create_project("Bad status")
    action = projects.create_action_in_project(
        project.id, "Do thing", "Thing done", "today"
    )
    with pytest.raises(ValidationError):
        projects.update_action_in_project(action.id, {"status": "nope"})


def test_update_missing_action_raises() -> None:
    with pytest.raises(KeyError):
        projects.update_action_in_project("ghost-a01", {"status": "done"})


def test_create_action_requires_nonempty_fields() -> None:
    project = projects.create_project("Validation")
    with pytest.raises(ValidationError):
        projects.create_action_in_project(project.id, "", "done", "today")


def test_list_projects_status_filter() -> None:
    projects.create_project("A")
    projects.create_project("B")
    assert len(projects.list_projects()) == 2
    assert len(projects.list_projects(status="active")) == 2
    assert len(projects.list_projects(status="done")) == 0


def test_atomic_write_leaves_no_temp_files(data_dir: Path) -> None:
    projects.create_project("Clean")
    leftovers = list((data_dir / "projects").glob("*.tmp"))
    assert leftovers == []
