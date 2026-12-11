# Decisions

Owner decisions for DesignForge, numbered `DF-DEC-NNN`. The repository itself comes from CoreForge
`CF-DEC-005` (Owner, 2026-12-11): generic site utilities in CoreForge, the visual theme here.

| ID | Status | Decision | Rationale |
| --- | --- | --- | --- |
| DF-DEC-001 | Approved | Owner decision 2026-12-11: DesignForge holds the look of the forges (themes, tokens, fonts, stylesheets, scripts and look templates such as layouts, covers and DOCX/Typst/PPTX references) and supports several selectable themes from the start. A theme is a folder with `theme.json` and `tokens.json`; the active theme is chosen per call (`use_theme`) and defaults to `handbook`. Content templates (book template, document types) stay in each forge. The `handbook` theme moves from HandbookForge with its Git history. | One look, reused by HandbookForge, DocForge and MediaForge, without DocForge installing HandbookForge to get it; a future template system needs themes to choose from. |

## Recording a decision

1. Add the proposal in a pull request with context, alternatives and consequences.
2. Keep the status **Proposed** until the Owner confirms it.
3. Do not rewrite an approved decision; supersede it with a new row that references the old ID.
