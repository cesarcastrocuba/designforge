# Status

| Item | State |
| --- | --- |
| Repository | Public, created by the Owner on 2026-12-11 (`CF-DEC-005` in CoreForge) |
| Themes | `handbook` (default), imported from HandbookForge with history; selectable themes per `DF-DEC-001` |
| Release | `0.1.0` released on 2026-12-11 (`540e8ef`) |
| Documentation site | `pages` workflow builds it with CoreForge's docs-site generator and the exported site theme; deploys from `main` to <https://cesarcastrocuba.github.io/designforge/> |
| Callers | None yet. HandbookForge and DocForge still use their own copies |

## Next actions

1. Pin `requirements-site.txt` to the CoreForge `0.7.0` release, merge the documentation site and
   release `0.2.0` with `designforge.sitetheme` (Owner approval), so CoreForge's own site can use it.
2. HandbookForge depends on DesignForge and removes its copies (`design.py`, tokens, fonts, styles,
   scripts, DOCX and Typst references), with byte-identical output.
3. DocForge takes its web look and fonts from DesignForge instead of HandbookForge, removes its
   copied fonts and moves its diagram palette into the theme tokens.
4. Token contrast and validation findings move to CoreForge's `contrast` and `Problem` once
   CoreForge `0.7.0` is released.
5. Later: more look templates (covers, PPTX references) and a second theme when a product needs it.
