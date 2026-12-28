"""Render the game's font out of the EXE (docs/re/text.md).

    python -X utf8 tools/font.py OUT.png [ADDR COUNT]     default: the kana and symbol block

A glyph is 11 rows of one little-endian halfword; the 12 mask words at MASKS give the bit of each pixel, left to
right. Needs Pillow. Read-only.
"""
import struct
import sys
from pathlib import Path

EXE = Path(__file__).resolve().parent.parent / "work/cless/tree/SLPS_033.75"
BASE = 0x80010000 - 0x800          # address of file offset 0
GLYPH = 22
MASKS = 0x800FA4A0
BLOCKS = {"kana": 0x800E777C, "kanji": 0x800EA484, "extra": 0x800FA354}


def main():
    from PIL import Image

    exe = EXE.read_bytes()
    out = sys.argv[1]
    addr = int(sys.argv[2], 16) if len(sys.argv) > 2 else BLOCKS["kana"]
    count = int(sys.argv[3]) if len(sys.argv) > 3 else (BLOCKS["kanji"] - BLOCKS["kana"]) // GLYPH
    masks = struct.unpack_from("<12H", exe, MASKS - BASE)
    cols = 32
    im = Image.new("L", (cols * 13 + 1, (count + cols - 1) // cols * 12 + 1), 40)
    for i in range(count):
        rows = struct.unpack_from("<11H", exe, addr - BASE + i * GLYPH)
        x0, y0 = i % cols * 13 + 1, i // cols * 12 + 1
        for y, row in enumerate(rows):
            for x, m in enumerate(masks):
                im.putpixel((x0 + x, y0 + y), 255 if row & m else 0)
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save(out)
    print(f"{count} glyphs at {addr:#x}; masks {[hex(m) for m in masks]}")


if __name__ == "__main__":
    main()
