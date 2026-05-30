# Actionable Data Schema

Actionable is **local-first**: all data lives as plain files on disk so it
stays portable, diffable, and editable by hand.

- **Knowledge notes** → markdown files (`data/knowledge/<id>.md`)
- **Projects & actions** → JSON files (`data/projects/<id>.json`)

These formats map directly onto the Pydantic models in
[`backend/app/models.py`](../backend/app/models.py).

---

## 1. Knowledge note (markdown)

A knowledge note is a markdown file with a **YAML frontmatter** block
followed by a free-form markdown **body**.

### Frontmatter fields

| Field        | Type            | Required | Description                          |
| ------------ | --------------- | -------- | ------------------------------------ |
| `id`         | string          | yes      | Unique id; matches the file stem.    |
| `title`      | string          | yes      | Note title.                          |
| `tags`       | list of strings | no       | Free-form tags (default `[]`).       |
| `created_at` | datetime (ISO)  | yes      | Creation timestamp, UTC.             |

Everything after the closing `---` is the markdown `body`.

### Example — `data/knowledge/note-raspberry-pi-setup.md`

```markdown
---
id: note-raspberry-pi-setup
title: Raspberry Pi Setup Notes
tags:
  - hardware
  - homelab
created_at: 2026-05-30T09:15:00Z
---

# Raspberry Pi Setup Notes

Running Actionable on a Pi 5:

- Use the 64-bit OS for ARM compatibility.
- `docker compose up` brings the backend online on port 8000.
```

---

## 2. Project (JSON)

A project is a goal-oriented container. Its JSON file embeds the list of
its actions.

### Project fields

| Field         | Type                       | Required | Description                          |
| ------------- | -------------------------- | -------- | ------------------------------------ |
| `id`          | string                     | yes      | Unique project id; file stem.        |
| `title`       | string                     | yes      | Short project name.                  |
| `description` | string                     | no       | Longer context (default `""`).       |
| `status`      | enum: `draft`/`active`/`done` | no    | Lifecycle state (default `active`).  |
| `created_at`  | datetime (ISO)             | yes      | Creation timestamp, UTC.             |
| `actions`     | list of Action             | no       | Nested actions (default `[]`).       |

### Action fields

| Field            | Type                          | Required | Description                                |
| ---------------- | ----------------------------- | -------- | ------------------------------------------ |
| `id`             | string                        | yes      | Unique action id.                          |
| `project_id`     | string                        | yes      | Id of the owning project.                  |
| `action`         | string                        | yes      | What to do, phrased as a verb.             |
| `done_statement` | string                        | yes      | Observable condition that means "done".    |
| `timeframe`      | string                        | yes      | Human time estimate/window (e.g. "today"). |
| `status`         | enum: `draft`/`active`/`done` | no       | Lifecycle state (default `draft`).         |
| `created_at`     | datetime (ISO)                | yes      | Creation timestamp, UTC.                   |

### Example — `data/projects/proj-launch-actionable.json`

```json
{
  "id": "proj-launch-actionable",
  "title": "Launch Actionable v0",
  "description": "Get the local-first dashboard running end to end.",
  "status": "active",
  "created_at": "2026-05-30T09:00:00Z",
  "actions": [
    {
      "id": "act-health-endpoint",
      "project_id": "proj-launch-actionable",
      "action": "Verify the /health endpoint responds",
      "done_statement": "GET /health returns {\"status\": \"ok\"} with HTTP 200",
      "timeframe": "today",
      "status": "active",
      "created_at": "2026-05-30T09:05:00Z"
    }
  ]
}
```
