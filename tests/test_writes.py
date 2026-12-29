"""The build's write check (tools/verify.py) on the EXE patched in memory, and the mistakes it must catch."""
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import build  # noqa: E402
import extract  # noqa: E402
import insert  # noqa: E402
import leftovers  # noqa: E402
import marker  # noqa: E402
import ranking  # noqa: E402
import tofarc  # noqa: E402
import verify  # noqa: E402

BASE = insert.BASE
EXE = ROOT / "work/cless/tree/SLPS_033.75"


@pytest.fixture(scope="module")
def planned(tmp_path_factory):
    original = EXE.read_bytes()
    path, log = tmp_path_factory.mktemp("exe") / "SLPS", []
    path.write_bytes(original)
    patched = bytearray(build.engine(path, log))
    rows = verify.done_rows()
    insert.program(rows, patched, extract.japanese(), log)
    return original, bytes(patched), log, rows


def rewrite(planned, address, data):
    """The plan with one more, recorded or replaced, write: what a build that did this would look like."""
    original, patched, log, rows = planned
    at = address - BASE
    out = bytearray(patched)
    out[at:at + len(data)] = data
    log = [w for w in log if not (w[0] < at + len(data) and at < w[0] + len(w[1]))]
    return original, bytes(out), log + [(at, data, "test")], rows


def row(planned, key):
    return next(r for r in planned[3] if r["id"] == key)


def test_the_plan_is_clean(planned):
    assert verify.exe(*planned) == []


def test_swapped_target(planned):
    two, four = row(planned, "exe:80010480"), row(planned, "exe:8001048C")
    other = planned[1][four["ptr"][0] - BASE:][:4]
    problems = verify.exe(*rewrite(planned, two["ptr"][0], bytes(other)))
    assert any(p.startswith("exe:80010480: a pointer reads") for p in problems), problems


def test_overlapping_and_unrecorded_writes(planned):
    original, patched, log, rows = planned
    at, data, _ = next(w for w in log if w[2] == "pool")
    assert any("overlaps" in p for p in verify.recorded(original, patched, log + [(at + 1, data[1:], "second")]))
    stray = bytearray(patched)
    stray[0x1000] ^= 1
    assert any("outside writes" in p for p in verify.recorded(original, bytes(stray), log))


def test_identical_write_made_twice(planned):
    original, patched, log, rows = planned
    pooled = next(w for w in log if w[2] == "pool")
    assert any("overlaps" in p for p in verify.recorded(original, patched, log + [pooled]))


def test_logged_write_outside_the_ranges(planned):
    """A write the log owns up to is still no good in the header, which nothing declares."""
    assert planned[0][0x400] == 0
    bad = rewrite(planned, BASE + 0x400, b"\x01")
    assert verify.recorded(*bad[:3]) == []
    assert any(p.startswith("range: 0x000400") for p in verify.exe(*bad))


def japanese_in(patched, leaves, rows):
    return {where: text for where, text in leftovers.japanese(patched, leaves, leaves, rows) - leftovers.kept().keys()}


def test_japanese_left_in_the_exe(planned):
    original, patched, log, rows = planned
    exe_rows = [r for r in rows if r["id"].startswith("exe:")]
    assert japanese_in(patched, {}, exe_rows) == {}
    pause = row(planned, "exe:80010480")  # its pointer back on the Japanese
    bad = bytearray(patched)
    site = pause["ptr"][0] - BASE
    bad[pause["offset"]:pause["offset"] + pause["max"]] = original[pause["offset"]:pause["offset"] + pause["max"]]
    bad[site:site + 4] = original[site:site + 4]
    assert "exe:80010480" in japanese_in(bytes(bad), {}, exe_rows)
    # a string no extractor listed, behind a pointer word of its own
    bad = bytearray(patched)
    bad[0x1000:0x1008] = "未訳".encode("cp932") + bytes(4)
    struct.pack_into("<I", bad, 0x1010, BASE + 0x1000)
    assert japanese_in(bytes(bad), {}, exe_rows) == {f"exe:{BASE + 0x1000:08X}": "未訳"}


