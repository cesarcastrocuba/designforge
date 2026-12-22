# What is DesignForge

DesignForge is the shared look of the forges. It holds the themes, the design tokens, the fonts,
the stylesheets, the scripts and the look templates that the sites and documents of the project
use, so a book, a document, a product site and a video frame cannot drift into separate visual
systems (`DF-DEC-001`).

## What it gives

- **Themes and tokens.** A theme is a named set of semantic tokens: colour roles for the light,
  dark and print schemes, typography, spacing, radii, motion and the contrast pairs the colours must
  meet. Every generator reads the active theme ([Tokens and themes](tokens-and-themes.md)).
- **The web look.** The stylesheets and scripts of the reading sites and the portal, the Quarto
  theme staging for books and sites (`designforge.quarto`) and the site chrome
  (`designforge.sitechrome`: header, phone drawer, icons, footer).
- **The common template of the forge sites.** `designforge.quartosite` draws the parts every
  three-column site shares: cards, hero, doors, page metadata, edit links and the chrome written
  after the render ([The site template](site-template.md)).
- **Look templates.** The Word reference document and font embedding, the Typst style, social
  cards, the document viewer and one-page posters ([Look templates](look-templates.md)).

## What it does not hold

| Here (look) | In CoreForge (no look) | In each forge (content) |
| --- | --- | --- |
| Themes, tokens, fonts, stylesheets, scripts, site chrome, the template's page parts, Word and Typst styles, social cards, viewer, posters | `llms.txt`, sitemap, head metadata, the deployed-site check, WCAG contrast maths, the `_quarto.yml` of a template site | HandbookForge: books, profiles, portal pages. DocForge: document types and packs. DiagramForge: diagrams. MediaForge: videos |

## Who uses it

HandbookForge (books and their portal), the hub, DocForge and its case sites, DiagramForge,
CoreForge, MediaForge and the Forge Platform site. Each pins a released DesignForge commit; the
list, read from CoreForge's registry, is on [Sites that use it](../examples/sites.qmd).

## Tech stack

| Part | What it is |
| --- | --- |
| Language | Python (the version is on [Dependencies and versions](../reference/dependencies.qmd)) |
| Dependencies | `jsonschema` (token, poster and viewer schemas) and CoreForge (WCAG contrast, `DF-DEC-004`); Pillow only for social cards (`designforge[images]`) |
| Fonts | Inter and JetBrains Mono, SIL Open Font License 1.1, subset to WOFF2 for the web |
| Web | CSS custom properties from the tokens, Bootstrap icons as inline SVG, small scripts without a framework |
| Sites and books | Quarto, with the theme staged by `designforge.quarto` or `designforge.quartosite` |
| Print | Typst (Quarto's) and Word through Pandoc's reference document |
