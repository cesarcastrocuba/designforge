"""The poster: a chapter or a document on one page, in one of five models (DF-DEC-010).

A forge writes a *poster manifest* (``schemas/poster.schema.json``): a title, the items in order
and, by model, a centre, an axis, key figures or a callout. The model says how the page reads:

- ``road``: one stop per item along a road, each a column with its text and the decision it frames;
- ``cycle``: the items around a circle, each leading to the next, with a centre idea;
- ``compare``: options side by side (when to choose each, what you gain and pay), other questions below;
- ``timeline``: moments on an axis (``at`` on ``axis``), with key figures and a callout;
- ``levels``: levels from the strongest at the top to the weakest at the base.

The look comes from the theme (both schemes) and ``assets/poster/poster.css``; the drawing is fixed
by the order of the items, so the same manifest always gives the same page. Items with ``link``
are links; ``note`` becomes ``data-note`` for a page's side panel. The HTML needs no script, so it
prints (WeasyPrint) and reads the same in a browser:

    from designforge import poster
    html = poster.poster_markup(manifest)       # a fragment for a page that loads poster_css()
    poster.write_poster(out_dir, manifest)      # index.html, poster.css, poster.json, fonts/
"""

from __future__ import annotations

import json
import math
import re
from functools import cache
from html import escape
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from . import design
from .assets import asset_text
from .themes import load_theme, use_theme

SCHEMA_ID = "designforge.poster/1"
MODELS = ("road", "cycle", "compare", "timeline", "levels")
# Six hues, each with a solid colour and a tint, for light and dark (text on solid passes AA).
HUES = (
    ("#0F766E", "#5EEAD4"),
    ("#B45309", "#FBBF24"),
    ("#6D28D9", "#C4B5FD"),
    ("#15803D", "#86EFAC"),
    ("#BE185D", "#F9A8D4"),
    ("#1D4ED8", "#93C5FD"),
)


@cache
def schema() -> dict[str, Any]:
    """The poster manifest's JSON Schema."""

    from importlib.resources import files

    text = files("designforge").joinpath("schemas/poster.schema.json").read_text(encoding="utf-8")
    loaded: dict[str, Any] = json.loads(text)
    return loaded


def manifest_problems(manifest: Any) -> list[str]:
    """Every way *manifest* breaks the schema, as ``path: message`` lines (empty when valid)."""

    validator = Draft202012Validator(schema())
    problems = []
    for error in sorted(validator.iter_errors(manifest), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(part) for part in error.absolute_path) or "(manifest)"
        problems.append(f"{where}: {error.message}")
    if not problems and manifest.get("model") == "timeline":
        axis = manifest["axis"]
        if axis["end"] <= axis["start"]:
            problems.append("axis: end must be after start")
        for index, item in enumerate(manifest["items"]):
            if "at" not in item:
                problems.append(f"items/{index}: a timeline item needs `at`")
            elif not axis["start"] <= item["at"] <= axis["end"]:
                problems.append(f"items/{index}/at: {item['at']} is outside the axis")
    return problems


def check_manifest(manifest: Any) -> None:
    """Raise ``ValueError`` listing every problem when *manifest* is not a valid poster."""

    problems = manifest_problems(manifest)
    if problems:
        raise ValueError("invalid poster manifest:\n" + "\n".join(f"- {p}" for p in problems))


def _rgb(colour: str) -> str:
    return ", ".join(str(int(colour[i : i + 2], 16)) for i in (1, 3, 5))


