"""Redraw the Japanese text inside the TIM images of TOF.BIN from gfx/*.tsv.

    python -X utf8 tools/gfx.py render [GROUP ..] [--out gfx/out]   draw the groups (gfx/<group>.tsv), before/after sheets
                                                                   as gfx/out/<group>_NN.png
    python -X utf8 tools/gfx.py check                              every image of gfx/survey.tsv is redrawn or ruled out,
                                                                   text fits, no pixel changes outside the rects

The build calls edits(leaves) and gets {leaf: new TIM bytes}. Images keep their size, palette and VRAM position. The
finished pictures hold original artwork, so gfx/out/ is not committed: gfx/*.tsv plus the dump regenerate them.

TSV columns, tab separated, # comments: leaf, rect, style, text, options
  leaf   TOF.BIN path as tofarc.walk names it (0051/0/0/2/1)
  rect   x,y,w,h: cleared, then the text is drawn inside it; "all" for the whole image
  style  a key of gfx/styles.json
  text   | breaks the line; "" only clears; Unicode is fine if the font has it
  options, space separated
    clear=auto|paper|left|none|#RRGGBB  left: each row takes the pixel just left of the rect (plates, gradient bars); auto (default): transparent, or the commonest colour when the image has none;
                                   paper: per pixel, the lightest nearby paper colour (sketches on white or toned paper)
    align=l|c|r  valign=t|m|b  size=N  angle=DEG  dx=N dy=N  min=0.6 (narrowest horizontal squeeze)  fill=#a,#b
    base=1         one baseline for every word drawn at this height (words the game sets side by side)
    turn=DEG       rect, clearing and text all rotated about the rect's centre, counterclockwise (tilted notes)
    wide=W from=X  the text belongs to a picture W pixels wide cut into several images; this one starts at X

gfx/survey.tsv covers every image: leaf name (a regular expression), "text" or "none", and what it shows.

Leaves 0021 and 0023 are packs the walker does not split: their images are named 0021#3478 (hex offset in the leaf).
"""
import argparse
import json
import math
import re
import struct
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter, ImageFont

import latin
import tofarc

ROOT = Path(__file__).resolve().parents[1]
GFX = ROOT / "gfx"
S = 4  # supersampling


