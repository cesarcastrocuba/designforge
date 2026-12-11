"""Themes: named sets of design tokens that every generator in :mod:`designforge.design` reads.

DesignForge is built for several selectable themes from the start (``DF-DEC-001``). A theme is a
folder with a ``theme.json`` (``id``, ``title``, ``description``) and a ``tokens.json`` that
validates against ``schemas/design-tokens.schema.json``. The packaged themes live under
``src/designforge/themes/``; a forge or a book may also point at a theme folder of its own.

The active theme is a context variable: :func:`use_theme` selects one for a block, and every
generator called inside it (``book_theme_css()``, ``docx_values()``...) uses its tokens. Without
a selection the default theme, ``handbook``, is used, so existing callers keep their output.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

DEFAULT_THEME = "handbook"

_ACTIVE: ContextVar[str | Path] = ContextVar("designforge_theme", default=DEFAULT_THEME)


@dataclass(frozen=True)
class Theme:
    """A theme's identity, read from its ``theme.json``."""

    id: str
    title: str
    description: str
    path: Path


def _packaged_root() -> Path:
    return Path(str(files("designforge").joinpath("themes")))


def theme_dir(theme: str | Path | None = None) -> Path:
    """The folder of a theme: a packaged theme id, a folder path, or the active theme."""

    selected = _ACTIVE.get() if theme is None else theme
    if isinstance(selected, Path):
        folder = selected
    else:
        folder = _packaged_root() / selected
        if not folder.is_dir():
            known = ", ".join(t.id for t in list_themes()) or "none"
            raise ValueError(f"unknown theme {selected!r}; packaged themes: {known}")
    if not (folder / "tokens.json").is_file():
        raise ValueError(f"theme folder {folder} has no tokens.json")
    return folder


def load_theme(theme: str | Path | None = None) -> Theme:
    """The ``theme.json`` of a theme (see :func:`theme_dir` for the argument)."""

    folder = theme_dir(theme)
    try:
        data = json.loads((folder / "theme.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read {folder / 'theme.json'}: {exc}") from exc
    for key in ("id", "title", "description"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f"{folder / 'theme.json'}: '{key}' must be a non-empty string")
    return Theme(id=data["id"], title=data["title"], description=data["description"], path=folder)


def list_themes() -> list[Theme]:
    """The packaged themes, sorted by id."""

    root = _packaged_root()
    return [load_theme(folder) for folder in sorted(root.iterdir()) if (folder / "theme.json").is_file()]


def active_theme() -> str | Path:
    """The theme the generators use right now."""

    return _ACTIVE.get()


@contextmanager
def use_theme(theme: str | Path) -> Iterator[Theme]:
    """Make ``theme`` (an id or a folder) the active theme inside the ``with`` block."""

    loaded = load_theme(theme)
    token = _ACTIVE.set(theme)
    try:
        yield loaded
    finally:
        _ACTIVE.reset(token)
