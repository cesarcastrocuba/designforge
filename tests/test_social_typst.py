"""designforge.social.typst_card writes the book card's Typst source (no Pillow needed)."""

from __future__ import annotations

from designforge.design import load_tokens
from designforge.social import typst_card


def test_typst_card_layout_and_escaping():
    source = typst_card(
        title='A "quoted" \\ title',
        summary="One summary",
        footer=("Author", "", "Edition 1.0.0", "CC BY-SA 4.0"),
        kicker="Architecture trilogy",
    )
    colours = load_tokens()["color"]
    assert source.startswith("#set page(width: 1200pt, height: 630pt")
    assert colours["canvas"]["light"] in source and colours["accent_solid"]["light"] in source
    assert '[#"ARCHITECTURE TRILOGY"]' in source
    assert '[#"A \\"quoted\\" \\\\ title"]' in source
    assert '[#"Author · Edition 1.0.0 · CC BY-SA 4.0"]' in source
    assert "size: 52pt" in source


def test_typst_card_title_size_and_default_kicker():
    assert "size: 36pt" in typst_card(title="T" * 80, summary="s", kicker="")
    assert '[#"HANDBOOKS HUB"]' in typst_card(title="T" * 50, summary="s")
    assert "size: 44pt" in typst_card(title="T" * 50, summary="s")
