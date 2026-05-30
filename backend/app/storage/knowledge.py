"""Storage for markdown knowledge notes.

Notes live as ``<id>.md`` files under ``settings.knowledge_dir`` with YAML
frontmatter (id, title, tags, created_at, updated_at) followed by a markdown
body. See /docs/SCHEMA.md for the on-disk format.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

import frontmatter

from app.config import get_settings
from app.models import KnowledgeNote, SearchHit
from app.storage._io import atomic_write_text

_TERM = re.compile(r"[a-z0-9]+")
_SNIPPET_LEN = 200


def _knowledge_dir() -> Path:
    return get_settings().knowledge_dir


def _note_path(note_id: str) -> Path:
    return _knowledge_dir() / f"{note_id}.md"


def list_knowledge_ids() -> list[str]:
    """Return the ids (file stems) of all stored knowledge notes."""
    directory = _knowledge_dir()
    if not directory.exists():
        return []
    return sorted(p.stem for p in directory.glob("*.md"))


def read_knowledge_note(note_id: str) -> KnowledgeNote:
    """Load a single knowledge note by id.

    Args:
        note_id: Identifier matching the file stem (``<note_id>.md``).

    Returns:
        The parsed :class:`KnowledgeNote`.

    Raises:
        FileNotFoundError: If no matching note file exists.
    """
    path = _note_path(note_id)
    if not path.exists():
        raise FileNotFoundError(f"Knowledge note not found: {note_id}")
    post = frontmatter.loads(path.read_text(encoding="utf-8"))
    meta = post.metadata
    return KnowledgeNote(
        id=str(meta.get("id", note_id)),
        title=str(meta.get("title", note_id)),
        tags=list(meta.get("tags", []) or []),
        created_at=meta.get("created_at"),
        updated_at=meta.get("updated_at"),
        body=post.content,
    )


def write_knowledge_note(note: KnowledgeNote) -> None:
    """Persist a knowledge note to disk as a markdown file.

    Serialized as YAML frontmatter + body to
    ``settings.knowledge_dir / f"{note.id}.md"`` (atomic write).
    """
    post = frontmatter.Post(note.body)
    post["id"] = note.id
    post["title"] = note.title
    post["tags"] = note.tags
    post["created_at"] = note.created_at.isoformat()
    if note.updated_at is not None:
        post["updated_at"] = note.updated_at.isoformat()
    atomic_write_text(_note_path(note.id), frontmatter.dumps(post) + "\n")


def upsert_knowledge_note(title: str, content: str, tags: list[str]) -> KnowledgeNote:
    """Create or update a note keyed by the slug of its title.

    Writing a note whose title slugifies to an existing id overwrites that
    note (preserving its original ``created_at``); otherwise a new note is
    created.

    Args:
        title: Human-readable title; its slug becomes the note id.
        content: Markdown body.
        tags: Free-form tags.

    Returns:
        The written :class:`KnowledgeNote`.
    """
    from app.storage.ids import slugify

    note_id = slugify(title)
    now = datetime.now(timezone.utc)
    created_at = now
    if _note_path(note_id).exists():
        # Preserve the original creation time on update.
        created_at = read_knowledge_note(note_id).created_at
    note = KnowledgeNote(
        id=note_id,
        title=title,
        tags=tags,
        created_at=created_at,
        updated_at=now,
        body=content,
    )
    write_knowledge_note(note)
    return note


def _tokenize(text: str) -> list[str]:
    """Lowercase and split text into alphanumeric terms."""
    return _TERM.findall(text.lower())


def _make_snippet(body: str, terms: set[str]) -> str:
    """Return a short excerpt of ``body`` around the first matching term."""
    if not body:
        return ""
    lower = body.lower()
    pos = -1
    for term in terms:
        found = lower.find(term)
        if found != -1 and (pos == -1 or found < pos):
            pos = found
    if pos == -1:
        snippet = body[:_SNIPPET_LEN]
        return snippet + ("…" if len(body) > _SNIPPET_LEN else "")
    start = max(0, pos - _SNIPPET_LEN // 2)
    end = min(len(body), start + _SNIPPET_LEN)
    snippet = body[start:end].strip()
    prefix = "…" if start > 0 else ""
    suffix = "…" if end < len(body) else ""
    return f"{prefix}{snippet}{suffix}"


def search_knowledge_notes(query: str, limit: int = 10) -> list[SearchHit]:
    """Keyword search over knowledge notes (title, tags, body).

    Scoring is a simple weighted term-frequency match: title hits count ×3,
    tag hits ×2, and body hits ×1. Notes with no match are excluded. No
    embeddings — fast and ARM-friendly.

    Args:
        query: Free-text query; split into lowercase terms.
        limit: Maximum number of hits to return.

    Returns:
        Hits sorted by score (desc), then title, capped at ``limit``.
    """
    terms = set(_tokenize(query))
    if not terms:
        return []

    hits: list[SearchHit] = []
    for note_id in list_knowledge_ids():
        note = read_knowledge_note(note_id)
        title_terms = _tokenize(note.title)
        tag_terms = _tokenize(" ".join(note.tags))
        body_terms = _tokenize(note.body)
        score = 0
        for term in terms:
            score += 3 * title_terms.count(term)
            score += 2 * tag_terms.count(term)
            score += 1 * body_terms.count(term)
        if score > 0:
            hits.append(
                SearchHit(
                    id=note.id,
                    title=note.title,
                    tags=note.tags,
                    score=score,
                    snippet=_make_snippet(note.body, terms),
                )
            )

    hits.sort(key=lambda h: (-h.score, h.title))
    return hits[:limit]
