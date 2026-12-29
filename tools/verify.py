"""Check what an English EXE and TOF.BIN hold against the originals and the rows of script/ (phase7_check.py, and
tests/test_writes.py on an EXE patched in memory).

exe(): every changed byte belongs to one recorded write (romdiff.py --writes: original bytes, new bytes, no overlap);
every string reaches the game as its own translation, through its own pointers; no reference changed that nothing
listed, none still reads a moved string's old place, and nothing branches into the middle of replaced code.
archive(): every leaf is the planned one, and every text row is read back from where the game finds it.
Both return a list of problems.
"""
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import extract
import gfx
import insert
import latin
import marker
import ranking
import tofarc

ROOT = Path(__file__).resolve().parents[1]
BASE = insert.BASE
CODE = (0x80040000, 0x800D0000)  # the game's code; the rest of the EXE is data
REPLACED = [(0x80062498, 0x80062498 + 0x154), ranking.UPLOADS, ranking.SPACE]  # routines rewritten whole: entered at their start only
LOW = {9, 13, 32, 33, 35, 36, 37, 40, 41, 43}  # addiu, ori, loads and stores


def done_rows():
    return [r for r in marker.rows() if r["status"] == "done"]


def romdiff(original, built, writes):
    """romdiff.py --writes over two EXE images; writes: (offset, bytes, writer), identical ones count once."""
    lines = {(at, data): f"{at:X} {original[at:at + len(data)].hex()} {data.hex()} {who}" for at, data, who in writes}
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        (folder / "old").write_bytes(original)
        (folder / "new").write_bytes(built)
        (folder / "writes").write_text("\n".join(lines.values()), encoding="utf-8")
        result = subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", "romdiff.py", str(folder / "old"),
                                 str(folder / "new"), "--writes", str(folder / "writes")],
                                cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    report = (result.stdout + result.stderr).strip().splitlines()
    return ["writes: " + line for line in report[-12:]] if result.returncode else []


def string(data, address):
    at = address - BASE
    return data[at:data.index(b"\0", at)] if 0 <= at < len(data) else None


def target(original, built, site):
    """The address the lui / addiu pair ending at site loads in built."""
    at, _ = insert.load(original, site)
    high, = struct.unpack_from("<H", built, at)
    low, = struct.unpack_from("<h", built, site - BASE)
    return (high << 16) + low


def strings(original, built, rows, table):
    out = []
    for row in rows:
        if not row["id"].startswith("exe:"):
            continue
        source = table.encode(row["jp"])
        data = insert.encode(row, source)
        start, size = row["offset"], row["max"]
        found = [struct.unpack_from("<I", built, s - BASE)[0] for s in row.get("ptr", [])]
        found += [target(original, built, s) for s in row.get("lo", [])]
        moved = len(data) > size
        if not moved and built[start:start + size] != data.ljust(size, b"\0"):
            out.append(f'{row["id"]}: the slot does not hold its translation')
        for address in found:
            if (string(built, address) != data) if moved else (address != start + BASE):
                out.append(f'{row["id"]}: a pointer reads {address:08X}, not this string')
    return out


