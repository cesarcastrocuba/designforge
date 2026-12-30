"""The common template of the forge sites: a three-column Quarto docs site (``DF-DEC-014``).

DocForge's site was the pilot of the template (Forge Platform site alignment plan, phase F1). This
module carries its look so every forge's Quarto site draws the same pages without copying them:

* page parts a site's generator writes into its pages: the Library card (:func:`shelf_card`), the
  home hero (:func:`site_hero`), doors (:func:`doors`), feature cards (:func:`feature_cards`), the
  metadata line under a title (:func:`page_meta`) and the edit links at the end (:func:`page_tools`);
* the chrome written into the rendered pages (:func:`apply_chrome`): DesignForge's book and portal
  chrome, plus a phone drawer that repeats the top bar in its order, a menu's headings as
  sub-groups under the menu's name written once;
* the theme (:func:`write_theme`, :func:`theme_format`): the Handbook stylesheets, the site
  components and ``quartosite.css``, then the site's own layer.

The site keeps its content and anything only it has (DocForge's packs and samples). The
``_quarto.yml`` that lists the pages comes from CoreForge (``coreforge.quartosite``).
"""

from __future__ import annotations

import json
import re
import subprocess
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from html import escape, unescape
from pathlib import Path
from typing import Any

from . import quarto
from . import sitechrome as site_chrome
from .sitechrome import icon

# --------------------------------------------------------------------------- theme

STYLES = ("design-tokens.css", "handbook.css", "reading.css", "portal.css", "components.css", "quartosite.css")
"""The stylesheets of a template site, in the order a page loads them."""
SCRIPTS = (
    "handbook-table-scrollers",
    "handbook-search-palette",
    "handbook-theme-transition",
    "handbook-page-transition",
    "handbook-reading-nav",
    "site-figure",
)
"""The reading scripts of a template site."""


def write_theme(root: Path, *, layer: str = "", layer_name: str = "site.css",
                images: Iterable[Path] = ()) -> list[Path]:
    """Stage the theme under ``root``: the template's stylesheets and fonts, the site's own
    ``layer`` (``html/<layer_name>``) and its ``images`` (favicon, social cards) at the top."""
    root = Path(root)
    written = quarto.write_theme(root, styles=STYLES)
    if layer:
        target = root / "html" / layer_name
        target.write_text(layer, encoding="utf-8")
        written.append(target)
    for image in images:
        target = root / Path(image).name
        target.write_bytes(Path(image).read_bytes())
        written.append(target)
    return written


def theme_format(theme_dir: str, *, layer_name: str = "", styles: Sequence[str] = STYLES,
                 header: Sequence[str] = ()) -> dict[str, Any]:
    """The ``format.html`` keys that load the theme :func:`write_theme` staged under ``theme_dir``
    (relative to the Quarto project)."""
    return quarto.html_format(
        theme_dir,
        styles=styles,
        extra_css=[f"{theme_dir}/html/{layer_name}"] if layer_name else [],
        scripts=SCRIPTS,
        header=header,
    )


def theme_resources(theme_dir: str) -> list[str]:
    """Files Quarto must copy that no page names directly: the fonts and the social images."""
    return [f"{theme_dir}/fonts/**", f"{theme_dir}/og-*.png"]


# --------------------------------------------------------------------------- page parts


def text(value: object) -> str:
    """Escape a value for a raw HTML block of a Quarto page. A newline would end Pandoc's raw
    block, so it becomes its entity, which the HTML reader restores."""
    return escape(str(value), quote=True).replace("\n", "&#10;")


def html_block(block: str) -> str:
    """A raw HTML block for a Quarto page."""
    return "\n```{=html}\n" + block + "\n```\n"


def front_matter(title: str, description: str = "", aliases: Sequence[str] = (),
                 body_classes: str = "portal-home site-portal") -> str:
    """A home's YAML header: full width, no title block, no sidebar, the portal's home classes."""
    header: dict[str, object] = {"title": title}
    if description:
        header["description"] = description
    if aliases:
        header["aliases"] = list(aliases)
    header.update({"toc": False, "page-layout": "full", "sidebar": False,
                   "title-block-style": "none", "body-classes": body_classes})
    # JSON values are YAML too, so the header needs no YAML library.
    lines = [f"{key}: {json.dumps(value, ensure_ascii=False)}" for key, value in header.items()]
    return "---\n" + "\n".join(lines) + "\n---\n\n"


