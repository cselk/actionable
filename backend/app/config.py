"""Application configuration.

Settings are read from environment variables with sensible defaults so the
app runs out of the box (locally or in Docker) without extra setup.
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

# Load variables from a local .env file if present. In Docker, real
# environment variables take precedence and this is simply a no-op.
load_dotenv()


class Settings:
    """Runtime configuration sourced from environment variables.

    Attributes:
        app_name: Human-readable application name.
        host: Interface uvicorn binds to.
        port: TCP port the API listens on.
        data_dir: Root directory holding all local data.
        knowledge_dir: Directory of markdown knowledge notes.
        projects_dir: Directory of JSON project/action files.
    """

    def __init__(self) -> None:
        self.app_name: str = os.getenv("APP_NAME", "Actionable")
        self.host: str = os.getenv("HOST", "0.0.0.0")
        self.port: int = int(os.getenv("PORT", "8000"))

        self.data_dir: Path = Path(os.getenv("DATA_DIR", "./data")).resolve()
        self.knowledge_dir: Path = Path(
            os.getenv("KNOWLEDGE_DIR", str(self.data_dir / "knowledge"))
        ).resolve()
        self.projects_dir: Path = Path(
            os.getenv("PROJECTS_DIR", str(self.data_dir / "projects"))
        ).resolve()


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (read once per process)."""
    return Settings()
