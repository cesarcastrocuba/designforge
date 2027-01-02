# Changelog

All notable changes to DesignForge are recorded here. The format follows Keep a Changelog; versions
use semantic versioning.

## [Unreleased]

### Added

- A `caution` callout role (amber) in the handbook theme, light, dark and print, optional in the
  token schema. It is the amber of diagrams' "caution" or "medium" outcomes (DiagramForge's web
  copies of book figures take it from the tokens). Title contrast on its tint: 5.07:1 light and
  print, 9.52:1 dark; the accent on the canvas 4.9:1 light, 10.66:1 dark. The packaged
  `reference.docx` gains its callout style; no existing colour changes.

## [0.23.2] - 2027-01-01

### Fixed

- Typst books: the centring of 0.23.1 had no effect inside a figure, whose image sits in an inline box
  that shrinks to its content; the scaled figure is now centred in a box as wide as the text.

## [0.23.1] - 2027-01-01

### Fixed

- Typst books: a raster figure printed below its stated size (`handbook-scale-images`) is centred in the
  text width again. The reflowed scale kept the figure's box at the left margin, so every scaled figure
  sat to the left (Owner review of the Security Architecture preview, 2027-01-01).

## [0.23.0] - 2026-12-30

### Added

- `quartosite.viewer_thumb`: a table's small drawing opens the gallery viewer (the drawing large
  beside its source, *Copy*, its page, previous and next), like a gallery card (`DF-DEC-017`).

### Removed

- The *Side by side* tab of `figure_block` (Owner review, 2026-12-30): in a page column the drawing
  came out too small. The tabs are *Diagram* and *YAML*; full screen still shows both side by side.
  `view="both"` is no longer accepted.

## [0.22.0] - 2026-12-30

### Added

- The roadmap progress bar of an open row (`.site-bar`, `.site-bar-text`) and the width of the done
  table's last column, so the Forge Platform site draws its Roadmap with the shared parts instead of
  its own copy (`DF-DEC-017`).
- `quartosite.figure_block(..., classes=...)`: a site's own variant of a figure (a narrow drawing).

### Changed

- The third column of the decision rows is wider (8.5 rem), so it holds a topic as well as a status.

## [0.21.0] - 2026-12-30

### Added

- A drawing with its source (`DF-DEC-017`): `quartosite.figure_block(drawing, source)` draws tabs
  *Diagram*, *YAML* and *Side by side* (the drawing first), a *Copy* button and a full-screen button
  at the drawing's bottom right; full screen shows the drawing beside its source.
- A gallery with a viewer: `quartosite.gallery` of `gallery_card`s. A click opens the drawing large
  beside its source, with *Copy*, its page, and previous and next (arrow keys too).
- `site/figure.js`, loaded by every template site as the `site-figure` script; it also runs the
  filter chips of the Project pages (`data-site-filter` in a `data-site-filter-scope`).
- Parts of the generated Project pages in `components.css`: filter chips, decision rows that open,
  the roadmap board and its done table, and workflow health lights.

### Fixed

