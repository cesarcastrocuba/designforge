"""Shared reading-site chrome written into the built HTML (change 0130).

The phone bars, the book sidebar enhancements and the portal guide sidebar used to be built by
``reading-nav.js`` after the page had painted. Every page was therefore seen twice: first as Quarto
left it, then enhanced. A page transition made both states visible (design audit findings A1, A3
and A5). This module writes the same markup at build time. CSS decides which chrome a width shows,
and the script only keeps state: read marks, the drawer, the scroll-hidden bottom bar and the
section spy.

The transforms work on Quarto's own generated markup, whose shape is pinned with the Quarto
version. Each one is idempotent and leaves a page it does not recognise unchanged.

The chrome left HandbookForge for DesignForge (``DF-DEC-002``) so that every forge's Quarto site
(the Handbook Hub, the books, DocForge's sites) draws the same header, sidebar and bars without
installing HandbookForge. The same module carries the small pieces of markup those sites share:
the stroke icons (:func:`icon`), the table scroll wrappers (:func:`mark_table_scrollers`) and the
navbar repository link (:func:`source_item`).
"""
from __future__ import annotations

import re
from html import escape, unescape
from pathlib import Path
from typing import Iterable, Sequence

MARKS = ("note", "tip", "warning", "important", "review")
CHROME_MARKER = 'id="handbook-phone-bar"'
EXPECT_PHONE_NAV = ('<link rel="expect" href="#handbook-phone-nav" blocking="render" '
                    'media="(prefers-reduced-motion: no-preference)">')
HUB_URL = "https://cesarcastrocuba.github.io/handbooks-hub/"

_TAG = re.compile(r"<[^>]+>")
_SPACE = re.compile(r"\s+")


def plain_text(markup: str) -> str:
    """Visible text of a fragment: tags removed, entities decoded, white space collapsed."""
    return _SPACE.sub(" ", unescape(_TAG.sub("", markup))).strip()


def _attr(value: str) -> str:
    return escape(value, quote=True)


def _balanced(html: str, start: int, tag: str) -> int:
    """Index just after the element that opens at *start*, counting nested *tag* elements."""
    pattern = re.compile(rf"<(/?){tag}\b[^>]*>", re.IGNORECASE)
    depth = 0
    for match in pattern.finditer(html, start):
        depth += -1 if match.group(1) else 1
        if depth == 0:
            return match.end()
    return -1


# ---------------------------------------------------------------- shared phone markup


def menu_button(kind: str) -> str:
    """The phone menu. A book reuses Quarto's sidebar collapse; a portal page opens the drawer."""
    icon = '<i class="bi bi-layout-text-sidebar-reverse" aria-hidden="true"></i>'
    if kind == "book":
        return ('<button type="button" class="quarto-btn-toggle handbook-phone-menu" '
                'data-bs-toggle="collapse" data-bs-target=".quarto-sidebar-collapse-item" '
                'aria-controls="quarto-sidebar" aria-expanded="false" '
                'aria-label="Open navigation">' + icon + '</button>')
    return ('<button type="button" class="quarto-btn-toggle handbook-phone-menu handbook-guide-menu" '
            'data-handbook-drawer aria-controls="handbook-guide-sidebar" aria-expanded="false" '
            'aria-label="Open navigation">' + icon + '</button>')


SEARCH_BUTTON = ('<button type="button" class="quarto-search-button handbook-phone-search" '
                 'data-handbook-search aria-label="Search">'
                 '<i class="bi bi-search" aria-hidden="true"></i></button>')
THEME_BUTTON = ('<button type="button" role="switch" aria-checked="false" '
                'class="quarto-color-scheme-toggle handbook-phone-theme" '
                'onclick="window.quartoToggleColorScheme(); return false;" '
                'title="Toggle dark mode" aria-label="Toggle dark mode"><i class="bi" aria-hidden="true"></i></button>')


def phone_bar(title: str, home: str | None, kind: str) -> str:
    """Top bar: menu, page title, theme and search.

    The menu comes first, at the left edge, and its panel (a book's table of contents or a
    portal's drawer) opens on the left, where the desktop sidebar is, on every site (DF-DEC-013,
    superseding DF-DEC-010). Theme and search follow the title, search last, as on the desktop
    navbar (change 0136).

    The title links to the site's first page when the site has one (the navbar brand's target); a
    build without a cover, such as a single-chapter pilot, gets plain text, never a dead link.
    """
    if home:
        heading = f'<a class="handbook-phone-title" href="{_attr(home)}" title="{_attr(title)}">{escape(title)}</a>'
    else:
        heading = f'<span class="handbook-phone-title" title="{_attr(title)}">{escape(title)}</span>'
    return ('<header id="handbook-phone-bar" class="handbook-phone-bar">'
            + menu_button(kind) + heading
            + THEME_BUTTON + SEARCH_BUTTON + '</header>'
            '<div id="handbook-phone-progress" class="handbook-phone-progress" aria-hidden="true"></div>')


def phone_nav(previous: tuple[str, str] | None, following: tuple[str, str] | None) -> str:
    """Bottom bar with Back and ``Next: <title>``; empty when the page has neither."""
    if not previous and not following:
        return ""
    parts = ['<nav id="handbook-phone-nav" class="handbook-phone-nav" aria-label="Pages">']
    if previous:
        href, title = previous
        parts.append(f'<a class="handbook-phone-back" href="{_attr(href)}" '
                     f'aria-label="{_attr("Back: " + title)}">Back</a>')
    if following:
        href, title = following
        parts.append(f'<a class="handbook-phone-next" href="{_attr(href)}" '
                     f'aria-label="{_attr("Next: " + title)}"><span>Next: {escape(title)}</span></a>')
    parts.append('</nav>')
    return "".join(parts)


PLATFORM_LINK = ("Forge Platform", "https://cesarcastrocuba.github.io/forge-platform/")
"""The platform home, linked from the header of every site (Forge Platform ``PLAT-DEC-006``)."""

