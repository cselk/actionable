"""Tests for keyword search over knowledge notes."""

from __future__ import annotations

from app.storage import knowledge


def _seed() -> None:
    knowledge.upsert_knowledge_note(
        "Raspberry Pi setup", "Notes about the homelab server.", ["hardware"]
    )
    knowledge.upsert_knowledge_note(
        "Cooking", "A recipe that mentions raspberry jam once.", ["food"]
    )
    knowledge.upsert_knowledge_note(
        "Unrelated", "Nothing to see here.", ["misc"]
    )


def test_title_outranks_body() -> None:
    _seed()
    hits = knowledge.search_knowledge_notes("raspberry")
    assert [h.id for h in hits] == ["raspberry-pi-setup", "cooking"]
    assert hits[0].score > hits[1].score


def test_zero_score_notes_excluded() -> None:
    _seed()
    ids = {h.id for h in knowledge.search_knowledge_notes("raspberry")}
    assert "unrelated" not in ids


def test_tag_match_counts() -> None:
    _seed()
    hits = knowledge.search_knowledge_notes("hardware")
    assert hits and hits[0].id == "raspberry-pi-setup"


def test_snippet_contains_term() -> None:
    _seed()
    hit = knowledge.search_knowledge_notes("homelab")[0]
    assert "homelab" in hit.snippet.lower()


def test_limit_respected() -> None:
    _seed()
    assert len(knowledge.search_knowledge_notes("raspberry", limit=1)) == 1


def test_empty_query_returns_nothing() -> None:
    _seed()
    assert knowledge.search_knowledge_notes("   ") == []
