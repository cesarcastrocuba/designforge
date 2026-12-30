"""designforge.quartosite: the common template of the forge sites (DF-DEC-014)."""

from __future__ import annotations

from designforge import quarto, quartosite, sitechrome
from designforge.assets import asset_text

NAVBAR = (
    '<header id="quarto-header"><nav class="navbar"><a class="navbar-brand" href="./index.html">'
    '<span class="navbar-title">Forge</span></a>'
    '<ul class="navbar-nav navbar-nav-scroll ms-auto">'
    '<li class="nav-item dropdown"><a class="nav-link dropdown-toggle" href="#" id="nav-menu-a">'
    '<span class="menu-text">Get started</span>\n</a><ul class="dropdown-menu">'
    '<li><a class="dropdown-item" href="./index.html"><span class="dropdown-text">Overview</span></a></li>'
    '<li><hr class="dropdown-divider"></li><li class="dropdown-header">First steps</li>'
    '<li><a class="dropdown-item" href="./install.html"><span class="dropdown-text">Install</span></a></li>'
    "</ul></li>"
    '<li class="nav-item dropdown"><a class="nav-link dropdown-toggle" href="#" id="nav-menu-b">'
    '<span class="menu-text">Project</span>\n</a><ul class="dropdown-menu">'
    '<li class="dropdown-header">Status</li>'
    '<li><a class="dropdown-item" href="./status.html"><span class="dropdown-text">Status</span></a></li>'
    '<li class="dropdown-header">Changes</li>'
    '<li><a class="dropdown-item" href="./releases.html"><span class="dropdown-text">Releases</span></a></li>'
    "</ul></li>"
    '<li class="nav-item"><a class="nav-link" href="https://github.com/o/forge"><span class="menu-text">'
    '<span class="source-link">Source</span></span></a></li></ul></nav></header>'
)


def test_the_drawer_follows_the_bar_and_splits_a_menu_at_its_headings():
    assert quartosite.drawer_entries(NAVBAR) == [
        ("Get started", [("Overview", "./index.html")]),
        ("Get started · First steps", [("Install", "./install.html")]),
        ("Project · Status", [("Status", "./status.html")]),
        ("Project · Changes", [("Releases", "./releases.html")]),
        ("", [("Source", "https://github.com/o/forge")]),
    ]


def test_a_menu_is_named_once_in_the_drawer():
    html = quartosite.drawer_blocks(quartosite.drawer_entries(NAVBAR))
    assert html.count(">Get started</p>") == 1 and html.count(">Project</p>") == 1
    assert "Get started · " not in html and "Project · " not in html
    assert html.index(">Project</p>") < html.index(">Status</p>") < html.index(">Changes</p>")
    # A menu that opens on a heading keeps its separator above; the next sub-groups join it.
    assert html.count("site-drawer-first") == 1


def test_a_home_gets_a_drawer_with_every_menu():
    page = f'<html><body>{NAVBAR}<div id="quarto-content" class="page-columns"><main><p>Hi</p></main></div></body></html>'
    out = quartosite.chrome_page(page)
    assert sitechrome.CHROME_MARKER in out
    assert "site-drawer-sub" in out and ">First steps</p>" in out
    assert quartosite.chrome_page(out) == out


def test_page_parts_are_the_template_classes():
    card = quartosite.shelf_card(href="a.html", kicker="Pack", title="Architecture", heading="Architecture",
                                 chips=["30 types", ""], text_line="Decisions & designs", links=[("Open", "a.html")],
                                 colour="#0B5D5F")
    assert card.startswith('<article class="site-card site-book">')
    assert '<span class="site-tag">30 types</span>' in card and "Decisions &amp; designs" in card
    assert "--cover: #0B5D5F" in card
    assert quartosite.shelf([card]).startswith('<div class="site-shelf">')
    meta = quartosite.page_meta("https://raw.example/x.md", "word " * 450, "2026-12-21")
    assert '<div class="site-pagemeta">' in meta and "2 min read" in meta and "Updated 2026-12-21" in meta
    tools = quartosite.page_tools("https://github.com/o/forge/", "docs/x.md", "X & Y")
    assert "https://github.com/o/forge/edit/main/docs/x.md" in tools and "title=Docs%3A%20X%20%26%20Y" in tools


def test_the_theme_stages_the_template_and_the_sites_layer(tmp_path):
    image = tmp_path / "favicon.svg"
    image.write_text("<svg/>", encoding="utf-8")
    written = quartosite.write_theme(tmp_path / "_theme", layer="b{}", layer_name="forge.css", images=[image])
    root = tmp_path / "_theme"
    assert (root / "html" / "quartosite.css").read_text(encoding="utf-8") == quarto.STYLES["quartosite.css"]()
    assert (root / "html" / "forge.css").read_text(encoding="utf-8") == "b{}"
    assert (root / "favicon.svg").is_file() and all(p.is_file() for p in written)
    fmt = quartosite.theme_format("_theme", layer_name="forge.css")
    assert fmt["css"][-2:] == ["_theme/html/quartosite.css", "_theme/html/forge.css"]


def test_the_phone_drawer_scrolls():
    assert "overflow-y: auto;" in asset_text("html/reading.css")
    assert ".handbook-guide-sidebar { overflow-y: auto;" in asset_text("site/quartosite.css")


