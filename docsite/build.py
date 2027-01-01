"""The DesignForge documentation site on the common template of the forge sites (``DF-DEC-014``).

The pages come from three places:

* hand-written pages under ``docs/`` (Get started, Examples, the Project guides, the glossary);
* ``docs/using.md``, cut by its ``##`` headings: Install and one guide per heading;
* the package itself, at build time: the Look pages draw the tokens, the page parts, the posters,
  the viewer and the social card with this release; Reference reads the schemas, the docstrings and
  the programs' help; Examples reads CoreForge's registry; Project comes from
  ``coreforge.projectsite``.

``python -m docsite fetch-project`` gathers the Project facts, ``build`` writes the Quarto project
into ``_docsite``, ``check`` checks its links, ``quarto render _docsite`` renders it and the
post-render step (``chrome.py``) adds the chrome.
"""

from __future__ import annotations

import ast
import contextlib
import io
import json
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Any

from coreforge import projectsite as ps
from coreforge import quartosite as qs
from coreforge import sitebuild as sb
from coreforge.site import Link as LlmsLink
from coreforge.site import llms_txt, robots_txt
from coreforge.sitebuild import demote, header, page_description, slug

REPO = Path(__file__).resolve().parents[1]
DOCS = REPO / "docs"
OUT = REPO / "_docsite"
SITE_URL = "https://cesarcastrocuba.github.io/designforge/"
OWNER_REPO = "cesarcastrocuba/designforge"
REPOSITORY = f"https://github.com/{OWNER_REPO}"
RAW = f"https://raw.githubusercontent.com/{OWNER_REPO}/main/"
THEME = "_theme"
LAYER = "designforge.css"
DESCRIPTION = (
    "DesignForge is the shared look of the forges: themes and design tokens, fonts, stylesheets, "
    "the common template of the forge sites, and the Word, Typst, social card, viewer and poster "
    "templates."
)
USING = "docs/using.md"

PROJECT = ps.Project(
    repo="designforge",
    title="DesignForge",
    root=REPO,
    package="designforge",
    stack_page="../get-started/what-is-designforge.md#tech-stack",
)

ROOT_PAGES = {"README.md": "getting-started.md", "CONTRIBUTING.md": "contributing.md"}
GENERATED = {
    "docs/decisions.md": "project/decisions.qmd",
    "STATUS.md": "project/status.qmd",
    "CHANGELOG.md": "project/changelog.qmd",
    "SECURITY.md": "project/security.qmd",
    "NOTICE.md": "project/licences.qmd",
    "docs/site/themes.md": "look/themes.qmd",
    "docs/site/colors.md": "look/colors.qmd",
    "docs/site/contrast.md": "look/contrast.qmd",
    "docs/site/typography.md": "look/typography.qmd",
    "docs/site/components.md": "look/components.qmd",
}

Page = tuple[str, str, str]


# --------------------------------------------------------------------------- the guide, cut


def headings(source: str) -> list[tuple[str, str]]:
    """The ``##`` headings of ``source`` with their text up to the next one; the text before the
    first is ``("", intro)``."""
    text = (REPO / source).read_text(encoding="utf-8")
    found: list[tuple[str, list[str]]] = [("", [])]
    fence = ""
    for line in text.splitlines(keepends=True)[1:]:
        match = re.match(r"\s*(`{3,}|~{3,})", line)
        if match:
            fence = "" if fence and line.strip() == fence else (fence or match.group(1))
        heading = None if fence else re.match(r"## (.+)", line)
        if heading:
            found.append((heading.group(1).strip(), []))
            continue
        found[-1][1].append(line)
    return [(title, "".join(body)) for title, body in found]


def section(heading: str) -> str:
    for title, body in headings(USING):
        if title == heading:
            return body
    raise KeyError(f"{USING}: no heading {heading!r}")


@dataclass(frozen=True)
class Guide:
    heading: str
    icon: str
    summary: str

    @property
    def path(self) -> str:
        return f"guides/{slug(self.heading)}.qmd"


GUIDE_CUTS = (
    Guide(
        "Pick a theme",
        "palette",
        "Choose the active theme and call the web, print and Word generators.",
    ),
    Guide(
        "Publish a documentation site",
        "globe",
        "The site theme for CoreForge's one-column generator, and its components.",
    ),
    Guide(
        "Stage the look for Quarto",
        "brush",
        "The handbook look for a Quarto book or site, staged by designforge.quarto.",
    ),
    Guide(
        "Build a docs site on the common template",
        "layout-three-columns",
        "The three-column template: theme, page parts and chrome.",
    ),
    Guide(
        "Word files and social cards",
        "file-earmark-word",
        "Word fonts, the DOCX reference, social cards and the web font subsets.",
    ),
    Guide(
        "Show a document in the viewer",
        "collection-play",
        "Slides, flashcards and quizzes from a viewer manifest.",
    ),
    Guide(
        "Show a chapter on a poster",
        "easel",
        "A chapter or a document on one page, in five models.",
    ),
    Guide(
        "Add a theme",
        "plus-square",
        "A new packaged theme: files, checks and the Owner's decision.",
    ),
)
INSTALL = "get-started/install.qmd"
PLACES = {slug(g.heading): g.path for g in GUIDE_CUTS} | {"install": INSTALL}


def target(path: str, anchor: str) -> tuple[str | None, str] | None:
    """A link to ``docs/using.md`` goes to the page cut from that heading."""
    if path == USING:
        return (PLACES.get(anchor, "guides/index.qmd"), "")
    return None


# --------------------------------------------------------------------------- page lists

