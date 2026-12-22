"""DesignForge's own site builder (``docsite/``): every page builds and every link resolves."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def site(tmp_path_factory: pytest.TempPathFactory) -> Path:
    # The builder needs the CoreForge of requirements-site.txt (the site template, 0.25.0).
    pytest.importorskip("coreforge.sitebuild")
    sys.path.insert(0, str(ROOT))
    try:
        from docsite import build
    finally:
        sys.path.remove(str(ROOT))
    out = tmp_path_factory.mktemp("docsite")
    build.build_site(out, log=lambda _: None)
    assert build.check_site(out) == []
    return out


def test_every_guide_heading_is_a_page(site: Path) -> None:
    assert (site / "get-started" / "install.qmd").is_file()
    assert (site / "guides" / "add-a-theme.qmd").is_file()


def test_the_look_pages_are_drawn_by_the_package(site: Path) -> None:
    posters = (site / "look" / "posters.qmd").read_text(encoding="utf-8")
    for model in ("road", "cycle", "compare", "timeline", "levels"):
        assert f'data-poster-model="{model}"' in posters
    viewer = (site / "look" / "viewer.qmd").read_text(encoding="utf-8")
    assert viewer.count('class="site-viewer"') == 2
    assert "#F6F1E7" in (site / "look" / "colors.qmd").read_text(encoding="utf-8")


def test_the_old_addresses_redirect(site: Path) -> None:
    for page in ("using.html", "colors.html", "notice.html"):
        assert "http-equiv" in (site / page).read_text(encoding="utf-8")