def poster_css() -> str:
    """The poster's stylesheet: the six hues for both schemes, then ``assets/poster/poster.css``.

    Dark follows the sites' switch (``:root[data-theme=dark]``, Quarto's ``body.quarto-dark``) and,
    without a choice, the system preference; print always uses the light hues.
    """

    def rules(prefix: str, dark: bool) -> str:
        return "\n".join(
            f"{prefix}.site-poster .pc{i}{{--pc:{(bright if dark else solid)};"
            f"--pc-rgb:{_rgb(bright if dark else solid)};--pon:{'#0B1213' if dark else '#FFFFFF'}}}"
            for i, (solid, bright) in enumerate(HUES)
        )

    light = rules("", False)
    switched = rules(":root[data-theme=dark] ", True) + "\n" + rules("body.quarto-dark ", True)
    system = rules(":root:not([data-theme=light]):not(:has(body.quarto-light)) ", True)
    return (
        f"{light}\n@media screen {{\n{switched}\n@media (prefers-color-scheme: dark) {{\n{system}\n}}\n}}\n"
        f"{asset_text('poster/poster.css')}"
    )


# Presentation attributes of the SVG parts, in the light scheme: a renderer that does not apply
# the stylesheet's custom properties inside SVG (WeasyPrint, for PDF) still draws the poster in
# colour. In a browser the stylesheet wins over these attributes, so dark mode still applies.
_PAINT: dict[str, dict[str, str]] = {
    "road-bed": {"fill": "none", "stroke": "border", "stroke-width": "22", "stroke-linecap": "round"},
    "ring-bed": {"fill": "none", "stroke": "border", "stroke-width": "22", "stroke-linecap": "round"},
    "road-line": {"fill": "none", "stroke": "pc", "stroke-width": "7", "stroke-linecap": "round"},
    "road-drop": {"stroke": "pc", "stroke-width": "2", "stroke-dasharray": "2 5"},
    "road-stop": {"fill": "pc", "stroke": "canvas", "stroke-width": "5"},
    "road-n": {"fill": "pon", "font-size": "17", "font-weight": "800", "font-family": "sans-serif"},
    "ring-arc": {"fill": "none", "stroke": "pc", "stroke-width": "7", "stroke-linecap": "round"},
    "ring-head": {"fill": "pc"},
    "ring-core": {"fill": "surface", "stroke": "border"},
    "axis-bed": {"stroke": "border", "stroke-width": "18", "stroke-linecap": "round"},
    "axis-done": {"stroke": "pc", "stroke-width": "18", "stroke-linecap": "round", "opacity": ".85"},
    "axis-tick": {"fill": "muted", "font-size": "12", "font-family": "sans-serif"},
    "axis-limit": {"stroke": "muted", "stroke-width": "2.5", "stroke-dasharray": "4 4"},
    "axis-limit-text": {"fill": "muted", "font-size": "12", "font-weight": "700", "font-family": "sans-serif"},
    "tier": {"fill": "pc"},
    "tier-text": {"fill": "pon", "font-size": "26", "font-weight": "800", "font-family": "sans-serif"},
}
_PART = re.compile(r'<(path|line|circle|text|polygon|rect)( class="site-poster-([a-z-]+)(?: (pc\d))?")')


def _light() -> dict[str, str]:
    values = dict(re.findall(r"--([a-z-]+):\s*([^;]+);", design.css_variables("light")))
    return {name: values.get(name, fallback).strip() for name, fallback in
            (("border", "#DDD3C0"), ("muted", "#55666A"), ("surface", "#FFFFFF"), ("canvas", "#FFFFFF"))}


def _painted(markup: str) -> str:
    """Each SVG part of the poster with its light-scheme presentation attributes."""

    light = _light()

    def paint(match: re.Match[str]) -> str:
        rules = _PAINT.get(match.group(3))
        if not rules:
            return match.group(0)
        hue = HUES[int(match.group(4)[2:]) % len(HUES)][0] if match.group(4) else HUES[0][0]
        colours = {**light, "pc": hue, "pon": "#FFFFFF"}
        attrs = "".join(f' {name}="{colours.get(value, value)}"' for name, value in rules.items())
        return f"<{match.group(1)}{match.group(2)}{attrs}"

    return _PART.sub(paint, markup)