LOOK_TOKENS: list[Page] = [
    ("look/themes.qmd", "Themes", "palette"),
    ("look/colors.qmd", "Colours", "droplet"),
    ("look/contrast.qmd", "Contrast", "circle-half"),
    ("look/typography.qmd", "Typography", "fonts"),
    ("look/components.qmd", "Components", "puzzle"),
]
LOOK_PARTS: list[Page] = [
    ("look/site-chrome.qmd", "Site chrome", "window"),
    ("look/cards-and-shelves.qmd", "Cards and shelves", "grid-3x2-gap"),
    ("look/posters.qmd", "Posters", "easel"),
    ("look/viewer.qmd", "Viewer", "collection-play"),
    ("look/social-cards.qmd", "Social cards", "share"),
]
GET_STARTED: list[tuple[str, list[Page]]] = [
    ("", [("getting-started.md", "Overview", "signpost")]),
    (
        "First steps",
        [
            ("get-started/what-is-designforge.md", "What is DesignForge", "info-circle"),
            (INSTALL, "Install", "download"),
            ("get-started/quickstart.md", "Quickstart", "lightning"),
        ],
    ),
    (
        "How it works",
        [
            ("get-started/tokens-and-themes.md", "Tokens and themes", "sliders"),
            ("get-started/site-template.md", "The site template", "layout-three-columns"),
            ("get-started/look-templates.md", "Look templates", "file-earmark-richtext"),
        ],
    ),
    (
        "Help",
        [
            ("get-started/faq.md", "FAQ", "question-circle"),
            ("get-started/troubleshooting.md", "Troubleshooting", "wrench"),
        ],
    ),
]
GUIDES: list[Page] = [
    ("guides/index.qmd", "Overview", "grid-3x3-gap"),
    *((g.path, g.heading, g.icon) for g in GUIDE_CUTS),
]
EXAMPLES: list[Page] = [
    ("examples/index.md", "Overview", "info-circle"),
    ("examples/sites.qmd", "Sites that use it", "people"),
]
REFERENCE: list[Page] = [
    ("reference/commands.qmd", "Commands", "terminal"),
    ("reference/token-schema.qmd", "Token schema", "braces"),
    ("reference/manifests.qmd", "Poster and viewer schemas", "filetype-json"),
    ("reference/python-api.qmd", "Python API", "code-slash"),
    (ps.DEPENDENCIES, "Dependencies and versions", "diagram-3"),
    ("glossary.md", "Glossary", "alphabet"),
]
GENERATED_PAGES = frozenset(
    {
        INSTALL,
        "look/index.qmd",
        *(p for p, _, _ in (*LOOK_TOKENS, *LOOK_PARTS)),
        *(p for p, _, _ in GUIDES),
        "examples/sites.qmd",
        *(p for p, _, _ in REFERENCE if p.endswith(".qmd")),
        *(
            f"project/{name}.qmd"
            for name in (
                "status",
                "roadmap",
                "releases",
                "changelog",
                "decisions",
                "security",
                "licences",
            )
        ),
    }
)

SITE = sb.Docs(
    root=REPO,
    repository=REPOSITORY,
    root_pages=ROOT_PAGES,
    generated=GENERATED,
    generated_pages=GENERATED_PAGES,
    internal=("docs/site/",),
)


def rewrite(text: str, source: str, here: str) -> str:
    return SITE.rewrite(text, source, here, target)


# --------------------------------------------------------------------------- page parts


def docs_page(
    title: str, body: str, source: str, *, raw: str, extra: dict[str, Any] | None = None
) -> str:
    """A docs page: the header, the metadata line, the body, the tools."""
    from designforge.quartosite import last_changed, page_meta, page_tools

    meta = page_meta(RAW + source, raw, last_changed(REPO, source))
    tools = page_tools(REPOSITORY, source, title)
    return (
        header(title, page_description(body), **(extra or {}))
        + sb.html_block(meta)
        + "\n"
        + body.strip()
        + "\n\n"
        + sb.html_block(tools)
    )


def generated_page(title: str, description: str, body: str, source: str = "") -> str:
    """A page drawn from the package: the header, a line that says where it comes from, the body."""
    where = (
        f'<p class="site-generated-note">Drawn from <a href="{REPOSITORY}/blob/main/{source}">'
        f"<code>{escape(source)}</code></a> when the site is built.</p>"
        if source
        else ""
    )
    return (
        header(title, description)
        + (sb.html_block(where) + "\n" if where else "")
        + body.strip()
        + "\n"
    )


def cut_page(path: str, title: str, heading: str) -> str:
    body = rewrite(section(heading), USING, path)
    return docs_page(title, demote(body), USING, raw=section(heading))


def guides_index() -> str:
    from designforge.quartosite import cover_hue, shelf, shelf_card

    intro = rewrite(headings(USING)[0][1], USING, "guides/index.qmd")
    cards = shelf(
        shelf_card(
            href=g.path.removeprefix("guides/").replace(".qmd", ".html"),
            kicker="Guide",
            title=g.heading,
            heading=g.heading,
            chips=["Using DesignForge"],
            text_line=g.summary,
            links=[("Open", g.path.removeprefix("guides/").replace(".qmd", ".html"))],
            colour=cover_hue(index),
        )
        for index, g in enumerate(GUIDE_CUTS)
    )
    return generated_page(
        "Guides",
        "How a forge uses DesignForge, one task per page.",
        intro + "\n" + sb.html_block(cards),
    )


# --------------------------------------------------------------------------- Look


def _showcase(name: str) -> tuple[str, str, str]:
    from designforge import sitetheme

    title, lead, keys = sitetheme.SHOWCASE[name]
    html = "".join(
        f'<div class="df-generated df-{key}">{sitetheme.SECTIONS[key]()}</div>' for key in keys
    )
    return title, lead, html


def token_page(name: str) -> str:
    from designforge.themes import load_theme

    title, lead, html = _showcase(name)
    theme = load_theme()
    body = f"Theme: `{theme.id}` ({theme.title}).\n\n" + sb.html_block(html)
    return generated_page(
        title, page_description(lead), body, "src/designforge/themes/handbook/tokens.json"
    )


def components_page() -> str:
    from designforge import design

    callouts = design.load_tokens()["callout"]
    blocks = "\n".join(
        f'::: {{.callout-{name if name != "review" else "note"} title="{name.capitalize()}"}}\n'
        f"A `{name}` callout, from the theme's `callout.{name}` tokens.\n:::\n"
        for name in callouts
    )
    return generated_page(
        "Components",
        "Callouts, tables, code and questions as every site of the theme draws them.",
        "## Callouts {#callouts}\n\nIn Markdown a callout is a GitHub alert, such as `> [!NOTE]`; in Quarto, "
        "a `callout` block. Their colours come from the theme's `callout` tokens.\n\n"
        + blocks
        + "\n## Tables {#tables}\n\n| Token | Use |\n| --- | --- |\n| `accent` | links and focus |\n"
        "| `border` | rules and table lines |\n| `muted` | secondary text |\n\n"
        "A wide table scrolls sideways on a phone, with a shadow on the side that has more.\n\n"
        '## Code {#code}\n\n```python\nfrom designforge.themes import use_theme\n\nwith use_theme("handbook"):\n'
        "    ...\n```\n\nA code block gets a copy button.\n\n"
        "## Questions {#questions}\n\n"
        + sb.html_block(
            '<details class="site-qa"><summary>Where do these colours come from?</summary>'
            "<p>From the active theme's tokens: no page names a colour value.</p></details>"
        ),
        "src/designforge/themes/handbook/tokens.json",
    )