def test_japanese_among_packed_english(planned):
    """Strings only code or the ranking panel's tables lead to, with Japanese in front of the English left behind."""
    patched, exe_rows = planned[1], [r for r in planned[3] if r["id"].startswith("exe:")]
    assert [len(t) for t in verify.name_tables(patched)] == [len(ranking.names(15)), len(ranking.names(16)), 5]
    age = verify.name_tables(patched)[2][0][1]
    second_row = verify.target(patched, patched, ranking.LOADS[1] + 4) - BASE
    assert ranking.SPACE[0] <= second_row + BASE < ranking.SPACE[1]
    shown = next(r for r in exe_rows if r.get("lo") and not r.get("ptr") and r["max"] >= 28)  # any row loaded by code
    loaded = verify.target(patched, patched, shown["lo"][0]) - BASE
    data_rows = [r for r in marker.rows() if r["id"].startswith("exe:")]
    for at in (age, second_row, loaded):
        bad = bytearray(patched)
        bad[at:at + 4] = "未訳".encode("cp932")
        found = japanese_in(bytes(bad), {}, data_rows)
        assert found.get(f"exe:{at + BASE:08X}", "").startswith("未訳"), (hex(at + BASE), found)
        if at != loaded:
            assert any(p.startswith("ranking") for p in verify.labels(bytes(bad)))


def test_japanese_left_in_scripts_and_ui(planned):
    leaves = dict(tofarc.walk(tofarc.TOF.read_bytes()))
    rows = planned[3]
    story = {"0005/10010": leaves["0005/10010"]}
    assert any(where.startswith("0005/10010+") for where in japanese_in(planned[1], story, rows[:0]))
    menu = next(r for r in rows if r["id"].startswith("0020/0/") and "mirror" in r)
    path = menu["id"].split("@")[0]
    found = japanese_in(planned[1], {path: leaves[path], menu["mirror"]: leaves[menu["mirror"]]}, [menu])
    assert menu["id"] in found and f'{menu["mirror"]}@{menu["id"].split("@")[1]}' in found


@pytest.mark.parametrize("broken", [None, bytes])  # a copy left alone, and one blanked
def test_copy_of_a_redraw_left_behind(broken):
    original = tofarc.TOF.read_bytes()
    leaves = dict(tofarc.walk(original))
    path, copy = "0020/2/10", "0049/0/2/10"
    english = leaves[path][:-2] + bytes(b ^ 1 for b in leaves[path][-2:])
    edits = {path: english} if broken is None else {path: english, copy: broken(len(leaves[copy]))}
    built = tofarc.repack(original, edits, resize=True)
    problems = verify.archive(original, built, edits, [])
    assert f"{copy}#0: a copy of {path} that does not show its redraw" in problems


def test_stale_reader(planned):
    original, patched, log, rows = planned
    table = extract.japanese()
    moved = next(r for r in rows if r["id"].startswith("exe:") and r.get("ptr")
                 and len(insert.encode(r, table.encode(r["jp"]))) > r["max"])
    listed = dict(moved, ptr=moved["ptr"][1:])  # a reference the extractor never listed
    unmoved = bytearray(patched)
    site = moved["ptr"][0] - BASE
    unmoved[site:site + 4] = original[site:site + 4]
    others = [listed if r is moved else r for r in rows]
    log = [w for w in log if w[0] != site]
    problems = verify.stale(original, bytes(unmoved), others, log, table)
    assert any("still reads its old place" in p for p in problems), problems


def test_branch_into_replaced_code(planned):
    original = bytearray(planned[0])
    goal = ranking.SPACE[0] + 8
    struct.pack_into("<I", original, 0x80050000 - BASE, 2 << 26 | (goal & 0x0FFFFFFF) >> 2)
    assert verify.branches(bytes(original)) == [f"80050000 branches into replaced code at {goal:08X}"]


def test_ranking_rows_hold_no_japanese(planned):
    patched = planned[1]
    assert verify.labels(patched) == []
    for slot, size in ((ranking.SLOT_A, 40), (ranking.SLOT_B, 34)):
        assert b"\x91\xe8" not in patched[slot - BASE:slot - BASE + size]  # 題


def test_padding_stays_in_the_box(planned):
    table = extract.japanese()
    rows = {r["id"]: r for r in verify.done_rows()}
    for key in ("0020/0/60/1@0", "0020/0/71/0@0", "0020/0/75/0@0", "0020/0/112/1@0"):
        data = insert.encode(rows[key], table.encode(rows[key]["jp"]))
        assert len(data) == 40, key
        assert insert.overflow(rows[key], data + b"  ")
    assert verify.widths(list(rows.values()), table) == []


def test_label_wider_than_its_button(planned):
    problems = verify.exe(*rewrite(planned, 0x800E5F74, b"\x38\0"))  # the background groups in the original's 56 px
    assert "button list 800E5F70: 60 px of text in a 56 px button" in problems, problems


def test_edit_to_a_duplicate_leaf_is_caught():
    original = tofarc.TOF.read_bytes()
    leaves = dict(tofarc.walk(original))
    path = "0049/0/2/10"
    assert leaves[path] == leaves["0020/2/10"]
    built = tofarc.repack(original, {path: bytes(len(leaves[path]))}, resize=True)
    assert f"{path}: not the planned bytes" in verify.archive(original, built, {}, [])
