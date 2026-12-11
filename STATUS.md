# Status

| Item | State |
| --- | --- |
| Repository | Public, created by the Owner on 2026-12-11 (`CF-DEC-005` in CoreForge) |
| Themes | `handbook` (default), imported from HandbookForge with history; selectable themes per `DF-DEC-001` |
| Release | `0.2.0` (site themes and the documentation site), after `0.1.0` (`540e8ef`) |
| Documentation site | `pages` workflow builds it with CoreForge's docs-site generator and the exported site theme; deploys from `main` to <https://cesarcastrocuba.github.io/designforge/> |
| Site chrome | `designforge.sitechrome`, moved from HandbookForge with history (`DF-DEC-002`); HandbookForge and DocForge switch to it after the next release |
| Callers | HandbookForge (`0.2.0`: theme), DocForge (`0.2.0`: theme and fonts, PR 54 in DocForge) |

## Next actions

1. Release `0.3.0` (contrast from CoreForge, site chrome), then HandbookForge imports
   `designforge.sitechrome` and deletes `site_chrome.py`, its icons, table wrappers and portal
   `metadata.html`; DocForge does the same and stops installing HandbookForge.
2. DocForge moves its diagram palette into the theme tokens.
3. HandbookForge's generators of DesignForge assets (`generate_reference_docx.py`,
   `subset_web_fonts.py`) move here.
4. Token validation findings move to CoreForge's `Problem` (the contrast maths already comes from
   CoreForge `0.7.0`).
5. Later: more look templates (covers, PPTX references) and a second theme when a product needs it.
