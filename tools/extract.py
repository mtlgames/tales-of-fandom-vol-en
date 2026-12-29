"""Extract the shared source text directly from a verified original Cless track."""
import argparse
import json
import struct
from collections import defaultdict
from functools import cache
from pathlib import Path

import check_rom
import tofarc
from tbl import Table

ROOT = Path(__file__).resolve().parents[1]
BASE = 0x8000F800
LANG = "en"


def originals():
    # Both originals have the same extents (ISO directory sector 22).
    check_rom.check()
    with (ROOT / "rom/Tales of Fandom Vol. 1 - Cless Version (Japan).bin").open("rb") as disc:
        def payload(lba, sectors):
            disc.seek(2352 * lba)
            raw = disc.read(2352 * sectors)
            return b"".join(raw[i + 24:i + 2072] for i in range(0, len(raw), 2352))

        return payload(4069, 63817), payload(24, 501)


@cache
def japanese():
    lines = (ROOT / "tbl/jp.tbl").read_text(encoding="utf-8").splitlines()
    lines.extend(f"{i:02X}={chr(i)}" for i in range(32, 127))
    for lead in (*range(0x81, 0xA0), *range(0xE0, 0xFD)):
        for trail in range(0x40, 0xFD):
            code = bytes([lead, trail])
            try:
                char = code.decode("cp932")
            except UnicodeDecodeError:
                continue
            lines.append(f"{code.hex()}={char}")
    return Table(lines)


def entry(table, key, box, raw, *, data=False, **location):
    jp, _ = table.decode(raw, length=len(raw))
    if table.encode(jp) != raw:
        raise ValueError(f"{key}: lossy decode")
    status = "data" if data else "blank" if not jp.strip() else "todo"
    return dict(id=key, **location, jp=jp, **{LANG: ""}, max=len(raw), box=box, status=status)


# Sprite IDs from the earlier project (docs/re/prior-work.md). These are context
# hints, not spoken names or approved English spellings. Index = sprite ID / 100.
ACTORS = (
    "- リッド ファラ キール メルディ レイス チャット フォッグ クィッキー アイラ "
    "ワンダーシェフ プリムラ ウィリアム アン アルジェント ロエン ヒューラ サンク ジャッコ アルサー "
    "ルナリア キーファ スタン ルーティ リオン フィリア リリス チェルシー マリアン ディムロス "
    "ディムロス（破損） 味マスター１号 クレス ミント アーチェ クラース チェスター アミィ アミィ（幼少） クレス（幼少） "
    "チェスター（幼少） すず ミラルド ミゲール ゴーリ マリア クレイトン イライザ 司祭 - "
    "- イフリート - セルシウス ドラゴン トーマス 女性１ 男性１ 女性２ 隊長 "
    "男性２ 男性３ ピンク髪の少女 男性４ 番犬 司会者"
).split()