COVER_HUES = ("#1F5F8B", "#8A4B12", "#5B4A7A", "#2F6B3A", "#9B2C2C", "#0B5D5F", "#3D4F8F", "#7A3E65")
"""Cover hues, so two cards side by side never look alike. Each keeps white text at 4.5:1 or more."""


def cover_hue(index: int) -> str:
    """The hue of the cover at ``index`` (0-based), cycling through :data:`COVER_HUES`."""
    return COVER_HUES[index % len(COVER_HUES)]


def _cover_style(colour: str | None) -> str:
    # --cover names the colour for the hover ring, so it follows the cover's hue, not the accent.
    return f' style="--cover: {text(colour)}; background: {text(colour)}"' if colour else ""


def shelf_card(*, href: str, kicker: str, title: str, heading: str, chips: Sequence[str], text_line: str,
               links: Sequence[tuple[str, str]], colour: str | None = None, classes: str = "") -> str:
    """The Library card: a book cover on the left (a small label, the name at its foot), then the
    chips, the title, one line and the links. One card lists books, products, packs and example
    sites; cards sit in a :func:`shelf` grid."""
    chip_html = "".join(f'<span class="site-tag">{text(c)}</span>' for c in chips if c)
    link_html = "".join(f'<a href="{text(h)}">{text(t)}</a>' for t, h in links)
    return (
        f'<article class="site-card site-book{" " + classes if classes else ""}">'
        f'<a class="site-book-cover" href="{text(href)}"{_cover_style(colour)}>'
        f"<small>{text(kicker)}</small><strong>{text(title)}</strong></a>"
        f'<div class="site-book-body"><div class="site-chips">{chip_html}</div>'
        f'<h3><a href="{text(href)}">{text(heading)}</a></h3>'
        + (f"<p>{text(text_line)}</p>" if text_line else "")
        + f'<div class="site-book-links">{link_html}</div></div></article>'
    )


def shelf(cards: Iterable[str]) -> str:
    """The grid of Library cards."""
    return f'<div class="site-shelf">{"".join(cards)}</div>'


@dataclass
class Cover:
    """One fanned cover of a home hero: a kicker, a title, a foot line and its colour."""

    kicker: str
    title: str
    foot: str
    colour: str | None = None


def hero_covers(covers: Sequence[Cover]) -> str:
    """Up to three fanned covers, drawn by ``portal.css`` (``hero-shelf``)."""
    return "".join(
        f'<div class="shelf-book shelf-{index}"><div class="cover"'
        + _cover_style(cover.colour)
        + f'><span class="cover-kicker">{text(cover.kicker)}</span>'
        f'<span class="cover-title">{text(cover.title)}</span>'
        f'<span class="cover-foot">{text(cover.foot)}</span></div></div>'
        for index, cover in enumerate(list(covers)[:3])
    )


def site_hero(*, pill: str, title: str, accent: str, lede: str, actions: Sequence[tuple[str, str]],
              facts: Sequence[tuple[str, str]], covers: Sequence[Cover]) -> str:
    """The home hero (``site-hero``, ``DF-DEC-005``): copy on the band, covers on the right.
    ``facts`` are ``(value, label)`` pairs."""
    buttons = "".join(
        f'<a class="site-btn{"" if index == 0 else " site-btn-ghost"}" href="{text(href)}">{text(label)}</a>'
        for index, (label, href) in enumerate(actions)
    )
    meta = "".join(f"<div><dt>{text(label)}</dt><dd>{text(value)}</dd></div>" for value, label in facts)
    return (
        '<section class="site-hero site-hero-home" aria-labelledby="home-title">'
        '<div class="site-hero-in site-hero-split"><div class="site-hero-text">'
        f'<span class="site-pill">{text(pill)}</span>'
        f'<h1 id="home-title">{text(title)} <span>{text(accent)}</span></h1>'
        f"<p>{text(lede)}</p>"
        f'<p class="site-actions">{buttons}</p>'
        f'<dl class="site-hero-meta" aria-label="At a glance">{meta}</dl></div>'
        f'<div class="hero-shelf" aria-hidden="true">{hero_covers(covers)}</div></div></section>'
    )