def _hue(index: int) -> str:
    return f"pc{index % len(HUES)}"


def _a(text: str, item: dict[str, Any] | None, cls: str = "") -> str:
    """*text* (already escaped) as a link when *item* has one, with its note for a side panel."""

    item = item or {}
    note = f' data-note="{escape(item["note"])}"' if item.get("note") else ""
    cls_attr = f' class="{cls}"' if cls else ""
    if item.get("link"):
        return f'<a{cls_attr} href="{escape(item["link"])}"{note}>{text}</a>'
    return f"<span{cls_attr}{note}>{text}</span>" if (cls or note) else text


def _block(block: dict[str, Any] | None, cls: str) -> str:
    if not block:
        return ""
    label = f'<div class="site-poster-label">{escape(block["label"])}</div>' if block.get("label") else ""
    return f'<div class="{cls}">{label}<div class="site-poster-blocktext">{_a(escape(block["text"]), block)}</div></div>'


def _figures(figures: list[dict[str, Any]] | None, cls: str = "site-poster-figures") -> str:
    if not figures:
        return ""
    tiles = []
    for figure in figures:
        text = f'<span class="site-poster-figure-text">{escape(figure["text"])}</span>' if figure.get("text") else ""
        tiles.append(
            f'<div class="site-poster-figure">{_a(f"<b>{escape(figure["value"])}</b>", figure)}'
            f'<span class="site-poster-figure-label">{escape(figure["label"])}</span>{text}</div>'
        )
    return f'<div class="{cls}">{"".join(tiles)}</div>'


def _num(index: int) -> str:
    return f'<span class="site-poster-num" aria-hidden="true">{index + 1}</span>'


# --------------------------------------------------------------------------- models


def _road(manifest: dict[str, Any]) -> str:
    items = manifest["items"]
    n = len(items)
    width, height, amp = 1000.0, 120.0, 22.0
    xs = [(i + 0.5) * width / n for i in range(n)]
    ys = [height / 2 + (amp if i % 2 == 0 else -amp) for i in range(n)]
    pts = [(0.0, height / 2 + amp * 1.2)] + list(zip(xs, ys, strict=True)) + [(width, height / 2 - amp * 0.6)]
    svg = [f'<svg class="site-poster-road" viewBox="0 0 {width:.0f} {height:.0f}" aria-hidden="true">']
    path = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for (x0, y0), (x1, y1) in zip(pts, pts[1:], strict=False):
        mid = (x0 + x1) / 2
        path += f" C{mid:.1f},{y0:.1f} {mid:.1f},{y1:.1f} {x1:.1f},{y1:.1f}"
    svg.append(f'<path class="site-poster-road-bed" d="{path}"/>')
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:], strict=False)):
        mid = (x0 + x1) / 2
        hue = _hue(min(i, n - 1))
        svg.append(f'<path class="site-poster-road-line {hue}" d="M{x0:.1f},{y0:.1f} C{mid:.1f},{y0:.1f} {mid:.1f},{y1:.1f} {x1:.1f},{y1:.1f}"/>')
    for i, (x, y) in enumerate(zip(xs, ys, strict=True)):
        hue = _hue(i)
        svg.append(f'<line class="site-poster-road-drop {hue}" x1="{x:.1f}" y1="{y + 16:.1f}" x2="{x:.1f}" y2="{height:.1f}"/>')
        svg.append(f'<circle class="site-poster-road-stop {hue}" cx="{x:.1f}" cy="{y:.1f}" r="17"/>')
        svg.append(f'<text class="site-poster-road-n {hue}" x="{x:.1f}" y="{y + 6:.1f}" text-anchor="middle">{i + 1}</text>')
    svg.append("</svg>")
    cols = []
    for i, item in enumerate(items):
        tag = f'<div class="site-poster-tag">{escape(item["tag"])}</div>' if item.get("tag") else ""
        text = f'<div class="site-poster-text">{escape(item["text"])}</div>' if item.get("text") else ""
        detail = _block(item.get("detail"), "site-poster-detail")
        cols.append(
            f'<li class="site-poster-col {_hue(i)}"><h3>{_a(escape(item["label"]), item)}</h3>{tag}'
            f'<div class="site-poster-col-body">{text}</div>{detail}{_figures(item.get("figures"), "site-poster-mini")}</li>'
        )
    return f'{"".join(svg)}<ol class="site-poster-cols" style="--n:{n}">{"".join(cols)}</ol>'


