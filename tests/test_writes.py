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
    assert any("overlaps" in p for p in verify.romdiff(original, patched, log + [(at + 1, data[1:], "second")]))
    stray = bytearray(patched)
    stray[0x1000] ^= 1
    assert any("outside writes" in p for p in verify.romdiff(original, bytes(stray), log))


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


def test_edit_to_a_duplicate_leaf_is_caught():
    original = tofarc.TOF.read_bytes()
    leaves = dict(tofarc.walk(original))
    path = "0049/0/2/10"
    assert leaves[path] == leaves["0020/2/10"]
    built = tofarc.repack(original, {path: bytes(len(leaves[path]))}, resize=True)
    assert f"{path}: not the planned bytes" in verify.archive(original, built, {}, [])
