"""Embed the theme's document fonts in a Word file, so it shows them without them installed.

A Word package names its fonts in ``word/fontTable.xml``. :func:`name_fonts` adds each document
family with a fallback chain (``w:altName``: Segoe UI, Calibri, Arial for text; Consolas, Courier
New for code). :func:`embed_fonts` carries every bundled face of each named family as an
obfuscated TrueType part (ISO/IEC 29500-1, 17.8.1) and turns on ``w:embedTrueTypeFonts``. The fonts
are SIL OFL 1.1 with an installable embedding flag (OS/2 ``fsType`` 0) and are embedded unmodified;
their licences are listed in ``NOTICE.md``.

Only the standard library is used. The XML is rewritten with ``xml.etree``, keeping the prefixes
and every namespace declaration of the original root, so attributes such as ``mc:Ignorable`` keep
naming declared prefixes. HandbookForge (Pandoc's Word output) and DocForge (python-docx) both call
this module; each keeps its own font-key ``salt`` so its earlier output does not change.
"""

from __future__ import annotations

import hashlib
import io
import re
import uuid
import zipfile
from collections.abc import Iterable, MutableMapping
from xml.etree import ElementTree as ET

from .assets import asset_dir

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE_RELATIONSHIPS = "http://schemas.openxmlformats.org/package/2006/relationships"
W = "{" + W_NS + "}"
R = "{" + R_NS + "}"
FONT_RELATIONSHIP = R_NS + "/font"
OBFUSCATED_FONT = "application/vnd.openxmlformats-officedocument.obfuscatedFont"
FONT_TABLE_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.fontTable+xml"

# The bundled faces of each family, below ``assets/fonts``, in CT_Font embed order.
FONT_FILES: dict[str, tuple[tuple[str, str], ...]] = {
    "Inter": (
        ("embedRegular", "inter/Inter-Regular.ttf"),
        ("embedBold", "inter/Inter-Bold.ttf"),
        ("embedItalic", "inter/Inter-Italic.ttf"),
        ("embedBoldItalic", "inter/Inter-BoldItalic.ttf"),
    ),
    "JetBrains Mono": (
        ("embedRegular", "jetbrains-mono/JetBrainsMono-Regular.ttf"),
        ("embedBold", "jetbrains-mono/JetBrainsMono-Bold.ttf"),
        ("embedItalic", "jetbrains-mono/JetBrainsMono-Italic.ttf"),
    ),
}
FALLBACKS: dict[str, tuple[str, ...]] = {
    "Inter": ("Segoe UI", "Calibri", "Arial"),
    "JetBrains Mono": ("Consolas", "Courier New"),
}
EMBED_TAGS = ("embedRegular", "embedBold", "embedItalic", "embedBoldItalic")
# CT_Settings children that come before embedTrueTypeFonts, in schema order (ISO/IEC 29500-1).
SETTINGS_BEFORE_EMBED = (
    "writeProtection",
    "view",
    "zoom",
    "removePersonalInformation",
    "removeDateAndTime",
    "doNotDisplayPageBoundaries",
    "displayBackgroundShape",
    "printPostScriptOverText",
    "printFractionalCharacterWidth",
    "printFormsData",
)
_BASE_PREFIXES = {"w": W_NS, "r": R_NS}
_DECLARATION = re.compile(r'\sxmlns(?::([A-Za-z_][\w.-]*))?="([^"]*)"')


def _root_declarations(data: bytes) -> list[tuple[str, str]]:
    """The ``xmlns`` declarations of the document's root element, as (prefix, uri)."""

    text = data.decode("utf-8")
    start = re.search(r"<(?![?!])[^>]*>", text)
    return [(prefix or "", uri) for prefix, uri in _DECLARATION.findall(start.group(0))] if start else []


def register_namespaces() -> None:
    """Make ``xml.etree`` write the WordprocessingML prefixes ``w`` and ``r``."""

    _register(())


def _register(declarations: Iterable[tuple[str, str]]) -> None:
    for prefix, uri in {**_BASE_PREFIXES, **dict(declarations)}.items():
        if prefix and not prefix.startswith("ns") and prefix != "xml":
            ET.register_namespace(prefix, uri)


def _serialize(root: ET.Element, declarations: list[tuple[str, str]]) -> bytes:
    """Write ``root`` back, re-adding root declarations ``xml.etree`` dropped as unused."""

    data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    if not declarations:
        return data
    text = data.decode("utf-8")
    start = re.search(r"<(?![?!])[^>]*?(/?)>", text)
    if start is None:  # pragma: no cover - tostring always writes a start tag
        return data
    present = {prefix or "" for prefix, _ in _DECLARATION.findall(start.group(0))}
    missing = "".join(
        f' xmlns:{prefix}="{uri}"' if prefix else f' xmlns="{uri}"'
        for prefix, uri in declarations
        if prefix not in present
    )
    if not missing:
        return data
    cut = start.end() - len(start.group(1)) - 1
    return (text[:cut] + missing + text[cut:]).encode("utf-8")


def _parse(data: bytes) -> tuple[ET.Element, list[tuple[str, str]]]:
    declarations = _root_declarations(data)
    _register(declarations)
    return ET.fromstring(data), declarations


def _font_node(table: ET.Element, name: str) -> ET.Element:
    node = next((child for child in table.findall(W + "font") if child.get(W + "name") == name), None)
    return node if node is not None else ET.SubElement(table, W + "font", {W + "name": name})


