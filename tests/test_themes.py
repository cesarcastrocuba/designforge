"""Several themes can coexist; the active one drives every generator (DF-DEC-001)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from designforge import design
from designforge.themes import (
    DEFAULT_THEME,
    active_theme,
    list_themes,
    load_theme,
    theme_dir,
    use_theme,
)


def test_the_default_theme_is_packaged_and_valid():
    assert DEFAULT_THEME == "handbook"
    assert [t.id for t in list_themes()] == ["handbook"]
    assert load_theme().title == "Handbook"
    assert design.validate_tokens(design.load_tokens()) == []


def test_every_packaged_theme_validates():
    for theme in list_themes():
        assert theme.path.name == theme.id
        assert design.validate_tokens(design.load_tokens(theme=theme.id)) == [], theme.id


def _copy_theme(tmp_path: Path, accent: str) -> Path:
    folder = tmp_path / "night"
    shutil.copytree(theme_dir("handbook"), folder)
    tokens = json.loads((folder / "tokens.json").read_text(encoding="utf-8"))
    tokens["color"]["accent"]["light"] = accent
    (folder / "tokens.json").write_text(json.dumps(tokens), encoding="utf-8")
    (folder / "theme.json").write_text(
        json.dumps({"id": "night", "title": "Night", "description": "A test theme."}),
        encoding="utf-8",
    )
    return folder


def test_use_theme_switches_every_generator_and_restores(tmp_path):
    original = design.load_tokens()["color"]["accent"]["light"]
    folder = _copy_theme(tmp_path, "#123456")
    with use_theme(folder) as theme:
        assert theme.id == "night"
        assert active_theme() == folder
        assert design.load_tokens()["color"]["accent"]["light"] == "#123456"
        assert "#123456" in design.book_theme_css()
    assert active_theme() == DEFAULT_THEME
    assert design.load_tokens()["color"]["accent"]["light"] == original


def test_unknown_or_broken_themes_are_refused(tmp_path):
    with pytest.raises(ValueError, match="unknown theme"):
        theme_dir("missing")
    with pytest.raises(ValueError, match="no tokens.json"):
        theme_dir(tmp_path)
    folder = _copy_theme(tmp_path, "#123456")
    (folder / "theme.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="'id'"):
        load_theme(folder)
