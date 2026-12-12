"""Draw a site's 1200 x 630 social card (Open Graph image) from the theme's tokens and Inter.

Every forge site shows the same card: the theme's light canvas, a solid accent band at the top, the
site title in Inter Bold, a short accent rule, one to three lines of description and the site's
address in the accent colour. Only the bundled Inter faces and the theme's colour tokens are used,
so the card carries no third-party asset. The cards are committed by the sites that use them; this
module is how they are regenerated after a change of look (it replaces HandbookForge's
``scripts/generate_portal_og_image.py`` and DocForge's ``scripts/generate_social_images.py``).

Drawing needs Pillow (``pip install "designforge[images]"``)::

    python -m designforge.social --title "Handbook Hub" \\
        --line "Independent technical handbooks" --line "published as verified releases." \\
        --url cesarcastrocuba.github.io/handbooks-hub --out og-image.png
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from .assets import asset_dir
from .design import load_tokens

WIDTH, HEIGHT = 1200, 630
MARGIN = 80


def social_card(title: str, lines: Sequence[str], *, url: str = "", theme: str | None = None) -> Any:
    """The card as a Pillow ``Image``: ``title``, up to three description ``lines`` and ``url``."""

    from PIL import Image, ImageDraw, ImageFont

    if not 1 <= len(lines) <= 3:
        raise ValueError("a social card has one to three description lines")
    colour = load_tokens(theme=theme)["color"]
    fonts = Path(str(asset_dir("fonts/inter")))
    image = Image.new("RGB", (WIDTH, HEIGHT), colour["canvas"]["light"])
    draw = ImageDraw.Draw(image)
    # The accent band and rule use the same solid accent as the site chrome.
    draw.rectangle((0, 0, WIDTH, 14), fill=colour["accent_solid"]["light"])
    title_font = ImageFont.truetype(fonts / "Inter-Bold.ttf", 104)
    body_font = ImageFont.truetype(fonts / "Inter-Regular.ttf", 36)
    small_font = ImageFont.truetype(fonts / "Inter-Regular.ttf", 26)
    draw.text((MARGIN, 150), title, font=title_font, fill=colour["heading"]["light"])
    draw.rectangle((MARGIN, 316, MARGIN + 132, 324), fill=colour["accent_solid"]["light"])
    for index, line in enumerate(lines):
        draw.text((MARGIN, 356 + 52 * index), line, font=body_font, fill=colour["muted"]["light"])
    if url:
        draw.text((MARGIN, 520), url, font=small_font, fill=colour["accent"]["light"])
    return image


def write_social_card(
    output: Path, title: str, lines: Sequence[str], *, url: str = "", theme: str | None = None
) -> Path:
    """Draw the card and save it as an optimised PNG at ``output``."""

    output = Path(output)
    social_card(title, lines, url=url, theme=theme).save(output, format="PNG", optimize=True)
    return output


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m designforge.social", description=__doc__.splitlines()[0])
    parser.add_argument("--title", required=True)
    parser.add_argument("--line", action="append", required=True, help="a description line (one to three)")
    parser.add_argument("--url", default="", help="the site's address, without https://")
    parser.add_argument("--theme", default=None, help="theme id (default: the default theme)")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    print(write_social_card(args.out, args.title, args.line, url=args.url, theme=args.theme))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
