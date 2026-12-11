# Decisions

Owner decisions for DesignForge, numbered `DF-DEC-NNN`. The repository itself comes from CoreForge
`CF-DEC-005` (Owner, 2026-12-11): generic site utilities in CoreForge, the visual theme here.

| ID | Status | Decision | Rationale |
| --- | --- | --- | --- |
| DF-DEC-001 | Approved | Owner decision 2026-12-11: DesignForge holds the look of the forges (themes, tokens, fonts, stylesheets, scripts and look templates such as layouts, covers and DOCX/Typst/PPTX references) and supports several selectable themes from the start. A theme is a folder with `theme.json` and `tokens.json`; the active theme is chosen per call (`use_theme`) and defaults to `handbook`. Content templates (book template, document types) stay in each forge. The `handbook` theme moves from HandbookForge with its Git history. | One look, reused by HandbookForge, DocForge and MediaForge, without DocForge installing HandbookForge to get it; a future template system needs themes to choose from. |
| DF-DEC-002 | Approved | Owner decision 2026-12-11 (card "Moverlo a DesignForge"): the Handbook site chrome moves from HandbookForge to DesignForge as `designforge.sitechrome`, imported with its history: the build-time header, sidebar and phone bars (`apply_book_site`, `apply_portal_chrome`, `site_links`, offline search runtime), the stroke icons (`icon`), the table scroll wrappers (`mark_table_scrollers`), the navbar repository link (`source_item`) and the portal `metadata.html`. HandbookForge and DocForge import it from here and delete their copies; DocForge then no longer installs HandbookForge. | The chrome is look, not book logic: DocForge installed the whole books tool only to draw the same header and bars. Star counts (fetching, threshold) stay in HandbookForge; `source_item` shows the count its caller passes. |
| DF-DEC-003 | Approved | Owner request 2026-12-11 ("the header and footer differ between the sites"), approved on the card of 15:27Z with release `0.4.0`: every forge site gets one header and one footer from DesignForge. The docs-site layout (`site/docsite.css`) draws the Quarto navbar of the Handbook sites with the same metrics (`BOOK_METRICS`: height, width, brand and link sizes, spacing, collapse breakpoint) and the same Bootstrap Icons, shipped as inline SVG in the site theme (`sitechrome.nav_icon`, `theme.json` `icons`). The common footer is a full-width band in the navbar's surface tone with a top rule, text centred on the navbar width and a bold lead line; `handbook.css` gives it to every Quarto site (books, portal, HandbookForge site) and `docsite.css` to the docs sites. | The CoreForge and DesignForge sites looked like a different product: left-aligned links without icons, a boxed Source button, and a footer unlike the books'. A footer in the navbar's tone closes the page the way the header opens it. Changes the footer of every published book and portal. |

## Recording a decision

1. Add the proposal in a pull request with context, alternatives and consequences.
2. Keep the status **Proposed** until the Owner confirms it.
3. Do not rewrite an approved decision; supersede it with a new row that references the old ID.
