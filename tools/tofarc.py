"""Read and rebuild TOF.BIN, the game's one data archive (docs/re/archive.md).

    python -X utf8 tools/tofarc.py list              one line per top-level entry
    python -X utf8 tools/tofarc.py text [--all]      Shift-JIS text with kana, by entry path
    python -X utf8 tools/tofarc.py tims OUTDIR       every TIM image as a PNG, plus index.tsv (needs Pillow)

`walk()` yields (path, bytes) for every leaf. `repack()` accepts edits keyed by those paths.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOF = ROOT / "work/cless/tree/TOF.BIN"
SECTOR = 0x800
ID_PAKS = {"0005", "0007", "0009"}


def top(data):
    """u32 header sectors, u32 count, count sector offsets relative to the end of the header."""
    hs, n = struct.unpack_from("<II", data)
    offs = [(hs + s) * SECTOR for s in struct.unpack_from(f"<{n}I", data, 8)] + [len(data)]
    return [data[a:b] for a, b in zip(offs, offs[1:])]


def idpak(blob):
    """u32 count, count (u32 id, u32 offset) pairs; the last pair closes the list."""
    if len(blob) < 24:
        return None
    n = struct.unpack_from("<I", blob)[0]
    if not 2 <= n <= 2000 or 4 + 8 * n > len(blob):
        return None
    pairs = [struct.unpack_from("<II", blob, 4 + 8 * i) for i in range(n)]
    offs = [o for _, o in pairs]
    ids = [i for i, _ in pairs[:-1]]
    if offs != sorted(offs) or offs[0] < 4 + 8 * n or offs[-1] > len(blob) or any(o % 4 for o in offs):
        return None
    if ids != sorted(set(ids)):
        return None
    return [(str(i), blob[a:b]) for (i, a), (_, b) in zip(pairs, pairs[1:])]


def _offset_members(blob):
    """u32 count, count u32 offsets, sometimes then an end-of-data word; padding up to the first file.

    The gap up to a 16-byte aligned first file may hold junk.
    """
    if len(blob) < 12:
        return None
    n = struct.unpack_from("<I", blob)[0]
    head = 4 + 4 * n
    if not 1 <= n <= 2000 or head > len(blob):
        return None
    offs = list(struct.unpack_from(f"<{n}I", blob, 4))
    first = offs[0]
    if not head <= first <= head + 0x800:
        return None
    if any(o % 4 or o > len(blob) for o in offs) or offs != sorted(offs):
        return None
    gap = blob[head:first]
    end = struct.unpack_from("<I", gap)[0] if len(gap) >= 4 else 0
    has_end = offs[-1] <= end <= len(blob)
    if first != (head + 15) & ~15 and any(gap) and not (has_end and not any(gap[4:])):
        return None
    # Some paks have an end word before the padding. Entry 0032 has junk there.
    stop = end if has_end else len(blob)
    kids = [(str(i), blob[a:b]) for i, (a, b) in enumerate(zip(offs, offs[1:] + [stop]))]
    return kids, head if has_end else None


def offpak(blob):
    members = _offset_members(blob)
    return members[0] if members else None


def children(blob):
    # Six three-file sound banks also pass the id heuristic.
    return offpak(blob) or idpak(blob)


def _members(path, blob):
    """Child files and the location of the end word (if present), or None for a leaf."""
    if path.count("/") >= 4 or path.startswith("0005/"):
        return None  # A script header can look like a one-file offset pak.
    if path in ID_PAKS:
        kids = idpak(blob)
        if kids is None:
            raise ValueError(f"{path}: invalid id pak")
        return kids, 8 + 8 * len(kids)
    return _offset_members(blob)


def walk(data):
    def rec(path, blob):
        members = _members(path, blob)
        if members is None:
            yield path, blob
            return
        kids, _ = members
        for name, sub in kids:
            yield from rec(f"{path}/{name}", sub)

    for i, blob in enumerate(top(data)):
        yield from rec(f"{i:04d}", blob)


def fit(entry, size):
    """A rebuilt top entry in as few sectors as possible: padding after its end makes room, or is put back."""
    spare = len(entry) - len(entry.rstrip(b"\0"))
    if len(entry) > size:
        entry = entry[:len(entry) - min(len(entry) - size, max(spare - 4, 0))]
    return bytes(entry).ljust(max(size, (len(entry) + SECTOR - 1) // SECTOR * SECTOR), b"\0")


def repack(data, edits=None, resize=False):
    """Rebuild all tables from member sizes. Preserve gaps, closing IDs and trailing bytes.

    Leaves keep their size unless resize is set (the English build): a top entry then keeps its sector count where its
    padding allows.
    """
    pending = dict(edits or {})

    def rec(path, blob):
        members = _members(path, blob)
        if members is None:
            result = pending.pop(path, blob)
            if len(result) != len(blob) and not resize:
                raise ValueError(f"{path}: expected {len(blob)} bytes, got {len(result)}")
            return result

        kids, end_word = members
        ids = path in ID_PAKS
        first = struct.unpack_from("<I", blob, 8 if ids else 4)[0]
        out = bytearray(blob[:first])
        struct.pack_into("<I", out, 0, len(kids) + int(ids))
        for i, (name, sub) in enumerate(kids):
            if ids:
                struct.pack_into("<II", out, 4 + 8 * i, int(name), len(out))
            else:
                struct.pack_into("<I", out, 4 + 4 * i, len(out))
            out.extend(rec(f"{path}/{name}", sub))

        if end_word is not None:
            original_end = struct.unpack_from("<I", blob, end_word)[0]
            struct.pack_into("<I", out, end_word, len(out))
            out.extend(blob[original_end:])
        return out

    entries = top(data)
    hs, _, start = struct.unpack_from("<III", data)
    out = bytearray(data[:(hs + start) * SECTOR])
    struct.pack_into("<II", out, 0, hs, len(entries))
    for i, blob in enumerate(entries):
        struct.pack_into("<I", out, 8 + 4 * i, len(out) // SECTOR - hs)
        entry = rec(f"{i:04d}", blob)
        out.extend(fit(entry, len(blob)) if len(entry) != len(blob) else entry)
    if pending:
        raise ValueError(f"unknown TOF.BIN leaves: {sorted(pending)}")
    return bytes(out)


def is_tim(b):
    return len(b) > 20 and b[:4] == b"\x10\0\0\0" and b[4] in (0, 1, 2, 3, 8, 9) and b[5:8] == b"\0\0\0"


SJIS = re.compile(rb"(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\n]){2,}(?=\x00)")
KANA = re.compile("[ぁ-ゖァ-ヺ]{2,}")


def strings(blob):
    """(offset, text) for every NUL-terminated Shift-JIS run that holds two kana in a row."""
    for m in SJIS.finditer(blob):
        try:
            s = m.group().decode("cp932")
        except UnicodeDecodeError:
            continue
        if KANA.search(s):
            yield m.start(), s


def tim_images(b):
    """(width, height, bpp, PIL image with the first palette) for one TIM."""
    from PIL import Image

    flags = b[4]
    bpp = (4, 8, 16, 24)[flags & 3]
    pos, pal = 8, None
    rgb = lambda v: ((v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3)
    if flags & 8:
        size, _, _, pw, _ = struct.unpack_from("<IHHHH", b, pos)
        pal = [rgb(v) for v in struct.unpack_from(f"<{pw}H", b, pos + 12)]
        pos += size
    _, _, _, vw, h = struct.unpack_from("<IHHHH", b, pos)
    pix = b[pos + 12: pos + 12 + vw * 2 * h]
    w = vw * 16 // bpp
    if not w or not h or len(pix) < vw * 2 * h:
        return None
    if bpp == 16:
        px = [rgb(v) for v in struct.unpack_from(f"<{w * h}H", pix)]
    else:
        idx = pix if bpp == 8 else bytes(n for x in pix for n in (x & 15, x >> 4))
        if pal is None or len(set(pal[: 1 << bpp])) == 1:
            pal = [(i * 255 // ((1 << bpp) - 1),) * 3 for i in range(1 << bpp)]
        px = [pal[i] if i < len(pal) else (0, 0, 0) for i in idx[: w * h]]
    im = Image.new("RGB", (w, h))
    im.putdata(px)
    return w, h, bpp, im


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["list", "text", "tims"])
    ap.add_argument("out", nargs="?")
    ap.add_argument("--all", action="store_true", help="text: print every string, not one sample per group")
    ap.add_argument("--tof", default=str(TOF))
    a = ap.parse_args()
    data = Path(a.tof).read_bytes()
    if a.cmd == "list":
        for i, b in enumerate(top(data)):
            kids = children(b)
            kind = "empty" if not b else "zero" if not any(b) else "tim" if is_tim(b) else \
                f"pak[{len(kids)}]" if kids else b[:4].hex()
            print(i, len(b), kind)
    elif a.cmd == "text":
        groups = {}
        for path, b in walk(data):
            found = [] if is_tim(b) else list(strings(b))
            if a.all:
                for off, s in found:
                    print(f"{path}\t{off:#x}\t{s!r}")
            elif found:
                g = groups.setdefault(path.split("/")[0], [0, 0, path, found[0][1]])
                g[0] += 1
                g[1] += len(found)
        for k, (files, count, path, sample) in groups.items():
            print(f"{k}\tfiles={files}\tstrings={count}\t{path}\t{sample[:40]!r}")
    else:
        out = Path(a.out or ROOT / "work/tims")
        out.mkdir(parents=True, exist_ok=True)
        seen = {}
        with open(out / "index.tsv", "w", encoding="utf-8", newline="\n") as idx:
            for path, b in walk(data):
                if not is_tim(b):
                    continue
                first = seen.setdefault(b, path)
                if first != path:
                    idx.write(f"{path}\tsame as {first}\n")
                    continue
                try:
                    r = tim_images(b)
                except struct.error:
                    r = None
                if r is None:
                    idx.write(f"{path}\tunreadable\n")
                    continue
                w, h, bpp, im = r
                name = path.replace("/", "-") + ".png"
                im.save(out / name)
                idx.write(f"{path}\t{name}\t{w}x{h}\t{bpp}bpp\n")
        print(len(seen), "unique TIMs in", out, file=sys.stderr)


if __name__ == "__main__":
    main()
