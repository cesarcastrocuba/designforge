# Using DesignForge

DesignForge gives every forge the same look from one set of design tokens. This page shows how a
forge installs it, picks a theme, publishes a documentation site with it and adds a new theme.

## Install

A forge pins a released commit, like every other dependency of the project, and pins CoreForge
next to it:

```text
designforge @ git+https://github.com/cesarcastrocuba/designforge@<40-hex commit> # vX.Y.Z
coreforge @ git+https://github.com/cesarcastrocuba/coreforge@<40-hex commit> # vX.Y.Z
```

DesignForge's own requirement is `coreforge>=0.12.1`, with no commit (`DF-DEC-004`): pip and uv
take the forge's pinned CoreForge for it, so a CoreForge release no longer needs a DesignForge
release. Installed on its own, without a CoreForge requirement next to it, DesignForge cannot find
CoreForge (it is not on PyPI).

## Pick a theme

Every generator reads the *active* theme. Without a choice it is `handbook`.

```python
from designforge import design
from designforge.themes import list_themes, use_theme

print([t.id for t in list_themes()])
with use_theme("handbook"):           # a packaged id, or a folder with theme.json + tokens.json
    css = design.portal_theme_css()   # variables, fonts, light and dark schemes
    docx = design.docx_values()       # fonts and colours for the DOCX reference
```

The generators cover the web (`portal_theme_css`, `book_theme_css`, `reading_css`, `book_scss`,
`font_face_css`, `font_assets`), print (`typst_preamble`) and Word (`docx_values`,
`docx_callout_styles`). See the [themes](site/themes.md), [colours](site/colors.md) and
[typography](site/typography.md) of the packaged themes.

## Publish a documentation site

CoreForge builds the site from the forge's Markdown (`coreforge-docsite`, `CF-DEC-005`);
DesignForge gives it the look as a *site theme* folder:

```bash
pip install "designforge @ git+...@<commit>" "coreforge[site] @ git+...@<commit>"
python -m designforge.sitetheme export _theme --theme handbook
coreforge-docsite site.toml --theme-dir _theme --out _site
```

The site theme holds `site.css` (the theme's variables and fonts plus the documentation layout),
the web fonts with their licences, `favicon.svg` and `theme.json`, which carries the navbar icons
as inline SVG. This site is built that way; its showcase pages come from
`python -m designforge.sitetheme showcase docs/site`.

Every forge site has the same header and footer (`DF-DEC-003`), whether Quarto or CoreForge's
generator builds it:

- **Header**: the Quarto navbar of the Handbook sites. Brand on the left; links on the right, each
  with a Bootstrap icon, at the same height, size and spacing. In `site.toml`, a page names its
  icon with `icon` (one of `designforge.sitechrome.NAV_ICONS`) and pages that share a `menu` go in
  one dropdown. The repository link is last, with the GitHub icon.
- **Footer**: a full-width band in the navbar's surface tone with a rule on top, its text centred
  on the navbar's width. A bold lead line (`lead` in `site.toml`, `.footer-lead` in a Quarto
  footer) names the site; the second line holds the licence, the source link and `llms.txt`.

> [!TIP]
> In Markdown, a GitHub alert such as `> [!NOTE]` becomes a callout of the theme, on GitHub and
> on the site alike.

## Add a theme

1. Create `src/designforge/themes/<id>/` with `theme.json` (`id`, `title`, `description`) and
   `tokens.json`.
2. Run `make check`: the tests validate every packaged theme against
   `schemas/design-tokens.schema.json` and its contrast pairs (4.5:1 for text).
3. A theme that bundles a font or another third-party file needs a rights review and a row in
   [`NOTICE.md`](../NOTICE.md).
4. A new theme is an Owner decision (`AGENTS.md`); record it in [decisions](decisions.md).
