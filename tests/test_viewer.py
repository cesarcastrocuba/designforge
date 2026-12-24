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


CARDS = {
    "schema": "designforge.viewer/1",
    "mode": "cards",
    "title": "Identity architecture: flashcards",
    "language": "en",
    "items": [
        {"kind": "Term", "front": "AAL", "back": "Authenticator assurance level.", "cite": "6.2.2",
         "link": "https://example.org/book/chapters/ch06.html#sec-aal"},
        {"front": "Passkey", "back": "A FIDO credential."},
    ],
}
QUIZ = {
    "schema": "designforge.viewer/1",
    "mode": "quiz",
    "title": "Identity architecture: quiz",
    "items": [
        {"kind": "Term", "question": "Which term?", "options": ["AAL", "IAL", "FAL"], "answer": 0, "cite": "6.2.2"},
        {"question": "Which practice?", "options": ["Rotate keys", "Share keys"], "answer": 0},
    ],
}


def test_cards_and_quiz_manifests_are_valid() -> None:
    assert viewer.manifest_problems(CARDS) == []
    assert viewer.manifest_problems(QUIZ) == []


@pytest.mark.parametrize(
    ("data", "where"),
    [
        ({**CARDS, "items": [{"front": "Only a front"}]}, "items/0"),
        ({**CARDS, "items": [{"image": "slide.png"}]}, "items/0"),
        ({**QUIZ, "items": [{"question": "Q", "options": ["A"], "answer": 0}]}, "items/0/options"),
        ({**QUIZ, "items": [{"question": "Q", "options": ["A", "B"], "answer": 2}]}, "items/0/answer"),
        ({**QUIZ, "items": [{"question": "Q", "options": ["A", "B"]}]}, "items/0"),
        ({**CARDS, "items": [{"front": "F", "back": "B", "link": "javascript:alert(1)"}]}, "items/0/link"),
        ({**manifest(), "items": [{"front": "F", "back": "B"}]}, "items/0"),
    ],
)
def test_each_mode_requires_its_own_fields(data: dict[str, Any], where: str) -> None:
    problems = viewer.manifest_problems(data)
    assert any(problem.startswith(where) for problem in problems), problems


def test_cards_and_quiz_have_a_text_fallback_and_their_own_hash(tmp_path: Path) -> None:
    html = viewer.viewer_markup(CARDS)
    assert "<noscript><ol><li><strong>AAL</strong><br>Authenticator assurance level.</li>" in html
    quiz = viewer.viewer_markup(QUIZ)
    assert '<ol type="A"><li>AAL</li><li>IAL</li><li>FAL</li></ol><em>AAL</em>' in quiz
    viewer.write_viewer(tmp_path / "cards", CARDS)
    assert 'data-viewer-hash="card"' in (tmp_path / "cards" / "index.html").read_text(encoding="utf-8")
    viewer.write_viewer(tmp_path / "quiz", QUIZ)
    assert 'data-viewer-hash="question"' in (tmp_path / "quiz" / "index.html").read_text(encoding="utf-8")


RELATED = [
    {"title": "Sections of this chapter", "links": [{"title": "6.1 The Identity Fabric", "href": "../chapters/ch06.html#sec-fabric"}]},
    {"title": "Related chapters", "links": [{"title": "4. Risk", "href": "../chapters/ch04.html", "meta": "3 references"}]},
]


def test_related_links_are_checked_and_listed_without_scripts() -> None:
    data = {**CARDS, "related": RELATED}
    assert viewer.manifest_problems(data) == []
    bad = {**CARDS, "related": [{"title": "X", "links": [{"title": "Y", "href": "javascript:alert(1)"}]}]}
    assert any(problem.startswith("related/0/links/0/href") for problem in viewer.manifest_problems(bad))
    assert viewer.manifest_problems({**CARDS, "related": [{"title": "X", "links": []}]})
    html = viewer.viewer_markup(data)
    assert '<h3>Related chapters</h3><ul><li><a href="../chapters/ch04.html">4. Risk</a></li></ul></noscript>' in html
    js = viewer.viewer_js()
    assert "site-viewer-refs" in js and '"refs"' in js


def test_pages_mode_is_gone(tmp_path: Path) -> None:
    # DF-DEC-008: a book or a document with its own web page is linked there, not shown as pictures.
    data = {"schema": "designforge.viewer/1", "mode": "pages", "title": "Report",
            "items": [{"image": "pages/1.png"}]}
    assert any(problem.startswith("mode") for problem in viewer.manifest_problems(data))
    assert "pages" not in viewer.MODES
    assert '"pages"' not in viewer.viewer_js() and ".site-viewer-mode-pages" not in viewer.viewer_css()


SECTIONS = {
    "6.2.2": {"title": "Assurance Levels: IAL, AAL and FAL", "trail": "Chapter 6: Identity Architecture > 6.2 Authentication",
              "text": ["**Definition.** NIST SP 800-63-4 defines three dimensions of assurance."],
              "subsections": [], "href": "https://example.org/book/chapters/ch06.html#sec-aal"},
}


