"""Storage layer for Actionable.

Reads and writes local files: markdown knowledge notes and JSON project
files. Knowledge notes use YAML frontmatter; projects embed their actions.
"""

from app.storage.knowledge import (
    list_knowledge_ids,
    read_knowledge_note,
    search_knowledge_notes,
    upsert_knowledge_note,
    write_knowledge_note,
)
from app.storage.projects import (
    create_action_in_project,
    create_project,
    list_project_ids,
    list_projects,
    read_project,
    update_action_in_project,
    write_project,
)

__all__ = [
    # knowledge
    "list_knowledge_ids",
    "read_knowledge_note",
    "search_knowledge_notes",
    "upsert_knowledge_note",
    "write_knowledge_note",
    # projects
    "create_action_in_project",
    "create_project",
    "list_project_ids",
    "list_projects",
    "read_project",
    "update_action_in_project",
    "write_project",
]
