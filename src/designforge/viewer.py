"""The viewer: one component that shows a book's or document's inner parts in the browser (DF-DEC-007).

A forge writes a *viewer manifest* (``schemas/viewer.schema.json``): the document's title, its
items in order and the files to download. The mode says what an item is: ``slides`` (an image
each, with its words and notes), ``cards`` (a flashcard's front and back) or ``quiz`` (a question,
its options and the right answer) or ``tour`` (a guided walk: a step's title, paragraphs and points).
Cards, questions and steps may cite and link their source. The viewer's
script and stylesheet (``assets/viewer/``) draw it with the theme's look and both schemes:

    from designforge import viewer
    viewer.write_viewer(out_dir, manifest)   # index.html, viewer.css, viewer.js, viewer.json, fonts/

``viewer_markup`` gives the same viewer as an HTML fragment for a page that already loads the
theme, ``viewer.css`` and ``viewer.js`` (a docs site or a Quarto site).
"""

from __future__ import annotations

import json
import re
from functools import cache
from html import escape
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from . import design
from .assets import asset_text
from .themes import load_theme, use_theme

SCHEMA_ID = "designforge.viewer/1"
MODES = ("slides", "cards", "quiz", "tour")
HASH_NAMES = {"slides": "slide", "cards": "card", "quiz": "question", "tour": "step"}


@cache
def schema() -> dict[str, Any]:
    """The viewer manifest's JSON Schema."""

    from importlib.resources import files

    text = files("designforge").joinpath("schemas/viewer.schema.json").read_text(encoding="utf-8")
    loaded: dict[str, Any] = json.loads(text)
    return loaded


def manifest_problems(manifest: Any) -> list[str]:
    """Every way *manifest* breaks the schema, as ``path: message`` lines (empty when valid)."""

    validator = Draft202012Validator(schema())
    problems = []
    for error in sorted(validator.iter_errors(manifest), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(part) for part in error.absolute_path) or "(manifest)"
        problems.append(f"{where}: {error.message}")
    if not problems and manifest.get("mode") == "quiz":
        for index, item in enumerate(manifest["items"]):
            if item["answer"] >= len(item["options"]):
                problems.append(f"items/{index}/answer: {item['answer']} is not the index of an option")
    if not problems:
        sections = manifest.get("sections") or {}
        for g, group in enumerate(manifest.get("related") or []):
            for k, link in enumerate(group["links"]):
                if "section" in link and link["section"] not in sections:
                    problems.append(f"related/{g}/links/{k}/section: {link['section']} is not a key of sections")
    return problems


def check_manifest(manifest: Any) -> None:
    """Raise ``ValueError`` listing every problem when *manifest* breaks the schema."""

    problems = manifest_problems(manifest)
    if problems:
        raise ValueError("invalid viewer manifest:\n" + "\n".join(problems))


def viewer_css() -> str:
    """The viewer's own rules; the page supplies the theme's custom properties."""

    return asset_text("viewer/viewer.css")


def viewer_js() -> str:
    """The viewer's script."""

    return asset_text("viewer/viewer.js")


def icon(name: str, size: int = 20) -> str:
    """One of the viewer's icons as inline SVG (``size`` pixels as in its bar, ``currentColor``, hidden
    from assistive tech).

    The path data lives once, in the viewer's script, so a page that draws its own control bar
    next to a viewer (a mind map, say) shows the same glyphs.
    """

    match = re.search(r'^\s*"' + re.escape(name) + r'": (".*?"),?$', viewer_js(), re.M)
    if not match:
        raise KeyError(f"unknown viewer icon {name!r}")
    return (f'<svg aria-hidden="true" focusable="false" width="{size}" height="{size}" viewBox="0 0 16 16" '
            'fill="currentColor">' + json.loads(match.group(1)) + "</svg>")


def _json_for_script(manifest: dict[str, Any]) -> str:
    # Inside <script>, "</" could close the element early; "\u003c" keeps the JSON identical.
    return json.dumps(manifest, ensure_ascii=False, indent=1).replace("<", "\\u003c")


