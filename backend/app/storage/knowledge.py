"""Storage stubs for markdown knowledge notes.

Notes live as `<id>.md` files under ``settings.knowledge_dir`` with YAML
frontmatter (id, title, tags, created_at) followed by a markdown body.
See /docs/SCHEMA.md for the on-disk format.
"""

from __future__ import annotations

from app.models import KnowledgeNote


def read_knowledge_note(note_id: str) -> KnowledgeNote:
    """Load a single knowledge note by id.

    Args:
        note_id: Identifier matching the file stem (``<note_id>.md``).

    Returns:
        The parsed :class:`KnowledgeNote`.

    Raises:
        FileNotFoundError: If no matching note file exists.
    """
    # TODO: Phase 1 — read settings.knowledge_dir / f"{note_id}.md",
    # parse YAML frontmatter into fields, and the remainder into `body`.
    raise NotImplementedError("read_knowledge_note is a Phase 1 stub")


def write_knowledge_note(note: KnowledgeNote) -> None:
    """Persist a knowledge note to disk as a markdown file.

    Args:
        note: The note to write. Serialized as YAML frontmatter + body to
            ``settings.knowledge_dir / f"{note.id}.md"``.
    """
    # TODO: Phase 1 — render frontmatter from the model fields, append the
    # body, and write atomically to settings.knowledge_dir.
    raise NotImplementedError("write_knowledge_note is a Phase 1 stub")
