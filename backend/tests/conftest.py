"""Shared test fixtures.

Each test runs against an isolated temporary data directory so nothing
touches the real ``./data`` tree.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from app.config import get_settings


@pytest.fixture(autouse=True)
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the app's settings at a fresh temp data dir for each test."""
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path / "knowledge"))
    monkeypatch.setenv("PROJECTS_DIR", str(tmp_path / "projects"))
    # Settings are cached, so drop the cache to pick up the env above.
    get_settings.cache_clear()
    yield tmp_path
    get_settings.cache_clear()