def _cycle(manifest: dict[str, Any]) -> str:
    items = manifest["items"]
    n = len(items)
    size, cx, cy, r = 460.0, 230.0, 230.0, 170.0
    angle = [math.radians(-90 + 360 * i / n) for i in range(n)]
    svg = [f'<svg class="site-poster-ring" viewBox="0 0 {size:.0f} {size:.0f}" aria-hidden="true">',
           f'<circle class="site-poster-ring-bed" cx="{cx}" cy="{cy}" r="{r}"/>']
    gap = math.radians(min(14.0, 150.0 / n))
    for i in range(n):
        a0, a1 = angle[i] + gap, angle[(i + 1) % n] - gap + (2 * math.pi if i == n - 1 else 0)
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        large = 1 if (a1 - a0) > math.pi else 0
        svg.append(f'<path class="site-poster-ring-arc {_hue(i)}" d="M{x0:.1f},{y0:.1f} A{r},{r} 0 {large} 1 {x1:.1f},{y1:.1f}"/>')
        ax, ay = x1, y1
        tangent = a1 + math.pi / 2
        tip = 9.0
        p1 = (ax + tip * math.cos(tangent), ay + tip * math.sin(tangent))
        p2 = (ax - 7 * math.cos(tangent) + 7 * math.cos(a1), ay - 7 * math.sin(tangent) + 7 * math.sin(a1))
        p3 = (ax - 7 * math.cos(tangent) - 7 * math.cos(a1), ay - 7 * math.sin(tangent) - 7 * math.sin(a1))
        svg.append(f'<path class="site-poster-ring-head {_hue(i)}" d="M{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} L{p3[0]:.1f},{p3[1]:.1f} Z"/>')
    svg.append(f'<circle class="site-poster-ring-core" cx="{cx}" cy="{cy}" r="{r - 52:.0f}"/>')
    for i in range(n):
        x, y = cx + r * math.cos(angle[i]), cy + r * math.sin(angle[i])
        svg.append(f'<circle class="site-poster-road-stop {_hue(i)}" cx="{x:.1f}" cy="{y:.1f}" r="22"/>')
        svg.append(f'<text class="site-poster-road-n {_hue(i)}" x="{x:.1f}" y="{y + 7:.1f}" text-anchor="middle">{i + 1}</text>')
    svg.append("</svg>")
    centre = manifest.get("center")
    core = ""
    if centre:
        label = f'<div class="site-poster-label">{escape(centre["label"])}</div>' if centre.get("label") else ""
        core = f'<div class="site-poster-ring-text">{label}<div>{_a(escape(centre["text"]), centre)}</div></div>'
    rows = []
    for i, item in enumerate(items):
        tag = f'<div class="site-poster-tag">{escape(item["tag"])}</div>' if item.get("tag") else ""
        rows.append(
            f'<li class="site-poster-row {_hue(i)}">{_num(i)}<div>{tag}'
            f'<div class="site-poster-row-label">{_a(escape(item["label"]), item)}</div>'
            f'{_block(item.get("detail"), "site-poster-detail")}</div></li>'
        )
    return (
        f'<div class="site-poster-split"><div class="site-poster-ring-wrap">{"".join(svg)}{core}</div>'
        f'<ol class="site-poster-rows">{"".join(rows)}</ol></div>'
    )