class Tim:
    def __init__(self, blob):
        self.blob = blob
        self.bpp = (4, 8, 16, 24)[blob[4] & 3]
        if self.bpp > 8:
            raise ValueError("only palette images are supported")
        pos, self.palette = 8, []
        if blob[4] & 8:
            size, _, _, w, h = struct.unpack_from("<IHHHH", blob, pos)
            self.palette = struct.unpack_from(f"<{w * h}H", blob, pos + 12)
            pos += size
        _, _, _, vw, self.h = struct.unpack_from("<IHHHH", blob, pos)
        self.w, self.pos = vw * 16 // self.bpp, pos + 12
        raw = blob[self.pos:self.pos + vw * 2 * self.h]
        self.size = len(raw)
        self.index = bytearray(raw if self.bpp == 8 else (n for x in raw for n in (x & 15, x >> 4)))
        if not self.palette:
            raise ValueError("no palette")
        self.colours = self.palette[:1 << self.bpp]
        self.rgb = [((v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3) for v in self.colours]
        # colour word 0 is transparent on this GPU
        self.holes = {i for i, v in enumerate(self.colours) if v == 0}
        self.clear = min(self.holes, default=None)

    def image(self, back=(90, 0, 90)):
        im = Image.new("RGB", (self.w, self.h))
        im.putdata([back if i in self.holes else self.rgb[i] if i < len(self.rgb) else (0, 0, 0) for i in self.index])
        return im

    def bytes(self):
        raw = bytes(self.index) if self.bpp == 8 else bytes(a | b << 4 for a, b in zip(self.index[::2], self.index[1::2]))
        assert len(raw) == self.size
        return self.blob[:self.pos] + raw + self.blob[self.pos + self.size:]

    @lru_cache(None)
    def nearest(self, colour):
        best = min((sum(w * (a - b) ** 2 for w, a, b in zip((3, 6, 1), colour, c)), i)
                   for i, c in enumerate(self.rgb) if self.colours[i])
        return best[1]


@lru_cache(None)
def styles():
    return json.loads((GFX / "styles.json").read_text(encoding="utf-8"))


@lru_cache(None)
def font(name, size):
    return ImageFont.truetype(str(ROOT / "fonts" / name), size)


def pixel_mask(lines, scale=1):
    """The game's own 5x9 dialogue letters, for labels too small for an outline font."""
    face = latin.font()
    im = Image.new("L", (6 * max(map(len, lines)), 11 * len(lines)))
    for row, line in enumerate(lines):
        for n, c in enumerate(line):
            for y in range(11):
                bits = face[(ord(c) - 32) * 11 + y]
                for x in range(5):
                    if bits & (16 >> x):
                        im.putpixel((n * 6 + x, row * 11 + y), 255)
    return im.crop(im.getbbox())


def text_mask(lines, name, size, align, gap, stroke=0):
    """Ink mask at S times the final size, cropped to a box common to every stroke width."""
    f = font(name, round(size * S))
    pad = 12 * S
    up, down = f.getmetrics()
    step = round((up + down) * gap)
    boxes = [f.getlength(s) for s in lines]
    im = Image.new("L", (int(max(boxes)) + 2 * pad, step * (len(lines) - 1) + up + down + 2 * pad))
    d = ImageDraw.Draw(im)
    for n, (s, w) in enumerate(zip(lines, boxes)):
        x = pad + {"l": 0, "c": (max(boxes) - w) / 2, "r": max(boxes) - w}[align]
        d.text((x, pad + n * step), s, font=f, fill=255, stroke_width=round(stroke * S))
    return im


def gradient(size, colours, box):
    """Vertical blend of the colours over box's rows."""
    im = Image.new("RGB", (1, size[1]))
    top, bottom = box[1], max(box[3] - 1, box[1] + 1)
    stops = [ImageColor.getrgb(c) for c in colours]
    for y in range(size[1]):
        t = min(max((y - top) / (bottom - top), 0), 1) * (len(stops) - 1)
        i = min(int(t), len(stops) - 2) if len(stops) > 1 else 0
        a, b = stops[i], stops[min(i + 1, len(stops) - 1)]
        im.putpixel((0, y), tuple(round(p + (q - p) * (t - i)) for p, q in zip(a, b)))
    return im.resize(size)


def draw(text, style, opts, room):
    """RGBA picture of the text, no larger than room; raises when it can't fit."""
    st = dict(styles()[style])
    lines = text.split("|")
    fill = opts["fill"].split(",") if "fill" in opts else st["fill"]
    strokes = st.get("strokes", [])  # [[colour, px], ..] from the inside out, px measured from the ink
    if st["font"] == "pixel":
        ink = pixel_mask(lines)
        reach = max([round(px) for _, px in strokes], default=0)
        ink = ImageChops.offset(_extend(ink, reach), 0)
        out = Image.new("RGBA", ink.size)
        for colour, px in reversed(strokes):
            grown = ink.filter(ImageFilter.MaxFilter(2 * round(px) + 1)) if px >= 1 else ink
            out.paste(ImageColor.getrgb(colour) + (255,), (0, 0), grown)
        out.paste(gradient(ink.size, fill, ink.getbbox()).convert("RGBA"), (0, 0), ink)
        if out.width > room[0] or out.height > room[1]:
            raise ValueError(f"{text!r} is {out.size}, room {room}")
        return out
    size, least = float(opts.get("size", st["size"])), float(opts.get("min", st.get("min", 0.65)))
    smooth = st.get("smooth", True)
    while True:
        args = lines, st["font"], size, opts.get("align", "c"), st.get("gap", 0.9)
        ink = text_mask(*args)
        layers = [(gradient(ink.size, [colour], ink.getbbox()), text_mask(*args, px)) for colour, px in reversed(strokes)]
        layers.append((gradient(ink.size, fill, ink.getbbox()), ink))
        out = Image.new("RGBA", ink.size)
        for paint, mask in layers:
            # not alpha-weighted twice: paste, then join the alphas
            alpha = ImageChops.lighter(out.getchannel("A"), mask)
            out.paste(paint, (0, 0), mask)
            out.putalpha(alpha)
        if glow := st.get("glow"):
            halo = text_mask(*args, glow[1]).filter(ImageFilter.GaussianBlur(glow[1] * S * 0.6))
            back = Image.new("RGB", ink.size, "black")
            back.paste(ImageColor.getrgb(glow[0]), (0, 0), halo)
            back.paste(out.convert("RGB"), (0, 0), out.getchannel("A"))
            alpha = halo.point(lambda v: 255 if v > 24 else 0)
            back.putalpha(ImageChops.lighter(alpha, out.getchannel("A")))
            out = back
        if slant := st.get("slant"):
            w, h = out.size
            out = out.transform((round(w + h * slant), h), Image.Transform.AFFINE, (1, slant, -h * slant, 0, 1, 0),
                                Image.Resampling.BICUBIC)
        box = out.getchannel("A").getbbox()
        if "base" in opts:  # rows as tall as "Hy", so words drawn apart share a baseline
            tall = text_mask(["Hy"], *args[1:], max([px for _, px in strokes], default=0)).getbbox()
            box = box[0], tall[1], box[2], tall[3]
        out = out.crop(box)
        if angle := float(opts.get("angle", 0)):
            out = out.rotate(angle, Image.Resampling.BICUBIC, expand=True)
            out = out.crop(out.getchannel("A").getbbox())
        w, h = out.width / S, out.height / S
        squeeze = min(1, room[0] / w)
        if h <= room[1] + 0.5 and squeeze >= least:
            break
        size -= 0.5
        if size < st.get("floor", 6):
            raise ValueError(f"{text!r} in {style} does not fit {room}")
    final = max(1, min(room[0], round(w * squeeze))), max(1, min(room[1], round(h)))
    # premultiplied, so edges don't pick up the black behind transparent pixels
    small = out.convert("RGBa").resize(final, Image.Resampling.BOX).convert("RGBA")
    if not smooth:
        small.putalpha(small.getchannel("A").point(lambda v: 255 if v > 110 else 0))
    return small


def _extend(im, n):
    out = Image.new("L", (im.width + 2 * n, im.height + 2 * n))
    out.paste(im, (n, n))
    return out


def options(text):
    return dict(o.split("=", 1) for o in text.split())


def apply(tim, rect, style, text, opts):
    x0, y0, w, h = (0, 0, tim.w, tim.h) if rect == "all" else map(int, rect.split(","))
    if x0 < 0 or y0 < 0 or x0 + w > tim.w or y0 + h > tim.h:
        raise ValueError(f"rect {rect} outside {tim.w}x{tim.h}")
    mode = opts.get("clear", "auto")
    turn = math.radians(float(opts.get("turn", 0)))
    if turn:
        # the rect rotated about its centre, counterclockwise
        cx, cy, cos, sin = x0 + w / 2, y0 + h / 2, math.cos(turn), math.sin(turn)
        cells = [(x, y) for y in range(tim.h) for x in range(tim.w)
                 if abs((x - cx) * cos - (y - cy) * sin) <= w / 2 and abs((x - cx) * sin + (y - cy) * cos) <= h / 2]
    else:
        cells = [(x, y) for y in range(y0, y0 + h) for x in range(x0, x0 + w)]
    if mode != "none":
        if mode == "paper":
            paper(tim, cells)
        elif mode == "left":
            for x, y in cells:
                tim.index[y * tim.w + x] = tim.index[y * tim.w + x0 - 1]
        else:
            if mode.startswith("#"):
                i = tim.nearest(ImageColor.getrgb(mode))
            elif tim.clear is not None:
                i = tim.clear
            else:
                seen = [tim.index[y * tim.w + x] for x, y in cells]
                i = max(set(seen), key=seen.count)
            for x, y in cells:
                tim.index[y * tim.w + x] = i
    if not text:
        return
    canvas = int(opts.get("wide", w))
    pic = draw(text, style, opts, (canvas, h))
    px = x0 - int(opts.get("from", 0)) + int(opts.get("dx", 0))
    px += {"l": 0, "c": (canvas - pic.width) // 2, "r": canvas - pic.width}[opts.get("align", "c")]
    py = y0 + {"t": 0, "m": (h - pic.height) // 2, "b": h - pic.height}[opts.get("valign", "m")] + int(opts.get("dy", 0))
    allowed = set(cells)
    if turn:
        flat = Image.new("RGBA", (w, h))
        flat.paste(pic, (px - x0, py - y0))
        pic = flat.convert("RGBa").rotate(math.degrees(turn), Image.Resampling.BICUBIC, expand=True).convert("RGBA")
        px, py = round(cx - pic.width / 2), round(cy - pic.height / 2)
    for n, (r, g, b, a) in enumerate(pic.get_flattened_data()):
        x, y = px + n % pic.width, py + n // pic.width
        if (x, y) not in allowed or a < 20:
            continue
        at = y * tim.w + x
        under = tim.index[at]
        if under in tim.holes:
            if a >= 128:
                tim.index[at] = tim.nearest((r, g, b))
        else:
            c = tim.rgb[under]
            tim.index[at] = tim.nearest(tuple((p * a + q * (255 - a)) // 255 for p, q in zip((r, g, b), c)))


def paper(tim, cells):
    """Replace ink by the commonest light colour of the rect: sketches sit on plain paper."""
    seen = {}
    for x, y in cells:
        i = tim.index[y * tim.w + x]
        seen[i] = seen.get(i, 0) + 1
    fill = max(seen, key=lambda i: seen[i] * (sum(tim.rgb[i]) > 330))
    for x, y in cells:
        tim.index[y * tim.w + x] = fill


def rows(group):
    out = []
    for n, line in enumerate((GFX / f"{group}.tsv").read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        cells = line.split("\t")
        if len(cells) in (3, 4):  # editors drop trailing empty columns
            cells += [""] * (5 - len(cells))
        if len(cells) != 5:
            raise ValueError(f"{group}.tsv:{n}: {len(cells)} columns")
        out.append((n, *cells))
    return out


def groups():
    return sorted(p.stem for p in GFX.glob("*.tsv") if p.stem != "survey")


def render(group, leaves):
    """{leaf: (original Tim, new Tim)}, [problems]"""
    done, bad = {}, []
    for n, leaf, rect, style, text, opts in rows(group):
        if leaf not in leaves:
            bad.append(f"{group}.tsv:{n}: no TIM {leaf}")
            continue
        if leaf not in done:
            done[leaf] = Tim(leaves[leaf]), Tim(leaves[leaf])
        try:
            apply(done[leaf][1], rect, style, text, options(opts))
        except (ValueError, KeyError) as e:
            bad.append(f"{group}.tsv:{n}: {leaf}: {type(e).__name__} {e}")
    return done, bad


PACKS = {  # leaf: offsets of the images with text inside it
    "0021": (0x3478, 0x3C38, 0x3FD4, 0x5A04, 0x63A4),
    "0023": (0x5C, 0x6F8, 0x9B8, 0x2708, 0x2BC8, 0x3088, 0x3548, 0x3A08, 0x3EC8, 0x4388),
}


def tim_size(blob):
    """Bytes of the TIM that starts blob: header, palette block, pixel block."""
    pos = 8
    if blob[4] & 8:
        pos += struct.unpack_from("<I", blob, pos)[0]
    return pos + struct.unpack_from("<I", blob, pos)[0]


def all_leaves(archive=None):
    out = {}
    for p, b in tofarc.walk(archive or tofarc.TOF.read_bytes()):
        if tofarc.is_tim(b):
            out[p] = b
        for at in PACKS.get(p, ()):
            assert tofarc.is_tim(b[at:]), f"{p}#{at:x}"
            out[f"{p}#{at:x}"] = b[at:at + tim_size(b[at:])]
    return out


def edits(leaves):
    """New bytes for every redrawn TIM and for each byte-identical copy of it elsewhere in the archive. A name with
    # is an image inside a pack leaf: the build writes it at that hex offset."""
    copies, out = {}, {}
    for path, blob in leaves.items():
        copies.setdefault(blob, []).append(path)
    for group in groups():
        done, bad = render(group, leaves)
        if bad:
            raise ValueError("\n".join(bad))
        for leaf, (_, new) in done.items():
            for path in copies[leaves[leaf]]:
                if path in out:
                    raise ValueError(f"{path} redrawn twice")
                out[path] = new.bytes()
    return out


def sheet(done, group, out):
    """Original above English, 2x (1x for the 640x480 art), several per page."""
    page, x, y, row, n = None, 0, 0, 0, 0

    def flush():
        nonlocal n
        if page:
            page.crop((0, 0, 1300, y + row)).save(out / f"{group}_{n:02d}.png")
            n += 1

    for leaf, (old, new) in done.items():
        z = 1 if old.w > 400 else 2
        pics = [t.image().resize((t.w * z, t.h * z), 0) for t in (old, new)]
        side = z == 1
        w = (pics[0].width * (2 if side else 1)) + 6
        h = pics[0].height * (1 if side else 2) + 18
        w = max(w, 7 * len(leaf) + 6)
        if page and x + w > 1300:
            x, y, row = 0, y + row, 0
        if page is None or y + h > 1000:
            flush()
            page, x, y, row = Image.new("RGB", (1300, 1000), (60, 60, 60)), 0, 0, 0
        ImageDraw.Draw(page).text((x + 2, y), leaf, fill=(0, 255, 0))
        page.paste(pics[0], (x, y + 12))
        page.paste(pics[1], (x + pics[0].width + 2, y + 12) if side else (x, y + 14 + pics[0].height))
        x, row = x + w, max(row, h)
    flush()
    return n


def check_group(group):
    done, bad = render(group, all_leaves())
    return group, bad, {leaf: old.index != new.index for leaf, (old, new) in done.items()}


def check():
    leaves, bad = all_leaves(), []
    drawn = {}
    with ProcessPoolExecutor(4) as pool:
        for group, problems, done in pool.map(check_group, groups()):
            bad += problems
            for leaf, changed in done.items():
                if leaf in drawn:
                    bad.append(f"{leaf}: in {drawn[leaf]} and {group}")
                drawn[leaf] = group
                if not changed:
                    bad.append(f"{leaf}: unchanged")
    english = {leaves[leaf] for leaf in drawn}  # byte-identical copies are redrawn with them (edits)
    ruled = []
    for line in (GFX / "survey.tsv").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            pattern, state, note = line.split("\t")
            hits = [p for p in leaves if re.fullmatch(pattern, p)]
            if not hits:
                bad.append(f"survey.tsv: {pattern} matches no image")
            if state == "text":
                bad += [f"{p}: Japanese text not redrawn ({note})" for p in hits if leaves[p] not in english]
            elif state == "none" and note:
                bad += [f"{p}: redrawn, but survey.tsv says it has no Japanese" for p in hits if p in drawn]
                ruled += hits
            else:
                bad.append(f"survey.tsv: {pattern}: state {state!r} needs a note")
    bad += [f"{p}: not surveyed" for p in leaves if leaves[p] not in english and p not in ruled]
    print(f"{len(drawn)} images redrawn, {len(leaves)} in the game, {len(bad)} problems")
    print("\n".join(bad[:60]))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["render", "check"])
    ap.add_argument("groups", nargs="*")
    ap.add_argument("--out", default=str(GFX / "out"))
    a = ap.parse_args()
    if a.cmd == "check":
        return check()
    leaves, out, failed = all_leaves(), Path(a.out), 0
    out.mkdir(parents=True, exist_ok=True)
    for group in a.groups or groups():
        done, bad = render(group, leaves)
        for old in out.glob(f"{group}_[0-9][0-9].png"):
            old.unlink()
        print(f"{group}: {len(done)} images, {sheet(done, group, out)} sheets in {out}")
        print("".join(f"  {b}\n" for b in bad), end="")
        failed += bool(bad)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