def site_chrome_page() -> str:
    from designforge import sitechrome

    family = "\n".join(
        f"{i}. [{name}]({url})" for i, (name, url) in enumerate(sitechrome.FAMILY, 1)
    )
    return generated_page(
        "Site chrome",
        "The top bar, the sidebar, the phone drawer and the footer every forge site shares.",
        "Every forge site has the same chrome (`DF-DEC-003`, `DF-DEC-013`, `DF-DEC-014`). This page is "
        "itself an example: resize the window to see it change.\n\n"
        "## Top bar {#top-bar}\n\nThe brand on the left; the sections on the right, each with an icon, then "
        "the Forges menu, the source link, the theme switch and search (Ctrl+K or /). A section opens a "
        "menu that lists the same pages, in the same order, as its sidebar.\n\n"
        "## Sidebar and contents {#sidebar}\n\nOn a wide screen a page has three columns: the section's "
        "pages on the left with a progress count, the page, and *On this page* on the right.\n\n"
        "## Phone drawer {#phone-drawer}\n\nUp to 991.98 px wide the top bar folds into a button on the "
        "**left** that opens a drawer from the left. The drawer repeats the top bar in its order: the "
        "current section's pages first, a menu's headings as sub-groups under the menu's name, then the "
        "source and the Forges.\n\n"
        "## Forges menu {#forges}\n\nEvery site links the whole family in one order, the same in the menu and "
        f"the footer:\n\n{family}\n\n"
        "## Footer {#footer}\n\nA band in the bar's tone with a rule on top: a bold line that names the "
        "site, then the version, licences, source and the family line.\n\n"
        "## Dark scheme {#dark}\n\nThe switch follows the system until the reader picks a scheme, with a "
        "circular reveal. Drawn diagrams and examples are inverted with their hues kept, so their lines and "
        "text turn light.\n",
        "src/designforge/sitechrome.py",
    )


def cards_page() -> str:
    from designforge.quartosite import (
        Door,
        cover_hue,
        doors,
        feature_cards,
        figure_block,
        gallery,
        gallery_card,
        shelf,
        shelf_card,
    )

    cards = shelf(
        shelf_card(
            href=f"{title.lower()}.html",
            kicker="Look",
            title=title,
            heading=title,
            chips=[chip],
            text_line=line,
            links=[("Open", f"{title.lower()}.html")],
            colour=cover_hue(index),
        )
        for index, (title, chip, line) in enumerate(
            [
                ("Themes", "Tokens", "The packaged themes and what each one is for."),
                ("Posters", "Look template", "A chapter or a document on one page."),
                ("Viewer", "Look template", "Slides, flashcards and quizzes in the browser."),
            ]
        )
    )
    door_html = doors(
        [
            Door(
                "../get-started/quickstart.html",
                "Site owners",
                "Theme a site",
                "Five steps to the common look.",
                "Quickstart",
                "check",
            ),
            Door(
                "../guides/index.html",
                "Forges",
                "Use a template",
                "Word, social cards, viewer, posters.",
                "The guides",
                "layout",
            ),
            Door(
                "themes.html",
                "Designers",
                "Read the tokens",
                "Colours, contrast and type.",
                "Themes",
                "design",
            ),
        ]
    )
    band = feature_cards(
        "One look",
        "Feature cards",
        [
            ("shield", "Contrast-checked", "Every theme meets its contrast pairs."),
            ("pin", "Pinned", "Callers pin a released commit."),
            ("spark", "Live", "Every part on this page is drawn by this release."),
            ("door", "Light and dark", "Both schemes, and print."),
        ],
    )
    return generated_page(
        "Cards and shelves",
        "The Library card, doors, feature cards, drawings with their source and galleries of the template, drawn with this release.",
        "## Shelf cards {#shelf}\n\n`shelf_card` and `shelf`: the Library card, used for books, packs, guides "
        "and pages. A small cover on the left, chips, a title, one line and a link.\n\n"
        + sb.html_block(cards)
        + "\n\n## Doors {#doors}\n\n`doors`: a home's main paths, one per kind of reader.\n\n"
        + sb.html_block(door_html)
        + "\n\n## Feature cards {#features}\n\n`feature_cards`: a band of short claims with an icon.\n\n"
        + sb.html_block(band)
        + "\n\n## Drawing with its source {#figure}\n\n`figure_block`: a drawing and the source that "
        "draws it, in tabs (*Diagram*, *YAML*), with *Copy* and a full-screen button at the drawing's bottom "
        "right, where full screen shows both side by side (`DF-DEC-017`).\n\n"
        + sb.html_block(figure_block(_SAMPLE_DRAWING, _SAMPLE_SOURCE))
        + "\n\n## Gallery {#gallery}\n\n`gallery_card` and `gallery`: a click opens the drawing large "
        "beside its source, with previous and next.\n\n"
        + sb.html_block(gallery(
            gallery_card(href="#gallery", title=title, chip=chip, drawing=_SAMPLE_DRAWING, source=_SAMPLE_SOURCE)
            for title, chip in [("Three steps", "steps"), ("The same, again", "steps")]))
        + "\n",
        "src/designforge/quartosite.py",
    )


_SAMPLE_SOURCE = "type: steps\ntitle: Theme a site\nsteps:\n  - Stage the theme\n  - Write the pages\n  - Apply the chrome\n"
_SAMPLE_DRAWING = (
    '<svg viewBox="0 0 420 90" role="img" aria-label="Three steps: stage the theme, write the pages, apply the chrome" '
    'font-family="Inter, sans-serif" font-size="13">'
    + "".join(
        f'<rect x="{10 + i * 140}" y="20" width="120" height="50" rx="10" fill="#1F6F5C"/>'
        f'<text x="{70 + i * 140}" y="50" fill="#FFFDF8" text-anchor="middle">{label}</text>'
        for i, label in enumerate(["Stage the theme", "Write the pages", "Apply the chrome"]))
    + "</svg>"
)


def _releases() -> list[tuple[str, str]]:
    """``(version, date)`` of every release in the changelog, oldest first."""
    text = (REPO / "CHANGELOG.md").read_text(encoding="utf-8")
    return list(reversed(re.findall(r"^## \[(\d+\.\d+\.\d+)\] - (\d{4}-\d{2}-\d{2})", text, re.M)))