@dataclass
class Door:
    """One door under the hero: who it is for, a title, a sentence and the link's words."""

    href: str
    who: str
    title: str
    text: str
    action: str
    icon: str


def doors(items: Sequence[Door], label: str = "Choose a path") -> str:
    """Door cards under the hero; the middle one of an odd row is the dark card."""
    middle = len(items) // 2 if len(items) % 2 else -1
    cards = "".join(
        f'<a class="site-card site-door{" site-card-dark" if index == middle else ""}" href="{text(item.href)}">'
        f'<span class="site-icon" aria-hidden="true">{icon(item.icon)}</span>'
        f'<span class="site-card-who">{text(item.who)}</span><h2>{text(item.title)}</h2>'
        f"<p>{text(item.text)}</p>"
        f'<span class="site-card-foot">{text(item.action)}<span aria-hidden="true">→</span></span></a>'
        for index, item in enumerate(items)
    )
    return f'<nav class="site-doors" aria-label="{text(label)}">{cards}</nav>'


def feature_cards(eyebrow: str, title: str, items: Sequence[tuple[str, str, str]]) -> str:
    """Feature cards: ``(icon, title, text)`` per feature, under an eyebrow and a heading."""
    cells = "".join(
        f'<li class="site-card"><span class="site-icon" aria-hidden="true">{icon(name)}</span>'
        f"<h3>{text(heading)}</h3><p>{text(body)}</p></li>"
        for name, heading, body in items
    )
    return (f'<p class="site-eyebrow">{text(eyebrow)}</p><h2>{text(title)}</h2>'
            f'<ul class="site-cards home-features" aria-label="{text(title)}">{cells}</ul>')


WORDS_PER_MINUTE = 200


def last_changed(repo: Path, path: str) -> str | None:
    """The date of the last commit that changed ``path`` (YYYY-MM-DD); None outside Git."""
    try:
        result = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%cs", "--", path],
                                capture_output=True, text=True, check=False, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    date = result.stdout.strip()
    return date if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date) else None


def reading_minutes(markdown: str) -> int:
    """Minutes to read the page's prose, code blocks left out, at 200 words a minute."""
    prose = re.sub(r"```.*?```", "", markdown, flags=re.S)
    words = len(re.findall(r"[A-Za-z0-9][\w'-]*", prose))
    return max(1, round(words / WORDS_PER_MINUTE))


COPY_SCRIPT = (
    "<script>document.querySelectorAll('.site-copy-page').forEach(b=>b.addEventListener('click',async()=>{"
    "const label=b.textContent;try{const r=await fetch(b.dataset.src);"
    "await navigator.clipboard.writeText(await r.text());b.textContent='Copied'}"
    "catch(e){b.textContent='Copy failed'}setTimeout(()=>{b.textContent=label},2000)}))</script>"
)
"""One small script per page: *Copy page* fetches the page's Markdown and copies it."""


def page_meta(raw_url: str, markdown: str, updated: str | None) -> str:
    """The line under a docs page's title: when it last changed, how long it takes to read,
    *Copy page* and *View as Markdown*. ``raw_url`` is the page's Markdown source."""
    parts = []
    if updated:
        parts.append(f'<span><i class="bi bi-calendar3" aria-hidden="true"></i> Updated {escape(updated)}</span>')
    parts.append(f'<span><i class="bi bi-clock" aria-hidden="true"></i> {reading_minutes(markdown)} min read</span>')
    parts.append(f'<button type="button" class="site-copy-page" data-src="{escape(raw_url)}">'
                 '<i class="bi bi-clipboard" aria-hidden="true"></i> Copy page</button>')
    parts.append(f'<a href="{escape(raw_url)}"><i class="bi bi-markdown" aria-hidden="true"></i> View as Markdown</a>')
    return f'<div class="site-pagemeta">{"".join(parts)}</div>{COPY_SCRIPT}'


