"""Put the English of script/ into the game: story scripts, UI strings and EXE strings (docs/re/engine.md).

build.py calls text(exe, leaves, log) with the engine-patched EXE (a bytearray, edited in place) and the original
TOF.BIN leaves; it returns {leaf path: new bytes}. Leaves may change length (tofarc.repack(resize=True)).

Story scripts are repacked and grow by whole sectors when they must. A UI string longer than its Japanese moves the
rest of its pak along; in the two menu entries the growth comes out of the never-indexed fragments after the last
message. EXE strings that no longer fit move into the level-1 kanji bank, which English never draws from.
"""
import json
import struct
from pathlib import Path

import extract
import gfx
import latin
import marker
import textfit

ROOT = Path(__file__).resolve().parents[1]
BASE = 0x8000F800
POOL = (0x800F8954, 0x800F9D54)  # relocated EXE strings, just below the latin routine
JUNK = {"0020": "0020/0/117/1", "0049": "0049/0/0/117/1"}  # its bytes after the string are stale fragments
# one-row layouts whose text sits in the middle of its field: shorter English is padded on both sides
CENTRED = {"login-button", "subtitles", "memory", "lab-option", "options", "filter", "age", "pause",
           "bookmark-heading", "effect", "adjust"}
SPACED = {"gallery-page", "bookmark"}  # centred in the Japanese by leading spaces
UNPADDED = {"dialogue", "location", "caption", "choice", "warning", "imode"}
TRAILING = {"choice", "imode", "bookmark", "pause"}  # these keep the Japanese's closing line break
CARD_EXACT = {"card", "card-prefix"}  # copied by a fixed length, the user's name follows


def fullwidth(text):
    return "".join("　" if c == " " else chr(ord(c) + 0xFEE0) for c in text).encode("cp932")


def pad(line, cells, centred):
    """Latin text padded to the cells its Japanese took: the slot is redrawn whole, so no old letters stay."""
    spare = 2 * cells - len(line)
    if spare <= 0:
        return line
    left = (spare + 1) // 2 if centred else 0  # letters end in a blank column: the odd space goes to the left
    return " " * left + line + " " * (spare - left)


