"""Validation findings and packaged schemas."""

from __future__ import annotations

import json
from dataclasses import dataclass
from importlib.resources import files
from typing import Any


@dataclass(frozen=True, order=True)
class Issue:
    """One deterministic validation finding: a JSON location (``$.color.text``) and a message.

    The same shape as HandbookForge's ``Issue``; a forge maps it to a CoreForge ``Problem``.
    """

    location: str
    message: str

    def __str__(self) -> str:
        return f"{self.location}: {self.message}"


def load_packaged_schema(name: str) -> dict[str, Any]:
    """A JSON schema shipped in ``src/designforge/schemas/``."""

    try:
        text = files("designforge").joinpath("schemas", name).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"packaged schema not found or unreadable: {name}") from exc
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError(f"packaged schema {name} is not a JSON object")
    return data