def page_tools(repository: str, source: str, title: str, branch: str = "main") -> str:
    """*Edit this page*, *View source* and *Report an issue* at the end of a docs page."""
    from urllib.parse import quote

    repository = repository.rstrip("/")
    issue = f"{repository}/issues/new?title={quote('Docs: ' + title)}"
    links = [
        (f"{repository}/edit/{branch}/{source}", "pencil-square", "Edit this page"),
        (f"{repository}/blob/{branch}/{source}", "file-earmark-code", "View source"),
        (issue, "exclamation-circle", "Report an issue"),
    ]
    items = "".join(f'<a href="{escape(href)}"><i class="bi bi-{name}" aria-hidden="true"></i> {label}</a>'
                    for href, name, label in links)
    return f'<div class="site-pagetools">{items}</div>'


# --------------------------------------------------------------------------- chrome after render

Drawer = list[tuple[str, list[tuple[str, str]]]]
"""The phone drawer's groups: (label, links). A menu's heading group is "Menu · Heading"."""

_SITE_LINKS = re.compile(r'<div class="handbook-site-links">.*?</ul></div>', re.S)
_EMPTY_GUIDES = '<p class="handbook-guide-heading">Guides</p>'
_NAV_LIST = re.compile(r'<ul class="navbar-nav[^"]*"')
_NAV_ANCHOR = re.compile(r'<a class="nav-link[^"]*" href="([^"]+)"[^>]*>(.*?)</a>', re.S)
_SWITCHER_ICON = re.compile(r'<i class="bi [^"]*" aria-hidden="true"></i>(?=<span class="menu-text">)')
_MENU = re.compile(r'<a class="nav-link dropdown-toggle"[^>]*>.*?<span class="menu-text">(.*?)</span>\s*</a>\s*'
                   r'<ul class="dropdown-menu[^"]*"[^>]*>(.*?)</ul>', re.S)
_MENU_ITEM = re.compile(r'<a class="dropdown-item" href="([^"]+)"[^>]*>.*?<span class="dropdown-text">(.*?)</span>', re.S)
_PLAIN = re.compile(r'<a class="nav-link(?! dropdown-toggle)[^"]*" href="([^"]+)"[^>]*>(.*?)</a>', re.S)
_HIDDEN = re.compile(r'<span class="(?:visually-hidden|star-count)"[^>]*>.*?</span>', re.S)


def _site_title(html: str, default: str = "Home") -> str:
    match = re.search(r'<span class="navbar-title">(.*?)</span>', html, re.S)
    return site_chrome.plain_text(match.group(1)) if match else default


def home_href(html: str) -> str | None:
    """The navbar brand's link: the site's home, relative to the page."""
    match = re.search(r'<a class="navbar-brand" href="([^"]+)"', html)
    return match.group(1) if match else None


def _lists(html: str) -> list[tuple[int, int, bool]]:
    """Every navbar list as (start, end, is_switcher); a switcher is Quarto's left list."""
    spans = []
    for match in _NAV_LIST.finditer(html):
        end = site_chrome._balanced(html, match.start(), "ul")  # noqa: SLF001 - same package
        if end > 0:
            spans.append((match.start(), end, "me-auto" in match.group(0)))
    return spans


def drawer_links(html: str) -> list[tuple[str, str]]:
    """Every navbar link, flat: the site's own first, then a left-hand switcher's."""
    own: list[tuple[str, str]] = []
    others: list[tuple[str, str]] = []
    for start, end, switcher in _lists(html):
        for href, body in _NAV_ANCHOR.findall(html[start:end]):
            label = site_chrome.plain_text(_HIDDEN.sub("", body))
            if label and href != "#":
                (others if switcher else own).append((label, unescape(href)))
    return own + others


def drawer_entries(html: str) -> Drawer:
    """The navbar's entries in its order: a drop-down menu is (label, its links), a menu's
    heading starts a group "Menu · Heading", a plain link (Source) is ("", [that link])."""
    found: list[tuple[int, str, list[tuple[str, str]]]] = []
    for start, end, switcher in _lists(html):
        if switcher:
            continue
        segment = html[start:end]
        menus = list(_MENU.finditer(segment))
        for match in menus:
            label = site_chrome.plain_text(match.group(1))
            parts = re.split(r'<li class="dropdown-header">(.*?)</li>', match.group(2), flags=re.S)
            for index in range(0, len(parts), 2):
                items = [(site_chrome.plain_text(t), unescape(h)) for h, t in _MENU_ITEM.findall(parts[index])]
                heading = site_chrome.plain_text(parts[index - 1]) if index else ""
                if items:
                    found.append((start + match.start() + index, f"{label} · {heading}" if heading else label, items))
        for match in _PLAIN.finditer(segment):
            if any(m.start() <= match.start() < m.end() for m in menus):
                continue
            label = site_chrome.plain_text(_HIDDEN.sub("", match.group(2)))
            if label and match.group(1) != "#":
                found.append((start + match.start(), "", [(label, unescape(match.group(1)))]))
    return [(label, items) for _, label, items in sorted(found, key=lambda f: f[0])]


