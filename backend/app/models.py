"""Pydantic data models for Actionable.

These mirror the on-disk schema documented in /docs/SCHEMA.md:
  - Knowledge notes are stored as markdown files with YAML frontmatter.
  - Projects and their actions are stored as JSON files.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class ActionStatus(str, Enum):
    """Lifecycle state shared by projects and actions."""

    DRAFT = "draft"
    ACTIVE = "active"
    DONE = "done"


class Action(BaseModel):
    """A single, concrete next step belonging to a project.

    The `done_statement` captures what "done" looks like, and `timeframe`
    is a free-form human estimate (e.g. "today", "this week", "30 min").
    """

    id: str = Field(..., description="Unique action identifier.")
    project_id: str = Field(..., description="ID of the owning project.")
    action: str = Field(
        ..., min_length=1, description="What to do, phrased as a verb."
    )
    done_statement: str = Field(
        ...,
        min_length=1,
        description="Observable condition that means this action is complete.",
    )
    timeframe: str = Field(
        ..., min_length=1, description="Human-readable time estimate or window."
    )
    status: ActionStatus = Field(
        default=ActionStatus.DRAFT, description="Current lifecycle state."
    )
    created_at: datetime = Field(..., description="When the action was created (UTC).")
    updated_at: Optional[datetime] = Field(
        default=None, description="When the action was last updated (UTC)."
    )


class Project(BaseModel):
    """A goal-oriented container for related actions."""

    id: str = Field(..., description="Unique project identifier.")
    title: str = Field(..., min_length=1, description="Short project name.")
    description: str = Field(default="", description="Optional longer context.")
    goal: str = Field(
        default="", description="The outcome this project aims to achieve."
    )
    status: ActionStatus = Field(
        default=ActionStatus.ACTIVE, description="Current lifecycle state."
    )
    created_at: datetime = Field(..., description="When the project was created (UTC).")
    updated_at: Optional[datetime] = Field(
        default=None, description="When the project was last updated (UTC)."
    )
    actions: list[Action] = Field(
        default_factory=list, description="Actions belonging to this project."
    )


class KnowledgeNote(BaseModel):
    """A markdown knowledge note: YAML frontmatter plus a markdown body."""

    id: str = Field(..., description="Unique note identifier (also the file stem).")
    title: str = Field(..., min_length=1, description="Note title.")
    tags: list[str] = Field(default_factory=list, description="Free-form tags.")
    created_at: datetime = Field(..., description="When the note was created (UTC).")
    updated_at: Optional[datetime] = Field(
        default=None, description="When the note was last updated (UTC)."
    )
    body: str = Field(default="", description="Markdown body text (after frontmatter).")


class SearchHit(BaseModel):
    """A single ranked result from a keyword search over knowledge notes."""

    id: str = Field(..., description="Note identifier.")
    title: str = Field(..., description="Note title.")
    tags: list[str] = Field(default_factory=list, description="Note tags.")
    score: int = Field(..., description="Relevance score (higher is better).")
    snippet: str = Field(
        default="", description="Short excerpt of the body around a match."
    )
