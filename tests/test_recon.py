"""Phase 1: the facts docs/re/ rests on, checked against the unpacked disc."""
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import tofarc  # noqa: E402

TREE = ROOT / "work/cless/tree"
pytestmark = pytest.mark.skipif(not (TREE / "TOF.BIN").is_file(), reason="disc not unpacked")


@pytest.fixture(scope="module")
def entries():
    return tofarc.top((TREE / "TOF.BIN").read_bytes())


def test_top_table(entries):
    assert len(entries) == 1540


def test_scripts(entries):
    scripts = tofarc.children(entries[5])
    assert len(scripts) == 313
    lines, control = 0, set()
    for _, blob in scripts:
        count, area = struct.unpack_from("<I", blob, 8)[0], struct.unpack_from("<I", blob, 0x14)[0]
        assert area == 0x20 + 8 * count
        for opcode, param in struct.iter_unpack("<II", blob[0x20:area]):
            if opcode == 0x17:
                text = blob[area + param: blob.index(0, area + param)]
                text.decode("cp932")
                control |= {c for c in text if c < 0x20}
                lines += 1
    assert lines == 6864
    assert control == {9, 10}


def test_ui_text_is_reached_as_leaves(entries):
    found = [s for _, blob in tofarc.walk((TREE / "TOF.BIN").read_bytes()) if not tofarc.is_tim(blob)
             for _, s in tofarc.strings(blob)]
    assert "どのデータからプレイしますか？" in found


def test_font_is_in_the_exe():
    exe = (TREE / "SLPS_033.75").read_bytes()
    masks = struct.unpack_from("<12H", exe, 0x800FA4A0 - 0x8000F800)
    assert masks == (0x80, 0x40, 0x20, 0x10, 8, 4, 2, 1, 0x8000, 0x4000, 0x2000, 0x1000)


def test_file_dat_is_blank():
    assert not any((TREE / "FILE.DAT").read_bytes())


def test_notes_exist():
    for name in ("disc", "archive", "text", "graphics", "prior-work"):
        assert (ROOT / f"docs/re/{name}.md").is_file()
