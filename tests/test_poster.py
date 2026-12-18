"""The poster component: manifest schema, five models, markup and stand-alone page (DF-DEC-012)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest

from designforge import poster


def items(count: int = 3, **extra: Any) -> list[dict[str, Any]]:
    return [{"label": f"Item {i + 1}", "link": f"https://example.org/#s{i + 1}", "note": f"Note {i + 1}", **extra}
            for i in range(count)]


def manifest(model: str = "road", **changes: Any) -> dict[str, Any]:
    data: dict[str, Any] = {"schema": "designforge.poster/1", "model": model, "title": "Identity at a glance",
                            "language": "en", "items": items()}
    if model == "timeline":
        data["axis"] = {"start": 0, "end": 24, "step": 6, "prefix": "M"}
        data["items"] = [{**item, "at": at} for item, at in zip(items(), (0, 9, 20), strict=True)]
    data.update(changes)
    return data


@pytest.mark.parametrize("model", poster.MODELS)
def test_every_model_draws_every_item_with_its_link_and_note(model: str) -> None:
    html = poster.poster_markup(manifest(model))
    assert f'data-poster-model="{model}"' in html
    for i in range(1, 4):
        assert f'href="https://example.org/#s{i}" data-note="Note {i}">Item {i}</a>' in html


@pytest.mark.parametrize(
    ("changes", "where"),
    [
        ({"model": "map"}, "model"),
        ({"items": items(1)}, "items"),
        ({"items": items(9)}, "items"),
        ({"items": [{"text": "no label"}, {"label": "x"}]}, "items/0"),
        ({"colour": "red"}, "(manifest)"),
    ],
)
def test_schema_names_each_problem(changes: dict[str, Any], where: str) -> None:
    problems = poster.manifest_problems(manifest(**changes))
    assert any(p.startswith(where) for p in problems), problems


def test_a_timeline_needs_an_axis_and_moments_on_it() -> None:
    data = manifest("timeline")
    del data["axis"]
    assert poster.manifest_problems(data)
    data = manifest("timeline")
    data["items"][2]["at"] = 30
    assert "items/2/at: 30 is outside the axis" in poster.manifest_problems(data)
    data = manifest("timeline")
    del data["items"][0]["at"]
    assert "items/0: a timeline item needs `at`" in poster.manifest_problems(data)


def test_text_is_escaped() -> None:
    html = poster.poster_markup(manifest(title="<script>x</script>", items=[{"label": "a & b"}, {"label": "<b>"}]))
    assert "<script>x" not in html and "&lt;script&gt;" in html and "a &amp; b" in html


def test_road_draws_one_stop_and_one_column_per_item() -> None:
    html = poster.poster_markup(manifest("road", items=items(5)))
    assert html.count('class="site-poster-road-stop') == 5
    assert html.count('<li class="site-poster-col') == 5


def test_compare_shows_gain_cost_and_the_other_questions() -> None:
    data = manifest("compare", items=items(2, text="when", gain="g", cost="c"),
                    others=[{"tag": "Decision 2", "label": "Other question?", "options": ["A", "B"]}])
    html = poster.poster_markup(data)
    assert "You gain" in html and "You pay" in html and "Other question?" in html and "<li>B</li>" in html


def test_spanish_words() -> None:
    html = poster.poster_markup(manifest("compare", language="es", items=items(2, text="cuando")))
    assert "Elige cuando" in html and "Opción 1" in html


def test_write_poster_makes_a_stand_alone_folder(tmp_path: Path) -> None:
    written = {p.relative_to(tmp_path).as_posix() for p in poster.write_poster(tmp_path, manifest("cycle"))}
    assert {"index.html", "poster.css", "poster.json"} <= written
    assert any(name.startswith("fonts/") for name in written)
    assert '<link rel="stylesheet" href="poster.css">' in (tmp_path / "index.html").read_text(encoding="utf-8")


def test_stylesheet_uses_only_theme_properties_and_its_hues() -> None:
    from designforge import design

    known = set(re.findall(r"--([a-z0-9-]+):", design.css_variables("light"))) | {"pc", "pc-rgb", "pon", "gap"}
    used = set(re.findall(r"var\(--([a-z0-9-]+)", poster.poster_css()))
    assert used <= known, used - known


def test_hues_have_a_dark_variant_for_each_switch() -> None:
    css = poster.poster_css()
    for i in range(len(poster.HUES)):
        assert f".site-poster .pc{i}{{" in css
        assert f":root[data-theme=dark] .site-poster .pc{i}{{" in css
        assert f"body.quarto-dark .site-poster .pc{i}{{" in css


@pytest.mark.parametrize("model", poster.MODELS)
def test_model_class_never_matches_a_part_class(model: str) -> None:
    # The section's model class must not collide with a part's class (the road SVG is
    # `site-poster-road`), or rules for the part would hide the whole poster.
    html = poster.poster_markup(manifest(model))
    assert f'class="site-poster site-poster-model-{model}"' in html


def test_compare_labels_the_text_with_the_tag_and_shows_a_detail() -> None:
    data = manifest("compare", items=[
        {"label": "A", "tag": "Description", "text": "First", "detail": {"label": "Main drawback", "text": "Cost"}},
        {"label": "B", "text": "Second"},
    ])
    html = poster.poster_markup(data)
    assert '<div class="site-poster-label">Description</div><div class="site-poster-when">First</div>' in html
    assert '<div class="site-poster-option-detail"><div class="site-poster-label">Main drawback</div>' in html
    assert '<div class="site-poster-label">Choose when</div><div class="site-poster-when">Second</div>' in html


def test_svg_parts_carry_light_colours_for_print_engines() -> None:
    html = poster.poster_markup(manifest("road"))
    assert 'class="site-poster-road-stop pc0" fill="#0F766E" stroke="' in html
    assert 'class="site-poster-road-n pc0" fill="#FFFFFF"' in html
    css = poster.poster_css()
    assert ".site-poster .site-poster-title { font-size: 2.1rem; }" in css  # print: no clamp()