_PAGES = "https://cesarcastrocuba.github.io/"
FAMILY_MENU = "Forges"
"""The header menu that links every site of the family (``DF-DEC-009``)."""
FAMILY = (
    ("Forge Platform", _PAGES + "forge-platform/"),
    ("CoreForge", _PAGES + "coreforge/"),
    ("DesignForge", _PAGES + "designforge/"),
    ("DiagramForge", _PAGES + "diagramforge/"),
    ("DocForge", _PAGES + "docforge/"),
    ("MediaForge", _PAGES + "mediaforge/"),
    ("HandbookForge", _PAGES + "handbookforge/"),
    ("Handbook Hub", HUB_URL),
)
"""Every site of the family, in the order of the header's Forges menu and the footer's line: the
platform, the base, the look, the products, the library (DF-DEC-013). The platform's Products page
follows this order too."""


def family_menu() -> dict[str, object]:
    """The Forges menu as a Quarto navbar item: the platform first, then each product site."""
    return {"text": FAMILY_MENU, "icon": "signpost-split",
            "menu": [{"text": text, "href": href} for text, href in FAMILY]}


def family_footer(current: str = "") -> str:
    """The footer's family line: a link to every site, the current one (by URL) as plain text."""
    parts = []
    for text, href in FAMILY:
        if current and current.rstrip("/") == href.rstrip("/"):
            parts.append(f'<span aria-current="page">{escape(text)}</span>')
        else:
            parts.append(f'<a href="{_attr(href)}">{escape(text)}</a>')
    return f'<span class="site-footer-family">{" · ".join(parts)}</span>'


SITE_LINK_ICONS = (("platform", "bi-signpost-split"), ("github", "bi-github"), ("hub", "bi-house"), ("source", "bi-github"), ("download", "bi-download"),
                   ("guide", "bi-book"), ("design", "bi-palette"), ("library", "bi-collection"))


def _site_icon(text: str) -> str:
    """A small line icon for a known navbar or drawer link (change 0136); others stay text only."""
    words = re.findall(r"[a-z]+", text.lower())
    for key, icon in SITE_LINK_ICONS:
        if any(word.startswith(key) for word in words):
            return f'<i class="bi {icon}" aria-hidden="true"></i>'
    return ""


_NAV_LINK = re.compile(r'(<a class="nav-link[^"]*"[^>]*>)(\s*)(<span class="menu-text">)(.*?)(</span>)', re.S)
_SOURCE_TOOL = re.compile(r'\s*<a href="[^"]*" title="Source Code" class="quarto-navigation-tool[^"]*" '
                          r'aria-label="Source Code"><i class="bi bi-github"></i></a>')


def navbar_icons(html: str) -> str:
    """The desktop navbar links take the drawer's icons, and one repository link remains.

    Each text link gets the same small line icon as in the phone drawer (change 0136). When the
    navbar has the ``.source-link`` repository link, Quarto's separate GitHub icon, which opens
    the same repository, is removed.
    """
    start = html.find('<ul class="navbar-nav')
    if start < 0:
        return html
    end = _balanced(html, start, "ul")
    if end < 0:
        return html

    def decorate(match: re.Match[str]) -> str:
        if '<i class="bi' in match.group(1) + match.group(2):
            return match.group(0)
        return match.group(1) + match.group(2) + _site_icon(plain_text(match.group(4))) + match.group(3) + match.group(4) + match.group(5)

    nav = _NAV_LINK.sub(decorate, html[start:end])
    html = html[:start] + nav + html[end:]
    if 'class="source-link"' in nav:
        html = _SOURCE_TOOL.sub("", html, count=1)
    return html


def site_links(links: Sequence[tuple[str, str]], label: str = "Site", *, icons: bool = True) -> str:
    """Links that live in the desktop navbar, repeated at the top of the phone drawer.

    The Forges list goes without icons (*icons* false), as in the desktop menu.
    """
    if not links:
        return ""
    items = "".join(f'<li><a href="{_attr(href)}">{_site_icon(text) if icons else ""}<span>{escape(text)}</span></a></li>'
                    for text, href in links)
    return (f'<div class="handbook-site-links"><p class="handbook-site-links-label">{escape(label)}</p>'
            f'<ul>{items}</ul></div>')


def _insert_after_body(html: str, markup: str) -> str:
    match = re.search(r"<body\b[^>]*>", html)
    if not match:
        return html
    return html[:match.end()] + "\n" + markup + html[match.end():]


def _insert_top_bar(html: str, markup: str) -> str:
    """Place the phone top bar after Quarto's header, so the skip link and the desktop controls
    keep their place first in the document; a page without that header gets it after ``<body>``."""
    start = html.find('<header id="quarto-header"')
    end = _balanced(html, start, "header") if start >= 0 else -1
    if end < 0:
        return _insert_after_body(html, markup)
    return html[:end] + "\n" + markup + html[end:]


def _insert_before_body_end(html: str, markup: str) -> str:
    index = html.rfind("</body>")
    if index < 0 or not markup:
        return html
    return html[:index] + markup + "\n" + html[index:]


def _with_phone_nav(html: str, markup: str) -> str:
    """Append the bottom bar and hold the first render until the parser has reached it.

    The bar closes the body, and a cross-document view transition reveals the new page at its first
    render, often before the parser gets there. The bar then misses the transition snapshot and
    appears only when the transition ends. ``rel="expect"`` with ``blocking="render"`` keeps that
    first render (and the snapshot) waiting for the bar; browsers without it ignore the link, and a
    reader who prefers reduced motion has no transition and no wait.
    """
    if not markup:
        return html
    head = html.find("</head>")
    if head >= 0 and 'rel="expect"' not in html[:head]:
        html = html[:head] + EXPECT_PHONE_NAV + "\n" + html[head:]
    return _insert_before_body_end(html, markup)


