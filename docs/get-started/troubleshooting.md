# Troubleshooting

## A contrast pair fails

`make check` fails (`test_every_packaged_theme_validates` in `tests/test_themes.py`) and shows the problems `design.validate_tokens` found. Darken the
foreground (light scheme) or lighten it (dark scheme) until it reaches the pair's minimum: 4.5:1
for text, 3:1 for large text and graphics. [Contrast](../look/contrast.qmd) lists every pair of the
packaged themes.

## `No module named 'coreforge'`

DesignForge needs CoreForge, which is not on PyPI. Install it from Git at a released commit next to
DesignForge ([Install](install.md)). When a site builds DesignForge from a checkout under test,
install DesignForge with `--no-deps` so its requirement does not replace the pinned CoreForge.

## The site still shows the old look

The look is in the pinned release, not in a branch. Check the commit in the site's requirements and
in the `stack` block of its `CONTRIBUTING.md`; CoreForge's `stack-sync` opens the update pull
requests after a release. A browser may also keep the old stylesheet in its cache.

## The favicon is black or a blank square

The packaged `favicon.svg` is a template with placeholders. Write the rendered mark with
`designforge.design.favicon_svg()` instead of copying the file.

## The phone menu opens on the right or does not scroll

That is a site on a release before `0.15.0` (the drawer moved left, `DF-DEC-013`) or `0.16.0` (the
drawer scrolls). Pin `0.16.1` or later and rebuild.

## A social card fails with `No module named 'PIL'`

Social cards need Pillow: install `designforge[images]`.