def keyboard(original, built):
    """Every key that changed points at the letter gfx/keyboard.tsv draws on it."""
    out = []
    for line in (ROOT / "gfx/keyboard.tsv").read_text(encoding="utf-8").splitlines():
        if not line.startswith("0022/"):
            continue
        leaf, rect, _, char, *_ = line.split("\t")
        x, y, *_ = map(int, rect.split(","))
        site = 0x800E7388 + 0xF0 * int(leaf[-1]) + 4 * (12 * (y // 16) + x // 18) - BASE
        record, = struct.unpack_from("<I", built, site)
        letter, count = struct.unpack_from("<II", built, record - BASE)
        wide = {'"': "”", "'": "’"}.get(char) or chr(ord(char) + 0xFEE0)
        if count != 1 or string(built, letter) != wide.encode("cp932"):
            out.append(f"keyboard {leaf} {rect}: the key does not type {char!r}")
    return out


def references(data):
    """{site: address} of every pointer word and lui + low-half pair that reaches into the EXE."""
    words = struct.unpack(f"<{(len(data) - 0x800) // 4}I", data[0x800:len(data) - len(data) % 4])
    end, out = BASE + len(data), {}
    for i, word in enumerate(words):
        if 0x80010000 <= word < end:
            out[0x800 + 4 * i] = word
        if word >> 26 != 15:
            continue
        register = word >> 16 & 31
        for j in range(i + 1, min(i + 17, len(words))):
            low = words[j]
            op, source, dest = low >> 26, low >> 21 & 31, low >> 16 & 31
            if op in LOW and source == register:
                value = low & 0xFFFF
                address = (word << 16 & 0xFFFFFFFF) + (value if op == 13 else value - (value >> 15 << 16))
                if 0x80010000 <= address < end:
                    out[0x800 + 4 * j] = address
            if op == 15 and dest == register:
                break
    return out


def stale(original, built, rows, writes, table):
    """References that changed with no write to show for it (a shared lui), and reads of a moved string's old place."""
    moved = {r["offset"] + BASE: r["id"] for r in rows
             if r["id"].startswith("exe:") and len(insert.encode(r, table.encode(r["jp"]))) > r["max"]}
    written = {at + i for at, data, _ in writes for i in range(len(data))}
    engine = [(at, at + len(data)) for at, data, who in writes if who.endswith(".asm")]
    listed = {s - BASE for r in rows if r["id"].startswith("exe:") for s in r.get("lo", []) + r.get("ptr", [])}
    before, after = references(original), references(built)
    out = []
    for site in sorted(before.keys() | after.keys()):
        inside = any(lo <= site < hi for lo, hi in engine) or any(lo <= site + BASE < hi for lo, hi in REPLACED)
        if inside or site in written:
            continue
        if before.get(site) != after.get(site):
            out.append(f"reference at {site + BASE:08X} changed with no write of its own")
        elif after[site] in moved and site not in listed:
            out.append(f"{moved[after[site]]}: {site + BASE:08X} still reads its old place")
    return out


def branches(data):
    """Branches and jumps from outside a replaced routine to anywhere but its start."""
    out = []
    for pc in range(*CODE, 4):
        word, = struct.unpack_from("<I", data, pc - BASE)
        op = word >> 26
        if op in (2, 3):
            goal = pc & 0xF0000000 | (word & 0x3FFFFFF) << 2
        elif op in (1, 4, 5, 6, 7):
            goal = pc + 4 + 4 * struct.unpack("<h", struct.pack("<H", word & 0xFFFF))[0]
        else:
            continue
        for lo, hi in REPLACED:
            if lo < goal < hi and not lo <= pc < hi:
                out.append(f"{pc:08X} branches into replaced code at {goal:08X}")
    return out


def widths(rows, table):
    out = []
    for row in rows:
        if problem := insert.overflow(row, insert.encode(row, table.encode(row["jp"]))):
            out.append(f'{row["id"]}: {problem}')
    return out


def labels(built):
    """The ranking panel's two rows are where its loads look, and hold tools/ranking.py's words."""
    out = []
    for lui, words in zip(ranking.LOADS, (ranking.ROW_A, ranking.ROW_B)):
        low, = struct.unpack_from("<h", built, lui + 4 - BASE)
        high, = struct.unpack_from("<H", built, lui - BASE)
        address = (high << 16) + low
        expected = latin.encode(ranking.padded(ranking.row(words)).ljust(ranking.ROOM if words is ranking.ROW_A else 0))
        if string(built, address) != expected:
            out.append(f"ranking row loaded at {lui:08X}: not the English words")
    return out


def exe(original, built, writes, rows):
    if len(original) != len(built):
        return ["the EXE changed length"]
    table = extract.japanese()
    return (romdiff(original, built, writes) + strings(original, built, rows, table) + keyboard(original, built)
            + labels(built) + stale(original, built, rows, writes, table) + branches(original) + widths(rows, table))


def ui_string(leaf, original, built, offset):
    """The bytes the game reads for the UI string at offset of the original leaf."""
    if leaf == "0018":  # a count, then the offsets
        count, = struct.unpack_from("<I", original)
        index = struct.unpack_from(f"<{count}I", original, 4).index(offset)
        start, end = struct.unpack_from("<2I", built, 4 + 4 * index)
        return built[start:end].rstrip(b"\0")
    return built[offset:built.index(b"\0", offset)]


def text(before, after, rows):
    table = extract.japanese()
    out = []
    for row in rows:
        key = row["id"]
        if key.startswith("exe:"):
            continue
        data = insert.encode(row, table.encode(row["jp"]))
        if "@" in key:
            path, offset = key.split("@")
            for leaf in [path] + ([row["mirror"]] if "mirror" in row else []):
                if ui_string(leaf, before[leaf], after[leaf], int(offset)) != data:
                    out.append(f"{key}: {leaf} does not show its translation")
        else:
            blob = after["0005/" + key.split(":")[0]]
            area, = struct.unpack_from("<I", blob, 20)
            for site in row["ptr"] if isinstance(row["ptr"], list) else [row["ptr"]]:
                start = area + struct.unpack_from("<I", blob, site)[0]
                if blob[start:blob.index(b"\0", start)] != data:
                    out.append(f"{key}: the script does not show its translation")
    return out


def pictures(before):
    """Every leaf the redraw tables (gfx/<group>.tsv) name."""
    out = {row[1].split("#")[0] for group in gfx.groups() for row in gfx.rows(group)}
    assert out <= before.keys(), sorted(out - before.keys())
    return out


def archive(original, built, edits, rows):
    """edits: the planned {leaf: new bytes}, redraws and their copies included."""
    before, after = dict(tofarc.walk(original)), dict(tofarc.walk(built))
    if set(before) != set(after):
        return ["TOF.BIN entries appeared or vanished"]
    out = [f"{p}: redrawn in gfx/ but not planned" for p in sorted(pictures(before)) if edits.get(p, before[p]) == before[p]]
    # the one padding that may differ: zeros at the end of an edited top entry, taken or put back to keep its sectors
    edited = {p[:4] for p in edits}
    last = {p[:4]: p for p in before}
    padded = {p for entry, p in last.items() if entry in edited}
    for path, blob in before.items():
        want, got = edits.get(path, blob), after[path]
        if got != want and not (path in padded and got.rstrip(b"\0") == want.rstrip(b"\0")):
            out.append(f"{path}: not the planned bytes")
    if built != tofarc.repack(original, edits, resize=True):
        out.append("TOF.BIN differs from the planned archive outside its leaves")
    return out + text(before, after, rows)