# ---------------------------------------------------------------- book pages


def _navbar_links(html: str) -> list[tuple[str, str]]:
    """The navbar's text links (Handbook Hub, Source, Downloads), repeated in the phone drawer."""
    start = html.find('<ul class="navbar-nav')
    if start < 0:
        return []
    end = _balanced(html, start, "ul")
    links = []
    for href, body in re.findall(r'<a class="nav-link[^"]*" href="([^"]+)"[^>]*>(.*?)</a>', html[start:end], re.S):
        # The drawer shows the visible label: hidden names and the star count stay in the navbar.
        body = re.sub(r'<span class="(?:visually-hidden|star-count)"[^>]*>.*?</span>', "", body, flags=re.S)
        text = plain_text(body)
        if text:
            links.append((text, unescape(href)))
    return links


def _page_title(html: str) -> str:
    match = re.search(r'<h1 class="title"[^>]*>(.*?)</h1>', html, re.S)
    if match:
        title = plain_text(match.group(1))
        if title:
            return title
    match = re.search(r"<title>(.*?)</title>", html, re.S)
    return plain_text(match.group(1)).split(" – ")[0] if match else ""


def _pager(html: str) -> tuple[tuple[str, str] | None, tuple[str, str] | None]:
    def link(kind: str):
        match = re.search(rf'<div class="nav-page nav-page-{kind}">\s*<a href="([^"]+)"[^>]*>(.*?)</a>',
                          html, re.S)
        if not match:
            return None
        body = re.sub(r'<span class="chapter-number">.*?</span>', "", match.group(2), flags=re.S)
        return unescape(match.group(1)), plain_text(body)
    return link("previous"), link("next")


def _section_kind(label: str) -> str:
    if re.search(r"appendi", label, re.I):
        return "appendices"
    if re.search(r"front matter|start here|before", label, re.I):
        return "front"
    return "chapters"


def _is_local(href: str) -> bool:
    return not re.match(r"^[a-z][a-z0-9+.-]*:|^//|^#", href, re.I)


def _collapse_section(section: str) -> str:
    """Close one top-level section: its toggle reports collapsed and its list loses ``show``."""
    section = re.sub(r'(<button type="button" class="sidebar-item-text sidebar-item-toggle[^>]*?aria-expanded=")true(")',
                     r"\1false\2", section, count=1)
    return re.sub(r'(<ul id="quarto-sidebar-section-\d+"[^>]*class="collapse[^"]*?) show(")', r"\1\2",
                  section, count=1)


def _decorate_section(section: str, index: int, expand: bool = True, practice: tuple[str, ...] = ()) -> str:
    """Mark, count and hidden label on one top-level sidebar section.

    Only the section that holds the current page stays open (change 0136); a reader opens any
    other one with its toggle, and a page outside every section (the cover) opens the first section.
    """
    if not expand:
        section = _collapse_section(section)
    label_match = re.search(r'<span class="menu-text" id="[^"]*">(.*?)</span>', section, re.S)
    if not label_match:
        return section
    label = plain_text(label_match.group(1))
    kind = "practice" if label in practice else _section_kind(label)
    hrefs = [href for href in re.findall(r'<a href="([^"]+)" class="sidebar-item-text sidebar-link', section)
             if _is_local(href)]
    paths = list(dict.fromkeys(hrefs))
    if kind == "appendices":
        letters = [letter for letter in re.findall(r'<span class="chapter-number">([A-Z])</span>', section)]
        if not letters:
            letters = [match for match in re.findall(r'>\s*Appendix ([A-Z])\b', section)]
        first = letters[0] if letters else "A"
        last = letters[-1] if letters else chr(ord("A") + max(0, len(paths) - 1))
        count = first if first == last else f"{first}–{last}"
        hidden, data = f"Appendices {first} to {last}", ""
    elif kind in ("front", "practice"):
        count, hidden, data = str(len(paths)), f"{len(paths)} pages", ""
    else:
        count, hidden = f"0/{len(paths)}", f"0 of {len(paths)} read"
        data = ' data-handbook-read-count'
    mark = (f'<span class="handbook-nav-mark" style="--handbook-nav-mark: var(--callout-'
            f'{MARKS[index % len(MARKS)]}-accent)" aria-hidden="true"></span>')
    section = section.replace(label_match.group(0), mark + label_match.group(0), 1)
    chevron = section.find('<i class="bi bi-chevron-right"')
    count_markup = f'<span class="handbook-nav-count"{data} aria-hidden="true">{escape(count)}</span>'
    if chevron >= 0:
        section = section[:chevron] + count_markup + section[chevron:]
    close = section.find("</button>")
    if close >= 0:
        section = (section[:close] + f'<span class="visually-hidden handbook-nav-count-label">{escape(hidden)}</span>'
                   + section[close:])
    return section