_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def poster_manifests() -> list[dict[str, Any]]:
    base = {"schema": "designforge.poster/1", "language": "en"}
    road = {
        **base,
        "model": "road",
        "eyebrow": "Road",
        "title": "From tokens to a published site",
        "items": [
            {
                "label": "Tokens",
                "text": "A theme's roles and values.",
                "link": "../get-started/tokens-and-themes.html",
            },
            {
                "label": "Validate",
                "text": "Schema, references and contrast.",
                "link": "contrast.html",
            },
            {
                "label": "Stage",
                "text": "Theme files beside the pages.",
                "link": "../get-started/site-template.html",
            },
            {"label": "Render", "text": "Quarto writes the pages."},
            {
                "label": "Chrome",
                "text": "apply_chrome adds the drawer.",
                "link": "site-chrome.html",
            },
        ],
    }
    cycle = {
        **base,
        "model": "cycle",
        "eyebrow": "Cycle",
        "title": "How a change reaches every site",
        "center": {"label": "One look", "text": "Pinned by every forge"},
        "items": [
            {"label": "Change", "text": "One subject, one branch."},
            {"label": "Check", "text": "make check and make full."},
            {"label": "Review", "text": "Another person or agent."},
            {"label": "Release", "text": "A tag on a released commit."},
            {"label": "Repin", "text": "stack-sync opens the pull requests."},
        ],
    }
    compare = {
        **base,
        "model": "compare",
        "eyebrow": "Compare",
        "title": "Three ways to give a site the look",
        "items": [
            {
                "label": "Common template",
                "text": "A three-column docs site.",
                "gain": "Same pages as every forge",
                "cost": "Quarto and CoreForge",
                "link": "../guides/build-a-docs-site-on-the-common-template.html",
            },
            {
                "label": "Quarto staging",
                "text": "A book or a custom site.",
                "gain": "Full control of the layout",
                "cost": "The site writes its own config",
                "link": "../guides/stage-the-look-for-quarto.html",
            },
            {
                "label": "Site theme",
                "text": "CoreForge's one-column generator.",
                "gain": "No Quarto",
                "cost": "The older look",
                "link": "../guides/publish-a-documentation-site.html",
            },
        ],
    }
    releases = _releases()
    days: dict[str, list[str]] = {}
    for version, date in releases:
        if version.endswith(".0"):
            days.setdefault(date, []).append(version)
    # One month on the axis, so a day is a number on it: the month of the latest minor release
    # (a patch alone in a new month puts nothing on the axis).
    month = max(days)[:7]
    moments = [(date, versions) for date, versions in days.items() if date.startswith(month)][-8:]
    first = int(moments[0][0][-2:])
    last = int(moments[-1][0][-2:])
    timeline = {
        **base,
        "model": "timeline",
        "eyebrow": "Timeline",
        "title": "Minor releases, from the changelog",
        "axis": {
            "start": first,
            "end": last + 1,
            "step": 2,
            "prefix": _MONTHS[int(moments[0][0][5:7]) - 1] + " ",
        },
        "items": [
            {
                "label": " and ".join(versions)
                if len(versions) < 3
                else f"{versions[0]} to {versions[-1]}",
                "text": date,
                "at": int(date[-2:]),
            }
            for date, versions in moments
        ],
    }
    levels = {
        **base,
        "model": "levels",
        "eyebrow": "Levels",
        "title": "The layers of the look",
        "items": [
            {"label": "Tokens", "text": "Roles and values of a theme."},
            {"label": "Generators", "text": "CSS, fonts, Typst and Word values."},
            {"label": "Templates", "text": "Site template, viewer, posters, cards."},
            {"label": "Sites and documents", "text": "What readers see."},
        ],
    }
    return [road, cycle, compare, timeline, levels]


def posters_page() -> str:
    from designforge import poster

    parts = []
    for manifest in poster_manifests():
        problems = poster.manifest_problems(manifest)
        if problems:
            raise ValueError(f"poster {manifest['model']}: {problems}")
        parts.append(
            f"## {manifest['eyebrow']} {{#{manifest['model']}}}\n\n"
            + sb.html_block(poster.poster_markup(manifest))
        )
    return generated_page(
        "Posters",
        "The five poster models, drawn by this release from small manifests.",
        "A poster shows a chapter or a document on one page (`DF-DEC-012`). Each one below is drawn by "
        "`poster.poster_markup` from a manifest about DesignForge itself; the timeline reads the changelog. "
        "[Show a chapter on a poster](../guides/show-a-chapter-on-a-poster.qmd) explains the manifest.\n\n"
        + sb.html_block('<link rel="stylesheet" href="poster.css">')
        + "\n\n"
        + "\n\n".join(parts),
        "src/designforge/poster.py",
    )


def glossary_terms() -> list[tuple[str, str]]:
    text = (DOCS / "glossary.md").read_text(encoding="utf-8")
    return [
        (term, " ".join(body.split()))
        for term, body in re.findall(r"\*\*(.+?)\.\*\* (.+?)(?=\n\n|\Z)", text, re.S)
    ]


def viewer_manifests() -> list[dict[str, Any]]:
    cards = {
        "schema": "designforge.viewer/1",
        "mode": "cards",
        "title": "DesignForge glossary",
        "language": "en",
        "items": [
            {"front": term, "back": definition, "kind": "Term", "link": "../glossary.html"}
            for term, definition in glossary_terms()[:8]
        ],
    }
    quiz = {
        "schema": "designforge.viewer/1",
        "mode": "quiz",
        "title": "DesignForge in three questions",
        "language": "en",
        "items": [
            {
                "question": "Where does a forge site's _quarto.yml come from?",
                "options": ["DesignForge", "CoreForge", "Each site writes it by hand"],
                "answer": 1,
                "explanation": "CoreForge writes the structure; DesignForge gives the look.",
                "link": "../get-started/site-template.html",
            },
            {
                "question": "What does a forge name in its styles?",
                "options": ["Colour values", "Token roles", "Bootstrap classes"],
                "answer": 1,
                "explanation": "Roles such as accent and muted, so a theme can change every site.",
                "link": "../get-started/tokens-and-themes.html",
            },
            {
                "question": "Where does the phone menu open?",
                "options": ["On the left", "On the right", "At the bottom"],
                "answer": 0,
                "explanation": "On every site, from a button on the left (DF-DEC-013).",
                "link": "site-chrome.html",
            },
        ],
    }
    return [cards, quiz]


