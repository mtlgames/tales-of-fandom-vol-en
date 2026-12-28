"""The debug tool's lists and the viewer's string selection, against the unpacked original disc."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOF = ROOT / "work/cless/tree/TOF.BIN"
sys.path.insert(0, str(ROOT / "tools/debug"))


def rows():
    text = (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8")
    return [line.split("\t") for line in text.splitlines() if line and not line.startswith("#")]


def test_scene_list_covers_every_script_once():
    names = [r[0] for r in rows()]
    assert len(names) == len(set(names))
    assert sum(1 for n in names if n[0] == "s" and n[1:].isdigit()) == 313
    assert {"mode_menu", "options", "credits", "gallery_view", "lab_gameover", "lab_ranking"} <= set(names)
    assert all(len(r) == 3 and "=" in r[1] and r[2].isdigit() for r in rows())


@pytest.mark.skipif(not TOF.exists(), reason="needs the unpacked disc")
def test_viewer_selects_script_lines():
    import viewer

    data = TOF.read_bytes()
    (name, raw), = viewer.select(data, ["20040:3"])
    assert name == "20040:3"
    assert raw.decode("cp932") == "はい、ちょっと待ってね。"
    assert len(viewer.select(data, ["10020"])) == 86