def enhance_book_sidebar(sidebar: str, site: Sequence[tuple[str, str]], *, practice: tuple[str, ...] = ()) -> str:
    """Write sidebar option A (marks, counts, read dots, progress, phone site links) into the markup."""
    if "handbook-nav" in sidebar.split(">", 1)[0]:
        return sidebar
    sidebar = sidebar.replace('<nav id="quarto-sidebar" class="sidebar', '<nav id="quarto-sidebar" class="handbook-nav sidebar', 1)
    # The first entry repeats the book title, which the navbar title and the phone title already
    # link to (finding E2).
    first = re.search(r'(<ul class="list-unstyled mt-1">\s*)(<li class="sidebar-item">\s*<div class="sidebar-item-container">\s*'
                      r'<a href="(?:\./|(?:\.\./)*)index\.html" class="sidebar-item-text sidebar-link[^"]*">.*?</li>)', sidebar, re.S)
    if first:
        sidebar = sidebar[:first.start(2)] + sidebar[first.end(2):]
    sidebar = re.sub(r'<span class="chapter-number">(\d)</span>', r'<span class="chapter-number">0\1</span>', sidebar)
    sidebar = sidebar.replace('class="sidebar-item-text sidebar-link active">',
                              'class="sidebar-item-text sidebar-link active" aria-current="page">')

    def dot(match: re.Match[str]) -> str:
        href, body = match.group(1), match.group(0)
        if not _is_local(href):
            return body
        return body[:-4] + '<span class="handbook-nav-dot" aria-hidden="true"></span></a>'

    sidebar = re.sub(r'<a href="([^"]+)" class="sidebar-item-text sidebar-link[^"]*"[^>]*>.*?</a>', dot, sidebar, flags=re.S)

    # Top-level sections are the direct children of the first list.
    spans, position = [], 0
    for match in re.finditer(r'<li class="sidebar-item sidebar-item-section">', sidebar):
        if match.start() < position:
            continue
        end = _balanced(sidebar, match.start(), "li")
        if end < 0:
            break
        spans.append((match.start(), end))
        position = end
    current = [i for i, (a, b) in enumerate(spans) if 'sidebar-link active' in sidebar[a:b]]
    if not current:
        # The cover belongs to no section; it opens the first one, where its Next link leads
        # (front matter in a book that has one). Change 0139 replaced 0136's "open the chapters".
        current = [0] if spans else []
    pieces, position = [], 0
    for index, (a, b) in enumerate(spans):
        pieces.append(sidebar[position:a])
        piece = _decorate_section(sidebar[a:b], index, expand=not current or index in current, practice=practice)
        if practice and plain_text((re.search(r'<span class="menu-text" id="[^"]*">(.*?)</span>', piece, re.S) or [None, ''])[1]) in practice:
            # Study pages are not reading: no read dot, no place in the reading progress.
            piece = piece.replace('class="sidebar-item-text sidebar-link', 'class="handbook-nav-practice sidebar-item-text sidebar-link')
            piece = piece.replace('<span class="handbook-nav-dot" aria-hidden="true"></span>', '')
        pieces.append(piece)
        position = b
    pieces.append(sidebar[position:])
    sidebar = "".join(pieces)

    paths = {href for href in re.findall(r'<a href="([^"]+)" class="sidebar-item-text sidebar-link', sidebar) if _is_local(href)}
    progress = ('<div class="handbook-nav-progress"><span>Progress</span>'
                '<span class="handbook-nav-bar"><i></i></span>'
                f'<span class="handbook-nav-progress-count" aria-hidden="true">0 / {len(paths)}</span>'
                f'<span class="visually-hidden handbook-nav-progress-label">0 of {len(paths)} pages read</span></div>')
    close = sidebar.rfind("</nav>")
    sidebar = sidebar[:close] + progress + "\n" + sidebar[close:]
    opening = sidebar.find(">") + 1
    return sidebar[:opening] + site_links(site, "Handbook") + sidebar[opening:]


_FIGURE_IMG = re.compile(r"<img\b(?![^>]*\balt=)[^>]*>", re.I)
_CAPTION_LABEL = re.compile(r"^(Figure|Fig\.)\s+[A-Z0-9][\w.-]*\s*[:.—-]\s*", re.I)


def figure_alts(html: str) -> str:
    """Give an image inside a captioned figure its caption as text alternative (change 0136).

    A figure image without ``alt`` is announced by file name. The caption is the author's own
    description of the figure, so it is the honest fallback; ``check_figure_alts`` still reports
    the figure so the book can write a proper alternative.
    """
    out, position = [], 0
    for match in re.finditer(r"<figure\b", html):
        if match.start() < position:
            continue
        end = _balanced(html, match.start(), "figure")
        if end < 0:
            break
        block = html[match.start():end]
        caption = re.search(r"<figcaption\b[^>]*>(.*?)</figcaption>", block, re.S)
        if caption and _FIGURE_IMG.search(block):
            text = _CAPTION_LABEL.sub("", plain_text(caption.group(1)))
            block = _FIGURE_IMG.sub(lambda img, text=text: img.group(0)[:4] + f' alt="{_attr(text)}"' + img.group(0)[4:], block)
        out.append(html[position:match.start()])
        out.append(block)
        position = end
    out.append(html[position:])
    return "".join(out)


OFFLINE_RUNTIME = "quarto-offline.js"
_QUARTO_MODULE = re.compile(r'<script src="([^"]*)site_libs/quarto-html/quarto\.js" type="module"></script>')


def _offline_loader(html: str) -> str:
    """After Quarto's module script, load its classic bundle when the page is opened from disk.

    Browsers refuse ES modules from ``file://``, so a downloaded HTML edition lost Quarto's page
    runtime (table of contents, tabs, tooltips). The classic bundle is the same code without
    ``import``; on a web server the module runs and the loader does nothing (change 0136).
    """
    match = _QUARTO_MODULE.search(html)
    if not match or OFFLINE_RUNTIME in html:
        return html
    src = f"{match.group(1)}site_libs/quarto-html/{OFFLINE_RUNTIME}"
    loader = ('<script id="handbook-offline-runtime">if(location.protocol==="file:")document.write('
              f"'<script src=\"{_attr(src)}\" defer><\\/script>')</script>")
    return html[:match.end()] + loader + html[match.end():]