def story(table, name, blob):
    _, _, count, _, _, area, assets, end = struct.unpack_from("<8I", blob)
    if area != 32 + count * 8 or not area <= end <= len(blob) - 4 * assets:
        raise ValueError(f"{name}: bad script header")
    ops = list(struct.iter_unpack("<II", blob[32:area]))
    cursor = area
    # Both calls to function 28 take the same relative string offset.
    labels = defaultdict(list)
    for i, op in enumerate(ops):
        if op == (0x12, 28):
            labels[ops[i - 2][1]].append(36 + (i - 2) * 8)

    actor = line = 0
    box = "dialogue"
    for i, (op, param) in enumerate(ops):
        if (op, param) == (0x12, 28) and ops[i - 4] == (3, 6):
            rel = ops[i - 2][1]
            if area + rel != cursor or len(labels[rel]) != 2:
                raise ValueError(f"{name}: invalid score label")
            stop = blob.index(0, cursor, end)
            yield entry(table, f"{name}:label", "score", blob[cursor:stop],
                        offset=cursor, ptr=labels[rel])
            cursor = stop + 1
        if op == 0x12 and param in (2, 4, 11, 12, 23):
            # Calls end with argc, function. Walk back over x/y calculations
            # (binary + and -) to find the first argument, not an operand.
            arg = i - 1
            pending = ops[arg][1]
            while pending:
                arg -= 1
                code, value = ops[arg]
                if code in (2, 3):
                    pending -= 1
                elif code == 4 and value in (1, 2):
                    pending += 1
                elif (code, value) == (4, 5):  # unary in 20110
                    continue
                else:
                    raise ValueError(f"{name}: unexpected argument at {arg}")
            if param == 11:
                box = {0: "dialogue", 2: "location", 3: "choice", 8: "caption"}[value]
            elif param == 12:
                if value == 0:
                    actor = 0
            else:
                actor = value
        if op != 0x17:
            continue
        if area + param != cursor:
            raise ValueError(f"{name}:{line}: gap or interior pointer")
        stop = blob.index(0, cursor, end)
        raw = blob[cursor:stop]
        if box != "dialogue" or raw in (b"", b"\x81\x40"):
            actor = 0
        speaker = ACTORS[actor // 100] if 0 < actor < 100 * len(ACTORS) and actor % 100 == 0 else ""
        yield entry(table, f"{name}:{line}", box, raw, offset=cursor, ptr=36 + i * 8,
                    actor=actor, speaker=speaker)
        cursor = stop + 1
        line += 1
    if end - cursor > 3 or any(blob[cursor:end]):
        raise ValueError(f"{name}: unaccounted string bytes")


def interface(table, leaves):
    # 0018 has a closing offset, halfword alignment and no NULs.
    block = leaves["0018"]
    count, = struct.unpack_from("<I", block)
    offsets = struct.unpack_from(f"<{count + 1}I", block, 4)
    for i, (start, end) in enumerate(zip(offsets, offsets[1:])):
        yield entry(table, f"0018@{start}", "imode", block[start:end], ptr=4 + 4 * i)

    for path, blob in leaves.items():
        parts = path.split("/")
        if path.startswith("0017/0/"):
            box = "login"
        elif path.startswith(("0020/0/", "0020/1/")):
            box = "message" if parts[1] == "0" else "menu"
        elif path.startswith("1366/0/"):
            box = "gallery"
        elif (path.startswith(("0051/0/", "0054/1/", "0056/1/"))
              and len(parts) == 5 and parts[3] == "0"):
            box = {"0051": "option", "0054": "editor", "0056": "credits"}[parts[0]]
        else:
            continue
        meta = {}
        start = 0
        if box in ("login", "option", "editor", "credits"):
            start = 4
            meta["xy"] = list(struct.unpack_from("<HH", blob))
        if parts[0] == "0020":
            mirror = "0049/0/" + path[5:]
            if blob != leaves[mirror]:
                raise ValueError(f"{path}: divergent copy at {mirror}")
            meta["mirror"] = mirror
        stop = blob.index(0, start)
        raw = blob[start:stop]
        yield entry(table, f"{path}@{start}", box, raw,
                    data=(box == "message" and raw == b"\x81\xa1") or path.startswith("0020/1/21/"), **meta)


# Half-open RAM ranges of word-aligned C strings. Lookup rows are decoded
# for coverage but cannot safely be translated as prose.
POOLS = (
    (0x800103B4, 0x80010468, "bookmark"),
    (0x80010480, 0x800104EC, "pause"),
    (0x8003CF50, 0x8003CF64, "card"),
    (0x8003CF94, 0x8003CFEC, "card"),
    (0x8003CFF8, 0x8003D048, "ranking-glyphs"),
    (0x8003D338, 0x8003D344, "timer"),
    (0x8003D704, 0x8003D7E8, "profile"),
    (0x800E44DC, 0x800E44F4, "digits"),
    (0x800E4B68, 0x800E4C18, "symbols"),
    (0x800E4C24, 0x800E52BC, "editor-word"),
    (0x800E6510, 0x800E6528, "digits"),
    (0x800E6528, 0x800E6534, "effect"),
    (0x800E7200, 0x800E72A8, "warning"),
    (0x800E7378, 0x800E7384, "new"),
    (0x800E7384, 0x800E7388, "keyboard"),
    (0x80107F80, 0x80107F84, "spacing"),
    (0x80108014, 0x80108020, "timer"),
    (0x80108020, 0x801083E8, "editor-word"),
    (0x80109184, 0x8010919C, "editor-style"),
    (0x801091FC, 0x801095B4, "keyboard"),
    (0x80109BFC, 0x80109C00, "spacing"),
    (0x80109C30, 0x80109D98, "profile"),
)

# Addresses of instructions using the low half (not pointer words).
LO = {
    0x800104CC: [0x80058610], 0x8003CF50: [0x80088340],
    0x8003CF94: [0x800890E4], 0x8003CFC0: [0x80089438],
    0x8003CFF8: [0x8008D068], 0x8003D024: [0x8008D09C],
    0x8003D338: [0x80098FA8], 0x800E44DC: [0x80049D98, 0x80049DBC],
    0x800E4B68: [0x80056EBC], 0x800E6510: [0x8005ADFC, 0x8005AFB0],
    0x800E6528: [0x8005AFE8], 0x800E7200: [0x80060060],
    0x800E7378: [0x80063430], 0x800FA5E4: [0x80065C78, 0x80065C80],
    0x80107F80: [0x800440C0, 0x800440C4],
    0x80108014: [0x800584CC, 0x80058508], 0x80108018: [0x800584F4],
    0x8010801C: [0x8005852C], 0x80109BFC: [0x80099080, 0x800990AC],
}


# Pointer fields only. Some unrelated glyph bitmaps match even aligned
# addresses in these pools. Never repoint by a global search and replace.
POINTERS = (
    (0x80010468, 6, 4), (0x800E4C18, 3, 4), (0x800E67E0, 3, 4),
    (0x800FE910, 64, 4), (0x801083EC, 418, 8), (0x801095B4, 157, 8),
)


def executable(table, exe):
    refs = defaultdict(list)
    for start, count, stride in POINTERS:
        for site in range(start, start + count * stride, stride):
            address, = struct.unpack_from("<I", exe, site - BASE)
            refs[address].append(site)

    def row(addr, box, raw):
        meta = {}
        if addr in refs:
            meta["ptr"] = refs.pop(addr)
        if addr in LO:
            meta["lo"] = LO[addr]
        if not meta:
            raise ValueError(f"missing EXE reference to {addr:08X}")
        lookup = box in {"keyboard", "digits", "symbols", "ranking-glyphs", "timer", "spacing", "alphabet"}
        return entry(table, f"exe:{addr:08X}", box, raw, offset=addr - BASE, data=lookup, **meta)

    for start, end, box in POOLS:
        pos = start - BASE
        while pos < end - BASE:
            stop = exe.index(0, pos, end - BASE)
            yield row(pos + BASE, box, exe[pos:stop])
            pos = (stop + 4) & ~3
    # 32 fixed-width glyphs, no terminator.
    yield row(0x800FA5E4, "alphabet", exe[0x800FA5E4 - BASE:0x800FA624 - BASE])
    if refs:
        raise ValueError(f"unaccounted EXE targets: {list(map(hex, refs))}")


def extract(archive, exe):
    table = japanese()
    leaves = {p: b for p, b in tofarc.walk(archive)
              if p[:4] in {"0005", "0017", "0018", "0020", "0049", "0051", "0054", "0056", "1366"}}
    for path, blob in leaves.items():
        if path.startswith("0005/"):
            name = path[5:]
            yield f"story/{name}.json", list(story(table, name, blob))
    groups = defaultdict(list)
    for row in interface(table, leaves):
        groups[row["id"][:4]].append(row)
    for name, rows in groups.items():
        yield f"ui/{name}.json", rows
    yield "exe.json", list(executable(table, exe))


def dump(out, files):
    total = 0
    for name, rows in files:
        path = out / name
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(rows, stream, ensure_ascii=False, indent=1)
            stream.write("\n")
        total += len(rows)
    print(f"Wrote {total} entries under {out} (existing files preserved)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "script")
    args = parser.parse_args()
    dump(args.out, dict(extract(*originals())).items())