def viewer_page() -> str:
    from designforge import viewer

    cards, quiz = viewer_manifests()
    for manifest in (cards, quiz):
        problems = viewer.manifest_problems(manifest)
        if problems:
            raise ValueError(f"viewer {manifest['mode']}: {problems}")
    return generated_page(
        "Viewer",
        "Flashcards and a quiz in the document viewer, drawn by this release.",
        "The viewer shows a book's or a document's inner parts: slides, flashcards and quizzes "
        "(`DF-DEC-007`, `DF-DEC-008`). The cards below are this site's [glossary](../glossary.md); the quiz "
        "is about DesignForge. [Show a document in the viewer](../guides/show-a-document-in-the-viewer.qmd) "
        "explains the manifest and the keys.\n\n"
        + sb.html_block('<link rel="stylesheet" href="viewer.css">')
        + "\n\n## Flashcards {#cards}\n\n"
        + sb.html_block(viewer.viewer_markup(cards))
        + "\n\n## Quiz {#quiz}\n\n"
        + sb.html_block(viewer.viewer_markup(quiz))
        + "\n\n"
        + sb.html_block('<script src="viewer.js" defer></script>'),
        "src/designforge/viewer.py",
    )


SOCIAL = "og-image.png"


def social_card(out: Path) -> bool:
    """Draw this site's social card into the theme folder; False without Pillow."""
    try:
        from designforge.social import write_social_card
    except ImportError:  # pragma: no cover - the module itself needs no Pillow to import
        return False
    try:
        write_social_card(
            out / THEME / SOCIAL,
            "DesignForge",
            ["The shared look of the forges.", "Themes, tokens and templates."],
            url="cesarcastrocuba.github.io/designforge",
        )
    except ImportError:
        return False
    return True


def social_page(drawn: bool) -> str:
    image = (
        sb.html_block(
            f'<img class="site-social-card" src="../{THEME}/{SOCIAL}" alt="DesignForge social card" width="600">'
        )
        if drawn
        else "The build that wrote this page had no Pillow, so the card was not drawn."
    )
    return generated_page(
        "Social cards",
        "The 1200 x 630 card a link preview shows, drawn from the theme for this site.",
        "`designforge.social` draws the card a site's Open Graph metadata points to, from the theme's "
        "colours and Inter (`designforge[images]`). This site's card is drawn by the build:\n\n"
        + image
        + "\n\nA book's richer card (series, title, summary, author, edition, licence) is "
        "`designforge.social.typst_card(...)`, which the book build compiles with Quarto's Typst. "
        "[Word files and social cards](../guides/word-files-and-social-cards.qmd) has the commands.\n",
        "src/designforge/social.py",
    )


def look_index() -> str:
    from designforge.quartosite import cover_hue, shelf, shelf_card

    lines = {
        "Themes": "The packaged themes.",
        "Colours": "Every colour role in light, dark and print.",
        "Contrast": "The pairs each theme keeps readable.",
        "Typography": "Display, body and code styles.",
        "Components": "Callouts, tables, code and questions.",
        "Site chrome": "Top bar, sidebar, phone drawer and footer.",
        "Cards and shelves": "The Library card, doors and feature cards.",
        "Posters": "The five poster models.",
        "Viewer": "Flashcards and a quiz.",
        "Social cards": "The link preview card.",
    }

    def cards(pages: Sequence[Page], chip: str, offset: int) -> str:
        return shelf(
            shelf_card(
                href=path.removeprefix("look/").replace(".qmd", ".html"),
                kicker="Look",
                title=title,
                heading=title,
                chips=[chip],
                text_line=lines[title],
                links=[("Open", path.removeprefix("look/").replace(".qmd", ".html"))],
                colour=cover_hue(offset + index),
            )
            for index, (path, title, _) in enumerate(pages)
        )

    return generated_page(
        "Look",
        "Every part of the look, drawn by this release with the default theme.",
        "Each page of this section is drawn when the site is built, from the package itself, so it shows "
        "exactly what a forge gets from this release.\n\n## Tokens {#tokens}\n\n"
        + sb.html_block(cards(LOOK_TOKENS, "Tokens", 0))
        + "\n\n## Parts and templates {#parts}\n\n"
        + sb.html_block(cards(LOOK_PARTS, "Template", len(LOOK_TOKENS)))
        + "\n",
    )


# --------------------------------------------------------------------------- Examples and Reference


def registry() -> dict[str, Any]:
    """CoreForge's registry, as shipped in the pinned CoreForge package."""
    import importlib.resources

    text = (
        importlib.resources.files("coreforge").joinpath("registry.json").read_text(encoding="utf-8")
    )
    data: dict[str, Any] = json.loads(text)
    return data


def sites_page() -> str:
    data = registry()
    users = [r for r in data["repos"] if "designforge" in (r.get("uses") or [])]
    kinds: dict[str, list[dict[str, Any]]] = {}
    for repo in users:
        kinds.setdefault(repo["kind"], []).append(repo)
    owner = OWNER_REPO.split("/")[0]
    parts = [
        f"{len(users)} repositories of CoreForge's registry use DesignForge, each pinned to a released "
        "commit. The list is read from the registry when the site is built.\n"
    ]
    for kind, items in kinds.items():
        parts.append(f"\n## {kind.capitalize()} {{#{kind}}}\n")
        parts.append("| Repository | Status | Site |\n| --- | --- | --- |")
        for repo in items:
            site = f"[site]({repo['site']})" if repo.get("site") else ""
            parts.append(
                f"| [{repo.get('title', repo['name'])}](https://github.com/{owner}/{repo['name']}) "
                f"| {repo.get('status', '')} | {site} |"
            )
    return generated_page(
        "Sites that use it",
        "Every repository that takes its look from DesignForge, from CoreForge's registry.",
        "\n".join(parts) + "\n",
        "",
    )


PROGRAMS = (
    (
        "python -m designforge.sitetheme",
        "designforge.sitetheme",
        "Write a site theme folder, or the showcase pages, for CoreForge's one-column generator.",
    ),
    (
        "python -m designforge.social",
        "designforge.social",
        "Draw a social card (needs designforge[images]).",
    ),
)


def _help(module: str) -> str:
    import importlib

    main = importlib.import_module(module).main
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer), contextlib.suppress(SystemExit):
        main(["--help"])
    return buffer.getvalue().replace("usage: ", "", 1).rstrip()


