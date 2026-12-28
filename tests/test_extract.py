"""Phase 4. Check the committed text and physical coverage on the raw original."""
import hashlib
import json
import re
import struct
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import extract  # noqa: E402
import tofarc  # noqa: E402


@pytest.fixture(scope="module")
def original():
    return extract.originals()


@pytest.fixture(scope="module")
def docs(original):
    root = ROOT / "script"
    checked = {}
    for name, fresh in extract.extract(*original):
        rows = json.loads((root / name).read_text(encoding="utf-8"))
        assert [r["id"] for r in rows] == [r["id"] for r in fresh], name
        for source, row in zip(fresh, rows):
            assert isinstance(row["en"], str)
            for key in source.keys() - {"en", "max", "status", "speaker", "box"}:
                assert row[key] == source[key], (row["id"], key)
        checked[name] = rows
    assert len(checked) == 321
    assert {p.relative_to(root).as_posix() for p in root.rglob("*.json")} == checked.keys()
    ids = [r["id"] for rows in checked.values() for r in rows]
    assert len(ids) == len(set(ids)) == 8781
    return checked


@pytest.fixture(scope="module")
def table():
    return extract.japanese()


def check_bytes(table, row, raw):
    jp, used = table.decode(raw, length=len(raw))
    assert used == len(raw) and jp == row["jp"], row["id"]
    assert table.encode(row["jp"]) == raw, row["id"]
    assert not re.search(r"\[[0-9a-fA-F]{2}\]", jp), row["id"]


def test_story_pools_and_calls(original, docs, table):
    scripts = tofarc.idpak(tofarc.top(original[0])[5])
    assert len(scripts) == 313
    totals = Counter()
    for name, blob in scripts:
        rows = docs[f"story/{name}.json"]
        count, area, assets, end = (struct.unpack_from("<I", blob, i)[0] for i in (8, 20, 24, 28))
        assert 32 + 8 * count == area <= end <= end + 4 * assets <= len(blob)
        assert len(blob) % 2048 == 0 and len(blob) - end - 4 * assets < 2048
        # Independently enumerate reference sites, including both HUD calls.
        sites = {}
        choice = False
        for i in range(32, area, 8):
            op, arg = struct.unpack_from("<II", blob, i)
            if op == 0x1A:
                choice = True
            elif op in (0x18, 0x19):
                choice = False
            elif op == 0x17:
                sites[i + 4] = (area + arg, choice)
            elif (op, arg) == (0x12, 28):
                push, rel, argc, n = struct.unpack_from("<4I", blob, i - 16)
                assert (push, argc, n) == (3, 0x11, 3)
                sites[i - 12] = (area + rel, False)
        cursor = area
        for r in rows:
            assert r["offset"] == cursor
            label = r["id"].endswith(":label")
            pointers = r["ptr"] if label else [r["ptr"]]
            assert len(pointers) == (2 if label else 1)
            for site in pointers:
                assert sites.pop(site) == (cursor, r["box"] == "choice")
            stop = blob.index(0, cursor, end)
            check_bytes(table, r, blob[cursor:stop])
            cursor = stop + 1
            totals["label" if label else "line"] += 1
            totals["choice"] += r["box"] == "choice"
        assert not sites and blob[cursor:end] == bytes((-cursor) % 4), name
    assert totals == {"line": 6864, "label": 88, "choice": 263}
    first = docs["story/10010.json"]
    assert [(r["id"], r["actor"]) for r in first[3:5]] == [("10010:2", 3600), ("10010:3", 3700)]


def test_ui_ranges_and_duplicate_members(original, docs, table):
    rows = [r for name, group in docs.items() if name.startswith("ui/") for r in group]
    assert Counter(r["id"][:4] for r in rows) == {
        "0017": 9, "0018": 24, "0020": 324, "0051": 30, "0054": 38, "0056": 205, "1366": 692,
    }
    members = {p: b for p, b in tofarc.walk(original[0])
               if p.startswith(("0017/0/", "0018", "0020/0/", "0020/1/", "0049/0/0/",
                                "0049/0/1/", "1366/0/"))
               or re.fullmatch(r"(0051/0|0054/1|0056/1)/\d+/0/\d+", p)}
    imode = members.pop("0018")
    cursor = 104
    for r in rows:
        path, start = r["id"].split("@")
        start = int(start)
        if path == "0018":
            offset, stop = struct.unpack_from("<II", imode, r["ptr"])
            assert cursor == start == offset < stop <= len(imode)
            assert imode[start:stop].endswith(b"\r\n")
            check_bytes(table, r, imode[start:stop])
            cursor = stop
            continue
        b = members.pop(path)
        if path.startswith("0020/"):
            assert members.pop(r["mirror"]) == b
        assert start == (0 if path.startswith(("0020/", "1366/")) else 4)
        if start:
            assert struct.pack("<HH", *r["xy"]) == b[:start]
        stop = b.index(0, start)
        check_bytes(table, r, b[start:stop])
        if path == "0020/0/117/1":
            # The final member runs into stale messages and gallery records.
            assert stop == 34 and b[34:36] == bytes(2)
            assert hashlib.sha256(b[36:]).hexdigest() == (
                "712eafc03af010b65a96ed38705b87bf1561c601d4d210a832573747981a06fd")
        else:
            assert not any(b[stop:]), path
    assert not members and cursor == 0x61E and not any(imode[cursor:])


