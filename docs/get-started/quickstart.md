# Quickstart

Give a Quarto site the common look of the forges in five steps. The site keeps its pages; the
look comes from a pinned DesignForge release and the `_quarto.yml` from CoreForge.

## 1. Pin both forges

In the site's requirements, pin a released DesignForge commit and the CoreForge it needs (see
[Install](install.md)):

```text
designforge @ git+https://github.com/cesarcastrocuba/designforge@<40-hex commit> # vX.Y.Z
coreforge[site] @ git+https://github.com/cesarcastrocuba/coreforge@<40-hex commit> # vX.Y.Z
```

## 2. Stage the theme

```python
from pathlib import Path
from designforge import quartosite
from designforge.design import favicon_svg

out = Path("_docsite")
quartosite.write_theme(out / "_theme", layer="/* the site's own rules */\n", layer_name="site.css")
(out / "_theme" / "favicon.svg").write_text(favicon_svg(), encoding="utf-8")
html = quartosite.theme_format("_theme", layer_name="site.css")
```

`html` holds the `format.html` keys of `_quarto.yml`: the stylesheets in the template's order, the
fonts and the reading scripts.

## 3. Write the configuration

CoreForge writes the whole `_quarto.yml` from the site's sections, so the top bar, the sidebar and
the phone drawer list the same pages in the same order:

```python
from coreforge import quartosite as qs

site = qs.Site(title="My forge", url="https://example.org/my-forge/", favicon="_theme/favicon.svg")
sections = [qs.Section("Get started", "rocket-takeoff", (qs.Group("", (qs.Link("index.md", "Overview", "signpost"),)),))]
(out / "_quarto.yml").write_text(qs.to_yaml(qs.quarto_config(site, sections, html=html)), encoding="utf-8")
```

## 4. Use the page parts

A home page uses `site_hero`, `doors` and `feature_cards`; a list of books, packs or pages uses
`shelf_card` and `shelf`; a docs page puts `page_meta` under its title and `page_tools` at its end.
[Cards and shelves](../look/cards-and-shelves.qmd) shows each one drawn with this theme.

## 5. Render and add the chrome

```bash
quarto render _docsite
python -c "from designforge import quartosite; print(quartosite.apply_chrome('_docsite/_site'))"
```

`apply_chrome` writes the book chrome on pages with a sidebar, the portal chrome on a home and the
phone drawer on the left. A site usually runs it as Quarto's post-render step, as
[Build a docs site on the common template](../guides/build-a-docs-site-on-the-common-template.qmd)
shows.