def centre_like(line, field):
    """Latin text with the spaces in front that put its middle where the Japanese has its own: that text is centred by
    full-width spaces."""
    text = field.lstrip("　")
    middle = 4 * (len(field) - len(text)) + 2 * len(text.rstrip("　"))  # in half letters
    return " " * ((middle - len(line) + 1) // 2) + line


def overflow(row, data):
    """Why the row as written to the game, padding included, is wider than its measured box; None if it fits."""
    group = marker.group(row)
    lines = data.replace(b"\r", b"").split(b"\n")
    # a Latin letter is one byte of its pair; card titles and the default name are full-width, one letter in two
    letters = max(len(line) // (2 if group == "new" or group in CARD_EXACT else 1) for line in lines)
    limit = textfit.WIDTH[group] * (textfit.ROWS[group] if group == "warning" else 1)
    return f"{letters} letters written, the {group} box holds {limit}" if letters > limit else None


def put(exe, log, at, data, writer):
    """One write to the EXE, recorded for the build's write check (verify.py)."""
    exe[at:at + len(data)] = data
    log.append((at, bytes(data), writer))


def encode(row, original):
    """The bytes of one translated row; original: the Japanese bytes."""
    group = marker.group(row)
    jp = row["jp"].replace("[tab]", "")
    if group == "new":  # the default name goes into the save header like a typed one
        data = fullwidth(row["en"])
        if len(data) > row["max"]:
            raise ValueError(f'{row["id"]}: {len(data)} bytes, the name holds {row["max"]}')
        return data
    if group in CARD_EXACT:
        data = fullwidth(row["en"])
        if len(data) > row["max"]:
            raise ValueError(f'{row["id"]}: {len(data)} bytes, the card field holds {row["max"]}')
        return data + "　".encode("cp932") * ((row["max"] - len(data)) // 2)
    lines = textfit.layout(group, row["en"])
    closing = group in TRAILING and jp.endswith("[n]")
    if closing and lines[-1] == "":
        lines = lines[:-1]
    if group == "warning":  # no stored line breaks: the box wraps every 20 pairs
        lines = ["".join(s.ljust(40) for s in lines).rstrip()]
    elif group not in UNPADDED:
        fields = jp.removesuffix("[n]").removesuffix("[cr]").split("[n]")
        if len(fields) != len(lines):
            fields = [jp.replace("[n]", "")]
        cells = [len(extract.japanese().encode(f)) // 2 for f in fields]
        cells += cells[-1:] * (len(lines) - len(cells))
        cells = [min(n, textfit.WIDTH[group] // 2) for n in cells]  # a few Japanese lines run into the frame
        if group in SPACED and fields[0].startswith("　"):
            lines = [centre_like(s, f) for s, f in zip(lines, fields)]
        lines = [pad(s, n, group in CENTRED) for s, n in zip(lines, cells)]
        # these cells start right of the button's middle
        if group == "subtitles" and lines[0].startswith("  ") or group == "login-button" and len(row["en"]) % 2:
            lines = [s[1:] + " " for s in lines]
    elif group == "dialogue" and jp.startswith("　　　"):  # a title card in the dialogue box
        lines = [centre_like(s, f) for s, f in zip(lines, jp.split("[n]"), strict=True)]
    breaker = b"\r\n" if group == "imode" else b"\n"
    data = breaker.join(latin.encode(s) for s in lines)
    return data + breaker if closing else data


def stories(rows, leaves, table):
    out = {}
    for path in sorted((ROOT / "script/story").glob("*.json")):
        name = "0005/" + path.stem
        source = json.loads(path.read_text(encoding="utf-8"))
        english = {r["id"]: encode(r, table.encode(r["jp"])) for r in source if r["status"] == "done"}
        out[name] = marker.pack_story(leaves[name], source, english, grow=True)
    return out


def widen(leaves):
    """The Lab options heading box for "Greater Craymel Animations": its middle piece and right cap (records of
    type, group, x, y, w, h in layout 0051/0/3/3)."""
    middle, cap = bytearray(leaves["0051/0/3/3/7"]), bytearray(leaves["0051/0/3/3/8"])
    assert struct.unpack_from("<4H", middle, 4) == (44, 134, 64, 20) and struct.unpack_from("<H", cap, 4) == (108,)
    struct.pack_into("<H", middle, 8, 156)
    struct.pack_into("<H", cap, 4, 200)
    return {"0051/0/3/3/7": bytes(middle), "0051/0/3/3/8": bytes(cap)}


def interface(rows, leaves, table):
    changed = {}  # leaf -> {offset: (old length, new bytes)}
    for row in rows:
        key = row["id"]
        if "@" not in key:
            continue
        path, offset = key.split("@")
        original = table.encode(row["jp"])
        data = encode(row, original)
        for leaf in [path] + ([row["mirror"]] if "mirror" in row else []):
            at = int(offset)
            assert leaves[leaf][at:at + len(original)] == original, key
            changed.setdefault(leaf, {})[at] = (len(original), data)
    out = {}
    for leaf, strings in changed.items():
        old = leaves[leaf]
        if leaf == "0018":
            out[leaf] = messages(old, strings)
            continue
        (at, (size, data)), = strings.items()
        stop = at + size
        assert not old[stop:stop + 1].strip(b"\0"), leaf
        if leaf in JUNK.values():
            body = old[:at] + data + b"\0"
            body += bytes(-len(body) % 4)
            out[leaf] = body + old[len(body):]
            continue
        assert not old[stop:].strip(b"\0"), f"{leaf}: data after its string"
        body = old[:at] + data + b"\0"
        out[leaf] = body.ljust(max(len(old), (len(body) + 3) & ~3), b"\0")
    for entry, junk in JUNK.items():
        growth = sum(len(new) - len(leaves[p]) for p, new in out.items() if p.startswith(entry + "/"))
        if growth > 0:
            kept = out.get(junk, leaves[junk])
            string = kept.index(b"\0") + 1
            assert len(kept) - growth >= string, f"{entry}: menu text grew by {growth}"
            out[junk] = kept[:len(kept) - growth]
    return out


def messages(old, strings):
    """Leaf 0018: count, count + 1 offsets, then halfword-aligned strings without NULs."""
    count, = struct.unpack_from("<I", old)
    offsets = struct.unpack_from(f"<{count + 1}I", old, 4)
    head = bytearray(old[:offsets[0]])
    body = bytearray()
    for i, (start, end) in enumerate(zip(offsets, offsets[1:])):
        struct.pack_into("<I", head, 4 + 4 * i, len(head) + len(body))
        data = strings[start][1] if start in strings else old[start:end]
        body += data + bytes(len(data) % 2)
    struct.pack_into("<I", head, 4 + 4 * count, len(head) + len(body))
    out = bytes(head + body)
    return out.ljust(len(old), b"\0") if not old[offsets[-1]:].strip(b"\0") else out + old[offsets[-1]:]


def load(exe, site):
    """(lui offset, register) feeding the addiu at RAM address site."""
    word, = struct.unpack_from("<I", exe, site - BASE)
    assert word >> 26 == 9, f"{site:08X}: not addiu"
    source = word >> 21 & 31
    for back in range(1, 9):
        at = site - BASE - 4 * back
        lui, = struct.unpack_from("<I", exe, at)
        if lui >> 26 == 15 and lui >> 16 & 31 == source:
            return at, source
    raise ValueError(f"{site:08X}: no lui")


class Pool:
    """Room for moved data in the kanji bank."""

    def __init__(self, exe, log):
        self.exe, self.log, (self.free, self.end) = exe, log, POOL

    def put(self, data):
        """Store data, NUL-terminated and word-aligned; returns its RAM address."""
        address, self.free = self.free, self.free + ((len(data) + 4) & ~3)
        if self.free > self.end:
            raise ValueError("relocation pool full")
        put(self.exe, self.log, address - BASE, data.ljust(self.free - address, b"\0"), "pool")
        return address


def keyboards(exe, pool):
    """The name-entry pages 0 and 1 (hiragana, katakana) type what gfx/keyboard.tsv draws on their keys.

    Each page is 12 x 5 cell pointers to (string, variant count) records.
    """
    made = {}
    for line in (ROOT / "gfx/keyboard.tsv").read_text(encoding="utf-8").splitlines():
        if not line.startswith("0022/"):
            continue
        leaf, rect, _, char, *_ = line.split("\t")
        x, y, *_ = map(int, rect.split(","))
        site = 0x800E7388 + 0xF0 * int(leaf[-1]) + 4 * (12 * (y // 16) + x // 18) - BASE
        if char not in made:
            wide = {'"': "”", "'": "’"}.get(char) or chr(ord(char) + 0xFEE0)
            made[char] = pool.put(struct.pack("<II", pool.put(wide.encode("cp932")), 1))
        put(exe, pool.log, site, struct.pack("<I", made[char]), f"key {leaf} {rect}")


def executable(rows, exe, table, pool):
    log = pool.log
    for row in rows:
        if not row["id"].startswith("exe:"):
            continue
        original = table.encode(row["jp"])
        start = row["offset"]
        assert exe[start:start + len(original)] == original, row["id"]
        data = encode(row, original)
        if len(data) <= row["max"]:
            put(exe, log, start, data.ljust(row["max"], b"\0"), row["id"])
            continue
        if row["box"] == "card" or not (row.get("ptr") or row.get("lo")):
            raise ValueError(f'{row["id"]}: {len(data)} bytes, {row["max"]} in place and it cannot move')
        address = pool.put(data)
        old = start + BASE
        for site in row.get("ptr", []):
            assert struct.unpack_from("<I", exe, site - BASE)[0] == old, row["id"]
            put(exe, log, site - BASE, struct.pack("<I", address), row["id"] + " pointer")
        for site in row.get("lo", []):
            at, _ = load(exe, site)
            high, = struct.unpack_from("<H", exe, at)
            low, = struct.unpack_from("<h", exe, site - BASE)
            assert (high << 16) + low == old, row["id"]
            put(exe, log, at, struct.pack("<H", (address + 0x8000) >> 16), "lui " + str(site))
            put(exe, log, site - BASE, struct.pack("<H", address & 0xFFFF), row["id"] + " low half")


def pictures(leaves):
    """{leaf: new bytes}: every redrawn image (gfx.py) and the Craymel Lab sprite records in leaf 0010 that show the
    English words of the mission sentences."""
    out = {}
    for name, data in gfx.edits(gfx.all_leaves(leaves["_archive"])).items():
        leaf, _, at = name.partition("#")
        if at:
            blob = bytearray(out.get(leaf, leaves[leaf]))
            blob[int(at, 16):int(at, 16) + len(data)] = data
            data = bytes(blob)
        out[leaf] = data
    records = bytearray(leaves["0010"])
    atlases = [(0x2718 + 18 * i, "0011/0/86") for i in range(26)], [(0x28C8 + 18 * i, "0011/0/87") for i in range(26)]
    for line in (ROOT / "gfx/mission_fragments.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            continue
        number, _, _, *rects = line.split("\t")
        for rect, atlas in zip(rects, atlases):
            if rect == "-":
                continue
            at, leaf = atlas[int(number)]
            tim = gfx.Tim(leaves[leaf])
            vx, vy = struct.unpack_from("<HH", tim.blob, tim.pos - 8)
            x, y, w, h = map(int, rect.split(","))
            clut = struct.unpack_from("<HH", tim.blob, 12)
            assert tim.bpp == 4, leaf
            if int(number) < 24:  # words set side by side: the record ends where the ink does
                new = gfx.Tim(out.get(leaf, leaves[leaf]))
                inked = [c for c in range(w) if any(new.index[(y + r) * new.w + x + c] not in new.holes for r in range(h))]
                x, w = x + inked[0], inked[-1] - inked[0] + 1
            # x counts VRAM words (4 pixels); the drawer adds the top nibble as a pixel offset (0x800ADFAC)
            struct.pack_into("<6H", records, at, (vx + x // 4) | (x % 4) << 12, vy + y, w, h, *clut)
    goal_panel(leaves, out, records)
    out["0010"] = bytes(records)
    return out


def goal_panel(leaves, out, records):
    """The word after the number in the lab's goal panel (段, record at 0xA20) has a 12 px cell and the panel's atlas
    is full. "rows" is drawn with the panel's palette into the free corner of the mission atlas 0011/0/86."""
    word = gfx.Tim(leaves["0011/0/48"])
    gfx.apply(word, "0,0,24,12", "panel_brown", "rows", gfx.options("base=1 align=r"))
    old = out["0011/0/86"]
    atlas = gfx.Tim(old)
    x, y = 84, 84
    for r in range(12):
        row = (y + r) * atlas.w + x
        assert all(i in atlas.holes for i in atlas.index[row:row + 24]), "0011/0/86 corner is taken"
        atlas.index[row:row + 24] = word.index[r * word.w:r * word.w + 24]
    new = atlas.bytes()
    for path, blob in list(out.items()):
        if blob == old:
            out[path] = new
    assert struct.unpack_from("<3H", records, 0xA20) == (360 + 72 // 4, 336, 12)
    vx, vy = struct.unpack_from("<HH", atlas.blob, atlas.pos - 8)
    struct.pack_into("<6H", records, 0xA20, vx + x // 4, vy + y, 24, 12, *struct.unpack_from("<HH", word.blob, 12))
    # The record at 0x900 shows the end of 融合晶霊石 ("crystal stone") alone: point it at "Stone" in "Fused Stone".
    panel = gfx.Tim(out["0011/0/48"])
    ink = [c for c in range(60) if any(panel.index[r * panel.w + c] not in panel.holes for r in range(12))]
    start = max((b - a, b) for a, b in zip(ink, ink[1:]))[1]  # after the widest gap, the word space
    assert struct.unpack_from("<3H", records, 0x900) == (360 + 24 // 4, 324, 36)
    struct.pack_into("<3H", records, 0x900, (360 + start // 4) | (start % 4) << 12, 324, ink[-1] - start + 1)
    for at in (0x372, 0x384):  # "Chain" and "Drain" beside the high score: 28 px, the Japanese took 24
        assert struct.unpack_from("<2H", records, at + 4) == (24, 12)
        struct.pack_into("<H", records, at + 4, 28)


def program(rows, exe, table, log):
    """Every text write to the EXE, each recorded in log as (file offset, bytes, writer)."""
    pool = Pool(exe, log)
    executable(rows, exe, table, pool)
    keyboards(exe, pool)


def text(exe, leaves, log):
    table = extract.japanese()
    rows = [r for r in marker.rows() if r["status"] == "done"]
    edits = stories(rows, leaves, table)
    edits.update(interface(rows, leaves, table))
    edits.update(widen(leaves))
    program(rows, exe, table, log)
    return edits