def _compare(manifest: dict[str, Any]) -> str:
    words = _words(manifest)
    cols = []
    for i, item in enumerate(manifest["items"]):
        when_label = escape(item["tag"]) if item.get("tag") else words["when"]
        when = (f'<div class="site-poster-label">{when_label}</div><div class="site-poster-when">{escape(item["text"])}</div>'
                if item.get("text") else "")
        when += _block(item.get("detail"), "site-poster-option-detail")
        pair = ""
        if item.get("gain") or item.get("cost"):
            gain = f'<div class="site-poster-gain"><div class="site-poster-label">+ {words["gain"]}</div>{escape(item.get("gain", ""))}</div>'
            cost = f'<div class="site-poster-cost"><div class="site-poster-label">− {words["cost"]}</div>{escape(item.get("cost", ""))}</div>'
            pair = f'<div class="site-poster-pair">{gain}{cost}</div>'
        badge = _block(item.get("highlight"), "site-poster-badge")
        cols.append(
            f'<li class="site-poster-option {_hue(i)}"><div class="site-poster-option-head">'
            f'<div class="site-poster-label">{words["option"]} {i + 1}</div><h3>{_a(escape(item["label"]), item)}</h3></div>'
            f'<div class="site-poster-option-body">{when}{pair}{badge}</div></li>'
        )
    out = f'<ol class="site-poster-options" style="--n:{len(cols)}">{"".join(cols)}</ol>'
    others = manifest.get("others") or []
    if others:
        cards = []
        for j, other in enumerate(others):
            tag = f'<div class="site-poster-label">{escape(other["tag"])}</div>' if other.get("tag") else ""
            opts = "".join(f"<li>{escape(o)}</li>" for o in other.get("options", []))
            cards.append(f'<li class="site-poster-other {_hue(j + len(cols))}">{tag}'
                         f'<div class="site-poster-other-label">{_a(escape(other["label"]), other)}</div><ul>{opts}</ul></li>')
        out += (f'<h2 class="site-poster-h2">{words["others"]}</h2>'
                f'<ol class="site-poster-others" style="--n:{len(cards)}">{"".join(cards)}</ol>')
    return out


def _timeline(manifest: dict[str, Any]) -> str:
    axis = manifest["axis"]
    start, end = float(axis["start"]), float(axis["end"])
    width, x0, x1, y = 1000.0, 30.0, 970.0, 60.0
    x = lambda v: x0 + (x1 - x0) * (float(v) - start) / (end - start)  # noqa: E731
    items = sorted(enumerate(manifest["items"]), key=lambda pair: pair[1]["at"])
    last = max(item["at"] for _, item in items)
    # Markers keep apart (34 units) so close moments stay readable; the axis itself is exact.
    spots: list[float] = []
    for _, item in items:
        spot = x(item["at"])
        if spots and spot - spots[-1] < 34:
            spot = spots[-1] + 34
        spots.append(min(spot, x1))
    svg = [f'<svg class="site-poster-axis" viewBox="0 0 {width:.0f} 110" aria-hidden="true">',
           f'<line class="site-poster-axis-bed" x1="{x0}" y1="{y}" x2="{x1}" y2="{y}"/>',
           f'<line class="site-poster-axis-done pc0" x1="{x0}" y1="{y}" x2="{x(last):.1f}" y2="{y}"/>']
    step = axis.get("step")
    prefix = axis.get("prefix", "")
    if step:
        v = start + step
        while v < end:
            svg.append(f'<text class="site-poster-axis-tick" x="{x(v):.1f}" y="{y - 20}" text-anchor="middle">{escape(prefix)}{v:g}</text>')
            v += step
    limit = axis.get("limit")
    if limit:
        lx = x(limit["at"])
        svg.append(f'<line class="site-poster-axis-limit" x1="{lx:.1f}" y1="{y - 16}" x2="{lx:.1f}" y2="{y + 18}"/>')
        svg.append(f'<text class="site-poster-axis-limit-text" x="{lx:.1f}" y="{y + 40}" text-anchor="end">{escape(limit["label"])}</text>')
    for order in range(len(items)):
        cxp = spots[order]
        svg.append(f'<circle class="site-poster-road-stop {_hue(order)}" cx="{cxp:.1f}" cy="{y}" r="15"/>')
        svg.append(f'<text class="site-poster-road-n {_hue(order)}" x="{cxp:.1f}" y="{y + 5:.1f}" text-anchor="middle">{order + 1}</text>')
    svg.append("</svg>")
    cards = []
    for order, (_, item) in enumerate(items):
        tag = f'<div class="site-poster-label">{_num(order)} {escape(item.get("tag") or "")}</div>'
        text = f'<div class="site-poster-text">{escape(item["text"])}</div>' if item.get("text") else ""
        cards.append(f'<li class="site-poster-moment {_hue(order)}">{tag}<h3>{_a(escape(item["label"]), item)}</h3>{text}</li>')
    return (f'{"".join(svg)}<ol class="site-poster-moments" style="--n:{len(cards)}">{"".join(cards)}</ol>'
            f'{_figures(manifest.get("figures"))}{_block(manifest.get("callout"), "site-poster-callout pc4")}')