def test_exe_pools_and_references(original, docs, table):
    exe = original[1]
    rows = {r["offset"]: r for r in docs["exe.json"]}
    assert len(rows) == 507
    assert {off for off, _ in tofarc.strings(exe)} <= rows.keys()
    base = extract.BASE
    sites = set()
    for start, end, _ in extract.POOLS:
        cursor = start - base
        while cursor < end - base:
            r = rows.pop(cursor)
            stop = exe.index(0, cursor)
            check_bytes(table, r, exe[cursor:stop])
            for ptr in r.get("ptr", []):
                assert struct.unpack_from("<I", exe, ptr - base)[0] == base + cursor
                sites.add(ptr)
            cursor = (stop + 4) & ~3
            assert not any(exe[stop:cursor])
        assert cursor == end - base
    assert len(sites) == 651
    check_bytes(table, rows.pop(0x800FA5E4 - base), exe[0x800FA5E4 - base:0x800FA624 - base])
    assert not rows
    for address, instructions in extract.LO.items():
        for pc in instructions:
            assert struct.unpack_from("<H", exe, pc - base)[0] == address & 0xFFFF
    # Resolve the six initially missing addresses through the actual LUI/addiu pairs.
    for addr, hi in zip((0x800104CC, 0x8003CF50, 0x8003CF94, 0x8003CFC0, 0x800E6528, 0x800E7200),
                        (0x8005860C, 0x80088338, 0x800890E0, 0x80089434, 0x8005AFE4, 0x8006005C)):
        lo, = extract.LO[addr]
        upper, = struct.unpack_from("<I", exe, hi - base)
        lower, = struct.unpack_from("<I", exe, lo - base)
        assert upper >> 26 == 15 and lower >> 26 == 9
        assert (upper >> 16) & 31 == (lower >> 21) & 31
        assert ((upper & 65535) << 16) + struct.unpack_from("<h", exe, lo - base)[0] == addr


def test_unmasked_scans(original, docs):
    # Also catch unterminated runs. TIM pixels produce false matches for ャャャャ.
    kana = rb"(?:\x82[\x9f-\xf1]|\x83[\x40-\x7e\x80-\x96]){4,}"
    names = "クレス ミント アミィ チェスター アーチェ クラース すず リッド ファラ メルディ キール リリス スタン ルーティ リオン ウッドロウ フィリア テイルズ"
    pattern = re.compile(b"|".join([kana] + [re.escape(s.encode("cp932")) for s in names.split()]))
    paths = set()
    for name, rows in docs.items():
        if name.startswith("ui/"):
            for r in rows:
                paths.add(r["id"].split("@")[0])
                if "mirror" in r:
                    paths.add(r["mirror"])
    for path, b in tofarc.walk(original[0]):
        if tofarc.is_tim(b):
            continue
        hit = pattern.search(b)
        if hit and path.startswith("0005/"):
            # The sector tail after the asset list can repeat old lines.
            start, assets, end = struct.unpack_from("<III", b, 20)
            assert hit.start() >= start and not pattern.search(b, end, end + 4 * assets)
        elif hit:
            assert path in paths, (path, hit.start())

    # The only other hits are odd bytes of two identical ascending u16 tables.
    exe = original[1]
    outside = {m.start() + extract.BASE for m in pattern.finditer(exe)
               if not any(a <= m.start() + extract.BASE < b for a, b, _ in extract.POOLS)}
    assert outside == {0x80106ECD, 0x80106EE3, 0x8010750D, 0x80107523}


def test_dump_preserves_translation(tmp_path):
    extract.dump(tmp_path, [("scene.json", [{"en": "Keep this"}])])
    extract.dump(tmp_path, [("scene.json", [{"en": ""}])])
    assert json.loads((tmp_path / "scene.json").read_text(encoding="utf-8")) == [{"en": "Keep this"}]
