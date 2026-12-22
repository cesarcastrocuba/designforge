# Architecture

DesignForge is a Python package of themes and the generators that turn them into stylesheets,
scripts, page parts and document styles. It has no server and no state: every output is computed
from the active theme and the packaged assets.

## The flow

```text
themes/<id>/tokens.json ──► design (tokens, CSS variables, fonts, Typst, DOCX values)
                                │
         ┌──────────────┬───────┼─────────────┬──────────────┬─────────────┐
         ▼              ▼       ▼             ▼              ▼             ▼
      quarto       sitechrome  sitetheme    social        poster        viewer
   (Quarto theme)  (chrome)   (docs-site   (social      (one-page     (slides,
         │                     theme)       cards)       posters)      cards, quiz)
         ▼
     quartosite (the common template of the forge sites)
```

- `themes` resolves the active theme (a packaged id or a folder) and `design` loads and validates
  its tokens against `schemas/design-tokens.schema.json`.
- `design` turns the tokens into CSS custom properties for each scheme, the font faces, the
  reading and portal layouts, the motion values, the Typst preamble and the DOCX values. The WCAG
  contrast maths comes from CoreForge (`coreforge.contrast`, `DF-DEC-004`).
- `quarto` stages that look for a Quarto book or site; `quartosite` builds the three-column
  template on it (`DF-DEC-014`); `sitechrome` rewrites rendered HTML (top bar icons, phone drawer,
  sidebar, footer, table scrollers).
- `poster` and `viewer` validate a caller's manifest against their schema and draw it with the
  theme's variables; `social` draws a PNG card with Pillow or writes Typst for a book's card;
  `docx` and `reference_docx` handle Word.

## Boundaries

- DesignForge holds the look only. The structure of a site and the generic site checks are
  CoreForge's; content is each forge's (`AGENTS.md`).
- It imports no forge except CoreForge, and only the layers the registry allows
  (`coreforge arch-check` in the code tier).
- Callers pin a released commit; a change to the default theme changes every published look.

## Assets

`src/designforge/assets/` holds what every theme shares: `fonts/` (Inter and JetBrains Mono, TTF
and WOFF2 subsets with their licences), `html/` (reading CSS and scripts, favicon template),
`portal/`, `site/` (components, template and docs-site CSS, `site.js`), `poster/`, `viewer/`,
`typst/`, `docx/` and `icons/`. `scripts/check_wheel.py` (in `make full`) fails when the wheel
misses any of them.
