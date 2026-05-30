# Actionable

A local-first, AI-powered personal dashboard. Your knowledge lives as
markdown notes and your projects/actions as JSON — all on your own machine.
A FastAPI backend serves this data and (in later phases) exposes it to
Claude through an MCP server.

> **Status: Phase 1 — MCP Core.** The storage layer is implemented (local
> markdown + JSON) and exposed to Claude via the `actionable-mcp` MCP server
> (stdio). The FastAPI `/health` endpoint still runs. AI/semantic search,
> voice, the frontend UI, and `link_idea` are not built yet.

## Prerequisites

- **Docker** with the Compose plugin (`docker compose`) — the only
  requirement to run it.
- *Optional, for local non-Docker runs:* **Python 3.11+**.

Designed to be ARM-friendly, so it runs on a Raspberry Pi as well as a
regular desktop.

## Run with Docker (one command)

```bash
docker compose up --build
```

Then check it's alive:

```bash
curl http://localhost:8000/health
# {"status":"ok"}
```

Configuration is optional — copy `.env.example` to `.env` to override any
defaults (e.g. `PORT`).

## Run locally without Docker

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API reads settings from environment variables (or a root `.env`); see
`.env.example` for the full list.

## MCP server (use it from Claude Desktop)

The `actionable-mcp` server exposes the local data to Claude over **stdio**.
It shares the same storage layer and reads the same `./data` directory as
the backend.

Install dependencies (as in "Run locally" above), then add this to your
`claude_desktop_config.json` (use absolute paths):

```json
{
  "mcpServers": {
    "actionable": {
      "command": "/abs/path/to/actionable/backend/.venv/bin/python",
      "args": ["-m", "app.mcp"],
      "cwd": "/abs/path/to/actionable/backend",
      "env": { "DATA_DIR": "/abs/path/to/actionable/data" }
    }
  }
}
```

Restart Claude Desktop and the `actionable` tools will appear. Available
tools: `search_knowledge`, `get_knowledge`, `write_knowledge`,
`list_projects`, `get_project`, `create_project`, `create_action`,
`update_action` (plus a `link_idea` stub reserved for Phase 2).

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest -q
```

## Project layout

```
.
├── backend/            FastAPI app (Python 3.11+)
│   ├── app/
│   │   ├── main.py     FastAPI instance + /health
│   │   ├── config.py   Env-driven settings
│   │   ├── models.py   Pydantic models: Project, Action, KnowledgeNote
│   │   ├── storage/    Local md/json read/write + keyword search
│   │   └── mcp/        actionable-mcp server (python -m app.mcp)
│   ├── tests/          Pytest unit tests
│   ├── Dockerfile
│   ├── requirements.txt
│   └── requirements-dev.txt
├── data/
│   ├── knowledge/      Markdown knowledge notes (you create these)
│   └── projects/       JSON project/action files (you create these)
├── frontend/           Placeholder — built in a later phase
├── docs/
│   └── SCHEMA.md       On-disk data format + examples
├── docker-compose.yml
├── .env.example
└── .gitignore
```

The on-disk data format is documented in [`docs/SCHEMA.md`](docs/SCHEMA.md).

## Roadmap

| Phase | Focus                                                                 |
| ----- | --------------------------------------------------------------------- |
| 0     | Setup: structure, FastAPI skeleton, schema, Docker. ✅                 |
| **1** | **MCP Core: storage layer + actionable-mcp server (CRUD tools). ✅**   |
| 2     | `link_idea`, semantic/embedding search, smarter retrieval.            |
| 3     | AI features: capture, organize, and surface actions intelligently.    |
| 4     | Voice pipeline: speech-to-text capture and spoken responses.          |
| 5     | Frontend dashboard UI.                                                 |
| 6     | Polish: auth, packaging, deployment hardening for the Pi.             |

## License

TBD.
