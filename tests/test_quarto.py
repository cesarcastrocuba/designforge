"""designforge.quarto stages the handbook look for a Quarto site and names it in format.html."""

from __future__ import annotations

from designforge import design, quarto


def test_write_theme_lays_out_scss_styles_and_fonts(tmp_path):
    written = quarto.write_theme(tmp_path / "_theme")

    root = tmp_path / "_theme"
    assert (root / "handbook-light.scss").read_text(encoding="utf-8") == design.book_scss("light")
    assert (root / "handbook-dark.scss").read_text(encoding="utf-8") == design.book_scss("dark")
    for name in quarto.DEFAULT_STYLES:
        assert (root / "html" / name).read_text(encoding="utf-8") == quarto.STYLES[name]()
    # The common template's stylesheet is opt-in, so the books and the hub keep their look.
    assert not (root / "html" / "quartosite.css").exists()
    for relative, data in {**design.font_assets(), **design.font_licenses()}.items():
        assert (root / "fonts" / relative).read_bytes() == data
    assert all(path.is_file() for path in written)
    # design-tokens.css names its fonts from html/, so fonts/ must be its sibling.
    assert "../fonts/" in (root / "html" / "design-tokens.css").read_text(encoding="utf-8")


def test_write_styles_keeps_the_callers_selection_and_order(tmp_path):
    names = ("design-tokens.css", "portal.css")
    written = quarto.write_styles(tmp_path, names)
    assert [path.name for path in written] == list(names)
    assert sorted(path.name for path in tmp_path.iterdir()) == sorted(names)


def test_html_format_names_the_staged_files_in_order():
    fmt = quarto.html_format(
        "site/_theme",
        styles=("design-tokens.css", "handbook.css"),
        extra_css=("site/_theme/html/extra.css",),
        scripts=("handbook-reading-nav", "handbook-search-palette"),
        header=("<meta name='x'>",),
    )
    assert fmt["theme"] == {
        "light": ["cosmo", "site/_theme/handbook-light.scss"],
        "dark": ["cosmo", "site/_theme/handbook-dark.scss"],
    }
    assert fmt["css"] == [
        "site/_theme/html/design-tokens.css",
        "site/_theme/html/handbook.css",
        "site/_theme/html/extra.css",
    ]
    assert fmt["respect-user-color-scheme"] is True
    assert fmt["include-in-header"][0] == {"text": quarto.metadata_header()}
    assert fmt["include-in-header"][1] == {"text": "<meta name='x'>"}
    ids = [entry["text"].split('"')[1] for entry in fmt["include-after-body"]]
    assert ids == ["handbook-reading-nav", "handbook-search-palette"]


def test_theme_without_prefix_names_the_scss_files_alone():
    assert quarto.theme() == {
        "light": ["cosmo", "handbook-light.scss"],
        "dark": ["cosmo", "handbook-dark.scss"],
    }


def test_metadata_header_carries_both_canvas_colours():
    canvas = design.load_tokens()["color"]["canvas"]
    header = quarto.metadata_header()
    assert canvas["light"] in header and canvas["dark"] in header
    assert "{{" not in header


def test_every_script_has_a_body():
    for script_id in quarto.SCRIPTS:
        (entry,) = quarto.script_includes([script_id])
        assert entry["text"].startswith(f'<script id="{script_id}">')
        assert len(entry["text"]) > len(script_id) + 30