def commands_page() -> str:
    parts = [
        "DesignForge is a library; these are its programs. Each block is the program's own `--help`, "
        "read when the site is built.\n"
    ]
    for program, module, what in PROGRAMS:
        parts.append(
            f"\n## `{program}` {{#{slug(module)}}}\n\n{what}\n\n```text\n{_help(module)}\n```\n"
        )
    parts.append(
        "\n## `python -m designforge.reference_docx [OUT]` {#reference-docx}\n\n"
        "Writes the DOCX reference document to `OUT` (default: the packaged "
        "`assets/docx/reference.docx`). It takes no options.\n\n"
        "## `python scripts/subset_web_fonts.py` {#subset-web-fonts}\n\n"
        "Regenerates the WOFF2 subsets from the committed TTF files (repository checkout, needs "
        "`fonttools[woff]`).\n"
    )
    return generated_page(
        "Commands", "The programs DesignForge ships, from their own help.", "".join(parts)
    )


def _schema(name: str) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(
        (REPO / "src" / "designforge" / "schemas" / name).read_text(encoding="utf-8")
    )
    return data


def _type(spec: dict[str, Any]) -> str:
    if "$ref" in spec:
        return f"`{spec['$ref'].rsplit('/', 1)[-1]}`"
    if "const" in spec:
        return f"`{json.dumps(spec['const'])}`"
    if "enum" in spec:
        return " · ".join(f"`{v}`" for v in spec["enum"])
    kind = spec.get("type", "")
    if kind == "array":
        return f"list of {_type(spec.get('items', {}))}"
    if isinstance(kind, list):
        return " or ".join(kind)
    return str(kind)


def _cell(text: str) -> str:
    return " ".join(str(text).split()).replace("|", "\\|")


def schema_tables(schema: dict[str, Any], level: str = "##") -> str:
    parts = []
    required = set(schema.get("required", []))
    rows = ["| Field | Type | Required | Notes |", "| --- | --- | --- | --- |"]
    for key, spec in schema.get("properties", {}).items():
        rows.append(
            f"| `{key}` | {_cell(_type(spec))} | {'yes' if key in required else ''} | {_cell(spec.get('description', ''))} |"
        )
    parts.append("\n".join(rows))
    for name, spec in (schema.get("$defs") or {}).items():
        if "properties" in spec:
            parts.append(f"\n{level} `{name}` {{#{slug(name)}}}\n\n" + schema_tables(spec, level))
    return "\n".join(parts)


def token_schema_page() -> str:
    schema = _schema("design-tokens.schema.json")
    rows = ["| Group | Type | Required | Notes |", "| --- | --- | --- | --- |"]
    required = set(schema.get("required", []))
    for key, spec in schema.get("properties", {}).items():
        rows.append(
            f"| `{key}` | {_cell(_type(spec))} | {'yes' if key in required else ''} | {_cell(spec.get('description', ''))} |"
        )
    defs = "\n".join(
        f"\n## `{name}` {{#{slug(name)}}}\n\n{_cell(spec.get('description', ''))}\n\n"
        + schema_tables(spec, "###")
        for name, spec in (schema.get("$defs") or {}).items()
        if "properties" in spec
    )
    return generated_page(
        "Token schema",
        "The fields of tokens.json, read from the token schema.",
        f"{_cell(schema.get('description', ''))}\n\n## Groups {{#groups}}\n\n"
        + "\n".join(rows)
        + "\n"
        + defs
        + "\n",
        "src/designforge/schemas/design-tokens.schema.json",
    )


def manifests_page() -> str:
    parts = []
    for name, title in (("poster.schema.json", "Poster"), ("viewer.schema.json", "Viewer")):
        schema = _schema(name)
        parts.append(
            f"\n## {title} manifest {{#{title.lower()}}}\n\n{_cell(schema.get('description', ''))} "
            f"Schema id `{schema.get('$id', '')}`.\n\n" + schema_tables(schema, "###")
        )
    return generated_page(
        "Poster and viewer schemas",
        "The fields of the poster and viewer manifests, read from their schemas.",
        "A forge describes a poster or a viewer document in a JSON manifest; DesignForge checks it against "
        "these schemas before drawing (`manifest_problems`).\n" + "\n".join(parts) + "\n",
        "src/designforge/schemas/",
    )


def _first_line(node: ast.AST) -> str:
    doc = (
        ast.get_docstring(node)
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef))
        else None
    )
    return " ".join((doc or "").strip().split("\n\n")[0].split())


def _signature(node: ast.FunctionDef) -> str:
    args = [a.arg for a in node.args.posonlyargs + node.args.args]
    if node.args.vararg:
        args.append("*" + node.args.vararg.arg)
    elif node.args.kwonlyargs:
        args.append("*")
    args += [a.arg for a in node.args.kwonlyargs]
    if node.args.kwarg:
        args.append("**" + node.args.kwarg.arg)
    return f"{node.name}({', '.join(args)})"


API_MODULES = (
    "themes",
    "design",
    "quarto",
    "quartosite",
    "sitechrome",
    "sitetheme",
    "poster",
    "viewer",
    "social",
    "docx",
    "reference_docx",
    "assets",
    "validation",
)


def python_api_page() -> str:
    parts = [
        "Every public module, class and function of the package, with the first paragraph of its "
        "docstring, read from the source of this release.\n"
    ]
    for name in API_MODULES:
        source = REPO / "src" / "designforge" / f"{name}.py"
        tree = ast.parse(source.read_text(encoding="utf-8"))
        parts.append(f"\n## `designforge.{name}` {{#{slug(name)}}}\n\n{_first_line(tree)}\n")
        rows = []
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
                shown = (
                    _signature(node) if isinstance(node, ast.FunctionDef) else f"class {node.name}"
                )
                rows.append(f"| `{shown}` | {_cell(_first_line(node))} |")
        if rows:
            parts.append("| Name | What it does |\n| --- | --- |\n" + "\n".join(rows) + "\n")
    return generated_page(
        "Python API",
        "The public modules and functions of the package, from their docstrings.",
        "".join(parts),
        "src/designforge/",
    )


# --------------------------------------------------------------------------- home


