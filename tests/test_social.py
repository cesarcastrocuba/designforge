"""designforge.social draws the forges' social card."""

from __future__ import annotations

import pytest

pytest.importorskip("PIL")

from designforge.social import COVER, HEIGHT, WIDTH, main, podcast_cover, social_card  # noqa: E402


def test_card_size_and_canvas():
    image = social_card("Title", ["One line"], url="example.org")
    assert image.size == (WIDTH, HEIGHT)
    assert image.mode == "RGB"


def test_line_count_is_checked():
    with pytest.raises(ValueError):
        social_card("Title", [])
    with pytest.raises(ValueError):
        social_card("Title", ["a", "b", "c", "d"])


def test_cli_writes_the_same_bytes_twice(tmp_path):
    first, second = tmp_path / "a.png", tmp_path / "b.png"
    for out in (first, second):
        assert (
            main(["--title", "Hub", "--line", "Books", "--url", "example.org", "--out", str(out)])
            == 0
        )
    assert first.read_bytes() == second.read_bytes()


def test_podcast_cover_is_a_square_of_the_accent_with_a_light_foot():
    image = podcast_cover(
        "Solutions Architecture Handbook", kicker="Series", subtitle="Narrated", author="A. Author"
    )
    assert image.size == (COVER, COVER) and image.mode == "RGB"
    assert image.getpixel((10, 10)) != image.getpixel(
        (10, COVER - 10)
    )  # accent above, canvas below


def test_podcast_cover_fits_a_long_title_and_needs_one():
    podcast_cover("A Remarkably Long Title For A Podcast About Enterprise Architecture Practice")
    with pytest.raises(ValueError):
        podcast_cover("  ")


def test_cli_draws_the_podcast_cover_the_same_twice(tmp_path):
    first, second = tmp_path / "a.png", tmp_path / "b.png"
    for out in (first, second):
        assert main(["--podcast", "--title", "Hub", "--author", "Someone", "--out", str(out)]) == 0
    assert first.read_bytes() == second.read_bytes()
