# Status

| Item | State |
| --- | --- |
| Repository | Public, created by the Owner on 2026-12-11 (`CF-DEC-005` in CoreForge) |
| Themes | `handbook` (default), imported from HandbookForge with history; selectable themes per `DF-DEC-001` |
| Release | `0.7.0` (`designforge.quarto`, the Quarto theme staging), after `0.6.0` (Word fonts, DOCX reference generator, social card), after `0.5.0` (CoreForge without a pinned commit, `DF-DEC-004`; Forge Platform header link), after `0.4.3` and `0.4.2` (Python 3.14, CoreForge 0.12), `0.4.1` (footer size from the metrics), `0.4.0` (`96c5415`, common header and footer, `DF-DEC-003`), `0.3.0` (`0074b6a`, site chrome), `0.2.0` (`b219744`, site themes and the documentation site) and `0.1.0` (`540e8ef`) |
| Documentation site | `pages` workflow builds it with CoreForge's docs-site generator and the exported site theme; deploys from `main` to <https://cesarcastrocuba.github.io/designforge/> |
| Site chrome | `designforge.sitechrome`, moved from HandbookForge with history (`DF-DEC-002`); HandbookForge and DocForge switch to it from `0.3.0` |
| Common header and footer | `DF-DEC-003`: docs sites draw the Quarto navbar with icons; one footer band for Quarto and docs sites; from `0.4.0` |
| Callers | HandbookForge (`0.2.0`: theme), DocForge (`0.2.0`: theme and fonts, PR 54 in DocForge) |

## Next actions

1. HandbookForge imports
   `designforge.sitechrome` and deletes `site_chrome.py`, its icons, table wrappers and portal
   `metadata.html`; DocForge does the same and stops installing HandbookForge.
2. DocForge moves its diagram palette into the theme tokens.
3. Done in `0.6.0`: the generators of DesignForge assets (DOCX reference, WOFF2 subsets, social
   card) and the Word font embedding live here; HandbookForge and DocForge delete their copies.
4. Token validation findings move to CoreForge's `Problem` (the contrast maths already comes from
   CoreForge `0.7.0`).
5. Later: more look templates (covers, PPTX references) and a second theme when a product needs it.
