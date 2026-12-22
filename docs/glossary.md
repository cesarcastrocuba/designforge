# Glossary

**Accent.** The theme's main colour role: links, focus and active marks. `accent_solid` is its
version for filled surfaces, with `on_solid` for the text on them.

**Callout.** A boxed note (`note`, `tip`, `warning`, `important`, `review`). In Markdown, a GitHub
alert such as `> [!NOTE]`.

**Chrome.** What every page of a site shares around its content: the top bar, the sidebar, the
phone drawer, the footer. DesignForge writes it after Quarto renders the pages.

**Contrast pair.** Two colour roles the theme promises to keep readable together, with the schemes
and the minimum ratio (WCAG 2.2: 4.5:1 for text).

**Door.** A card on a home page that opens one of the site's main paths, for one kind of reader.

**Look template.** A non-web template of the look: the Word reference document, the Typst style,
the social card, the viewer, the poster.

**Manifest.** The JSON a forge writes to describe a poster or a viewer document; it is checked
against its schema before drawing.

**Phone drawer.** The menu a phone opens with the button on the left of the top bar
(`DF-DEC-013`); it repeats the top bar in its order.

**Role.** The name of a token (`muted`, `border`), as opposed to its value. Forges use roles.

**Scheme.** One of the three sets of colour values: `light` and `dark` on the web, `print` for PDF
and Word.

**Shelf card.** The Library card: a small cover on the left, chips, a title, one line and links. A
shelf is a grid of them.

**Site theme.** The folder `sitetheme export` writes for CoreForge's older one-column generator;
template sites stage their theme with `quartosite.write_theme` instead.

**Theme.** A named set of tokens (`theme.json` and `tokens.json`).

**Token.** One design value of a theme: a colour per scheme, a size, a duration.
