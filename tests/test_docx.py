"""designforge.docx names the document fonts and embeds the bundled faces in a Word package."""

from __future__ import annotations

import io
import zipfile
from xml.etree import ElementTree as ET

from designforge.assets import asset_bytes
from designforge.docx import (
    FONT_FILES,
    W_NS,
    R,
    W,
    embed_fonts,
    embed_fonts_in_docx,
    font_key,
    name_fonts,
    obfuscate,
)

CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
W14_NS = "http://schemas.microsoft.com/office/word/2010/wordml"


def package(table: bytes | None = None) -> dict[str, bytes]:
    members = {
        "[Content_Types].xml": (
            f'<?xml version="1.0" encoding="UTF-8"?><Types xmlns="{CT_NS}">'
            '<Default Extension="xml" ContentType="application/xml"/></Types>'
        ).encode(),
        "word/settings.xml": (
            f'<w:settings xmlns:w="{W_NS}"><w:zoom w:percent="100"/><w:defaultTabStop w:val="720"/></w:settings>'
        ).encode(),
    }
    if table is not None:
        members["word/fontTable.xml"] = table
    return members


def test_name_fonts_chains_fallbacks():
    table = ET.fromstring(name_fonts(None, ["Inter", "Inter", "JetBrains Mono"]))
    alternates = {node.get(W + "name"): node.find(W + "altName") for node in table.findall(W + "font")}
    assert alternates["Inter"].get(W + "val") == "Segoe UI"
    assert alternates["Calibri"].get(W + "val") == "Arial"
    assert alternates["Arial"] is None
    assert alternates["JetBrains Mono"].get(W + "val") == "Consolas"
    assert len(table.findall(W + "font")) == 7


def test_every_bundled_face_is_embedded_and_deobfuscates():
    members = package(name_fonts(None, ["Inter", "JetBrains Mono"]))
    count = embed_fonts(members, salt="test")
    assert count == sum(len(faces) for faces in FONT_FILES.values())
    table = ET.fromstring(members["word/fontTable.xml"])
    inter = next(node for node in table if node.get(W + "name") == "Inter")
    regular = inter.find(W + "embedRegular")
    key = regular.get(W + "fontKey")
    original = asset_bytes("fonts/inter/Inter-Regular.ttf")
    assert key == font_key(original, "test")
    assert obfuscate(members["word/fonts/font1.odttf"], key) == original
    assert regular.get(R + "id") == "rIdFont1"
    assert b'Extension="odttf"' in members["[Content_Types].xml"]
    assert b"/word/fontTable.xml" in members["[Content_Types].xml"]
    settings = ET.fromstring(members["word/settings.xml"])
    assert [child.tag.removeprefix(W) for child in settings] == ["zoom", "embedTrueTypeFonts", "defaultTabStop"]


def test_embedding_again_replaces_earlier_parts():
    members = package(name_fonts(None, ["Inter"]))
    first = embed_fonts(members)
    snapshot = dict(members)
    assert embed_fonts(members) == first
    assert members == snapshot


def test_families_limit_the_embedding():
    members = package(name_fonts(None, ["Inter", "JetBrains Mono"]))
    assert embed_fonts(members, families=["JetBrains Mono"]) == 3
    assert "word/fonts/font4.odttf" not in members


def test_no_font_table_and_no_families_changes_nothing():
    members = package()
    assert embed_fonts(members) == 0
    assert "word/fontTable.xml" not in members


def test_root_declarations_survive_the_rewrite():
    table = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:fonts xmlns:mc="{MC_NS}" '
        f'xmlns:w="{W_NS}" xmlns:w14="{W14_NS}" mc:Ignorable="w14"><w:font w:name="Calibri"/></w:fonts>'
    ).encode()
    out = name_fonts(table, ["Inter"])
    start = out.decode().split(">", 2)[1]
    assert f'xmlns:w14="{W14_NS}"' in start and f'xmlns:mc="{MC_NS}"' in start
    assert 'mc:Ignorable="w14"' in start
    ET.fromstring(out)


def test_embed_fonts_in_docx_keeps_entry_times():
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, content in package().items():
            archive.writestr(zipfile.ZipInfo(name, (2020, 1, 2, 3, 4, 6)), content)
    out = embed_fonts_in_docx(buffer.getvalue(), ["Inter"])
    with zipfile.ZipFile(io.BytesIO(out)) as archive:
        assert {info.date_time for info in archive.infolist()} == {(2020, 1, 2, 3, 4, 6)}
        assert "word/fonts/font4.odttf" in archive.namelist()


def test_packaged_reference_matches_its_generator(tmp_path):
    from designforge.reference_docx import write_reference

    output = tmp_path / "reference.docx"
    write_reference(output)
    assert output.read_bytes() == asset_bytes("docx/reference.docx")


def test_reference_normal_text_and_no_update_request():
    with zipfile.ZipFile(io.BytesIO(asset_bytes("docx/reference.docx"))) as archive:
        styles = ET.fromstring(archive.read("word/styles.xml"))
        normal = styles.find(f"{W}style[@{W}styleId='Normal']")
        assert normal.find(f"{W}rPr/{W}sz").get(W + "val") == "21"
        for name in archive.namelist():
            if name.endswith(".xml"):
                root = ET.fromstring(archive.read(name))
                assert not list(root.iter(W + "updateFields"))
                assert not any(
                    node.get(W + "type") in {"band1Horz", "band2Horz"} for node in root.iter(W + "tblStylePr")
                )