def offline_runtime(quarto_html: Path) -> str | None:
    """Bundle ``quarto.js`` and the modules it imports into one classic script.

    Returns ``None`` when the runtime has a shape this bundler does not know, so a Quarto upgrade
    fails the offline check instead of shipping a broken bundle.
    """
    main = (quarto_html / "quarto.js").read_text(encoding="utf-8")
    imports = re.findall(r'^import \* as (\w+) from "\./([\w/.-]+)";\s*$', main, re.M)
    if not imports or re.search(r"^\s*(import|export)\b", re.sub(
            r'^import \* as \w+ from "[^"]+";\s*$', "", main, flags=re.M), re.M):
        return None
    parts = ['/* Generated by handbookforge from Quarto\'s quarto.js for file:// reading. */',
             "(function () {", "'use strict';"]
    for name, relative in imports:
        module = (quarto_html / relative).read_text(encoding="utf-8")
        if re.search(r"^\s*import\b", module, re.M):
            return None
        names = re.findall(r"^export (?:async )?(?:function\*?|const|let|class)\s+(\w+)", module, re.M)
        body = re.sub(r"^export (?=(?:async )?(?:function|const|let|class)\b)", "", module, flags=re.M)
        if re.search(r"^\s*export\b", body, re.M):
            return None
        parts.append(f"const {name} = (function () {{\n{body}\nreturn {{ {', '.join(names)} }};\n}})();")
    parts.append(re.sub(r'^import \* as \w+ from "[^"]+";\s*$', "", main, flags=re.M))
    parts.append("})();")
    return "\n".join(parts) + "\n"


def search_index_script(search_json: str) -> str:
    """``search.json`` as a classic script, which a page opened from disk may load (change 0136)."""
    return "window.handbookSearchIndex = " + search_json.strip() + ";\n"


def apply_book_chrome(html: str, *, practice: tuple[str, ...] = ()) -> str:
    """Write the phone bars and the enhanced sidebar into one rendered book page."""
    if CHROME_MARKER in html or 'id="quarto-sidebar"' not in html:
        return html
    html = navbar_icons(_offline_loader(figure_alts(html)))
    start = html.find('<nav id="quarto-sidebar"')
    end = _balanced(html, start, "nav")
    if end < 0:
        return html
    links = _navbar_links(html)
    html = html[:start] + enhance_book_sidebar(html[start:end], links, practice=practice) + html[end:]
    brand = re.search(r'<a class="navbar-brand" href="([^"]+)"', html)
    home = unescape(brand.group(1)) if brand else None
    previous, following = _pager(html)
    html = _insert_top_bar(html, phone_bar(_page_title(html), home, "book"))
    return _with_phone_nav(html, phone_nav(previous, following))


def apply_book_site(directory: Path, *, practice: tuple[str, ...] = ()) -> int:
    """Apply the book chrome to every rendered page that has Quarto's book sidebar.

    ``practice`` names sidebar sections whose pages are study material rather than reading: they
    count their pages, take no reading marks and stay out of the reading progress (``DF-DEC-016``).
    """
    updated = 0
    root = Path(directory)
    runtime_dir = root / "site_libs" / "quarto-html"
    if (runtime_dir / "quarto.js").is_file() and not (runtime_dir / OFFLINE_RUNTIME).exists():
        bundle = offline_runtime(runtime_dir)
        if bundle is not None:
            (runtime_dir / OFFLINE_RUNTIME).write_text(bundle, encoding="utf-8")
    if (root / "search.json").is_file():
        (root / "search-index.js").write_text(
            search_index_script((root / "search.json").read_text(encoding="utf-8")), encoding="utf-8")
    for path in sorted(root.rglob("*.html")):
        html = path.read_text(encoding="utf-8")
        changed = apply_book_chrome(html, practice=practice)
        if changed != html:
            path.write_text(changed, encoding="utf-8")
            updated += 1
    return updated


# ---------------------------------------------------------------- portal pages


def _slug(text: str) -> str:
    return re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", text.lower()))


def guide_sections(html: str) -> tuple[str, list[tuple[str, str]]]:
    """Level-2 headings of a guide page as (id, text), giving an id to a heading that has none.

    FAQ question headings (``.faq-anchor``) and headings inside a callout are skipped, so the FAQ
    lists its topics, not every question.
    """
    start = html.find('id="quarto-document-content"')
    if start < 0:
        return html, []
    used = set(re.findall(r'\bid="([^"]+)"', html))
    sections: list[tuple[str, str]] = []
    out, position = [], 0
    callout_ranges = []
    for match in re.finditer(r'<div class="callout\b', html):
        end = _balanced(html, match.start(), "div")
        if end > 0:
            callout_ranges.append((match.start(), end))
    for match in re.finditer(r"<h2\b([^>]*)>(.*?)</h2>", html[start:], re.S):
        attrs, body = match.group(1), match.group(2)
        absolute = start + match.start()
        if "faq-anchor" in attrs or any(a <= absolute < b for a, b in callout_ranges):
            continue
        text = plain_text(body)
        if not text:
            continue
        identifier = None
        own = re.search(r'\bid="([^"]+)"', attrs)
        # Quarto puts the id on the section that the heading opens; the spy then follows the section.
        section_open = html.rfind("<section ", start, absolute)
        parent = (re.match(r'<section id="([^"]+)"[^>]*>\s*$', html[section_open:absolute])
                  if section_open >= 0 else None)
        if parent:
            identifier = parent.group(1)
        elif own:
            identifier = own.group(1)
        else:
            base = _slug(text) or f"section-{len(sections) + 1}"
            identifier, suffix = base, 2
            while identifier in used:
                identifier, suffix = f"{base}-{suffix}", suffix + 1
            used.add(identifier)
            out.append(html[position:absolute])
            out.append(f'<h2 id="{_attr(identifier)}"{attrs}>{body}</h2>')
            position = start + match.end()
        sections.append((identifier, text))
    out.append(html[position:])
    return "".join(out), sections


