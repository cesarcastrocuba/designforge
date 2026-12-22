# Tokens and themes

Every colour, size and duration that DesignForge draws comes from a theme's tokens. A forge names
roles (`accent`, `muted`, `border`), never values, so changing a theme changes every site and
document at once.

## A theme

A theme is a folder with two files:

- `theme.json`: `id`, `title` and `description`.
- `tokens.json`: the tokens, valid against
  [`design-tokens.schema.json`](../reference/token-schema.qmd).

The packaged themes live in `src/designforge/themes/<id>/`; today there is one, `handbook`, the
look of the Handbook library ([Themes](../look/themes.qmd)). A theme can also be any folder with
those two files, passed by path.

## The tokens

| Group | Holds |
| --- | --- |
| `color` | Colour roles (`canvas`, `surface`, `text`, `muted`, `heading`, `accent`, `accent_solid`, `on_solid`, `border`, `code`, `chrome_rule`), each with a `light`, `dark` and `print` value |
| `type` | The `brand`, `body`, `display` and `code` styles: web and print families, sizes, line height and measure |
| `callout` | The `note`, `tip`, `warning`, `important` and `review` callouts: accent and tint per scheme |
| `space`, `radius` | The spacing unit and section gap; control, card, tag and cover radii |
| `motion` | Durations, easings and distances of transitions, reveals and page changes (`DF-DEC-006`) |
| `contrast` | The colour pairs the theme promises, each with its schemes and minimum ratio |
| `web` | Web-only sizes: fluid headings, cards, buttons, tags and the hero's measure |

## The active theme

Every generator reads the active theme; without a choice it is `handbook`:

```python
from designforge import design
from designforge.themes import list_themes, use_theme

print([t.id for t in list_themes()])
with use_theme("handbook"):              # an id, or a folder with theme.json and tokens.json
    css = design.portal_theme_css()
```

## Checks

`design.validate_tokens()` checks a theme against the schema, that every reference names a real
role, that every contrast pair meets its minimum (4.5:1 for text, WCAG 2.2 AA, with CoreForge's
contrast maths) and that the motion highlight stays readable. The tests run it on every packaged
theme, so a theme that drops below its contrast fails the pull request. The pairs and their ratios
are on [Contrast](../look/contrast.qmd).
