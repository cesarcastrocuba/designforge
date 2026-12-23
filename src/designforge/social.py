"""Draw the 1200 x 630 social cards (Open Graph images) of the forges from the theme's tokens and Inter.

Every forge site shows the same card: the theme's light canvas, a solid accent band at the top, the
site title in Inter Bold, a short accent rule, one to three lines of description and the site's
address in the accent colour. Only the bundled Inter faces and the theme's colour tokens are used,
so the card carries no third-party asset. The cards are committed by the sites that use them; this
module is how they are regenerated after a change of look (it replaces HandbookForge's
``scripts/generate_portal_og_image.py`` and DocForge's ``scripts/generate_social_images.py``).

A podcast's cover (:func:`podcast_cover`) is the square counterpart for podcast apps: 3000 x 3000
pixels, the theme's solid accent behind the kicker, the title in white Inter Bold, a subtitle and a
light band at the foot with the author; it is drawn to be read at the small sizes podcast apps show.

A book's card is richer (series kicker, title, summary, author, edition and licence) and is drawn
by Typst, which Quarto bundles: :func:`typst_card` returns its source, and the book build compiles it
with ``quarto typst compile --ppi 72 --font-path <Inter folder>`` (it replaces the copy in
HandbookForge's ``book_seo.py``, ``CF-DEC-010``). Both cards share the canvas, the accent band and
the type scale of the theme.

Drawing the site card needs Pillow (``pip install "designforge[images]"``)::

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
COVER = 3000  # Apple Podcasts asks for a square of 1400 to 3000 pixels
COVER_MARGIN = 240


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


def _wrap(draw: Any, words: Sequence[str], font: Any, width: int) -> list[str]:
    lines: list[str] = []
    for word in words:
        trial = f"{lines[-1]} {word}" if lines else word
        if lines and draw.textlength(trial, font=font) <= width:
            lines[-1] = trial
        else:
            lines.append(word)
    return lines


def podcast_cover(
    title: str, *, kicker: str = "", subtitle: str = "", author: str = "", theme: str | None = None
) -> Any:
    """A podcast's square cover as a Pillow ``Image`` (``COVER`` pixels a side).

    The title is wrapped on words and set as large as fits in three lines above the foot;
    ``kicker`` (shown in capitals above it), ``subtitle`` and ``author`` are optional.
    """

    from PIL import Image, ImageDraw, ImageFont

    if not title.strip():
        raise ValueError("a podcast cover needs a title")
    colour = {name: value["light"] for name, value in load_tokens(theme=theme)["color"].items()}
    fonts = Path(str(asset_dir("fonts/inter")))
    size, margin, width = COVER, COVER_MARGIN, COVER - 2 * COVER_MARGIN
    band = size - 560  # the light foot with the author
    image = Image.new("RGB", (size, size), colour["accent_solid"])
    draw = ImageDraw.Draw(image)
    y = 330
    if kicker:
        draw.text(
            (margin, y),
            kicker.upper(),
            font=ImageFont.truetype(fonts / "Inter-SemiBold.ttf", 110),
            fill=colour["canvas"],
        )
    y = 640
    for points in range(380, 159, -20):
        title_font = ImageFont.truetype(fonts / "Inter-Bold.ttf", points)
        lines = _wrap(draw, title.split(), title_font, width)
        widest = max(draw.textlength(line, font=title_font) for line in lines)
        gap = int(points * 1.16)
        bottom = y + len(lines) * gap + 120 + 140 + 190  # rule and subtitle under the title
        if len(lines) <= 3 and widest <= width and bottom <= band - 140:
            break
    for line in lines:
        draw.text((margin, y), line, font=title_font, fill=colour["on_solid"])
        y += gap
    y += 120
    draw.rectangle((margin, y, margin + 360, y + 30), fill=colour["canvas"])
    if subtitle:
        draw.text(
            (margin, y + 140),
            subtitle,
            font=ImageFont.truetype(fonts / "Inter-Regular.ttf", 150),
            fill=colour["canvas"],
        )
    draw.rectangle((0, band, size, size), fill=colour["canvas"])
    if author:
        draw.text(
            (margin, size - 360),
            author,
            font=ImageFont.truetype(fonts / "Inter-SemiBold.ttf", 110),
            fill=colour["text"],
        )
    return image


def write_podcast_cover(output: Path, title: str, **options: str | None) -> Path:
    """Draw the cover and save it as a PNG at ``output`` (``options`` as :func:`podcast_cover`)."""

    output = Path(output)
    podcast_cover(title, **options).save(output, format="PNG", optimize=True)  # type: ignore[arg-type]
    return output


def _typst_str(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").replace("\r", " ")
    return f'"{escaped}"'


def typst_card(
    *,
    title: str,
    summary: str,
    footer: Sequence[str] = (),
    kicker: str = "Handbooks Hub",
    theme: str | None = None,
) -> str:
    """Typst source of a book's 1200 x 630 card: kicker, title, summary and a footer line.

    ``summary`` is used as given (trim it first); ``footer`` parts (author, edition, licence) are
    joined with a middle dot, empty parts left out. The title shrinks for long titles.
    """

    colours = load_tokens(theme=theme)["color"]
    title_size = 52 if len(title) <= 44 else (44 if len(title) <= 72 else 36)
    footer_line = " · ".join(part for part in footer if part)
    return "\n".join(
        [
            f'#set page(width: {WIDTH}pt, height: {HEIGHT}pt, margin: 0pt, fill: rgb("{colours["canvas"]["light"]}"))',
            f'#set text(font: "Inter", fill: rgb("{colours["text"]["light"]}"), lang: "en")',
            f'#place(top + left, rect(width: 100%, height: 14pt, fill: rgb("{colours["accent_solid"]["light"]}")))',
            "#pad(x: 84pt, top: 82pt, bottom: 64pt)[",
            "  #block(width: 100%, height: 100%, clip: true)[",
            f'    #text(size: 17pt, weight: "bold", tracking: 1.4pt, fill: rgb("{colours["accent"]["light"]}"))'
            f"[#{_typst_str((kicker or 'Handbooks Hub').upper())}]",
            "    #v(22pt)",
            f'    #text(size: {title_size}pt, weight: "bold", fill: rgb("{colours["heading"]["light"]}"))[#{_typst_str(title)}]',
            "    #v(18pt)",
            f'    #text(size: 23pt, fill: rgb("{colours["muted"]["light"]}"))[#{_typst_str(summary)}]',
            "    #place(bottom + left)[",
            f'      #line(length: 100%, stroke: 1.5pt + rgb("{colours["border"]["light"]}"))',
            "      #v(16pt)",
            f'      #text(size: 19pt, weight: "medium", fill: rgb("{colours["text"]["light"]}"))[#{_typst_str(footer_line)}]',
            "    ]",
            "  ]",
            "]",
            "",
        ]
    )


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
    parser.add_argument(
        "--line", action="append", default=[], help="a description line (one to three)"
    )
    parser.add_argument("--url", default="", help="the site's address, without https://")
    parser.add_argument(
        "--podcast", action="store_true", help="draw a square podcast cover instead of a card"
    )
    parser.add_argument("--kicker", default="", help="podcast cover: the line above the title")
    parser.add_argument("--subtitle", default="", help="podcast cover: the line under the title")
    parser.add_argument("--author", default="", help="podcast cover: the author at the foot")
    parser.add_argument("--theme", default=None, help="theme id (default: the default theme)")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.podcast:
        options = {
            "kicker": args.kicker,
            "subtitle": args.subtitle,
            "author": args.author,
            "theme": args.theme,
        }
        print(write_podcast_cover(args.out, args.title, **options))
        return 0
    if not args.line:
        parser.error("a social card needs --line")
    print(write_social_card(args.out, args.title, args.line, url=args.url, theme=args.theme))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