def guide_sidebar(groups: Iterable[tuple[str, Sequence[tuple[str, str]]]], current: str | None,
                  sections: Sequence[tuple[str, str]], site: Sequence[tuple[str, str]],
                  *, drawer_only: bool, brand: str = "Handbook Hub", base: str = "",
                  family: str | None = None) -> str:
    """The guide rail; on a site home it is only the phone drawer.

    *base* prefixes every guide link, so the library can list guides that live on another site.
    *family*, the site's own URL, adds the header's Forges menu under the site links, so the phone
    drawer offers what the desktop bar does (``DF-DEC-010``); the current site is left out.
    """
    classes = "handbook-guide-sidebar handbook-nav" + (" handbook-guide-drawer-only" if drawer_only else "")
    parts = [f'<nav id="handbook-guide-sidebar" class="{classes}" aria-label="Guides">',
             site_links(site, brand)]
    if family is not None:
        parts.append(site_links([(text, href) for text, href in FAMILY
                                 if href.rstrip("/") != family.rstrip("/")], FAMILY_MENU, icons=False))
    parts.append('<p class="handbook-guide-heading">Guides</p>')
    for index, (label, items) in enumerate(groups):
        parts.append('<section class="handbook-guide-group"><p class="handbook-guide-title">'
                     f'<span class="handbook-nav-mark" style="--handbook-nav-mark: var(--callout-{MARKS[index % len(MARKS)]}-accent)" aria-hidden="true"></span>'
                     f'<span>{escape(label)}</span><span class="handbook-nav-count" aria-hidden="true">{len(items)}</span>'
                     f'<span class="visually-hidden">{len(items)} pages</span></p><ul class="handbook-guide-items">')
        for slug, title in items:
            if slug == current:
                parts.append(f'<li class="handbook-guide-current"><a class="sidebar-link active" aria-current="page" '
                             f'href="{_attr(base + slug)}.html">{escape(title)}</a>')
                if sections:
                    parts.append('<ul class="handbook-guide-sections">' + "".join(
                        f'<li><a href="#{_attr(identifier)}">{escape(text)}</a></li>' for identifier, text in sections)
                        + '</ul>')
                parts.append('</li>')
            else:
                parts.append(f'<li><a class="sidebar-link" href="{_attr(base + slug)}.html">{escape(title)}</a></li>')
        parts.append('</ul></section>')
    parts.append('</nav><div class="handbook-guide-backdrop" hidden></div>')
    return "".join(parts)


_TITLE_BLOCK = re.compile(r'\s*<header id="title-block-header"[^>]*>.*?</header>', re.S)


def home_title(html: str) -> str:
    """The library home's hero carries the page's one h1; Quarto's title block is removed (0136).

    ``title-block-style: none`` still leaves Quarto's banner title in website pages, which would
    give the home two level-1 headings.
    """
    if 'class="home-hero"' not in html and 'class="site-hero site-hero-home"' not in html:
        return html
    return _TITLE_BLOCK.sub("", html)


def apply_portal_chrome(html: str, *, current: str | None, groups, order: Sequence[tuple[str, str]],
                        site: Sequence[tuple[str, str]], brand: str = "Handbook Hub",
                        base: str = "", family: str | None = None) -> str:
    """Phone bars and the guide rail (or the home drawer) for one rendered portal page."""
    if CHROME_MARKER in html:
        return html
    html = navbar_icons(home_title(html))
    content = re.search(r'<div id="quarto-content" class="([^"]*)">', html)
    if not content:
        return html
    sections: list[tuple[str, str]] = []
    if current:
        html, sections = guide_sections(html)
        content = re.search(r'<div id="quarto-content" class="([^"]*)">', html)
    rail = guide_sidebar(groups, current, sections, site, drawer_only=current is None,
                         brand=brand, base=base, family=family)
    opening = content.group(0)
    classes = content.group(1) + (" handbook-guide-layout" if current else "")
    html = html.replace(opening, f'<div id="quarto-content" class="{classes}">' + rail, 1)
    title = brand if current is None else (_page_title(html) or brand)
    previous = following = None
    slugs = [slug for slug, _ in order]
    if current in slugs:
        index = slugs.index(current)
        if index > 0:
            previous = (order[index - 1][0] + ".html", order[index - 1][1])
        if index < len(order) - 1:
            following = (order[index + 1][0] + ".html", order[index + 1][1])
    html = _insert_top_bar(html, phone_bar(title, "index.html", "portal"))
    return _with_phone_nav(html, phone_nav(previous, following))


# --- Stroke icons ---------------------------------------------------------------------------

# Stroke icons drawn in currentColor, so they follow both themes and need no icon font: the web
# font subsets do not carry symbols such as a check mark or a star.
ICONS = {
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'hash': '<path d="M5 9h14M5 15h14M10 4 8 20M16 4l-2 16"/>',
    'layout': '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M4 10h16M10 10v10"/>',
    'shield': '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    'pin': '<path d="M20 12a8 8 0 1 1-2.3-5.7M20 4v5h-5"/>',
    'design': '<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor"/>',
    'people': '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14.2c2.8.4 5 2.8 5 5.8"/>',
    'open': '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 7.7-1.5"/>',
    'editions': '<rect x="3" y="5" width="11" height="14" rx="1.5"/><path d="M17 7h2.5A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5H17M7 9h3M7 13h3"/>',
    'chapter': '<path d="M6 4h9a2 2 0 0 1 2 2v14H8a2 2 0 0 1-2-2z"/><path d="M9 8h5M9 12h5M9 16h3"/>',
    'spark': '<path d="M12 3l1.7 4.8L18.5 9.5l-4.8 1.7L12 16l-1.7-4.8L5.5 9.5l4.8-1.7z"/><path d="M18 15l.8 2.2L21 18l-2.2.8L18 21l-.8-2.2L15 18l2.2-.8z"/>',
    'door': '<path d="M5 21V4a1 1 0 0 1 1-1h8v18"/><path d="M14 3l5 2v16l-5 1"/><circle cx="11" cy="12" r="1"/><path d="M3 21h17"/>',
    'home': '<path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z"/>',
    'pencil': '<path d="M4 20h4L20 8l-4-4L4 16z"/>',
    'chevron': '<path d="M9 6l6 6-6 6"/>',
    'download': '<path d="M12 4v11"/><path d="M7 10l5 5 5-5"/><path d="M5 20h14"/>',
    'star': '<path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.9-5.2-2.8-5.2 2.8 1-5.9-4.3-4.1 5.9-.8z"/>',
}
def icon(name: str) -> str:
    return ('<svg class="icon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
            + ICONS[name] + '</svg>')


