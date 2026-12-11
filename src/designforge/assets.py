"""The packaged files every theme shares: fonts, stylesheets, scripts, DOCX and Typst references.

They live under ``src/designforge/assets/`` and are read through ``importlib.resources``, so an
installed wheel works the same as a checkout.
"""

from __future__ import annotations

from importlib.resources import files
from importlib.resources.abc import Traversable


def asset_dir(relative: str = "") -> Traversable:
    """The packaged ``assets/<relative>`` folder."""

    folder = files("designforge").joinpath("assets")
    for part in filter(None, relative.split("/")):
        folder = folder.joinpath(part)
    return folder


def asset_text(relative: str) -> str:
    """The text of the packaged ``assets/<relative>`` file."""

    return asset_dir(relative).read_text(encoding="utf-8")


def asset_bytes(relative: str) -> bytes:
    """The bytes of the packaged ``assets/<relative>`` file (fonts, ``docx/reference.docx``)."""

    return asset_dir(relative).read_bytes()
