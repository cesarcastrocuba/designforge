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

The site theme holds `site.css` (the theme's variables and fonts for both schemes, the
documentation layout, the search dialog and the shared components), the web fonts with their
licences, `favicon.svg`, `site.js` and `search-palette.js`, and `theme.json`, which carries the
navbar icons as inline SVG and lists the scripts every page loads. This site is built that way; its showcase pages come from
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

Every product site also shares one set of components (`DF-DEC-005`), from
`site/components.css`. CoreForge's generator draws the chrome ones from the Markdown; a page or a
Quarto portal writes the others as HTML with the same classes:

| Component | Class | Drawn by |
| --- | --- | --- |
| Hero with breadcrumbs, on a dark band | `site-hero`, `site-crumbs` | the generator, from a page's `# title` and first paragraph |
| On this page | `site-toc` | the generator, on a page with five `##` sections or more |
| Header tools: theme (revealed in a circle), search (Ctrl+K or /), phone menu | `site-tools`, `site-tool` | the generator, with `site.js`, `theme-transition.js` and `search-palette.js` |
| Copy button on code | `site-copy` | `site.js` |
| Motion: page transition, scroll reveals, link underline, button lift, reading progress | (shared `motion.css`, also in the Quarto sites' `reading.css`) | `site.css` (`DF-DEC-006`) |
| A diagram that turns to light lines in dark mode | `site-diagram` (on the `<figure>`) | the page |
| Page not found | `site-404` | the generator (`404.html`) |
| Buttons (teal; amber on the band) | `site-btn`, `site-btn-ghost` | the page |
| Feature and link cards | `site-cards`, `site-card` | the page |
| Doors: a home page's main paths | `site-door` (dark: `site-card-dark`) | the page |
| Questions | `site-qa` (a `<details>`) | the page |

The books and the case sites keep their own reading look; they do not load these components.

## Stage the look for Quarto

A Quarto site or book gets the handbook look from `designforge.quarto`:

```python
from designforge import quarto

quarto.write_theme(project / "_theme")          # SCSS themes, html/*.css, fonts/
html = quarto.html_format(
    "_theme",
    extra_css=["_theme/html/site.css"],         # the forge's own layer, after the theme
    scripts=["handbook-search-palette", "handbook-reading-nav"],
)
```

`html` holds the `format.html` keys (`theme`, `css`, `respect-user-color-scheme`,
`include-in-header`, `include-after-body`). Name the stylesheets (`quarto.STYLES`) and scripts
(`quarto.SCRIPTS`) in the order the site wants them; a forge with another folder layout calls
`write_scss`, `write_styles`, `write_fonts`, `theme`, `metadata_header` and `script_includes`
directly.

## Word files and social cards

- **Word fonts**: `designforge.docx.embed_fonts_in_docx(data, ["Inter", "JetBrains Mono"])`
  returns the Word file with those families named (with fallbacks such as Segoe UI and Consolas)
  and their bundled faces embedded, so Word shows them on a machine without them. A forge that
  already holds the package parts calls `embed_fonts(members, ...)` instead.
- **DOCX reference**: `python -m designforge.reference_docx` regenerates
  `assets/docx/reference.docx`, the styles Pandoc reads for the books' Word edition.
- **Social card**: `python -m designforge.social --title ... --line ... --url ... --out og.png`
  (install `designforge[images]`) draws the 1200 x 630 card a site's Open Graph metadata points
  to, from the theme's colours and Inter. Sites commit the card; redraw it after a change of look.
  A book's richer card (series kicker, title, summary, author, edition, licence) is
  `designforge.social.typst_card(...)`: Typst source the book build compiles with Quarto's Typst at
  every edition, so it needs no Pillow.
- **Web fonts**: `python scripts/subset_web_fonts.py` regenerates the WOFF2 subsets from the
  committed TTF files.

## Show a document in the viewer

The viewer shows a document's slides one at a time in the browser, with the theme's look in both
schemes, a control bar (previous, next, thumbnails, speaker notes, full screen, downloads), the
keyboard (arrows, Page Up and Page Down, Home, End, `N` for notes, which float over the slide so it keeps the full width, Escape to close them, `F` for full screen), swipes on a
phone and a `#slide-N` address for each slide (`DF-DEC-007`). A forge describes the document in a
*viewer manifest*, checked against [`schemas/viewer.schema.json`](../src/designforge/schemas/viewer.schema.json):

```json
{
  "schema": "designforge.viewer/1",
  "mode": "slides",
  "title": "Identity architecture: briefing deck",
  "language": "en",
  "aspect": "16:9",
  "downloads": [{"href": "deck.pptx", "format": "pptx", "label": "PowerPoint"}],
  "items": [
    {"image": "slides/slide-01.png", "width": 1600, "height": 900,
     "title": "Identity Architecture", "text": "The words of the slide", "notes": "Speaker notes"}
  ]
}
```

Paths are relative to the manifest. Each item's `text` is the image's text alternative and what a
search finds. Then:

```python
from designforge import viewer

viewer.manifest_problems(manifest)          # [] when valid, else "path: message" lines
viewer.write_viewer(out_dir, manifest)      # index.html, viewer.json, viewer.css, viewer.js, fonts/
html = viewer.viewer_markup(manifest)       # a fragment for a page that loads viewer.css and viewer.js
```

`write_viewer` makes a folder that works on its own (open `index.html`, or publish it); the images
stay the caller's and must sit at the paths the manifest names. A page with several viewers keys
each one only while it has the focus.

Two more modes show study material, with the same bar, keys and full screen:

- `pages`: a document's pages, an image each (`image`, optional `title`, `text`, `notes`), shown
  like slides but fitted to the screen height, portrait by default (`aspect` 210:297), with page
  thumbnails. The notes button appears only when a page has notes. Address `#page-N`. Use it to
  leaf through a PDF edition or a case document in the browser.
- `cards`: flashcards. Each item has `front` and `back`, and may have `kind` (a label such as
  Term), `cite` (such as `6.2.2`) and `link` (where to read more). The reader flips a card with a
  click or Space, then marks it *I know it* (`2`) or *show it again later* (`1`, which sends it to
  the end of the pile); `S` shuffles. A bar counts the cards learned. Address `#card-N`.
- `quiz`: multiple choice. Each item has `question`, `options` (two to six) and `answer` (the index
  of the right option), and may have `kind`, `context` (where the question comes from, shown in brackets
  after the question), `explanation` (shown after answering), `cite` and `link`. The reader answers with a click,
  `1`-`6` or `A`-`F`; the answer is final and shows the right option and where to read more. After
  the last question the viewer shows the score and the sections to reread. Address `#question-N`.

Any mode may carry `related`: groups (`title`, `links`) of links (`title`, `href`, optional `meta`
such as "3 references") to the sections, chapters, other books, worked cases and study material
around the document. The bar then shows a References button (bookmarks icon, key `R`) that opens
them in a panel over the stage; `Esc` closes it.

Without scripts, cards and questions show as a plain list with their answers, and the related links
as lists under their group titles.

## Add a theme

1. Create `src/designforge/themes/<id>/` with `theme.json` (`id`, `title`, `description`) and
   `tokens.json`.
2. Run `make check`: the tests validate every packaged theme against
   `schemas/design-tokens.schema.json` and its contrast pairs (4.5:1 for text).
3. A theme that bundles a font or another third-party file needs a rights review and a row in
   [`NOTICE.md`](../NOTICE.md).
4. A new theme is an Owner decision (`AGENTS.md`); record it in [decisions](decisions.md).
