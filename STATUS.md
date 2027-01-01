# Status

| Item | State |
| --- | --- |
| Repository | Public, created by the Owner on 2026-12-11 (`CF-DEC-005` in CoreForge) |
| Themes | `handbook` (default), imported from HandbookForge with history; selectable themes per `DF-DEC-001` |
| Release | `0.23.2` (scaled figures of Typst books centred inside their figure), after `0.23.1` (scaled figures of Typst books centred again), after `0.23.0` (a drawing with two tabs, Diagram and YAML, and table thumbnails that open the viewer, `DF-DEC-017`), after `0.22.0` (the roadmap progress bar and a figure variant class, so the Forge Platform site uses the shared Project parts, `DF-DEC-017`), after `0.21.0` (a drawing with its source in tabs, full screen and a gallery viewer, and the parts of the Project pages, `DF-DEC-017`), after `0.20.0` (viewer icons for a page's own control bar, `viewer.icon`, and file-type icons for CSV, SVG, Markdown and text downloads), after `0.19.0` (spaced repetition of cards and a review of the missed questions, `DF-DEC-016`), after `0.18.0` (viewer progress in the browser and the guided tour mode, `DF-DEC-015`), after `0.17.0` (podcast cover), after `0.16.2` (full-width home cards, plain code in the dark scheme), after `0.16.1` (the left drawer and the phone bar up to 991.98 px wide, `DF-DEC-013`), after `0.16.0` (the common template of the forge sites, `designforge.quartosite`, `DF-DEC-014`; the phone drawer scrolls), after `0.15.0` (the phone menu opens on the left on every site, the Forges order, no sideways scroll, `DF-DEC-013`), after `0.14.0` (posters in five models, `DF-DEC-012`; viewer section preview, `DF-DEC-011`), after `0.13.2` (the book phone menu opens on the right too), after `0.13.1` (the portal drawer lists the Forges menu), after `0.13.0` (the portal phone menu opens on the right, `DF-DEC-010`), after `0.12.1` (a series row spans the library grid), after `0.12.0` (the Forges menu and footer family line, series rows, `DF-DEC-009`), after `0.11.0` (the viewer keeps slides, cards and quiz; mode `pages` removed, `DF-DEC-008`), after `0.10.0` (the document viewer: slides, cards, quiz and pages, `DF-DEC-007`), after `0.9.3` (site cards rise into place, never invisible), after `0.9.2` (one motion layer for every site, `DF-DEC-006`), after `0.9.1` (accessibility of the shared components), after `0.9.0` (shared site components, scripts and hero, `DF-DEC-005`), after `0.8.0` (`designforge.social.typst_card`), after `0.7.0` (`designforge.quarto`, the Quarto theme staging), after `0.6.0` (Word fonts, DOCX reference generator, social card), after `0.5.0` (CoreForge without a pinned commit, `DF-DEC-004`; Forge Platform header link), after `0.4.3` and `0.4.2` (Python 3.14, CoreForge 0.12), `0.4.1` (footer size from the metrics), `0.4.0` (`96c5415`, common header and footer, `DF-DEC-003`), `0.3.0` (`0074b6a`, site chrome), `0.2.0` (`b219744`, site themes and the documentation site) and `0.1.0` (`540e8ef`) |
| Documentation site | `pages` workflow: the common Quarto template of the forge sites (`DF-DEC-014`; `docsite/` with CoreForge `v0.25.1` and this checkout), 48 pages whose Look section is drawn by the release being built, rebuilt every six hours, deployed from `main` to <https://cesarcastrocuba.github.io/designforge/> |
| Site chrome | `designforge.sitechrome`, moved from HandbookForge with history (`DF-DEC-002`); HandbookForge and DocForge switch to it from `0.3.0` |
| Common header and footer | `DF-DEC-003`: docs sites draw the Quarto navbar with icons; one footer band for Quarto and docs sites; from `0.4.0` |
| Posters | `designforge.poster` (`DF-DEC-012`): road, cycle, compare, timeline and levels; HandbookForge and DocForge build the manifests |
| Document viewer | `designforge.viewer` (`DF-DEC-007`): modes slides, cards and quiz, unreleased; DocForge writes the first manifests (deck viewer) |
| Callers | HandbookForge (books and portal: theme, `designforge.quarto`, site chrome, Word fonts, social cards; pinned at `v0.8.0` from HandbookForge `0.34.0`), DocForge (web theme through `designforge.quarto`, site chrome, Word fonts, the handbook look layered over every document; `v0.8.0` from DocForge `0.8.0`), CoreForge, DiagramForge and Forge Platform (documentation-site theme) |

## Next actions

1. Done in `0.3.0`: HandbookForge and DocForge use `designforge.sitechrome`; DocForge no longer
   installs HandbookForge.
2. Closed (2026-12-12, wave 2 of the extraction plan): DocForge's key palette has one copy, in
   DiagramForge's `tokens/builtin.json`, and DocForge layers this repository's `handbook` tokens
   over every document; no diagram palette moves into the theme tokens.
3. Done in `0.6.0`: the generators of DesignForge assets (DOCX reference, WOFF2 subsets, social
   card) and the Word font embedding live here; HandbookForge and DocForge delete their copies.
4. Done in `0.7.0` and `0.8.0`: one Quarto theme staging (`designforge.quarto`) for books, portal,
   the DocForge site and case sites, and one social card drawing in Typst.
5. Token validation findings move to CoreForge's `Problem` (the contrast maths already comes from
   CoreForge `0.7.0`).
6. Later: more look templates (covers, PPTX references) and a second theme when a product needs it.
