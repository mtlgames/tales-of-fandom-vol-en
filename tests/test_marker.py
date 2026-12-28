"""Checks independent of the PCSX tour."""

import json
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import latin  # noqa: E402
import marker  # noqa: E402
import tofarc  # noqa: E402


def test_every_pair():
    face = latin.font()
    assert len(face) == 95 * 11
    assert max(face) < 32 and not any(face[:11])
    assert len({face[i:i+11] for i in range(0, len(face), 11)}) == 95
    for x in range(95):
        for y in range(95):
            a, b = latin.encode(chr(32+x) + chr(32+y))
            assert 0xA0 <= a <= 0xCF and 0x40 <= b <= 0xFE
            assert (a - 0xA0) * 2 + int(b >= 0xA0) == x
            assert (b - 0x40) % 96 == y
    assert latin.encode("A") == latin.encode("A ")
    assert latin.encode("") == b""
    with pytest.raises(ValueError):
        latin.encode("あ")


def test_marker_coverage():
    rows = list(marker.rows())
    entries = list(marker.markers())
    assert len({tag for _, tag, _, _ in entries}) == len(entries) == 7816
    assert {r["id"] for r, *_ in entries} == {
        r["id"] for r in rows if r["status"] not in ("blank", "data")}
    assert all(r["status"] == "data" for r in rows if r["id"].startswith("0020/1/21/"))
    assert {marker.group(r) for r, *_ in entries} == {
        s.split("\t")[0] for s in (ROOT / "docs/boxes.tsv").read_text(encoding="utf-8").splitlines()
        if not s.startswith("#")}
    table = marker.extract.japanese()
    for r, _, data, _ in entries:
        assert len(data) == len(table.encode(r["jp"]))
        if r["box"] == "imode":
            assert data.endswith(b"\r\n") and max(map(len, data.split(b"\r\n"))) <= 40


def test_relocation():
    source = json.loads((ROOT / "script/story/10010.json").read_text(encoding="utf-8"))
    scripts = dict(tofarc.idpak(tofarc.top(tofarc.TOF.read_bytes())[5]))
    original = scripts["10010"]
    assert marker.pack_story(original, source, {}) == original
    edits = {r["id"]: marker.stress(r, tag, data, lines)[0]
             for r, tag, data, lines in marker.markers() if r["id"].startswith("10010:")}
    result = marker.pack_story(original, source, edits)
    area, count, end = struct.unpack_from("<III", original, 20)
    moved, = struct.unpack_from("<I", result, 28)
    assert 2 <= (moved-area)/(end-area) <= 2.5
    assert original[end:end+4*count] == result[moved:moved+4*count]
    for row in source:
        ptr = row["ptr"]
        for site in ptr if isinstance(ptr, list) else [ptr]:
            offset, = struct.unpack_from("<I", result, site)
            assert result[area+offset:].split(b"\0", 1)[0] == edits.get(row["id"], b"")
    with pytest.raises(ValueError):
        marker.pack_story(original, source, {"10010:2": b"x" * len(original)})