def drawer_block(label: str, items: list[tuple[str, str]]) -> str:
    """One group of the drawer. A menu's heading group is a sub-group (``site-drawer-sub``) named
    by its heading; a plain link has no label and keeps its icon (Source: GitHub)."""
    _, _, heading = label.partition(" · ")
    if heading:
        block = site_chrome.site_links(items, heading, icons=False)
        return block.replace('<div class="handbook-site-links">', '<div class="handbook-site-links site-drawer-sub">', 1)
    if label:
        return site_chrome.site_links(items, label, icons=False)
    return site_chrome.site_links(items, "").replace('<p class="handbook-site-links-label"></p>', "", 1)


def drawer_blocks(entries: Drawer) -> str:
    """The drawer's groups in order, a menu's name written once: above its first group, or above
    its first sub-group when the menu opens on a heading (Project > Status)."""
    parts, previous = [], ""
    for label, items in entries:
        menu, _, heading = label.partition(" · ")
        block = drawer_block(label, items)
        if heading and menu != previous:
            block = block.replace("site-drawer-sub", "site-drawer-sub site-drawer-first", 1)
            block = block.replace('<p class="handbook-site-links-label">',
                                  f'<p class="handbook-site-links-label site-drawer-menu">{escape(menu)}</p>'
                                  '<p class="handbook-site-links-label">', 1)
        parts.append(block)
        previous = menu
    return "".join(parts)


def _is_source(entry: tuple[str, list[tuple[str, str]]]) -> bool:
    return not entry[0] and entry[1][0][1].startswith("https://github.com/")


def _plain_switcher(html: str) -> str:
    """A switcher stays text only (the toolkit gives known words an icon)."""
    for start, end, switcher in _lists(html):
        if switcher:
            return html[:start] + _SWITCHER_ICON.sub("", html[start:end]) + html[end:]
    return html


_SOURCE_TEXT = '<span class="menu-text"><span class="source-link">'


def _source_icon(html: str) -> str:
    """The GitHub mark before the navbar's Source link, wherever the link sits."""
    if _SOURCE_TEXT not in html or 'bi-github" aria-hidden="true"></i><span class="menu-text"><span class="source-link"' in html:
        return html
    return html.replace(_SOURCE_TEXT, '<i class="bi bi-github" aria-hidden="true"></i>' + _SOURCE_TEXT, 1)


def page_hero(html: str) -> str:
    """A docs page's title block becomes the full-width hero, with Home and the page as crumbs;
    its first paragraph, which the hero now shows as the lead, leaves the body."""
    home = home_href(html) or "index.html"
    match = re.search(r'<h1 class="title[^"]*">(.*?)</h1>', html, re.S)
    title = site_chrome.plain_text(match.group(1)) if match else ""
    html = site_chrome.quarto_hero(html, crumbs=[("Home", home), (title, None)] if title else [("Home", home)])
    lead = re.search(r'<p class="site-hero-lead">(.*?)</p>', html, re.S)
    body = html.find('id="quarto-document-content"')
    if lead and body >= 0:
        first = re.compile(r"\s*<p>(.*?)</p>\n?", re.S)
        start = html.find(">", body) + 1
        found = first.match(html, start)
        if found and site_chrome.plain_text(found.group(1)) == site_chrome.plain_text(lead.group(1)):
            html = html[:found.start()] + "\n" + html[found.end():]
    return html


Transform = Callable[[str], str]


