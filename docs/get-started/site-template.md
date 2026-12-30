# The site template

The forge sites share one three-column Quarto template (`DF-DEC-014`): the sections in the top bar,
the section's pages in the left sidebar, the page in the middle and "On this page" on the right. On
a phone the sidebar and the top bar fold into one drawer that opens on the left (`DF-DEC-013`).

## Who does what

| Part | Owner |
| --- | --- |
| The look: stylesheets, fonts, scripts, page parts and the chrome after the render | DesignForge, `designforge.quartosite` |
| The structure: sections, menus, sidebar, Project pages and the whole `_quarto.yml` | CoreForge, `coreforge.quartosite` and `coreforge.projectsite` |
| The shared parts of a site builder: link rewriting, Commands page, redirects, link check | CoreForge, `coreforge.sitebuild` |
| The pages | Each forge |

DocForge was the pilot; DiagramForge, CoreForge and this site follow it.

## The theme

`quartosite.write_theme(root, layer=..., layer_name=..., images=[...])` stages the template's
stylesheets (`design-tokens.css`, `handbook.css`, `reading.css`, `portal.css`, `components.css`,
`quartosite.css`), the fonts, the site's own layer and its images. `theme_format(root,
layer_name=...)` returns the `format.html` keys that load them in that order, with the reading
scripts (table scrollers, search palette, theme and page transitions, reading navigation).

## The page parts

| Part | Function | Where |
| --- | --- | --- |
| Library card and shelf | `shelf_card`, `shelf` | lists of books, packs, pages |
| Home hero with covers | `site_hero`, `Cover`, `hero_covers` | a home |
| Doors | `doors`, `Door` | a home's main paths |
| Feature cards | `feature_cards` | a home's band |
| Drawing with its source | `figure_block` | a diagram and its YAML in tabs, *Copy*, full screen (`DF-DEC-017`) |
| Gallery | `gallery_card`, `gallery`, `viewer_thumb` | drawings (and table thumbnails) that open large beside their source |
| Front matter | `front_matter` | any generated page |
| Metadata line | `page_meta` | under a docs page's title: updated date, reading time, *Copy page*, *View as Markdown* |
| Edit links | `page_tools` | at the end: *Edit this page*, *View source*, *Report an issue* |

[Cards and shelves](../look/cards-and-shelves.qmd) draws each one.

## The chrome

After `quarto render`, `apply_chrome(site)` rewrites every page: the book chrome where there is a
sidebar, the portal chrome on a home, and the phone drawer, which repeats the top bar in its order
with a menu's headings as sub-groups. `marks`, `hero` and `finish` let a site recolour its sidebar,
turn a page's title into a hero and add its last touch. [Site chrome](../look/site-chrome.qmd)
describes what a reader sees.