def _levels(manifest: dict[str, Any]) -> str:
    items = manifest["items"]
    n = len(items)
    w, h, top, base = 420.0, 360.0, 0.34, 1.0
    gap = 8.0
    band = (h - gap * (n - 1)) / n
    svg = [f'<svg class="site-poster-pyramid" viewBox="0 0 {w:.0f} {h:.0f}" aria-hidden="true">']
    for i, item in enumerate(items):
        ya, yb = i * (band + gap), i * (band + gap) + band
        wa = w * (top + (base - top) * ya / h)
        wb = w * (top + (base - top) * yb / h)
        hue = _hue(i)
        svg.append(f'<path class="site-poster-tier {hue}" d="M{(w - wa) / 2:.1f},{ya:.1f} L{(w + wa) / 2:.1f},{ya:.1f} '
                   f'L{(w + wb) / 2:.1f},{yb:.1f} L{(w - wb) / 2:.1f},{yb:.1f} Z"/>')
        label = item.get("short") or item["label"]
        svg.append(f'<text class="site-poster-tier-text {hue}" x="{w / 2:.1f}" y="{(ya + yb) / 2 + 8:.1f}" text-anchor="middle">{escape(label)}</text>')
    svg.append("</svg>")
    words = _words(manifest)
    rows = []
    for i, item in enumerate(items):
        text = f'<div class="site-poster-text">{escape(item["text"])}</div>' if item.get("text") else ""
        rows.append(f'<li class="site-poster-row {_hue(i)}"><span class="site-poster-chip">{escape(item.get("short") or str(i + 1))}</span>'
                    f'<div><div class="site-poster-row-label">{_a(escape(item["label"]), item)}</div>{text}'
                    f'{_block(item.get("detail"), "site-poster-detail")}</div></li>')
    return (f'<div class="site-poster-split"><div class="site-poster-pyramid-wrap">'
            f'<div class="site-poster-axis-note">▲ {words["stronger"]}</div>{"".join(svg)}</div>'
            f'<ol class="site-poster-rows">{"".join(rows)}</ol></div>'
            f'{_figures(manifest.get("figures"))}{_block(manifest.get("callout"), "site-poster-callout pc0")}')


_WORDS = {
    "en": {"when": "Choose when", "gain": "You gain", "cost": "You pay", "option": "Option",
           "others": "The other decisions", "stronger": "stronger"},
    "es": {"when": "Elige cuando", "gain": "Ganas", "cost": "Pagas", "option": "Opción",
           "others": "Las otras decisiones", "stronger": "más fuerte"},
}


