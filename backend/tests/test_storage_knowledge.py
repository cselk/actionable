"""Tests for the knowledge-note storage layer."""

from __future__ import annotations

import pytest

from app.storage import knowledge
from app.storage.ids import slugify, unique_slug


def test_write_read_round_trip() -> None:
    note = knowledge.upsert_knowledge_note(
        "My First Note", "Hello **world**.", ["intro", "demo"]
    )
    loaded = knowledge.read_knowledge_note(note.id)
    assert loaded.id == "my-first-note"
    assert loaded.title == "My First Note"
    assert loaded.tags == ["intro", "demo"]
    assert loaded.body.strip() == "Hello **world**."
    assert loaded.created_at == note.created_at
    assert loaded.updated_at is not None


def test_upsert_overwrites_same_title_preserving_created_at() -> None:
    first = knowledge.upsert_knowledge_note("Same Title", "v1", [])
    second = knowledge.upsert_knowledge_note("Same Title", "v2", ["edited"])
    assert first.id == second.id
    assert knowledge.list_knowledge_ids() == ["same-title"]
    loaded = knowledge.read_knowledge_note(second.id)
    assert loaded.body.strip() == "v2"
    assert loaded.tags == ["edited"]
    assert loaded.created_at == first.created_at


def test_missing_note_raises() -> None:
    with pytest.raises(FileNotFoundError):
        knowledge.read_knowledge_note("does-not-exist")


def test_slugify_and_unique_slug() -> None:
    assert slugify("Launch v0!") == "launch-v0"
    assert slugify("   ") == "untitled"
    assert unique_slug("Launch v0", {"launch-v0"}) == "launch-v0-2"
    assert unique_slug("Launch v0", {"launch-v0", "launch-v0-2"}) == "launch-v0-3"
