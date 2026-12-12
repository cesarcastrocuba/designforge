"""designforge.social draws the forges' social card."""

from __future__ import annotations

import pytest

pytest.importorskip("PIL")

from designforge.social import HEIGHT, WIDTH, main, social_card  # noqa: E402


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
        assert main(["--title", "Hub", "--line", "Books", "--url", "example.org", "--out", str(out)]) == 0
    assert first.read_bytes() == second.read_bytes()
