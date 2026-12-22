"""Site themes and showcase pages for the forges' documentation sites.

CoreForge builds every forge's documentation site (``coreforge-docsite``) and takes its look from
a *site theme* folder. This module exports one for any DesignForge theme:

    python -m designforge.sitetheme export _theme [--theme handbook]

writes ``site.css`` (the theme's variables for both schemes, fonts, the documentation layout, the
search dialog and the shared site components), the web fonts and their licences, ``favicon.svg``,
``site.js`` and ``search-palette.js`` (theme toggle, phone menu, Copy buttons, reading progress and
search, DF-DEC-005) and ``theme.json`` (the footer credit, the icons and the scripts to load). The
layout styles the classes of CoreForge's page template (``site-header``, ``site-nav``,
``site-hero``, ``callout``...).

    python -m designforge.sitetheme showcase docs/site [--theme handbook]

writes Markdown pages that show a theme (colours, contrast pairs, typography, callouts, the list
of themes) as HTML generated from its tokens; DesignForge's own site draws the same sections
on its Look pages (``docsite/``).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable, Sequence
from html import escape
from pathlib import Path

from . import design, sitechrome
from .assets import asset_text
from .themes import list_themes, load_theme, use_theme


def _swatch_rows(scheme: str) -> str:
    colors = design.load_tokens()["color"]
    background = colors["canvas"][scheme]
    rows = []
    for role, values in colors.items():
        value = values[scheme]
        ratio = design.contrast_ratio(value, background)
        rows.append(
            f'<tr><td><span class="df-swatch" style="background:{value}"></span></td>'
            f"<td><code>{escape(role)}</code></td><td><code>{value}</code></td>"
            f"<td>{ratio:.2f}:1</td></tr>"
        )
    return "".join(rows)


def section_colors() -> str:
    parts = []
    for scheme in design.SCHEMES:
        parts.append(
            f"<h3>{scheme.capitalize()}</h3><table><thead><tr><th></th><th>Role</th><th>Value</th>"
            f"<th>On canvas</th></tr></thead><tbody>{_swatch_rows(scheme)}</tbody></table>"
        )
    return "".join(parts)


def section_contrast() -> str:
    tokens = design.load_tokens()
    colors = tokens["color"]
    rows = []
    for pair in tokens["contrast"]:
        for scheme in pair["schemes"]:
            fg = colors[pair["foreground"]][scheme]
            bg = colors[pair["background"]][scheme]
            ratio = design.contrast_ratio(fg, bg)
            rows.append(
                f'<tr><td><span class="df-sample" style="color:{fg};background:{bg}">Aa</span></td>'
                f"<td>{escape(pair['name'])}</td><td>{scheme}</td><td>{ratio:.2f}:1</td>"
                f"<td>{pair['minimum']:g}:1</td></tr>"
            )
    return (
        "<table><thead><tr><th></th><th>Pair</th><th>Scheme</th><th>Ratio</th><th>Minimum</th>"
        f"</tr></thead><tbody>{''.join(rows)}</tbody></table>"
    )


def section_typography() -> str:
    type_tokens = design.load_tokens()["type"]
    rows = []
    for role in ("display", "body", "code"):
        values = type_tokens[role]
        family = (
            "var(--font-mono)"
            if role == "code"
            else ("var(--font-display)" if role == "display" else "var(--font-sans)")
        )
        rows.append(
            f'<div class="df-type"><p class="df-type-sample" style="font-family:{family};'
            f'font-size:{values["web_size_px"]}px;line-height:{values["line_height"]}">'
            "Decisions you can trace, 0123456789</p>"
            f'<p class="df-type-meta"><code>{role}</code> · web {values["web_size_px"]} px · '
            f"print {escape(str(values['print_family']))} {values['print_size_pt']} pt · "
            f"line height {values['line_height']}</p></div>"
        )
    return "".join(rows)


def section_callouts() -> str:
    names = design.load_tokens()["callout"]
    return "".join(
        f'<div class="callout callout-{name}"><p class="callout-title">{name.capitalize()}</p>'
        f"<p>A <code>{name}</code> callout, drawn from the theme's "
        f"<code>callout.{name}</code> tokens.</p></div>"
        for name in names
    )


def section_themes() -> str:
    rows = "".join(
        f"<tr><td><code>{escape(t.id)}</code></td><td>{escape(t.title)}</td>"
        f"<td>{escape(t.description)}</td></tr>"
        for t in list_themes()
    )
    return f"<table><thead><tr><th>Id</th><th>Title</th><th>Description</th></tr></thead><tbody>{rows}</tbody></table>"


SECTIONS: dict[str, Callable[[], str]] = {
    "colors": section_colors,
    "contrast": section_contrast,
    "typography": section_typography,
    "callouts": section_callouts,
    "themes": section_themes,
}


SHOWCASE: dict[str, tuple[str, str, Sequence[str]]] = {
    "colors.md": (
        "Colours",
        "Every colour role of the theme in the light, dark and print schemes, with its contrast "
        "against the canvas. A forge uses the role names, never the values.",
        ("colors",),
    ),
    "contrast.md": (
        "Contrast",
        "The colour pairs the theme promises to keep readable, checked against WCAG 2.2: 4.5:1 for "
        "text and 3:1 for large text and graphics. The tests fail when a pair drops below its minimum.",
        ("contrast",),
    ),
    "typography.md": (
        "Typography",
        "The display, body and code styles, with their web and print sizes.",
        ("typography",),
    ),
    "themes.md": (
        "Themes",
        "The packaged themes. A forge selects one per build; without a choice it gets `handbook`.",
        ("themes",),
    ),
    "components.md": (
        "Components",
        "Callouts and tables as every site of the theme draws them. In Markdown a callout is a "
        "GitHub alert, such as `> [!NOTE]`.",
        ("callouts",),
    ),
}


SITE_SCRIPTS = ("site.js", "theme-transition.js", "search-palette.js")
"""The scripts a site theme ships, in the order a page loads them (``theme.json`` ``scripts``)."""


def _metrics(css: str) -> str:
    for name, value in design.BOOK_METRICS.items():
        css = css.replace("{{" + name + "}}", value)
    return css


def site_theme_css() -> str:
    """Fonts and both schemes. ``html[data-theme]`` (the site's toggle) wins over the system."""

    light = f"{design.css_variables('light')}\n{design._aliases('light')}"
    dark = f"{design.css_variables('dark')}\n{design._aliases('dark')}"
    return (
        design.font_face_css("fonts/")
        + f"\n:root{{\ncolor-scheme:light;\n{light}\n}}\n"
        + "body{font-family:var(--font-sans);font-size:var(--body-size);color:var(--text);"
        + "background:var(--canvas);line-height:var(--body-line)}\n"
        + f":root[data-theme=dark]{{\ncolor-scheme:dark;\n{dark}\n}}\n"
        + f"@media(prefers-color-scheme:dark){{\n:root:not([data-theme=light]){{\ncolor-scheme:dark;\n{dark}\n}}\n}}"
    )


def components_css() -> str:
    """The shared site components (hero, crumbs, buttons, cards, doors, questions...): DF-DEC-005."""

    return _metrics(asset_text("site/components.css"))


def quartosite_css() -> str:
    """The common template of the forge sites' Quarto docs sites (DF-DEC-014)."""

    return _metrics(asset_text("site/quartosite.css"))


def search_palette_css() -> str:
    """The search dialog's styles, the same rules the Quarto sites carry in handbook.css."""

    return _metrics(asset_text("html/search-palette.css"))


def site_css() -> str:
    """Fonts and both schemes, the type scale, the layout, the search dialog and the components."""

    return "\n".join(
        (
            site_theme_css(),
            design.scale_css(),
            _metrics(asset_text("site/docsite.css")),
            search_palette_css(),
            components_css(),
            design.motion_css(),
        )
    )


def site_js() -> str:
    """The site behaviour script, with its two icons inlined."""

    js = asset_text("site/site.js")
    for name in ("clipboard", "check2"):
        js = js.replace("{{icon-" + name + "}}", sitechrome.nav_icon(name))
    return js


def export_site_theme(out: Path, theme: str | Path | None = None) -> list[Path]:
    """Write a site theme folder for CoreForge's docs-site generator; return the files written."""

    out.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    with use_theme(theme or load_theme().id) as loaded:
        files: dict[str, bytes] = {f"fonts/{k}": v for k, v in design.font_assets().items()}
        files.update({f"fonts/{k}": v for k, v in design.font_licenses().items()})
        files["site.css"] = site_css().encode("utf-8")
        files["favicon.svg"] = design.favicon_svg().encode("utf-8")
        files["site.js"] = site_js().encode("utf-8")
        files["search-palette.js"] = asset_text("html/search-palette.js").encode("utf-8")
        files["theme-transition.js"] = design.theme_transition_js().encode("utf-8")
        credit = f"Look: DesignForge, theme {loaded.id}"
        files["theme.json"] = (
            json.dumps(
                {
                    "id": loaded.id,
                    "credit": credit,
                    "icons": {name: sitechrome.nav_icon(name) for name in sitechrome.NAV_ICONS},
                    "scripts": list(SITE_SCRIPTS),
                    "family": {
                        "menu": sitechrome.FAMILY_MENU,
                        "icon": "signpost-split",
                        "sites": [{"title": text, "url": href} for text, href in sitechrome.FAMILY],
                    },
                },
                indent=2,
            )
            + "\n"
        ).encode("utf-8")
        for relative, data in sorted(files.items()):
            target = out / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            written.append(target)
    return written


def write_showcase(out: Path, theme: str | Path | None = None) -> list[Path]:
    """Write the showcase Markdown pages of a theme into ``out``; return them."""

    out.mkdir(parents=True, exist_ok=True)
    written = []
    with use_theme(theme or load_theme().id) as loaded:
        for name, (title, lead, sections) in SHOWCASE.items():
            html = "".join(
                f'<div class="df-generated df-{key}">{SECTIONS[key]()}</div>' for key in sections
            )
            text = (
                f"<!-- Generated by python -m designforge.sitetheme showcase; do not edit. -->\n\n"
                f"# {title}\n\n{lead}\n\nTheme: `{loaded.id}` ({loaded.title}).\n\n{html}\n"
            )
            if name == "components.md":
                text += (
                    "\n> [!NOTE]\n> A GitHub alert in the Markdown source becomes this callout.\n\n"
                    "| Token | Use |\n| --- | --- |\n| `accent` | links and focus |\n"
                    "| `border` | rules and table lines |\n"
                )
            target = out / name
            target.write_text(text, encoding="utf-8")
            written.append(target)
    return written


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m designforge.sitetheme", description=__doc__.splitlines()[0]
    )
    parser.add_argument("action", choices=("export", "showcase"))
    parser.add_argument("out", type=Path)
    parser.add_argument("--theme", help="a packaged theme id or a theme folder (default: handbook)")
    args = parser.parse_args(argv)
    theme: str | Path | None = args.theme
    if theme and ("/" in str(theme) or Path(str(theme)).is_dir()):
        theme = Path(str(theme))
    try:
        action: Callable[[Path, str | Path | None], list[Path]] = (
            export_site_theme if args.action == "export" else write_showcase
        )
        written = action(args.out, theme)
    except (OSError, ValueError) as exc:
        print(f"sitetheme: {exc}", file=sys.stderr)
        return 2
    print(f"sitetheme {args.action}: {len(written)} file(s) in {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