- A closed FAQ card (`site-qa`) kept an empty band under its question: the card's flex gap. It is a
  block now, on every site that folds questions (the platform's FAQ too).

## [0.20.0] - 2026-12-24

### Added

- `viewer.icon(name)`: one of the viewer's icons as inline SVG, so a page that draws its own control
  bar beside a viewer (HandbookForge's mind map) shows the same glyphs. New icons: zoom in, zoom out,
  fit, branches, search, and CSV, SVG, Markdown and text files for downloads (`format` `csv`, `svg`,
  `md`, `txt` now show their file type; Bootstrap Icons 1.13.1, MIT).

## [0.19.0] - 2026-12-23

### Added

- Viewer spaced repetition and a review of the misses (`DF-DEC-016`): with a `store`, cards move
  between Leitner boxes (0, 1, 3, 7, 16 and 35 days) and the ones due today come first; a finished
  quiz offers *Review the ones I missed*. The viewer dispatches `designforge-viewer:progress` on every
  change.
- `apply_book_site(..., practice=(...))`: sidebar sections named there hold study pages, not
  reading. They show their number of pages, carry no read dots and stay out of the reading
  progress (`DF-DEC-016`); `reading-nav.js` skips their links (`handbook-nav-practice`).

### Fixed

- A quiz mounted again (its review) replaces its key handler instead of adding a second one.
- A link to a section of a page with viewers (`study/ch01.html#quiz`) scrolls to it again: a viewer
  no longer replaces such an anchor with its own position (`#step-1`) when it loads, only once the
  reader uses a viewer.

## [0.18.0] - 2026-12-23

### Added

- Viewer progress in the browser (`DF-DEC-015`): a `cards` or `quiz` manifest may name a `store`;
  the learned cards and the quiz answers are kept in `localStorage` under that name and survive a
  reload. *Reset progress* (cards) and *Start again* (quiz) forget them. Nothing is sent anywhere.
  Manifests without `store` behave as before.
- Viewer mode `tour`: a guided walk through a chapter, one step (title, paragraphs, points, source)
  at a time, with a row of numbered steps that marks the ones seen. The schema adds `paragraphs`
  and `points` to items.

## [0.17.0] - 2026-12-23

### Added

- `designforge.social.podcast_cover()` and `python -m designforge.social --podcast`: a podcast's
  3000 x 3000 cover (the square Apple Podcasts and Spotify ask for) from the theme's tokens and
  Inter: the solid accent with the kicker, the title in white set as large as fits in three lines,
  a subtitle, and a light foot with the author. Owner choice 2026-12-23 (style B of three mockups)
  for MediaForge's podcast feeds. New look, no change to existing ones.

## [0.16.2] - 2026-12-22

### Changed

- The documentation site moves to the common template of the forge sites (`DF-DEC-014`, site
  alignment plan F4): Quarto, built by `docsite/` with CoreForge's `quartosite`, `projectsite` and
  `sitebuild` (`0.25.0`) and this checkout's `designforge.quartosite`, in 48 pages and six sections
  (Get started, Look, Guides, Examples, Reference, Project). The Look pages draw the tokens, the
  page parts, the five poster models, the viewer (flashcards from the glossary and a quiz) and the
  social card with the release being built; Reference reads the schemas, the docstrings and the
  programs' help; Examples reads CoreForge's registry; Project follows its sources every six
  hours. `docs/using.md` stays the source of Install and the eight guides. The old addresses
  (`using.html` with its anchors, `themes.html`, `colors.html`, `contrast.html`,
  `typography.html`, `components.html`, `decisions.html`, `status.html`, `changelog.html`,
  `security.html`, `notice.html`) redirect. `site.toml` is retired. CoreForge pinned to `v0.25.1`.
- New pages: what DesignForge is, quickstart, tokens and themes, the site template, look templates,
  FAQ, troubleshooting, examples, glossary, onboarding, architecture and a codebase guide.

### Fixed

- `quartosite.css`, every site on the common template: a home's reading measure now applies only
  to plain paragraphs and lists, so feature cards, doors and shelves on a home take the full width
  again (they were capped at the measure and came out narrow). A code block without a language
  (```` ```text ```` or a bare fence) is drawn as the same card as the others, in the scheme's text
  colour; in the dark scheme its text was black on dark. Changes the published look of every site on
  the template.

## [0.16.1] - 2026-12-21

### Changed

- The phone chrome (the bar, the left drawer, the bottom navigation) now covers every width where
  Quarto collapses its top bar, up to 991.98 px (`nav-phone-max`, was 768 px; `guide-tablet-min`
  992 px, was 769 px), as `DF-DEC-013` asks: between 769 and 991 px a site no longer falls back
  to Quarto's drop-down menu and its second breadcrumb bar (owner review, 2026-12-21). This
  changes every published look at those widths, books and the hub included, once they repin.

## [0.16.0] - 2026-12-21

### Added

- `designforge.quartosite`, the common template of the forge sites (`DF-DEC-014`), taken from
  DocForge's site: the Library card (`shelf_card`, `shelf`), `site_hero`, `doors`,
  `feature_cards`, `front_matter`, `page_meta`, `page_tools`, the theme staging (`write_theme`,
  `theme_format`) and the chrome after render (`apply_chrome`, `chrome_page`), whose phone drawer
  follows the top bar and writes a menu's name once over its sub-groups.
- `quartosite.css` (in `quarto.STYLES`, staged only on request): the Library card, the page
  metadata line and edit links, the code card with its language bar, the note box, the drawer's
  sub-groups and the collapsed bar's tools.

### Fixed

- The phone drawer scrolls when its links outgrow the screen (it stopped at the bottom of the
  screen, owner review 2026-12-21). Every Quarto site with a drawer changes; books and case sites
  show it at their next edition.

### Changed

- `quarto.write_theme`, `write_styles` and `html_format` stage `quarto.DEFAULT_STYLES` when the
  caller names no stylesheets (the five they staged before), so the new stylesheet is opt-in.

## [0.15.0] - 2026-12-20

### Changed

- The phone menu opens on the left on every site (`DF-DEC-013`, superseding `DF-DEC-010`): the menu
  button comes first in the phone bar of the books, the case sites and the portals (hub,
  HandbookForge, DocForge), the portal drawer and a book's table of contents slide in from the
  left, and the docs sites (platform, CoreForge, DesignForge, DiagramForge, MediaForge) show their
  navigation as a drawer from the left with the button at the left edge, instead of a list under
  the bar. A tap outside the drawer closes it. Every published phone look changes; books and case
  sites show it at their next edition.
- The Forges menu and the footer's family line list the sites in the Owner's order: Forge Platform,
  CoreForge, DesignForge, DiagramForge, DocForge, MediaForge, HandbookForge, Handbook Hub.

### Fixed

- Pages with a band (`site-hero`) no longer scroll sideways by the width of the vertical scrollbar
  (`50vw` counts it on Windows, Linux and "always show scrollbars"): the page clips that sliver.
- A picture in a docs-site page never runs past the column (`max-width: 100%`): a wide diagram on
  DiagramForge's architecture pack page widened the page.

## [0.14.0] - 2026-12-18

### Added

- `designforge.poster` (`DF-DEC-012`): one-page posters (infographics) in five models, `road`
  (default), `cycle`, `compare`, `timeline` and `levels`, from a `designforge.poster/1` manifest
  (`schemas/poster.schema.json`). `poster_markup()`, `poster_css()`, `write_poster()` and
  `manifest_problems()`. No script; six hues in light and dark; prints in the light hues.
- Viewer section preview (`DF-DEC-011`): a manifest's optional `sections` and `book`; *Read N.N*
  and References links with a `section` open the section's text in a panel beside the stage, a
  bottom sheet on a phone. A visible *Exit full screen* button in full screen.

### Fixed

- Viewer: References links open in a new tab, so a viewer inside an iframe no longer loads the
  book into the frame.

## [0.13.2] - 2026-12-18

### Changed

- The book phone menu also sits at the right edge of the phone bar, and the table of contents opens
  on the right (`DF-DEC-010`). Every Quarto page now opens its phone menu on the right, as the docs
  sites do: the hub and HandbookForge (0.13.0), and DocForge's pages, the case sites and the books,
  which use the book chrome. A book shows it from its next edition.
- CoreForge `v0.23.0`, the versions the CoreForge registry sets (`coreforge repin`, CoreForge `CF-DEC-016`).

## [0.13.1] - 2026-12-18

### Added

- `guide_sidebar(..., family=URL)` and `apply_portal_chrome(..., family=URL)`: the phone drawer of a
  Quarto portal page lists the header's Forges menu (every other site of the family) under its site
  links, so the drawer offers what the desktop bar does (`DF-DEC-010`).

## [0.13.0] - 2026-12-18

### Changed

- The phone menu of a Quarto portal page (the hub, HandbookForge and DocForge sites) sits at the
  right edge of the phone bar and its drawer slides in from the right, as the docs sites' menu
  opens on the right (`DF-DEC-010`). A book keeps its table of contents on the left.

## [0.12.1] - 2026-12-18

### Fixed

- `portal.css`: a `series-row` inside the library's card grid spans the whole row, so a trilogy
  keeps its three cards side by side among single books.

## [0.12.0] - 2026-12-18

### Added

- The family of sites (`DF-DEC-009`): `sitechrome.FAMILY` lists the Forge Platform, CoreForge,
  DesignForge, DiagramForge, HandbookForge, DocForge, MediaForge and the Handbook Hub;
  `family_menu()` is the header's Forges menu for a Quarto navbar, `family_footer()` the footer's
  family line, and the site theme's `theme.json` carries `family` for CoreForge's docs-site
  generator. `components.css` styles `site-footer-family`.
- `portal.css`: a series of books is one row (`series-row`, `series-grid`), each cover above its
  text, so a trilogy sits side by side on a desktop.

### Changed

- `portal.css`: a Quarto navbar menu opens with the docs sites' chevron instead of Bootstrap's
  filled triangle. Changes the hub, HandbookForge and DocForge headers; books are unchanged.

## [0.11.0] - 2026-12-17

### Removed

- Viewer mode `pages` (`DF-DEC-008`): a book or a document that has its own web page is linked
  there, not shown as pictures of its PDF pages. The viewer keeps the inner parts that have no page
  of their own: `slides`, `cards` and `quiz`. A manifest with mode `pages` no longer validates.

## [0.10.0] - 2026-12-17

### Added

- The document viewer (`DF-DEC-007`): `designforge.viewer` and `assets/viewer/` (`viewer.css`,
  `viewer.js`) show a document's slides one at a time with the theme's look in both schemes: a
  floating control bar with Bootstrap Icons (previous, counter, next, thumbnails, speaker notes, full
  screen, downloads), keys, swipes and a `#slide-N` address. Forges describe the document in a viewer
  manifest (`schemas/viewer.schema.json`, `designforge.viewer/1`, mode `slides`);
  `manifest_problems`, `check_manifest`, `viewer_markup` and `write_viewer` (a stand-alone folder).
- Viewer modes `cards` (flashcards to flip, a pile to repeat, shuffle, a learned count) and `quiz`
  (multiple choice with a final answer, a score and the sections to reread), for the study products
  DocForge builds from a book's study data. Items may cite and link their source.
- Viewer mode `pages`: a document's pages (an image each), fitted to the screen height, portrait by
  default, with page thumbnails and a `#page-N` address, to leaf through a PDF in the browser.
- Manifest `related` (any mode): groups of links that the viewer opens from a References button
  (bookmarks icon, `R`) in a panel over the stage; listed under the items without scripts.

## [0.9.3] - 2026-12-16

### Fixed

- A `site-card` below the fold was held invisible until its scroll trigger fired (0.9.2 put card grids
  on the staggered object reveal): a jump, a print or a full-page capture showed empty space, and
  HandbookForge's visual audit measured contrast 1:1. Site cards now only rise into place when
  they scroll into view; they never fade, so they are always visible.

## [0.9.2] - 2026-12-16

### Changed

- One motion layer for every site (`DF-DEC-006`): `html/motion.css` (moved out of `reading.css`, which
  includes it) is also in the docs-site `site.css`, so the platform and the CoreForge, DesignForge,
  DiagramForge and MediaForge sites get the Quarto sites' theme reveal in a circle from the toggle
  (`theme-transition.js`, now in the site theme for both toggles), link underline, button lift,
  animated `details`, scroll reveal of callouts, figures, tables and cards, and the CSS progress bar.
  Quarto portals also reveal `site-card` grids. Books render as before.
- CoreForge `v0.20.0` (`9f5438c`) everywhere it is pinned; the documentation site gets its hero, breadcrumbs, "On this page", search and the 404 page (`CF-DEC-014`).

### Added

- `site-diagram`: a figure of a DiagramForge diagram turns to light lines in dark mode.

### Removed

- `site.js`'s own progress bar and theme fade, and `site-progress` and the docs-site page
  transition in `components.css`: `motion.css` replaces them.
- The portal's old guide cards (`.guide-grid`, `.guide-card`, `.guide-title`, `.guide-description`,
  `.guide-arrow` in `portal/portal.css`): HandbookForge's site now uses the shared `site-card`
  (`DF-DEC-005`). The reading layer's link underline now skips `.site-card` links instead.


## [0.9.1] - 2026-12-15

### Fixed

- Accessibility of the shared site components, found by HandbookForge's visual audit: the label of a
  dark card is in the card's text colour (contrast was 3.5:1 light and 2.4:1 dark), the hero's fact
  labels are 12 px (were 11.2 px) and breadcrumb links are at least 24 px tall.

## [0.9.0] - 2026-12-15

### Added

- Shared site components (`DF-DEC-005`): `site/components.css` (hero with breadcrumbs, buttons,
  feature and link cards, doors, questions, "On this page", Copy buttons, header tools, not-found
  page, reading progress, page transitions, the dark band and the bronze second accent
  `--accent-2`). The docs-site theme carries it in `site.css`; Quarto portals load it as
  `components.css` (`designforge.quarto.STYLES`).
- The site theme export writes `site.js` (theme toggle, phone menu, Copy buttons, reading progress)
  and `search-palette.js`, and lists them in `theme.json` `scripts`; `site.css` carries the search
  dialog, and `html[data-theme]` switches the scheme ahead of the system preference.
- `sitechrome.hero_html` and `sitechrome.quarto_hero`: the shared hero for Quarto pages. A
  rendered page's title block (title, subtitle or description, optional author and date facts)
  moves into a full-width `site-hero` band between the navbar and the page's columns, with
  breadcrumbs, extra facts and buttons; HandbookForge and DocForge use it for their portals and a
  book's web home page.
- Twelve more Bootstrap Icons in the site theme (`search`, `circle-half`, `list`, `x-lg`,
  `clipboard`, `check2`, `arrow-right`, `shield-lock`, `journal-check`, `question-circle`,
  `rocket-takeoff`, `book-half`).

### Changed

- Docs sites read wide: a 1240 px column, 17 px text without a measure, headings 48/28/20 px bold
  with no rule above a section, nav links in ink with the current page in the accent, light code
  blocks with a border and the Copy button. Changes every docs site's look.
- The search dialog's rules move from `html/handbook.css` to `html/search-palette.css`;
  `handbook.css` includes them, so the books' stylesheet is byte-identical.

- Pins CoreForge v0.19.0 (`c4ab4f0`: security tests, blocking architecture and coverage checks, `PLAT-DEC-007`) where used; the generated blocks are refreshed. Releases attach a CycloneDX SBOM and build-provenance attestations; Architecture and Coverage now block.
- CoreForge v0.18.0 and the documentation checks (`PLAT-DEC-008`): the hygiene "Documentation"
  job (report-only for a week), `doc-currency.toml`, generated versions, links and test blocks in
  `CONTRIBUTING.md` and a Documentation line in the pull request template.
- Pins CoreForge v0.17.0 (`5e2e9eb`); the CONTRIBUTING stack table is regenerated. The code tier runs the "Architecture" and "Coverage" jobs of the platform's testing strategy (`PLAT-DEC-007`), report-only; CONTRIBUTING describes them.
- Pins CoreForge v0.16.0 (`238e733`) and DesignForge v0.8.0 (`f9650df`) where used; the CONTRIBUTING stack table is regenerated.

### Fixed

- The release SBOM step installs the pinned CoreForge before the package: CoreForge is not on
  PyPI, so `pip install .` alone could not resolve it and the first 0.9.0 release run stopped
  before tagging.
- A card's title may be an `h2` as well as an `h3`, so the doors right under a page's `h1` keep the
  heading outline whole.

## [0.8.0] - 2026-12-12

### Added

- `designforge.social.typst_card`: the Typst source of a book's social card (kicker, title, summary,
  footer), moved from HandbookForge's `book_seo.py` so every social card of the forges is drawn in
  DesignForge (wave 3 of the extraction plan, `CF-DEC-010` in CoreForge). Output is byte-identical
  to the card HandbookForge drew.

### Changed

- Pins CoreForge v0.15.0 (`7151176`), DesignForge v0.7.0 (`f375aff`) and DiagramForge v0.3.0 (`541d133`) where used; the CONTRIBUTING stack table is regenerated.

## [0.7.0] - 2026-12-12

### Added

- `designforge.quarto`: stages the handbook look for a Quarto site or book in one place: the two
  Bootstrap themes (`handbook-light.scss`, `handbook-dark.scss` on `cosmo`), the token preamble and
  layout stylesheets under `html/`, the web fonts and licences under `fonts/`, the colour-scheme
  metadata and the reading scripts by `<script>` id. `write_theme` writes a folder and `html_format`
  returns the `format.html` keys that load it; the smaller functions (`write_scss`, `write_styles`,
  `write_fonts`, `theme`, `metadata_header`, `script_includes`) serve a forge with another layout.
  It replaces the staging code in HandbookForge (`build_staging`, `portal_quarto.stage_theme`) and
  DocForge (`design/web.py`); DocForge's staged theme is byte-identical through it.

### Changed

- The `pages` workflow calls CoreForge's `reusable-pages.yml` v0.14.0 (build, deploy from main, then `site-check` of the deployed pages).
- Pins CoreForge v0.14.0 (`52c4c12`) and DesignForge v0.6.0 (`47f8503`) where used; the CONTRIBUTING stack table is regenerated.

## [0.6.0] - 2026-12-12

### Added

- `designforge.docx`: names the document fonts in a Word font table with their fallbacks and embeds
  the bundled Inter and JetBrains Mono faces as obfuscated parts (`name_fonts`, `embed_fonts`,
  `embed_fonts_in_docx`). Standard library only; it keeps the namespace declarations of the
  original parts. It replaces HandbookForge's `docx_fonts.py` and DocForge's
  `design/docx_fonts.py`; with HandbookForge's font-key salt its output is byte-identical on a
  HandbookForge Word edition.
- `designforge.reference_docx`: the generator of `assets/docx/reference.docx`, moved from
  HandbookForge's `scripts/generate_reference_docx.py`; a test checks the packaged file against it
  byte for byte.
- `designforge.social` (extra `images`, Pillow): the sites' 1200 x 630 social card from the theme
  tokens and Inter, `python -m designforge.social`. It redraws HandbookForge's portal card byte for
  byte and replaces HandbookForge's and DocForge's own image scripts.
- `scripts/subset_web_fonts.py`, moved from HandbookForge: rerunning it reproduces the committed
  WOFF2 files.

### Changed

- Shared stack: CoreForge 0.13.1 (`8b214ad`, registry with DiagramForge 0.2.0) where pinned; the
  generated stack block in `CONTRIBUTING.md` follows.

### Added

- The documentation site links the Forge Platform home from its header (`[[links]]` in
  `site.toml`, Forge Platform `PLAT-DEC-006`); it shows once the site builds with CoreForge 0.13.0.

### Changed

- Shared stack: CoreForge 0.13.0 and DesignForge 0.5.0 (no CoreForge commit of its own,
  DesignForge `DF-DEC-004`) where used; the generated stack block in `CONTRIBUTING.md` follows.

## [0.5.0] - 2026-12-11

### Added

- `sitechrome.PLATFORM_LINK`: the Forge Platform home, which every site links from its header
  (Forge Platform `PLAT-DEC-006`, Owner choice 2026-12-11). A navbar or drawer link whose text names
  the platform gets the `bi-signpost-split` icon. HandbookForge and DocForge read the link from here.

### Changed

- `DF-DEC-004`: DesignForge depends on `coreforge>=0.12.1` without a commit; the forge that installs
  it pins CoreForge next to it, so a CoreForge release no longer forces a DesignForge release.
  This repository's CI pins CoreForge in `requirements-coreforge.txt`.

## [0.4.3] - 2026-12-11

### Changed

- Depends on CoreForge 0.12.1 (was 0.12.0), so a product can pin CoreForge 0.12.1 next to
  DesignForge: pip refuses two CoreForge commits in one environment.

## [0.4.2] - 2026-12-11

### Changed

- Python 3.14 (CoreForge `CF-DEC-009`): `requires-python = ">=3.14"`, CI, Ruff and mypy on 3.14.
- Depends on CoreForge 0.12.0 (was 0.8.0); the workflows pin CoreForge 0.12.0, whose hygiene
  check holds the repository to the shared stack (`CF-DEC-008`). `CONTRIBUTING.md` carries the
  generated stack block (`coreforge stack-docs --write`).
- Dependabot leaves forge pins (`cesarcastrocuba/*`) to the alignment pull requests.

## [0.4.1] - 2026-12-11

### Fixed

- The common footer's text size comes from the metrics (`{{text-caption}}`, `.9rem`) instead of
  a literal `.875rem` in `handbook.css`, which HandbookForge's design conformance check rejects.
  The docs-site footer uses the same value. A new test checks that book and portal CSS have no
  literal colours or sizes.

### Changed

- **Callers move to CoreForge `0.8.0`:** DesignForge now requires CoreForge `0.8.0` (`0ea7652`)
  for the contrast maths, and its documentation site uses the same version, whose generator draws
  the common header and footer. **Removed** the two `site/docsite.css` rules that kept CoreForge
  `0.7.0` pages readable.

## [0.4.0] - 2026-12-11

One header and one footer for every forge site (`DF-DEC-003`).

### Added

- The navbar icons of the Handbook sites (Bootstrap Icons 1.13.1, MIT, 17 icons unmodified) as
  inline SVG: `designforge.sitechrome.NAV_ICONS` and `nav_icon()`, exported in the site theme's
  `theme.json` under `icons` for CoreForge's docs-site generator.

### Changed

- **Every published look:** the footer of every Quarto site (books, the library portal, the
  HandbookForge site) is now the common footer: a full-width band in the navbar's surface tone with
  a top rule, text centred on the navbar width at `.875rem`, and a bold `.footer-lead` line. It was
  centred text on the page canvas.
- The docs-site layout (`site/docsite.css`) draws the Quarto navbar of the Handbook sites (same
  height, width, brand and link sizes, icons, right-aligned links, dropdown menus) and the same
  common footer. `site_css()` now fills the layout's metric placeholders from `BOOK_METRICS`.

## [0.3.0] - 2026-12-11

The Handbook site chrome (`DF-DEC-002`) and the contrast maths from CoreForge `0.7.0`.

### Added

- `designforge.sitechrome` (`DF-DEC-002`): the Handbook site chrome, moved from HandbookForge with
  its history (`site_chrome.py`, its tests and the portal `metadata.html`, now
  `assets/portal/metadata.html`): build-time header, book sidebar, phone bars and offline search
  runtime for Quarto sites, plus the shared stroke icons (`icon`), table scroll wrappers
  (`mark_table_scrollers`, `mark_table_scrollers_html`) and the navbar repository link
  (`source_item`, `compact`). HandbookForge and DocForge use it instead of their own code.

### Changed

- `design.contrast_ratio` and `design.relative_luminance` come from CoreForge `0.7.0`
  (`coreforge.contrast`) instead of a local copy; DesignForge now depends on CoreForge. `#RGB`
  colours are accepted too.

## [0.2.0] - 2026-12-11

### Added

- Site themes for CoreForge's docs-site generator (`coreforge[site]`):
  `python -m designforge.sitetheme export DIR` writes `site.css` (theme variables, fonts and the
  documentation layout for the generator's `site-*` and `callout` classes), the web fonts with
  their licences, `favicon.svg` and `theme.json`; `showcase DIR` writes Markdown pages that show a
  theme's colours, contrast pairs, typography, callouts and the list of themes.
- The DesignForge documentation site (`site.toml`, `docs/using.md`, `pages` workflow), published at
  <https://cesarcastrocuba.github.io/designforge/>.

## [0.1.0] - 2026-12-11

### Added

- The `handbook` theme, imported from HandbookForge with its Git history (`CF-DEC-005`):
  `design.py` (tokens, validation, CSS, SCSS, Typst and DOCX values), the token schema, the
  Inter and JetBrains Mono fonts with their licences, the reading and portal stylesheets, the
  shared scripts, the favicon, the DOCX reference and the Typst style.
- Selectable themes (`DF-DEC-001`): `designforge.themes` (`list_themes`, `load_theme`,
  `theme_dir`, `use_theme`); every generator reads the active theme, `handbook` by default.
- Repository baseline: CoreForge `hygiene` and `code` callers (v0.6.0, blocking), `ci`
  (`make check`, `make full` with a wheel content check), Dependabot, security policy, and the
  `release` workflow (CoreForge `reusable-release.yml`).