NAV_ICONS = (
    "github",
    "book",
    "palette",
    "collection",
    "house",
    "download",
    "journal-text",
    "file-earmark-text",
    "shield-check",
    "list-check",
    "clock-history",
    "people",
    "diagram-3",
    "gear",
    "signpost-split",
    "box-seam",
    "chevron-down",
    "search",
    "circle-half",
    "list",
    "x-lg",
    "clipboard",
    "check2",
    "arrow-right",
    "shield-lock",
    "journal-check",
    "question-circle",
    "rocket-takeoff",
    "book-half",
)
"""The Bootstrap Icons (1.13.1, MIT) that Quarto's navbar shows as a font, as inline SVG files, so
a site without Quarto (CoreForge's docs-site generator) draws the same glyphs."""


def nav_icon(name: str) -> str:
    """One navbar icon as inline SVG, 16 px, in ``currentColor`` and hidden from assistive tech."""

    if name not in NAV_ICONS:
        raise KeyError(f"unknown navbar icon {name!r}; one of {', '.join(NAV_ICONS)}")
    from .assets import asset_text

    svg = asset_text(f"icons/bootstrap/{name}.svg").strip()
    return re.sub(r"<svg\b", '<svg aria-hidden="true" focusable="false"', svg, count=1).replace(
        "\n", ""
    )


# --- Table scroll wrappers ------------------------------------------------------------------

_TABLE_CAPTION = re.compile(
    r'<figcaption\b[^>]*\bid="([^"]+)"[^>]*>(.*?)</figcaption>', re.S | re.I)
_TABLE_WRAPPER = re.compile(
    r'<div (?P<attrs>[^>]*\baria-describedby="(?P<id>[^"]+)"[^>]*)>'
    r'(?P<lead>\s*)<table\b', re.I)
_TABLE_TOKEN = re.compile(r'<table\b|</table\s*>', re.I)
_TABLE_CAPTION_TAG = re.compile(r'<caption\b[^>]*>(.*?)</caption>', re.S | re.I)
_TABLE_FIRST_HEADER = re.compile(r'<th\b[^>]*>(.*?)</th>', re.S | re.I)
_SCROLLER_CLASS = 'handbook-table-scroller'


def _caption_label(markup: str) -> str:
    """The caption's text without tags, entities or repeated whitespace."""
    text = unescape(re.sub(r'<[^>]+>', '', markup))
    return " ".join(text.split())


def _with_scroller_class(attrs: str) -> str:
    """Add the scroll-wrapper class to a start tag's attributes without duplicating it."""
    match = re.search(r'\bclass="([^"]*)"', attrs)
    if match:
        classes = match.group(1).split()
        if _SCROLLER_CLASS in classes:
            return attrs
        classes.append(_SCROLLER_CLASS)
        return attrs[:match.start()] + f'class="{" ".join(classes)}"' + attrs[match.end():]
    return f'{attrs} class="{_SCROLLER_CLASS}"'


def _table_spans(html: str) -> list[tuple[int, int]]:
    """The spans of top-level tables; a table nested in a cell is inside its outer span."""
    spans: list[tuple[int, int]] = []
    depth = 0
    start = 0
    for match in _TABLE_TOKEN.finditer(html):
        if match.group(0)[1] != '/':
            if depth == 0:
                start = match.start()
            depth += 1
        elif depth:
            depth -= 1
            if depth == 0:
                spans.append((start, match.end()))
    return spans


def _table_label(table: str) -> str:
    """The caption, else the first header cell, else a generic label."""
    match = _TABLE_CAPTION_TAG.search(table) or _TABLE_FIRST_HEADER.search(table)
    if match:
        text = _caption_label(match.group(1))
        if text:
            return text
    return 'Table'


def _wrap_table(html: str, start: int, end: int, label: str) -> str:
    # The new wrapper gets the label only: with JavaScript the script adds the stop when the
    # wrapper overflows, and without it no invisible desktop stop appears for a table that had no
    # wrapper before. Float wrappers keep the build-time attributes (today's no-JS behaviour).
    opening = (f'<div class="{_SCROLLER_CLASS} {_SCROLLER_CLASS}--bare" '
               f'aria-label="{escape(label, quote=True)}">')
    return html[:start] + opening + html[start:end] + '</div>' + html[end:]


def mark_table_scrollers_html(html: str) -> tuple[str, int]:
    """Give every table a keyboard-reachable scroll wrapper and a region role.

    Quarto wraps a captioned float table in ``<div aria-describedby="..."><table>``; other
    tables (in callouts and bare prose) have no wrapper. The phone stylesheet makes the wrapper
    the horizontal scroller, so both kinds get the ``handbook-table-scroller`` class, a caption
    or first-header label, and the conservative ``tabindex``/``role`` defaults: a reader without
    JavaScript keeps keyboard access, and ``table-scrollers.js`` removes the stop from wrappers
    that do not overflow. A table nested in a cell stays inside its outer table's wrapper.
    """
    captions = {match.group(1): _caption_label(match.group(2))
                for match in _TABLE_CAPTION.finditer(html)}
    marked = 0

    def mark(match: re.Match[str]) -> str:
        nonlocal marked
        attrs = match.group('attrs')
        if 'tabindex=' in attrs:
            return match.group(0)
        marked += 1
        label = captions.get(match.group('id')) or 'Table'
        return (f'<div {_with_scroller_class(attrs)} tabindex="0" role="region" '
                f'aria-label="{escape(label, quote=True)}">{match.group("lead")}<table')

    html = _TABLE_WRAPPER.sub(mark, html)

    prefix = re.compile(r'<div\b[^>]*\bclass="[^"]*' + _SCROLLER_CLASS + r'[^"]*"[^>]*>\s*$',
                        re.I)
    for start, end in reversed(_table_spans(html)):
        if prefix.search(html[max(0, start - 1200):start]):
            continue
        html = _wrap_table(html, start, end, _table_label(html[start:end]))
        marked += 1
    return html, marked