def chrome_page(html: str, *, marks: Transform | None = None, hero: Callable[[str], bool] | bool = False,
                finish: Transform | None = None) -> str:
    """The chrome of one rendered page; idempotent, an unknown page unchanged.

    A page with Quarto's sidebar gets the book chrome (marks, counts, read dots, phone bars with
    Back and Next); the drawer opens on the sidebar, then the bar's links the sidebar lacks and
    the Forges. A page without one (a home) gets the portal chrome and a drawer that repeats the
    top bar in its order. ``marks`` recolours the sidebar (a site's own sections), ``hero`` says
    whether a docs page's title becomes the hero, ``finish`` is the site's last touch.
    """
    if site_chrome.CHROME_MARKER in html:
        return html
    title = _site_title(html)
    links = drawer_links(html)
    entries = drawer_entries(html)
    tail = [e for e in entries if _is_source(e) or e[0] == site_chrome.FAMILY_MENU]
    own = [e for e in entries if e not in tail]
    switcher = any(is_switcher for _, _, is_switcher in _lists(html))
    if 'id="quarto-sidebar"' in html and 'class="sidebar-menu-container"' in html:
        html = site_chrome.apply_book_chrome(html)
        if marks:
            html = marks(html)
        listed = set(re.findall(r'<a href="([^"]+)" class="sidebar-(?:item-text sidebar-)?link', html))
        kept = [link for link in links if link[1] not in listed]
        family = [e for e in tail if e[0] == site_chrome.FAMILY_MENU]
        bottom = (site_chrome.site_links(kept, title) if kept else "") + drawer_blocks(family)
        html = _SITE_LINKS.sub("", html, count=1)
        start = html.find('<nav id="quarto-sidebar"')
        end = site_chrome._balanced(html, start, "nav") if start >= 0 else -1  # noqa: SLF001 - same package
        if end > 0:
            close = html.rfind("</nav>", start, end)
            html = html[:close] + bottom + html[close:]
    else:
        home = home_href(html) or "index.html"
        html = site_chrome.apply_portal_chrome(html, current=None, groups=(), order=(), site=links)
        html = html.replace(_EMPTY_GUIDES, "", 1)
        # The portal bar names the Hub and links its index; here it is this site's home.
        html = html.replace('href="index.html" title="Handbook Hub">Handbook Hub</a>',
                            f'href="{home}" title="{escape(title)}">{escape(title)}</a>', 1)
        html = _SITE_LINKS.sub(lambda m: drawer_blocks(own + tail) if entries and not switcher
                               else site_chrome.site_links(links, title), html, count=1)
    if hero is True or (callable(hero) and hero(html)):
        html = page_hero(html)
    html = _plain_switcher(_source_icon(html))
    return finish(html) if finish else html


def apply_chrome(site: Path, **options: Any) -> int:
    """Write the chrome into every page of a rendered site; returns the pages changed.
    ``options`` go to :func:`chrome_page`."""
    site = Path(site)
    site_chrome.mark_table_scrollers(site)
    # Quarto's runtime as a classic script for pages opened from disk, and the search index as a
    # script the search palette can load there (as sitechrome.apply_book_site).
    runtime = site / "site_libs" / "quarto-html"
    offline = runtime / site_chrome.OFFLINE_RUNTIME
    if (runtime / "quarto.js").is_file() and not offline.exists():
        bundle = site_chrome.offline_runtime(runtime)
        if bundle is not None:
            offline.write_text(bundle, encoding="utf-8")
    if (site / "search.json").is_file():
        (site / "search-index.js").write_text(
            site_chrome.search_index_script((site / "search.json").read_text(encoding="utf-8")), encoding="utf-8"
        )
    changed = 0
    for path in sorted(site.rglob("*.html")):
        if "site_libs" in path.parts:
            continue
        html = path.read_text(encoding="utf-8")
        updated = chrome_page(html, **options)
        if updated != html:
            path.write_text(updated, encoding="utf-8")
            changed += 1
    return changed


# --------------------------------------------------------------------------- drawings with their source