def _fallback(manifest: dict[str, Any]) -> str:
    """What a reader without scripts sees: every item in order, as an image or as text."""

    mode = manifest["mode"]
    parts = []
    for item in manifest["items"]:
        if mode == "slides":
            alt = escape(item.get("text") or item.get("title") or "")
            parts.append(f'<li><img src="{escape(item["image"])}" alt="{alt}" loading="lazy" style="max-width:100%"></li>')
        elif mode == "cards":
            parts.append(f"<li><strong>{escape(item['front'])}</strong><br>{escape(item['back'])}</li>")
        elif mode == "tour":
            paragraphs = "".join(f"<p>{escape(p)}</p>" for p in item.get("paragraphs", []))
            points = "".join(f"<li>{escape(p)}</li>" for p in item.get("points", []))
            parts.append(f"<li><strong>{escape(item['title'])}</strong>{paragraphs}"
                         + (f"<ul>{points}</ul>" if points else "") + "</li>")
        else:
            options = "".join(f"<li>{escape(option)}</li>" for option in item["options"])
            right = escape(item["options"][item["answer"]])
            why = f"<br>{escape(item['explanation'])}" if item.get("explanation") else ""
            parts.append(f"<li>{escape(item['question'])}<ol type=\"A\">{options}</ol><em>{right}</em>{why}</li>")
    related = ""
    for group in manifest.get("related") or []:
        links = "".join(f'<li><a href="{escape(link["href"])}">{escape(link["title"])}</a></li>'
                        for link in group.get("links", []))
        related += f"<h3>{escape(group['title'])}</h3><ul>{links}</ul>"
    return f"<noscript><ol>{''.join(parts)}</ol>{related}</noscript>"


def viewer_markup(manifest: dict[str, Any], *, hash_name: str | None = None) -> str:
    """The viewer as an HTML fragment, with the manifest inline (checked against the schema)."""

    check_manifest(manifest)
    hash_attr = f' data-viewer-hash="{escape(hash_name)}"' if hash_name else ""
    return (
        f'<div class="site-viewer"{hash_attr}>'
        f'<script type="application/json">{_json_for_script(manifest)}</script>'
        f"{_fallback(manifest)}</div>"
    )


def page_css() -> str:
    """The theme (fonts from ``fonts/``, both schemes) and the viewer, for a stand-alone page."""

    light = design.css_variables("light")
    dark = design.css_variables("dark")
    return "\n".join(
        (
            design.font_face_css("fonts/"),
            f":root{{color-scheme:light;\n{light}\n}}",
            f"@media(prefers-color-scheme:dark){{:root{{color-scheme:dark;\n{dark}\n}}}}",
            "body{margin:0;background:var(--canvas);color:var(--text);font-family:var(--font-sans);"
            "font-size:var(--body-size);line-height:var(--body-line)}",
            ".site-viewer-page{max-width:1240px;margin:0 auto;padding:clamp(16px,3vw,40px)}",
            ".site-viewer-page h1{font-family:var(--font-display);font-size:clamp(1.5rem,3vw,2.1rem);"
            "line-height:1.15;margin:0 0 1rem}",
            viewer_css(),
        )
    )


def viewer_page(manifest: dict[str, Any]) -> str:
    """A stand-alone ``index.html`` that loads ``viewer.css`` and ``viewer.js`` beside it."""

    check_manifest(manifest)
    title = escape(manifest["title"])
    lang = escape(manifest.get("language", "en"))
    return (
        "<!doctype html>\n"
        f'<html lang="{lang}">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{title}</title>\n"
        '<link rel="stylesheet" href="viewer.css">\n'
        '<script src="viewer.js" defer></script>\n'
        "</head>\n<body>\n"
        f'<main class="site-viewer-page">\n<h1>{title}</h1>\n'
        f"{viewer_markup(manifest, hash_name=HASH_NAMES[manifest['mode']])}\n</main>\n</body>\n</html>\n"
    )


def write_viewer(
    out: Path, manifest: dict[str, Any], *, theme: str | Path | None = None
) -> list[Path]:
    """Write a stand-alone viewer for *manifest* into *out*; return the files written.

    Slide images are the caller's: they must sit at the paths the manifest names, relative to
    *out*. Writes ``index.html``, ``viewer.json``, ``viewer.css``, ``viewer.js`` and the fonts.
    """

    check_manifest(manifest)
    out.mkdir(parents=True, exist_ok=True)
    with use_theme(theme or load_theme().id):
        files: dict[str, bytes] = {f"fonts/{k}": v for k, v in design.font_assets().items()}
        files.update({f"fonts/{k}": v for k, v in design.font_licenses().items()})
        files["viewer.css"] = page_css().encode("utf-8")
    files["viewer.js"] = viewer_js().encode("utf-8")
    files["viewer.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    files["index.html"] = viewer_page(manifest).encode("utf-8")
    written = []
    for name, data in sorted(files.items()):
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        written.append(path)
    return written