def _words(manifest: dict[str, Any]) -> dict[str, str]:
    return _WORDS["es"] if str(manifest.get("language", "en")).lower().startswith("es") else _WORDS["en"]


_MODELS = {"road": _road, "cycle": _cycle, "compare": _compare, "timeline": _timeline, "levels": _levels}


def poster_markup(manifest: dict[str, Any], *, heading: bool = True) -> str:
    """The poster as an HTML fragment (checked against the schema); ``heading`` adds its title block."""

    check_manifest(manifest)
    model = manifest["model"]
    head = ""
    if heading:
        eyebrow = f'<div class="site-poster-eyebrow">{escape(manifest["eyebrow"])}</div>' if manifest.get("eyebrow") else ""
        subtitle = f'<p class="site-poster-subtitle">{escape(manifest["subtitle"])}</p>' if manifest.get("subtitle") else ""
        head = f'<header class="site-poster-head">{eyebrow}<h2 class="site-poster-title">{escape(manifest["title"])}</h2>{subtitle}</header>'
    foot = ""
    if manifest.get("source") or manifest.get("hint"):
        foot = (f'<footer class="site-poster-foot"><span>{escape(manifest.get("source", ""))}</span>\n'
                f'<span>{escape(manifest.get("hint", ""))}</span></footer>')
    figures = _figures(manifest.get("figures")) if model in ("road", "cycle", "compare") else ""
    callout = _block(manifest.get("callout"), "site-poster-callout pc5") if model in ("road", "cycle", "compare") else ""
    lang = escape(manifest.get("language", "en"))
    return (f'<section class="site-poster site-poster-model-{model}" lang="{lang}" data-poster-model="{model}">'
            f"{head}{_painted(_MODELS[model](manifest))}{figures}{callout}{foot}</section>")


def page_css() -> str:
    """The theme (fonts from ``fonts/``, both schemes) and the poster, for a stand-alone page."""

    light = design.css_variables("light")
    dark = design.css_variables("dark")
    return "\n".join(
        (
            design.font_face_css("fonts/"),
            f":root{{color-scheme:light;\n{light}\n}}",
            f"@media screen and (prefers-color-scheme:dark){{:root{{color-scheme:dark;\n{dark}\n}}}}",
            "body{margin:0;background:var(--canvas);color:var(--text);font-family:var(--font-sans);"
            "font-size:var(--body-size);line-height:var(--body-line)}",
            ".site-poster-page{max-width:1500px;margin:0 auto;padding:clamp(16px,3vw,40px)}",
            poster_css(),
        )
    )


def poster_page(manifest: dict[str, Any]) -> str:
    """A stand-alone ``index.html`` that loads ``poster.css`` beside it."""

    check_manifest(manifest)
    title = escape(manifest["title"])
    lang = escape(manifest.get("language", "en"))
    return (
        "<!doctype html>\n"
        f'<html lang="{lang}">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{title}</title>\n"
        '<link rel="stylesheet" href="poster.css">\n'
        "</head>\n<body>\n"
        f'<main class="site-poster-page">\n{poster_markup(manifest)}\n</main>\n</body>\n</html>\n'
    )


def write_poster(out: Path, manifest: dict[str, Any], *, theme: str | Path | None = None) -> list[Path]:
    """Write a stand-alone poster for *manifest* into *out*; return the files written."""

    check_manifest(manifest)
    out.mkdir(parents=True, exist_ok=True)
    with use_theme(theme or load_theme().id):
        files: dict[str, bytes] = {f"fonts/{k}": v for k, v in design.font_assets().items()}
        files.update({f"fonts/{k}": v for k, v in design.font_licenses().items()})
        files["poster.css"] = page_css().encode("utf-8")
    files["poster.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    files["index.html"] = poster_page(manifest).encode("utf-8")
    written = []
    for name, data in sorted(files.items()):
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        written.append(path)
    return written
