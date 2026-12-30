"""The handbook look for a Quarto website or book, staged in one place.

HandbookForge (books and the library portal) and DocForge (its sites) render with Quarto and the
same theme: two Bootstrap themes generated from the tokens (``handbook-light.scss`` and
``handbook-dark.scss`` on top of ``cosmo``), the token preamble and the layout stylesheets, the web
fonts with their licences, the colour-scheme metadata and the reading scripts. Each forge used to
write these files itself; this module writes them and returns the ``format.html`` keys that load
them, so a forge keeps only what is its own (extra stylesheets, scripts, filters).

Layout of a staged theme folder (``html/`` and ``fonts/`` are siblings because
``design-tokens.css`` names its fonts as ``../fonts/<family>/<file>``)::

    <folder>/handbook-light.scss, handbook-dark.scss
    <folder>/html/design-tokens.css, handbook.css, reading.css, portal.css
    <folder>/fonts/<family>/<file> and the licences

Order matters to the cascade and to byte-identical output, so the caller names the stylesheets
and scripts it wants, in its order.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from pathlib import Path
from typing import Any

from . import design
from .assets import asset_text

SCHEMES = ("light", "dark")
BOOTSTRAP_BASE = "cosmo"

STYLES: dict[str, Callable[[], str]] = {
    "design-tokens.css": design.book_theme_css,
    "handbook.css": design.book_layout_css,
    "reading.css": design.reading_css,
    "portal.css": design.portal_layout_css,
    "components.css": lambda: _site_components(),
    "quartosite.css": lambda: _quartosite(),
}
"""Stylesheets by file name, written under ``html/``."""
DEFAULT_STYLES = ("design-tokens.css", "handbook.css", "reading.css", "portal.css", "components.css")
"""What a theme stages when the caller names no stylesheets; ``quartosite.css`` is opt-in (the
common template's sites, ``designforge.quartosite``)."""

SCRIPTS: dict[str, Callable[[], str]] = {
    "handbook-table-scrollers": design.table_scrollers_js,
    "handbook-search-palette": lambda: asset_text("html/search-palette.js"),
    "handbook-chapter-track": lambda: asset_text("html/chapter-header.js"),
    "handbook-theme-transition": design.theme_transition_js,
    "handbook-page-transition": design.page_transition_js,
    "handbook-reading-nav": lambda: asset_text("html/reading-nav.js"),
    "site-figure": lambda: asset_text("site/figure.js"),
}
"""Reading scripts by the ``id`` of the ``<script>`` element that carries them."""


def _site_components() -> str:
    from .sitetheme import components_css

    return components_css()


def _quartosite() -> str:
    from .sitetheme import quartosite_css

    return quartosite_css()


def scss_name(scheme: str) -> str:
    """File name of the Bootstrap theme for ``scheme`` (``light`` or ``dark``)."""
    return f"handbook-{scheme}.scss"


def write_scss(folder: Path) -> list[Path]:
    """Write ``handbook-light.scss`` and ``handbook-dark.scss`` into ``folder``."""
    folder.mkdir(parents=True, exist_ok=True)
    written = []
    for scheme in SCHEMES:
        target = folder / scss_name(scheme)
        target.write_text(design.book_scss(scheme), encoding="utf-8")
        written.append(target)
    return written


def write_styles(html_dir: Path, names: Sequence[str] = DEFAULT_STYLES) -> list[Path]:
    """Write the named stylesheets (keys of :data:`STYLES`) into ``html_dir``, in order."""
    html_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name in names:
        target = html_dir / name
        target.write_text(STYLES[name](), encoding="utf-8")
        written.append(target)
    return written


def write_fonts(fonts_dir: Path) -> list[Path]:
    """Write the web fonts and their licences into ``fonts_dir`` (``<family>/<file>``)."""
    written = []
    for relative, data in {**design.font_assets(), **design.font_licenses()}.items():
        target = fonts_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        written.append(target)
    return written


def write_theme(folder: Path, styles: Sequence[str] = DEFAULT_STYLES) -> list[Path]:
    """Stage a whole theme folder: the two SCSS themes, ``html/`` stylesheets and ``fonts/``."""
    return [
        *write_scss(folder),
        *write_styles(folder / "html", styles),
        *write_fonts(folder / "fonts"),
    ]


def theme(prefix: str = "") -> dict[str, list[str]]:
    """The ``format.html.theme`` value: ``cosmo`` plus the scheme's SCSS file under ``prefix``."""
    base = f"{prefix.rstrip('/')}/" if prefix else ""
    return {scheme: [BOOTSTRAP_BASE, f"{base}{scss_name(scheme)}"] for scheme in SCHEMES}


def metadata_header() -> str:
    """The ``<head>`` block that sets the colour scheme's canvas before the page paints."""
    canvas = design.load_tokens()["color"]["canvas"]
    return (
        asset_text("portal/metadata.html")
        .replace("{{light-canvas}}", canvas["light"])
        .replace("{{dark-canvas}}", canvas["dark"])
    )


def script_includes(ids: Iterable[str]) -> list[dict[str, str]]:
    """``include-after-body`` entries for the named scripts (keys of :data:`SCRIPTS`), in order."""
    return [{"text": f'<script id="{script_id}">{SCRIPTS[script_id]()}</script>'} for script_id in ids]


def html_format(
    prefix: str,
    *,
    styles: Sequence[str] = DEFAULT_STYLES,
    extra_css: Sequence[str] = (),
    scripts: Iterable[str] = (),
    header: Sequence[str] = (),
) -> dict[str, Any]:
    """The ``format.html`` keys that load a theme folder staged by :func:`write_theme`.

    ``prefix`` is the folder's path as Quarto sees it (relative to the project). ``header`` texts
    follow the colour-scheme metadata in ``include-in-header``.
    """
    base = f"{prefix.rstrip('/')}/" if prefix else ""
    return {
        "theme": theme(prefix),
        "css": [f"{base}html/{name}" for name in styles] + list(extra_css),
        "respect-user-color-scheme": True,
        "include-in-header": [{"text": metadata_header()}, *({"text": text} for text in header)],
        "include-after-body": script_includes(scripts),
    }