FULL_ICON = ('<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M1.5 1h4a.5.5 0 0 1 0 1H2.7'
             'l3.65 3.65a.5.5 0 0 1-.7.7L2 2.7v2.8a.5.5 0 0 1-1 0v-4a.5.5 0 0 1 .5-.5zm9 0h4a.5.5 0 0 1 .5.5v4a.5.5 0 0 '
             '1-1 0V2.7l-3.65 3.65a.5.5 0 0 1-.7-.7L13.3 2h-2.8a.5.5 0 0 1 0-1zM1.5 10a.5.5 0 0 1 .5.5v2.8l3.65-3.65a.5.5 '
             '0 0 1 .7.7L2.7 14h2.8a.5.5 0 0 1 0 1h-4a.5.5 0 0 1-.5-.5v-4a.5.5 0 0 1 .5-.5zm13 0a.5.5 0 0 1 .5.5v4a.5.5 0 '
             '0 1-.5.5h-4a.5.5 0 0 1 0-1h2.8l-3.65-3.65a.5.5 0 0 1 .7-.7L14 13.3v-2.8a.5.5 0 0 1 .5-.5z"/></svg>')
"""Bootstrap's ``arrows-fullscreen`` icon, for the full-screen button."""


def figure_block(drawing: str, source: str, *, source_label: str = "YAML", drawing_label: str = "Diagram",
                 view: str = "drawing", diagram: bool = True, classes: str = "") -> str:
    """A drawing with the source that draws it (``DF-DEC-017``): tabs for the drawing and the source
    (``view`` opens ``drawing`` or ``source``), a Copy button and a full-screen button at the
    drawing's bottom right; full screen shows both side by side, where there is room for them.
    ``drawing`` is an ``<img>`` or ``<svg>``; ``diagram`` turns its lines light in the dark scheme;
    ``classes`` are added to the outer block (a site's own variant, such as a narrow drawing)."""
    if view not in {"drawing", "source"}:
        raise ValueError(f"unknown view {view!r}")
    tabs = "".join(
        f'<button type="button" role="tab" data-site-view="{name}" aria-selected="{str(name == view).lower()}">'
        f"{text(label)}</button>"
        for name, label in (("drawing", drawing_label), ("source", source_label))
    )
    return (
        f'<div class="{" ".join(["site-figure", *classes.split()])}" data-view="{view}">'
        f'<div class="site-figure-bar" role="tablist" aria-label="{text(drawing_label)} and {text(source_label)}">{tabs}'
        f'<span class="site-figure-gap"></span><button type="button" data-site-copy>Copy {text(source_label)}</button></div>'
        f'<div class="site-figure-pane"><figure class="site-figure-drawing{" site-diagram" if diagram else ""}">'
        f"{drawing.strip()}"
        f'<button type="button" class="site-figure-full" data-site-full aria-label="Full screen" title="Full screen">'
        f"{FULL_ICON}</button></figure>"
        f'<pre class="site-figure-code"><code>{text(source)}</code></pre></div></div>'
    )


def viewer_thumb(*, href: str, title: str, drawing: str, source: str, diagram: bool = True) -> str:
    """A small drawing (a table's thumbnail) that opens the gallery viewer like a :func:`gallery_card`:
    the drawing large beside its source, Copy, its page, previous and next through the page's other
    thumbnails and cards. With a modifier key, or without script, the link opens ``href``."""
    return (
        f'<a class="site-viewer-thumb{" site-diagram" if diagram else ""}" href="{text(href)}" '
        f'data-title="{text(title)}" data-href="{text(href)}" aria-label="Enlarge {text(title)}">'
        f"{drawing.strip()}<template>{text(source)}</template></a>"
    )


def gallery_card(*, href: str, title: str, chip: str, drawing: str, source: str, diagram: bool = True) -> str:
    """One card of a :func:`gallery`: a drawing, its title and a chip. A click opens the gallery
    viewer (the drawing large beside its source, Copy, its page, previous and next); with a
    modifier key, or without script, the link opens ``href``."""
    return (
        f'<a class="site-gallery-card{" site-diagram" if diagram else ""}" href="{text(href)}" '
        f'data-title="{text(title)}" data-href="{text(href)}">'
        f'<span class="site-gallery-thumb">{drawing.strip()}</span>'
        f'<span class="site-gallery-title">{text(title)}</span><code>{text(chip)}</code>'
        f'<span class="site-gallery-hint" aria-hidden="true">Enlarge</span>'
        f"<template>{text(source)}</template></a>"
    )


def gallery(cards: Iterable[str]) -> str:
    """The grid of :func:`gallery_card` cards."""
    return f'<div class="site-gallery">{"".join(cards)}</div>'
