"""Low-level filesystem helpers shared by the storage modules.

Writes go through an atomic temp-file + ``os.replace`` so a crash mid-write
can never leave a half-written (corrupt) note or project file behind.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path


def ensure_dir(path: Path) -> None:
    """Create ``path`` (and parents) if it does not already exist."""
    path.mkdir(parents=True, exist_ok=True)


def atomic_write_text(path: Path, text: str) -> None:
    """Write ``text`` to ``path`` atomically.

    The data is written to a temporary file in the same directory and then
    moved into place with ``os.replace`` (atomic on POSIX), so readers never
    observe a partially written file.

    Args:
        path: Destination file path.
        text: Full file contents to write (UTF-8).
    """
    ensure_dir(path.parent)
    # Use a temp file in the same directory so os.replace stays on one fs.
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, path)
    except BaseException:
        # Clean up the temp file on any failure before re-raising.
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise
