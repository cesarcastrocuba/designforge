# DesignForge

The shared look of the forges: one place for the visual themes that HandbookForge, DocForge and
MediaForge apply to their sites and documents.

A **theme** is a named set of semantic design tokens (colour roles for light, dark and print,
typography, spacing, motion and the contrast pairs they must meet). Every generator here reads the
active theme, so the reading sites, the portal, the Typst/PDF and DOCX editions and, later,
MediaForge's frames cannot drift into separate visual systems. DesignForge is built for several
selectable themes from the start (`DF-DEC-001`); the first one, `handbook`, is the look the
Handbook library uses today.

## What lives here, and what does not

| Here (look) | In CoreForge (no look) | In each forge (content) |
| --- | --- | --- |
| Themes and their tokens, fonts and licences, base CSS, reading and portal layout CSS, shared scripts (theme switch, page transitions, table scrollers), the Quarto theme staging for books and sites (`designforge.quarto`), the Quarto site chrome (`designforge.sitechrome`: header, sidebar, phone bars, icons, table wrappers, repository link), favicon, DOCX reference and its generator (`designforge.reference_docx`), Word font embedding (`designforge.docx`), social cards (`designforge.social`), the document viewer (`designforge.viewer`, `DF-DEC-007`), Typst style; later covers and PPTX references | `llms.txt`, sitemap, robots, head metadata, deployed-site check, WCAG contrast (`CF-DEC-005`), reproducible archives, documentation currency, visual evidence | HandbookForge: book template, profiles, portal pages, filters, editions. DocForge: document types, packs, case sites. MediaForge: video pipeline |

## Using it

```python
from designforge import design
from designforge.themes import list_themes, use_theme

print([t.id for t in list_themes()])       # ['handbook']
css = design.book_theme_css()              # the default theme
with use_theme("handbook"):                # or a folder with theme.json + tokens.json
    docx = design.docx_values()
```

A forge installs DesignForge from Git at a released commit, next to its own pinned CoreForge
(DesignForge asks for `coreforge>=0.12.1` without a commit, `DF-DEC-004`):

```text
designforge @ git+https://github.com/cesarcastrocuba/designforge@<40-hex commit> # vX.Y.Z
coreforge @ git+https://github.com/cesarcastrocuba/coreforge@<40-hex commit> # vX.Y.Z
```

Documentation sites of the forges take their look from DesignForge: the forge sites share one
three-column Quarto template (`designforge.quartosite`, `DF-DEC-014`), with the structure from
CoreForge (`coreforge.quartosite`). See [`docs/using.md`](docs/using.md) and the published site,
<https://cesarcastrocuba.github.io/designforge/>, built on that template, which draws every
theme's colours, contrast pairs and typography, the site chrome, cards, posters, the viewer and
the social card with each release.

## Adding a theme

Create `src/designforge/themes/<id>/` with `theme.json` (`id`, `title`, `description`) and a
`tokens.json` that validates against `src/designforge/schemas/design-tokens.schema.json`. The
tests validate every packaged theme, including its contrast pairs. A theme that bundles a font or
another third-party file needs a rights review and a row in [`NOTICE.md`](NOTICE.md).

## Working here

Read [`AGENTS.md`](AGENTS.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md). Run `make check` before
every pull request; `make full` also builds the wheel and checks it ships every asset. Status lives
in [`STATUS.md`](STATUS.md) and decisions in [`docs/decisions.md`](docs/decisions.md).

## License

Code, styles, scripts and tokens: MIT. Bundled fonts: SIL Open Font License 1.1. See
[`NOTICE.md`](NOTICE.md).
