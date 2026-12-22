# FAQ

## Why a separate repository for the look?

So that a book, a document, a product site and a video frame share one source. Before DesignForge,
HandbookForge and DocForge each carried a copy of the stylesheets, and the copies drifted
(`DF-DEC-001`). Now each forge pins a DesignForge release and the look changes in one place.

## Can I use my own colours?

Yes: write a theme (a folder with `theme.json` and `tokens.json`) and pass its path wherever a
theme is accepted. A theme shipped in the package is an Owner decision, and its contrast pairs must
pass ([Add a theme](../guides/add-a-theme.qmd)).

## Does DesignForge build sites?

No. It gives the look and the page parts. The structure of a site (`_quarto.yml`, sections, Project
pages) comes from CoreForge, and the content from each forge ([The site template](site-template.md)).

## Why does DesignForge ask for CoreForge without a commit?

Each forge pins CoreForge next to DesignForge. A requirement of `coreforge>=0.12.1` lets the forge's
own pin win, so a CoreForge release does not need a DesignForge release (`DF-DEC-004`).

## Where do the diagrams' colours come from?

From DiagramForge, which takes the caller's tokens through `diagramforge.host`; the books and
documents pass this theme's. In the dark scheme a drawn diagram is inverted with its hues kept, so
its lines and text turn light.

## Which licence applies?

Code, stylesheets, scripts and tokens: MIT. The bundled fonts: SIL Open Font License 1.1. See
[Licences](../project/licences.qmd) and `NOTICE.md`.
