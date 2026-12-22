# Codebase guide

Where each part of DesignForge lives and which tests cover it.

| Path | What it is | Tests |
| --- | --- | --- |
| `src/designforge/themes/` | The packaged themes (`theme.json`, `tokens.json`) | `tests/test_themes.py` |
| `src/designforge/themes.py` | Resolving and switching the active theme | `tests/test_themes.py` |
| `src/designforge/design.py` | Tokens, validation and everything built from them | `tests/test_design.py` |
| `src/designforge/schemas/` | JSON schemas: tokens, poster, viewer | the tests of each module |
| `src/designforge/quarto.py` | The Quarto theme staging for books and sites | `tests/test_quarto.py` |
| `src/designforge/quartosite.py` | The common template's theme, page parts and chrome | `tests/test_quartosite.py` |
| `src/designforge/sitechrome.py` | The chrome written into rendered pages | `tests/test_sitechrome.py` |
| `src/designforge/sitetheme.py` | The site theme for CoreForge's older docs-site generator and the showcase sections | `tests/test_sitetheme.py` |
| `src/designforge/poster.py` | Posters in five models | `tests/test_poster.py` |
| `src/designforge/viewer.py` | The document viewer | `tests/test_viewer.py` |
| `src/designforge/social.py` | Social cards (PNG and Typst) | `tests/test_social.py`, `tests/test_social_typst.py` |
| `src/designforge/docx.py`, `reference_docx.py` | Word fonts and the reference document | `tests/test_docx.py` |
| `src/designforge/assets/` | Shared fonts, stylesheets, scripts and templates | `scripts/check_wheel.py` |
| `scripts/subset_web_fonts.py` | Regenerates the WOFF2 subsets from the committed TTF files | run by hand |
| `docsite/` | This site's builder (`python -m docsite build`) | `tests/test_site_builder.py` |
| `docs/` | The pages of this site that are written by hand | `python -m docsite check` |

## Conventions

- A public function has a docstring whose first line says what it returns or does; the
  [Python API](reference/python-api.qmd) page is built from them.
- A generated file says so in a first-line comment and is never edited by hand.
- Ruff and mypy run in `make check`; the code tier also runs the architecture and coverage checks
  (floor 90 %).