def name_fonts(table: bytes | None, families: Iterable[str]) -> bytes:
    """``word/fontTable.xml`` naming each family with its fallback chain (created when absent).

    Each name in a chain gets an ``w:altName`` pointing to the next; a family without fallbacks is
    named alone.
    """

    if table:
        root, declarations = _parse(table)
    else:
        _register(())
        root, declarations = ET.Element(W + "fonts"), []
    for family in dict.fromkeys(families):
        chain = (family, *FALLBACKS.get(family, ()))
        for index, name in enumerate(chain):
            node = _font_node(root, name)
            if index + 1 < len(chain):
                alternate = node.find(W + "altName")
                if alternate is None:
                    alternate = ET.Element(W + "altName")
                    node.insert(0, alternate)
                alternate.set(W + "val", chain[index + 1])
    return _serialize(root, declarations)


def font_key(data: bytes, salt: str = "designforge") -> str:
    """A GUID derived from the font bytes and ``salt``: the same font always gets the same key."""

    digest = hashlib.sha256(data).hexdigest()
    return "{" + str(uuid.uuid5(uuid.NAMESPACE_URL, f"{salt}:font:{digest}")).upper() + "}"


def obfuscate(data: bytes, key: str) -> bytes:
    """XOR the first 32 bytes with the GUID bytes in reverse order (ISO/IEC 29500-1, 17.8.1)."""

    guid = bytes.fromhex(key.strip("{}").replace("-", ""))[::-1]
    head = bytes(byte ^ guid[index % 16] for index, byte in enumerate(data[:32]))
    return head + data[32:]


def _content_types(types: bytes, count: int) -> bytes:
    text = types.decode("utf-8")
    text = re.sub(r'<Default Extension="odttf"[^>]*/>', "", text)
    if count:
        default = f'<Default Extension="odttf" ContentType="{OBFUSCATED_FONT}"/>'
        text = re.sub(r"(<Types\b[^>]*>)", lambda match: match.group(1) + default, text, count=1)
        if "/word/fontTable.xml" not in text:
            text = text.replace(
                "</Types>", f'<Override PartName="/word/fontTable.xml" ContentType="{FONT_TABLE_TYPE}"/></Types>'
            )
    return text.encode("utf-8")


def _settings(settings: bytes, embed: bool) -> bytes:
    root, declarations = _parse(settings)
    for existing in root.findall(W + "embedTrueTypeFonts"):
        root.remove(existing)
    if embed:
        before = {W + name for name in SETTINGS_BEFORE_EMBED}
        position = 0
        for index, child in enumerate(root):
            if child.tag in before:
                position = index + 1
        root.insert(position, ET.Element(W + "embedTrueTypeFonts"))
    return _serialize(root, declarations)


def embed_fonts(
    members: MutableMapping[str, bytes], *, families: Iterable[str] | None = None, salt: str = "designforge"
) -> int:
    """Embed the bundled faces of the families the font table names; return the part count.

    ``members`` maps the package's part names to their bytes and is changed in place: the font
    table, its relationships, the content types and ``embedTrueTypeFonts`` in the settings are
    rewritten, and any earlier embedded font part is replaced. ``families`` names them first
    (:func:`name_fonts`) and limits the embedding to them; without it every named family with
    bundled faces is embedded. A package without content types or (without ``families``) without
    a font table is left alone.
    """

    if "[Content_Types].xml" not in members:
        return 0
    wanted = None if families is None else list(dict.fromkeys(families))
    if wanted is not None:
        members["word/fontTable.xml"] = name_fonts(members.get("word/fontTable.xml"), wanted)
    if "word/fontTable.xml" not in members:
        return 0
    table, declarations = _parse(members["word/fontTable.xml"])
    package = asset_dir("fonts")
    for name in [name for name in members if name.startswith("word/fonts/")]:
        del members[name]
    relationships = []
    count = 0
    for node in table.findall(W + "font"):
        family = node.get(W + "name", "")
        if wanted is not None and family not in wanted:
            continue
        faces = FONT_FILES.get(family, ())
        if faces:
            for tag in EMBED_TAGS:
                for existing in node.findall(W + tag):
                    node.remove(existing)
        for tag, relative in faces:
            count += 1
            data = package.joinpath(*relative.split("/")).read_bytes()
            key = font_key(data, salt)
            part = f"fonts/font{count}.odttf"
            members["word/" + part] = obfuscate(data, key)
            identifier = f"rIdFont{count}"
            relationships.append(f'<Relationship Id="{identifier}" Type="{FONT_RELATIONSHIP}" Target="{part}"/>')
            ET.SubElement(node, W + tag, {R + "id": identifier, W + "fontKey": key})
    members["word/fontTable.xml"] = _serialize(table, declarations)
    if count:
        members["word/_rels/fontTable.xml.rels"] = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<Relationships xmlns="{PACKAGE_RELATIONSHIPS}">' + "".join(relationships) + "</Relationships>"
        ).encode("utf-8")
    else:
        members.pop("word/_rels/fontTable.xml.rels", None)
    members["[Content_Types].xml"] = _content_types(members["[Content_Types].xml"], count)
    if "word/settings.xml" in members:
        members["word/settings.xml"] = _settings(members["word/settings.xml"], bool(count))
    return count


def embed_fonts_in_docx(data: bytes, families: Iterable[str], *, salt: str = "designforge") -> bytes:
    """A copy of the Word file ``data`` with ``families`` named and their bundled faces embedded.

    Parts keep their order and their ZIP entry times; new parts take the time of the first entry.
    """

    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        infos = archive.infolist()
        members = {info.filename: archive.read(info.filename) for info in infos}
    if embed_fonts(members, families=families, salt=salt) == 0:
        return data
    stamp = infos[0].date_time if infos else (1980, 1, 1, 0, 0, 0)
    known = {info.filename: info for info in infos}
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in members.items():
            info = known.get(name) or zipfile.ZipInfo(name, stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, content)
    return buffer.getvalue()
