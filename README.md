# Actionable

A local-first, AI-powered personal dashboard. Your knowledge lives as
markdown notes and your projects/actions as JSON — all on your own machine.
A FastAPI backend serves this data and (in later phases) exposes it to
Claude through an MCP server.

> **Status: Phase 0 — Setup.** This repo is currently a clean, runnable
> skeleton: a FastAPI backend with a `/health` endpoint, the data schema,
> and Docker tooling. AI, MCP, voice, and the frontend UI are not built yet.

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

## Project layout

```
.
├── backend/            FastAPI app (Python 3.11+)
│   ├── app/
│   │   ├── main.py     FastAPI instance + /health
│   │   ├── config.py   Env-driven settings
│   │   ├── models.py   Pydantic models: Project, Action, KnowledgeNote
│   │   └── storage/    Read/write stubs (Phase 1)
│   ├── Dockerfile
│   └── requirements.txt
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
| **0** | **Setup (this repo): structure, FastAPI skeleton, schema, Docker.**   |
| 1     | Storage layer: real read/write for knowledge notes and project JSON.  |
| 2     | MCP server exposing the data + Claude integration.                    |
| 3     | AI features: capture, organize, and surface actions intelligently.    |
| 4     | Voice pipeline: speech-to-text capture and spoken responses.          |
| 5     | Frontend dashboard UI.                                                 |
| 6     | Polish: auth, packaging, deployment hardening for the Pi.             |

## License

TBD.
