"""Build a diagnostic Cless disc. Never write markers back to script/."""

import json
import string
import struct
from pathlib import Path

import build
import extract
import latin
import tofarc

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "work/qa/width"
DISC = OUT / "tof1_cless_en.cue"
FILL = " The quick brown fox jumps over the lazy dog. 0123456789" * 6


def rows():
    for path in sorted((ROOT / "script").rglob("*.json")):
        yield from json.loads(path.read_text(encoding="utf-8"))


def group(row):
    """One budget per layout. Reused values take the smaller field."""
    key, box = row["id"], row["box"]
    if key == "0051/0/3/0/5@4":  # its box is widened by the build (insert.widen)
        return "lab-header"
    if box == "card":
        return "card-prefix" if key == "exe:8003CF50" else "card"
    if box == "profile":
        if key == "exe:80109C30":
            return "country"
        return "age" if 0x8003D7AC <= int(key[4:], 16) < 0x8003D7E8 else "region"
    if box == "pause" and key == "exe:800104CC":
        return "bookmark-heading"
    if box == "bookmark" and key != "exe:800103B4":
        return "bookmark-name"
    if box == "editor-word":
        addr = int(key[4:], 16)
        if 0x800E4DB8 <= addr <= 0x800E4DFC:
            return "cut-menu"
        if 0x800E4D34 <= addr <= 0x800E4D50:
            return "cut-type"
        if 0x80108028 <= addr <= 0x80108040:
            return "settings"
        if 0x800E4C8C <= addr <= 0x800E4D28 or 0x80108060 <= addr < 0x80108160:
            return "background"
        if 0x800E529C <= addr <= 0x800E52AC:
            return "style-limit"
        if addr in (0x801083D8, 0x801083E0):
            return "style-answer"
        return "editor-word"
    if "@" not in key:
        return box
    parts = key.split("@")[0].split("/")
    i = int(parts[-1])
    if box == "gallery":
        return ("gallery-title", "gallery-caption", "gallery-caption", "gallery-page")[i]
    if box == "credits":
        if i >= 156:
            return "cast"
        if 1 <= i <= 48 or i in (51, 54, 59, 62, 65, 67, 68, 155) or any(
                a <= i <= b for a, b in ((70, 72), (75, 78), (80, 83), (85, 90), (92, 97),
                                         (101, 101), (103, 104), (106, 113), (115, 116),
                                         (118, 119), (121, 124), (126, 135), (137, 144),
                                         (146, 147), (149, 151), (153, 153))):
            return "credit-name"
        return box
    if box == "option":
        return ("options", "subtitles", "lab-option", "adjust", "memory")[int(parts[2])-1]
    if box == "editor" and parts[2] != "4":
        return ("search", "subject", "years", "voted")[int(parts[2])]
    if box in ("editor", "login"):
        return "login-button" if i < 3 else "login"
    if box == "menu":
        index = int(parts[2])
        if index == 0:
            return "yes-no"
        if index in (12, 13, 19):
            return "skit" if index == 12 else "web-list"
        if 15 <= index <= 18:
            return "filter"
        if index in (6, 11, 14):
            return "replay"
        if index == 10:
            return "online"
    if box == "message" and 49 <= int(parts[2]) <= 52:
        return "list-title"
    return box


def mark(raw, tag, card=False):
    """Respect hard breaks, tabs and single-byte skips. Preserve every field size."""
    text = tag + FILL
    data = bytearray(raw)
    lines = [""]
    i = n = 0
    while i < len(raw):
        if raw[i] < 128:
            if raw[i] == 10:
                lines.append("")
            i += 1
            continue
        if card:
            char = text[n]
            # System software reads card titles as real Shift-JIS.
            glyph = chr(ord(char) + 0xfee0) if char != " " else "\u3000"
            pair = glyph.encode("cp932")
            n += 1
        else:
            glyph = text[n:n+2]
            pair = latin.encode(glyph)
            n += 2
        lines[-1] += glyph
        data[i:i+2] = pair
        i += 2
    assert n >= len(tag) and len(data) == len(raw), (tag, raw)
    return bytes(data), lines