def test_a_home_header_is_yaml():
    import json

    header = quartosite.front_matter('A "home"', "One: two", ["old.html"])
    lines = dict(line.split(": ", 1) for line in header.strip("-\n").splitlines())
    assert json.loads(lines["title"]) == 'A "home"' and json.loads(lines["aliases"]) == ["old.html"]
    assert json.loads(lines["sidebar"]) is False and json.loads(lines["body-classes"]) == "portal-home site-portal"


DOCS_PAGE = (
    f"<html><head><title>Install – Forge</title></head><body>{NAVBAR}"
    '<div id="quarto-content" class="page-columns">'
    '<nav id="quarto-sidebar" class="sidebar collapse"><div class="sidebar-menu-container"><ul class="list-unstyled">'
    '<li class="sidebar-item"><a href="./install.html" class="sidebar-item-text sidebar-link active">'
    '<span class="menu-text">Install</span></a></li></ul></div></nav>'
    '<main class="content" id="quarto-document-content"><header id="title-block-header" class="quarto-title-block">'
    '<div class="quarto-title"><h1 class="title">Install</h1></div></header>\n'
    "<p>Get it running.</p>\n<p>More.</p></main></div></body></html>"
)


def test_home_parts_are_the_template_classes():
    hero = quartosite.site_hero(pill="New", title="Forge", accent="docs", lede="Lede.",
                                actions=[("Start", "a.html"), ("More", "b.html")], facts=[("3", "packs")],
                                covers=[quartosite.Cover("K", "Title", "F", "#123456")])
    assert 'class="site-hero site-hero-home"' in hero and "site-btn-ghost" in hero and "<dd>3</dd>" in hero
    doors = quartosite.doors([quartosite.Door("a", "W", "T", "x", "Go", "check") for _ in range(3)])
    assert doors.count("site-card-dark") == 1
    cards = quartosite.feature_cards("Eye", "Why", [("check", "One", "Text")])
    assert "home-features" in cards and "<h3>One</h3>" in cards


def test_last_changed_reads_git(tmp_path):
    from pathlib import Path

    assert quartosite.last_changed(Path(__file__).resolve().parents[1], "README.md")
    assert quartosite.last_changed(tmp_path, "nothing.md") is None


def test_a_docs_page_gets_the_book_chrome_and_the_hero():
    page = quartosite.chrome_page(DOCS_PAGE, marks=lambda h: h + "<!--marked-->", hero=True,
                                  finish=lambda h: h + "<!--done-->")
    assert page.endswith("<!--done-->") and "<!--marked-->" in page
    assert sitechrome.CHROME_MARKER in page and 'bi-github' in page
    assert quartosite.chrome_page(page) == page  # idempotent


def test_apply_chrome_writes_every_page(tmp_path):
    (tmp_path / "index.html").write_text(
        f'<html><body>{NAVBAR}<div id="quarto-content" class="page-columns"><main><p>Hi</p></main></div></body></html>',
        encoding="utf-8")
    (tmp_path / "install.html").write_text(DOCS_PAGE, encoding="utf-8")
    (tmp_path / "search.json").write_text("[]", encoding="utf-8")
    assert quartosite.apply_chrome(tmp_path) == 2
    assert (tmp_path / "search-index.js").is_file()
    assert quartosite.apply_chrome(tmp_path) == 0


def test_figure_block_has_tabs_copy_and_full_screen() -> None:
    html = quartosite.figure_block('<img src="a.svg" alt="A">', "type: steps\nsteps: []\n")
    assert 'data-view="drawing"' in html
    assert html.count("data-site-view=") == 2 and "Side by side" not in html
    assert 'aria-selected="true">Diagram<' in html
    assert "data-site-copy>Copy YAML<" in html
    assert "data-site-full" in html and "site-diagram" in html
    # A newline would end Pandoc's raw block: the source keeps it as an entity.
    assert "\n" not in html and "type: steps&#10;steps: []" in html


def test_figure_block_takes_a_site_variant_class() -> None:
    html = quartosite.figure_block("<img>", "a: 1", classes="fp-narrow")
    assert html.startswith('<div class="site-figure fp-narrow" data-view="drawing">')


def test_the_roadmap_bar_and_done_table_are_styled() -> None:
    css = asset_text("site/components.css")
    assert ".site-bar span" in css and "table.site-done th:last-child" in css


def test_a_table_thumbnail_opens_the_viewer() -> None:
    html = quartosite.viewer_thumb(href="a.html", title="Steps", drawing="<img>", source="type: steps")
    assert html.startswith('<a class="site-viewer-thumb site-diagram" href="a.html" data-title="Steps"')
    assert "<template>type: steps</template>" in html
    assert ".site-viewer-thumb" in asset_text("site/figure.js")


def test_figure_block_rejects_an_unknown_view() -> None:
    import pytest

    with pytest.raises(ValueError):
        quartosite.figure_block("<img>", "x", view="tabs")


def test_gallery_card_opens_the_viewer_and_keeps_its_link() -> None:
    card = quartosite.gallery_card(href="t.html", title="Steps", chip="steps", drawing="<img>", source="a: <b>")
    assert card.startswith('<a class="site-gallery-card site-diagram" href="t.html"')
    assert "<template>a: &lt;b&gt;</template>" in card
    assert quartosite.gallery([card]).startswith('<div class="site-gallery">')


def test_template_sites_load_the_figure_script() -> None:
    assert "site-figure" in quartosite.SCRIPTS
    script = quarto.SCRIPTS["site-figure"]()
    assert "requestFullscreen" in script and "site-viewer-dialog" in script and "data-site-filter" in script
