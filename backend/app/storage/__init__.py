"""Storage layer for Actionable.

Reads and writes local files: markdown knowledge notes and JSON project
files. Phase 0 ships typed stubs only — no real I/O yet.
"""

from app.storage.knowledge import read_knowledge_note, write_knowledge_note
from app.storage.projects import read_project, write_project

__all__ = [
    "read_knowledge_note",
    "write_knowledge_note",
    "read_project",
    "write_project",
]