def markers():
    table = extract.japanese()
    small = 0
    codes = string.digits + string.ascii_uppercase
    for index, row in enumerate(rows()):
        if row["status"] in ("data", "blank"):
            continue
        raw = table.encode(row["jp"])
        card = row["box"] == "card"
        first = len(mark(raw, "", card)[1][0])
        if first < 6:
            short = codes[small // 36] + codes[small % 36]
            small += 1
            tag = f"[{short}]" if first >= 4 else short
        else:
            tag = f"[{index:04}]"
        data, lines = mark(raw, tag, card)
        if row["box"] == "message" and len(data) > 40:
            data, lines = data[:40] + bytes(len(data)-40), [lines[0][:40]]
        if row["box"] == "imode" and max(map(len, lines)) > 40:
            # Add a CRLF in place of a pair. Keep the offset table and total size.
            data = b"\r\n".join(s if len(s) <= 40 else s[:38] + b"\r\n" + s[40:]
                                for s in data.split(b"\r\n"))
            lines = [part for s in lines for part in ([s] if len(s) <= 40 else [s[:38], s[40:]])]
        yield row, tag, data, lines


def pack_story(blob, rows, replacements, grow=False):
    """Rebase both kinds of operands and move the asset list. The script keeps its sectors unless grow is set, which
    adds whole sectors when the strings need them."""
    area, count, end = struct.unpack_from("<III", blob, 20)
    out = bytearray(blob)
    pos = area
    limit = len(blob) - 4 * count
    if grow:
        need = area + sum(len(replacements.get(r["id"], b" " * r["max"])) + 1 for r in rows) + 3 + 4 * count
        out.extend(bytes(max(0, (need + 0x7FF & ~0x7FF) - len(blob))))
        limit = len(out) - 4 * count
    size = len(out)
    for row in rows:
        start = row["offset"]
        text = replacements.get(row["id"], blob[start:start+row["max"]])
        if b"\0" in text or pos + len(text) + 1 > limit:
            raise ValueError(f'{row["id"]}: embedded NUL or script exceeds {len(blob)} bytes')
        sites = row["ptr"]
        for site in sites if isinstance(sites, list) else [sites]:
            assert struct.unpack_from("<I", blob, site)[0] == start - area
            struct.pack_into("<I", out, site, pos - area)
        out[pos:pos+len(text)+1] = text + b"\0"
        pos += len(text) + 1
    new_end = (pos + 3) & ~3
    out[pos:new_end] = bytes(new_end - pos)
    struct.pack_into("<I", out, 28, new_end)
    out[new_end:new_end+4*count] = blob[end:end+4*count]
    assert len(out) == size
    return bytes(out)


def stress(row, tag, data, lines):
    """Grow 10010 to exercise relocation and fill whole windows in other short scenes."""
    key = row["id"]
    widths = {"score": (24,), "location": (20, 20), "dialogue": (40, 40),
              "choice": (30,), "caption": (32,) * 4}
    if key.startswith("10010:") or key in {"10020:23", "10020:24", "10020:25", "10020:26", "90026:0"}:
        sizes = widths[row["box"]]
        if key.startswith("10010:") and row["box"] == "dialogue" and key != "10010:2":
            sizes = (40,) if len(data) < 26 else (40, 40)
        lines = [(tag + FILL)[:size-1] + "W" for size in sizes]
        if row["box"] == "choice":
            lines.append("")
        data = b"\n".join(map(latin.encode, lines)) + b"\t" * data.count(9)
    elif row["box"] == "dialogue" and max(map(len, lines)) > 40:
        # Reflow the unbroken JP runs. A few Japanese lines actually
        # exceed the surface by one cell. Reserve only two full rows.
        text = "".join(lines)[:80]
        lines = [text[:40], text[40:]]
        data = latin.encode(text) + b"\t" * data.count(9)
    return data, lines


def transform(exe, archive):
    latin.patch(exe)
    program = bytearray(exe.read_bytes())
    leaves = {p: b for p, b in tofarc.walk(archive)
              if p[:4] in {"0005", "0017", "0018", "0020", "0049", "0051", "0054", "0056", "1366"}}
    edits = {}
    stories = {}
    table = extract.japanese()
    listing = ["# id\tgroup\tjp\ten"]
    for row, tag, data, lines in markers():
        key = row["id"]
        original = table.encode(row["jp"])
        if key.startswith("exe:"):
            paths, start = [None], row["offset"]
        elif "@" in key:
            path, offset = key.split("@")
            paths, start = [path], int(offset)
            if "mirror" in row:
                paths.append(row["mirror"])
        else:
            paths = []
            name = key.split(":")[0]
            data, lines = stress(row, tag, data, lines)
            stories.setdefault(name, {})[key] = data
        for path in paths:
            buf = program if path is None else edits.setdefault(path, bytearray(leaves[path]))
            stop = start + len(original)
            assert buf[start:stop] == original and len(original) == len(data), key
            buf[start:stop] = data
        jp = row["jp"].replace("[tab]", "").replace("[cr]", "").replace("[n]", r"\n")
        if row["box"] in ("warning", "dialogue"):
            lines = [part for s in lines for part in ([s[i:i+40] for i in range(0, len(s), 40)] or [""])]
        if row["box"] in ("message", "imode"):
            # Original 21st cells run into the frame. Export the fully visible cells.
            jp = r"\n".join(s[:20] for s in jp.split(r"\n"))
        listing.append("\t".join([key, group(row), jp, r"\n".join(lines)]))
    for name, replacements in stories.items():
        path = "0005/" + name
        source = json.loads((ROOT / f"script/story/{name}.json").read_text(encoding="utf-8"))
        edits[path] = pack_story(leaves[path], source, replacements)
    assert len(listing) == 7817
    (OUT / "text.tsv").write_text("\n".join(listing) + "\n", encoding="utf-8")
    exe.write_bytes(program)
    return edits


def build_marker():
    build.check_rom.check()
    OUT.mkdir(exist_ok=True, parents=True)
    build._build_disc("cless", OUT, None, transform)


if __name__ == "__main__":
    build_marker()
