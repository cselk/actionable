"""Human-readable ID generation for notes and projects.

IDs are slugs derived from a title/name (e.g. "Launch v0" -> "launch-v0"),
with a numeric suffix appended on collision ("launch-v0-2"). Slugs keep the
on-disk files diffable and editable by hand, matching the local-first ethos.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

_NON_ALNUM = re.compile(r"[^a-z0-9]+")


def slugify(text: str) -> str:
    """Convert arbitrary text into a lowercase, dash-separated slug.

    Falls back to ``"untitled"`` if the input has no alphanumeric content.
    """
    slug = _NON_ALNUM.sub("-", text.strip().lower()).strip("-")
    return slug or "untitled"


def unique_slug(base: str, existing_ids: Iterable[str]) -> str:
    """Return a slug for ``base`` that does not collide with ``existing_ids``.

    Appends ``-2``, ``-3``, ... until an unused id is found.

    Args:
        base: The raw text to slugify.
        existing_ids: Ids already in use.
    """
    existing = set(existing_ids)
    slug = slugify(base)
    if slug not in existing:
        return slug
    i = 2
    while f"{slug}-{i}" in existing:
        i += 1
    return f"{slug}-{i}"