def mark_table_scrollers(directory: Path) -> int:
    """Mark every table in the rendered HTML site; returns the count."""
    marked = 0
    for path in sorted(directory.rglob("*.html")):
        html = path.read_text(encoding="utf-8")
        updated, count = mark_table_scrollers_html(html)
        if count:
            path.write_text(updated, encoding="utf-8")
            marked += count
    return marked


# --- Repository link ------------------------------------------------------------------------

def compact(count: int) -> str:
    """1234 -> "1.2k", 12000 -> "12k", as GitHub shows large counts."""

    if count < 1000:
        return str(count)
    if count < 10000:
        return f"{count / 1000:.1f}".rstrip("0").rstrip(".") + "k"
    return f"{count // 1000}k"


def source_item(href: str, count: int | None = None, text: str = "Source") -> dict[str, str]:
    """The navbar link to the repository, with the star count when one is given (change 0136).

    One link replaces the former "Source" and "★ Star" pair, which both opened the repository.
    Quarto parses the text as Markdown: ``.source-link`` lets CSS size the link as a 44 px touch
    target and ``.star-count`` carries the baked-in count. The caller decides whether a count is
    worth showing; ``None`` shows the link alone.
    """

    hidden = " on GitHub" if count is None else f" on GitHub, {count} {'star' if count == 1 else 'stars'}"
    number = "" if count is None else f' [★ {compact(count)}]{{.star-count aria-hidden="true"}}'
    # Quarto drops a navbar item's aria-label when it has no icon, so the name is visually hidden text.
    return {"text": f"[{text}]{{.source-link}}[{hidden}]{{.visually-hidden}}{number}", "href": href}


# --- Shared hero for Quarto pages (DF-DEC-005) ------------------------------------------------

_HERO_BLOCK = re.compile(r'<header id="title-block-header"[^>]*>.*?</header>\s*', re.S)
_TITLE = re.compile(r'<h1 class="title"[^>]*>(.*?)</h1>', re.S)
_SUBTITLE = re.compile(r'<p class="subtitle[^"]*">(.*?)</p>', re.S)
_DESCRIPTION = re.compile(r'<div class="description">\s*(.*?)\s*</div>', re.S)
_META = re.compile(
    r'<div class="quarto-title-meta-heading">(.*?)</div>\s*<div class="quarto-title-meta-contents">(.*?)</div>',
    re.S,
)


def hero_html(
    title: str,
    lead: str = "",
    *,
    crumbs: Sequence[tuple[str, str | None]] = (),
    meta: Sequence[tuple[str, str]] = (),
    actions: Sequence[tuple[str, str, bool]] = (),
    home: bool = False,
) -> str:
    """The shared hero band: breadcrumbs, the title (HTML), a lead, facts and buttons.

    ``crumbs`` are ``(text, href)`` pairs, the last one usually without a link; ``meta`` are
    ``(label, value)`` facts; ``actions`` are ``(text, href, ghost)`` buttons. Text is escaped;
    ``title`` and ``lead`` are HTML.
    """

    parts = []
    if crumbs:
        items = "".join(
            f'<a href="{_attr(href)}">{escape(text)}</a>' if href else f'<span aria-current="page">{escape(text)}</span>'
            for text, href in crumbs
        )
        parts.append(f'<nav class="site-crumbs" aria-label="Breadcrumb">{items}</nav>')
    parts.append(f'<h1 class="title">{title}</h1>')
    if lead:
        parts.append(f'<p class="site-hero-lead">{lead}</p>')
    if meta:
        facts = "".join(f"<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>" for label, value in meta)
        parts.append(f'<dl class="site-hero-meta">{facts}</dl>')
    if actions:
        buttons = "".join(
            f'<a class="site-btn{" site-btn-ghost" if ghost else ""}" href="{_attr(href)}">{escape(text)}</a>'
            for text, href, ghost in actions
        )
        parts.append(f'<p class="site-actions">{buttons}</p>')
    kind = " site-hero-home" if home else ""
    return f'<section class="site-hero{kind}"><div class="site-hero-in">{"".join(parts)}</div></section>\n'


def quarto_hero(
    html: str,
    *,
    crumbs: Sequence[tuple[str, str | None]] = (),
    meta: bool = False,
    extra_meta: Sequence[tuple[str, str]] = (),
    actions: Sequence[tuple[str, str, bool]] = (),
    home: bool = False,
) -> str:
    """Move a rendered Quarto page's title block into the shared hero, across the whole window.

    The title, the subtitle (or the description) as the lead and, with ``meta``, the author and
    date facts leave the title block; the band goes between the navbar and the page's columns.
    A page without a title block, or one already done, is returned unchanged.
    """

    if 'class="site-hero' in html:
        return html
    block = _HERO_BLOCK.search(html)
    anchor = html.find('<div id="quarto-content"')
    if not block or anchor < 0:
        return html
    header = block.group(0)
    title = _TITLE.search(header)
    if not title:
        return html
    lead_match = _SUBTITLE.search(header) or _DESCRIPTION.search(header)
    lead = " ".join(lead_match.group(1).split()) if lead_match else ""
    facts = [(plain_text(k), plain_text(v)) for k, v in _META.findall(header)] if meta else []
    facts = [(k, v) for k, v in facts if k and v] + list(extra_meta)
    band = hero_html(title.group(1).strip(), lead, crumbs=crumbs, meta=facts, actions=actions, home=home)
    html = html[: block.start()] + html[block.end() :]
    anchor = html.find('<div id="quarto-content"')
    return html[:anchor] + band + html[anchor:]