def home_page() -> str:
    from designforge import poster, viewer
    from designforge.quartosite import (
        Cover,
        Door,
        cover_hue,
        doors,
        feature_cards,
        front_matter,
        site_hero,
    )
    from designforge.themes import list_themes

    roles = len(__import__("designforge.design", fromlist=["load_tokens"]).load_tokens()["color"])
    users = len([r for r in registry()["repos"] if "designforge" in (r.get("uses") or [])])
    top = site_hero(
        pill=f"{len(list_themes())} theme · {roles} colour roles · {users} repositories",
        title="One look",
        accent="for every forge.",
        lede="Themes and design tokens, the common template of the forge sites, and the Word, Typst, "
        "viewer and poster templates, from one pinned release.",
        actions=[("Get started", "getting-started.html"), ("See the look", "look/index.html")],
        facts=[
            (str(roles), "colour roles"),
            (str(len(poster.MODELS)), "poster models"),
            (str(len(viewer.MODES)), "viewer modes"),
        ],
        covers=[
            Cover("Tokens", "Colours", "handbook", cover_hue(0)),
            Cover("Template", "Cards", "quartosite", cover_hue(1)),
            Cover("Posters", "Five models", "poster", cover_hue(2)),
        ],
    )
    routes = doors(
        [
            Door(
                "get-started/quickstart.html",
                "Site owners",
                "Give a site the look",
                "Pin, stage, render: the common template.",
                "Quickstart",
                "check",
            ),
            Door(
                "look/index.html",
                "Designers",
                "See every part",
                "Tokens, chrome, cards, posters, viewer.",
                "The look",
                "design",
            ),
            Door(
                "guides/index.html",
                "Forges",
                "Use a template",
                "Word, social cards, viewer and posters.",
                "The guides",
                "layout",
            ),
        ]
    )
    band = feature_cards(
        "One source",
        "What DesignForge gives every forge",
        [
            (
                "shield",
                "Contrast-checked",
                "Every theme meets its WCAG contrast pairs, or the build fails.",
            ),
            (
                "pin",
                "Pinned, never copied",
                "Callers pin a released commit; one release changes every site.",
            ),
            ("editions", "Web, print and Word", "One set of tokens for sites, PDF and DOCX."),
            ("door", "Open", "MIT code and tokens; SIL OFL fonts."),
        ],
    )
    return "\n".join(
        [
            front_matter("DesignForge", DESCRIPTION, body_classes="portal-home site-portal"),
            sb.html_block(top + routes),
            sb.html_block(band),
        ]
    )


# --------------------------------------------------------------------------- sections and config


def _have(path: str) -> bool:
    return path.endswith(".qmd") or (DOCS / path).is_file() or path in ROOT_PAGES.values()


def _links(pages: Sequence[Page]) -> tuple[qs.Link, ...]:
    return tuple(qs.Link(path, text, icon) for path, text, icon in pages if _have(path))


def sections() -> list[qs.Section]:
    get_started = qs.Section(
        "Get started",
        "rocket-takeoff",
        tuple(qs.Group(title, _links(pages)) for title, pages in GET_STARTED),
    )
    look = qs.Section(
        "Look",
        "palette",
        (
            qs.Group("", (qs.Link("look/index.qmd", "Overview", "grid-3x3-gap"),)),
            qs.Group("Tokens", _links(LOOK_TOKENS)),
            qs.Group("Parts and templates", _links(LOOK_PARTS)),
        ),
    )
    guides = qs.Section("Guides", "book", (qs.Group("", _links(GUIDES)),))
    examples = qs.Section("Examples", "collection", (qs.Group("", _links(EXAMPLES)),))
    reference = qs.Section("Reference", "journal-code", (qs.Group("", _links(REFERENCE)),))
    project = qs.project_section(lambda p: p if _have(p) else None)
    return [get_started, look, guides, examples, reference, project]


def footer() -> str:
    from designforge import __version__
    from designforge.sitechrome import family_footer

    fonts = (
        '<a href="https://github.com/rsms/inter/blob/master/LICENSE.txt">Inter OFL</a>, '
        '<a href="https://github.com/JetBrains/JetBrainsMono/blob/master/OFL.txt">JetBrains Mono OFL</a>'
    )
    links = [
        f"DesignForge {escape(__version__)}",
        "Code and tokens: MIT",
        f"Fonts: {fonts}",
        f'<a href="{REPOSITORY}">Source</a>',
        f'<a href="{REPOSITORY}/issues">Report an issue</a>',
    ]
    return (
        '<strong class="footer-lead">DesignForge: the shared look of the forges.</strong><br>'
        + " · ".join(links)
        + family_footer(SITE_URL)
    )


def site_config(facts: dict[str, Any], social: bool) -> str:
    from designforge.quartosite import theme_format, theme_resources
    from designforge.sitechrome import family_menu, source_item

    html = theme_format(THEME, layer_name=LAYER)
    html.update(ps.giscus(PROJECT, facts))
    site = qs.Site(
        title="DesignForge",
        url=SITE_URL,
        description=DESCRIPTION,
        repository=REPOSITORY,
        favicon=f"{THEME}/favicon.svg",
        social_image=f"{THEME}/{SOCIAL}" if social else "",
        footer=footer(),
        post_render=("chrome.py",),
    )
    config = qs.quarto_config(
        site,
        sections(),
        html=html,
        after=[family_menu(), source_item(REPOSITORY)],
        resources=[
            *theme_resources(THEME),
            "robots.txt",
            "llms.txt",
            "look/poster.css",
            "look/viewer.css",
            "look/viewer.js",
            *redirects(),
        ],
    )
    return qs.to_yaml(config)


# --------------------------------------------------------------------------- old addresses


def redirects() -> dict[str, str]:
    """A page at each address of the site before the template (``site.toml``, until 0.16.1)."""
    using = {slug(g.heading): g.path.replace(".qmd", ".html") for g in GUIDE_CUTS} | {
        "install": INSTALL.replace(".qmd", ".html")
    }
    table: dict[str, tuple[str, dict[str, str]]] = {
        "using.html": ("guides/index.html", using),
        "themes.html": ("look/themes.html", {}),
        "colors.html": ("look/colors.html", {}),
        "contrast.html": ("look/contrast.html", {}),
        "typography.html": ("look/typography.html", {}),
        "components.html": ("look/components.html", {}),
        "decisions.html": ("project/decisions.html", {}),
        "status.html": ("project/status.html", {}),
        "changelog.html": ("project/changelog.html", {}),
        "security.html": ("project/security.html", {}),
        "notice.html": ("project/licences.html", {}),
    }
    return sb.redirect_pages(SITE_URL, table)


