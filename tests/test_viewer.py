"""The viewer component: manifest schema, markup, stand-alone page and script (DF-DEC-007)."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

from designforge import viewer


def manifest(**changes: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "schema": "designforge.viewer/1",
        "mode": "slides",
        "title": "Identity architecture",
        "language": "en",
        "aspect": "16:9",
        "downloads": [{"href": "deck.pptx", "format": "pptx", "label": "PowerPoint"}],
        "items": [
            {"image": "slides/slide-01.png", "width": 1600, "height": 900, "title": "One", "text": "One"},
            {"image": "slides/slide-02.png", "title": "Two", "notes": "Say this."},
        ],
    }
    data.update(changes)
    return data


def test_a_complete_manifest_is_valid() -> None:
    assert viewer.manifest_problems(manifest()) == []


@pytest.mark.parametrize(
    ("changes", "where"),
    [
        ({"mode": "carousel"}, "mode"),
        ({"items": []}, "items"),
        ({"items": [{"image": "javascript:alert(1)"}]}, "items/0/image"),
        ({"downloads": [{"href": "data:text/html,x", "format": "pdf"}]}, "downloads/0/href"),
        ({"aspect": "wide"}, "aspect"),
        ({"schema": "designforge.viewer/2"}, "schema"),
        ({"colour": "red"}, "(manifest)"),
    ],
)
def test_schema_names_each_problem(changes: dict[str, Any], where: str) -> None:
    problems = viewer.manifest_problems(manifest(**changes))
    assert any(problem.startswith(where + ":") for problem in problems), problems
    with pytest.raises(ValueError, match="invalid viewer manifest"):
        viewer.check_manifest(manifest(**changes))


def test_markup_keeps_the_manifest_inert() -> None:
    hostile = manifest(title="</script><script>alert(1)</script>")
    html = viewer.viewer_markup(hostile, hash_name="slide")
    assert html.count("</script>") == 1
    assert '<div class="site-viewer" data-viewer-hash="slide">' in html
    inline = html.split('<script type="application/json">', 1)[1].split("</script>", 1)[0]
    assert json.loads(inline)["title"] == hostile["title"]
    assert "<noscript><ol><li><img src=\"slides/slide-01.png\" alt=\"One\"" in html


def test_write_viewer_makes_a_stand_alone_folder(tmp_path: Path) -> None:
    written = viewer.write_viewer(tmp_path, manifest())
    names = {path.relative_to(tmp_path).as_posix() for path in written}
    assert {"index.html", "viewer.css", "viewer.js", "viewer.json"} <= names
    assert any(name.startswith("fonts/") and name.endswith(".woff2") for name in names)
    page = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert '<html lang="en">' in page and "<title>Identity architecture</title>" in page
    css = (tmp_path / "viewer.css").read_text(encoding="utf-8")
    assert "--accent-solid:" in css and "prefers-color-scheme:dark" in css and ".site-viewer-stage" in css
    assert json.loads((tmp_path / "viewer.json").read_text(encoding="utf-8")) == manifest()


def test_write_viewer_refuses_an_invalid_manifest(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        viewer.write_viewer(tmp_path, manifest(items=[]))
    assert not any(tmp_path.iterdir())


def test_stylesheet_uses_only_theme_properties() -> None:
    import re

    from designforge import design

    known = set(re.findall(r"--([a-z0-9-]+):", design.css_variables("light"))) | {"viewer-aspect"}
    used = set(re.findall(r"var\(--([a-z0-9-]+)", viewer.viewer_css()))
    assert used <= known, used - known


def test_script_sets_text_never_markup_from_the_manifest() -> None:
    js = viewer.viewer_js()
    # innerHTML only ever receives the packaged icons.
    for line in js.splitlines():
        if "innerHTML" in line:
            assert "icon(" in line, line
    assert "textContent" in js and "safeUrl" in js


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_script_parses(tmp_path: Path) -> None:
    script = tmp_path / "viewer.js"
    script.write_text(viewer.viewer_js(), encoding="utf-8")
    subprocess.run(["node", "--check", str(script)], check=True)