def test_section_previews_are_checked() -> None:
    related = [{"title": "Sections", "links": [{"title": "6.2.2 Assurance", "href": "../ch06.html#sec-aal", "section": "6.2.2"}]}]
    data = {**CARDS, "book": {"title": "Security Architecture Handbook", "edition": "1.1.0"},
            "sections": SECTIONS, "related": related}
    assert viewer.manifest_problems(data) == []
    missing = {**data, "related": [{"title": "S", "links": [{"title": "6.3", "href": "x.html", "section": "6.3"}]}]}
    assert any(p.startswith("related/0/links/0/section") for p in viewer.manifest_problems(missing))
    no_text = {**data, "sections": {"6.2.2": {"title": "Assurance"}}}
    assert any(p.startswith("sections/6.2.2") for p in viewer.manifest_problems(no_text))
    bad_href = {**data, "sections": {"6.2.2": {**SECTIONS["6.2.2"], "href": "javascript:alert(1)"}}}
    assert any(p.startswith("sections/6.2.2/href") for p in viewer.manifest_problems(bad_href))


def test_script_previews_sections_and_opens_other_links_in_a_new_tab() -> None:
    js = viewer.viewer_js()
    assert "site-viewer-peek" in js and "data-viewer-section" in js
    # Every link the viewer makes leaves in a new tab, so an embedded viewer never loads a page in its frame.
    assert js.count('target = "_blank"') >= 3
    assert "site-viewer-exit" in js
    css = viewer.viewer_css()
    assert ".site-viewer-fullscreen .site-viewer-exit { display: inline-flex; }" in css


def test_progress_store_is_an_optional_name() -> None:
    # DF-DEC-013: cards and quiz keep their progress in the browser under the manifest's `store`.
    assert viewer.manifest_problems({**QUIZ, "store": "handbook-x/ch06/quiz"}) == []
    assert viewer.manifest_problems({**CARDS, "store": "handbook-x/ch06/cards"}) == []
    for bad in ("", "a b", "<script>"):
        assert any(p.startswith("store") for p in viewer.manifest_problems({**QUIZ, "store": bad})), bad


def test_script_keeps_progress_only_in_the_browser() -> None:
    js = viewer.viewer_js()
    assert '"designforge.viewer:"' in js and "localStorage" in js
    assert "site-viewer-reset" in js and "Reset progress" in js and "Borrar el progreso" in js
    assert "fetch(" in js and js.count("fetch(") == 1  # only the manifest is fetched; progress is never sent


def test_cards_follow_spaced_repetition_and_quiz_reviews_misses() -> None:
    # DF-DEC-016: Leitner boxes for cards, a review of the missed questions, a progress event.
    js = viewer.viewer_js()
    assert "const INTERVALS = [0, 1, 3, 7, 16, 35];" in js
    assert "Review the ones I missed" in js and "Repasar las que fallé" in js
    assert "{n} due today" in js and "{n} para hoy" in js
    assert '"designforge-viewer:progress"' in js
    assert "viewerKeys" in js  # a quiz mounted again replaces its key handler


TOUR = {
    "schema": "designforge.viewer/1",
    "mode": "tour",
    "title": "Identity architecture: guided tour",
    "store": "handbook-x/ch06/tour",
    "items": [
        {"kind": "Section 6.1", "title": "6.1 Identity Lifecycle", "paragraphs": ["**Definition.** Joiner, mover, leaver."],
         "points": ["6.1.1 Joiners"], "cite": "6.1", "link": "https://example.org/book/chapters/ch06.html#sec-6-1"},
        {"title": "Key takeaway", "paragraphs": ["Identity is the perimeter."]},
    ],
}


def test_tour_mode_walks_through_steps() -> None:
    assert viewer.manifest_problems(TOUR) == []
    no_text = {**TOUR, "items": [{"title": "6.1"}]}
    assert any(p.startswith("items/0") for p in viewer.manifest_problems(no_text))
    html = viewer.viewer_markup(TOUR)
    assert "<strong>6.1 Identity Lifecycle</strong>" in html and "<li>6.1.1 Joiners</li>" in html
    js = viewer.viewer_js()
    assert "mountTour" in js and "site-viewer-steps" in js and '"Recorrido guiado"' in js
    assert ".site-viewer-step.is-seen" in viewer.viewer_css()


def test_icons_come_from_the_viewer_script() -> None:
    for name in ("zoomIn", "zoomOut", "fit", "branches", "search", "full", "exit", "csv", "svg", "md", "txt"):
        svg = viewer.icon(name)
        assert 'width="20" height="20" viewBox="0 0 16 16"' in svg and "<path" in svg and 'aria-hidden="true"' in svg
    with pytest.raises(KeyError):
        viewer.icon("nope")