# --------------------------------------------------------------------------- the build

LAYER_CSS = """/* DesignForge's layer on the template: the showcase tables and the drawn examples. */
.df-swatch { display: inline-block; width: 2.5rem; height: 1.5rem; border-radius: 4px; border: 1px solid var(--border); vertical-align: middle; }
.df-sample { display: inline-block; padding: .15rem .6rem; border-radius: 4px; font-weight: 700; border: 1px solid var(--border); }
.df-type { padding: 1rem 0; border-bottom: 1px solid var(--border); }
.df-type-sample { margin: 0; color: var(--heading); }
.df-type-meta { margin: .35rem 0 0; color: var(--muted); font-size: var(--web-small-px); }
.site-generated-note { color: var(--muted); font-size: var(--web-small-px); }
.site-social-card { max-width: 100%; height: auto; border: 1px solid var(--border); border-radius: 8px; }
.site-poster { margin: 1rem 0 2.5rem; }
/* A poster's item links keep the poster's colours, not the page's link colour. */
#quarto-document-content .site-poster a { color: inherit; font-weight: inherit; text-decoration: none; background-image: none; }
#quarto-document-content .site-poster a:hover { text-decoration: underline; }
"""
CHROME = sb.chrome_script("docsite.build")
NOT_FOUND = sb.not_found_page("DesignForge")


def _has_hero(html: str) -> bool:
    return "portal-home" not in html


def apply_chrome(site: Path) -> int:
    from designforge.quartosite import apply_chrome as chrome

    return int(chrome(Path(site), hero=_has_hero))


def llms() -> str:
    base = SITE_URL.rstrip("/")

    def link(path: str, text: str) -> LlmsLink:
        return LlmsLink(text, f"{base}/{path.rsplit('.', 1)[0]}.html")

    start = [link(p, t) for _, pages in GET_STARTED for p, t, _ in pages if _have(p)]
    return llms_txt(
        "DesignForge",
        DESCRIPTION,
        [
            ("Start", start),
            ("Look", [link(p, t) for p, t, _ in (*LOOK_TOKENS, *LOOK_PARTS)]),
            ("Guides", [link(p, t) for p, t, _ in GUIDES]),
            ("Reference", [link(p, t) for p, t, _ in REFERENCE if _have(p)]),
            ("Optional", [LlmsLink("Source", REPOSITORY)]),
        ],
    )


def build_site(out: Path = OUT, log: Callable[[str], None] = print) -> dict[str, int]:
    from designforge import poster, viewer
    from designforge.design import favicon_svg
    from designforge.quartosite import write_theme

    out = Path(out)
    write_theme(out / THEME, layer=LAYER_CSS, layer_name=LAYER)
    (out / THEME / "favicon.svg").write_text(favicon_svg(), encoding="utf-8")
    drawn = social_card(out)
    pages: dict[str, str] = {}
    for path, target_path in SITE.pages():
        if path in GENERATED:
            continue
        raw = (REPO / path).read_text(encoding="utf-8")
        title, _, _ = sb.split_sections(raw)
        body = re.sub(r"\A#\s+.+?\n+", "", raw)
        if path == "README.md":
            title = "Overview"
        if path == USING:
            continue
        pages[target_path] = docs_page(
            title or "DesignForge", rewrite(body, path, target_path), path, raw=raw
        )
    pages[INSTALL] = cut_page(INSTALL, "Install", "Install")
    for guide in GUIDE_CUTS:
        pages[guide.path] = cut_page(guide.path, guide.heading, guide.heading)
    pages["guides/index.qmd"] = guides_index()
    pages["look/index.qmd"] = look_index()
    for name, path in (
        ("themes.md", "themes"),
        ("colors.md", "colors"),
        ("contrast.md", "contrast"),
        ("typography.md", "typography"),
    ):
        pages[f"look/{path}.qmd"] = token_page(name)
    pages["look/components.qmd"] = components_page()
    pages["look/site-chrome.qmd"] = site_chrome_page()
    pages["look/cards-and-shelves.qmd"] = cards_page()
    pages["look/posters.qmd"] = posters_page()
    pages["look/viewer.qmd"] = viewer_page()
    pages["look/social-cards.qmd"] = social_page(drawn)
    pages["look/poster.css"] = poster.poster_css()
    pages["look/viewer.css"] = viewer.viewer_css()
    pages["look/viewer.js"] = viewer.viewer_js()
    pages["examples/sites.qmd"] = sites_page()
    pages["reference/commands.qmd"] = commands_page()
    pages["reference/token-schema.qmd"] = token_schema_page()
    pages["reference/manifests.qmd"] = manifests_page()
    pages["reference/python-api.qmd"] = python_api_page()
    pages["index.qmd"] = home_page()
    pages["404.qmd"] = NOT_FOUND
    project = {
        p.relative_to(out).as_posix(): text for p, text in ps.project_pages(PROJECT, out).items()
    }
    project["project/decisions.qmd"] = rewrite(
        project["project/decisions.qmd"], "docs/decisions.md", "project/decisions.qmd"
    )
    notice = re.sub(r"\A#\s+.+?\n+", "", (REPO / "NOTICE.md").read_text(encoding="utf-8"))
    project["project/licences.qmd"] = (
        rewrite(project["project/licences.qmd"], "README.md", "project/licences.qmd")
        + "\n## Attribution {#attribution}\n\nFrom [`NOTICE.md`]("
        + SITE.github_url("NOTICE.md")
        + "):\n\n"
        + demote(rewrite(notice, "NOTICE.md", "project/licences.qmd"))
    )
    pages.update(project)
    pages.update(redirects())
    pages["_quarto.yml"] = site_config(ps.load_facts(out), drawn)
    pages["chrome.py"] = CHROME
    pages["robots.txt"] = robots_txt(SITE_URL)
    pages["llms.txt"] = llms()
    count = sb.write_files(out, pages)
    log(f"Wrote {count} files in {out}")
    return {"pages": count}


def check_site(out: Path = OUT) -> list[str]:
    """Every relative link of the generated pages resolves, and every heading of the guide is on a
    page."""
    problems = sb.check_links(Path(out))
    for heading, _ in headings(USING)[1:]:
        if slug(heading) not in PLACES:
            problems.append(f"{USING}: the heading {heading!r} is on no page")
    return problems


def fetch_project(out: Path = OUT) -> dict[str, Any]:
    return dict(ps.fetch_project(PROJECT, out))
