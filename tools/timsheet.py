"""Pack the small TIMs from `tofarc.py tims` into labelled sheets for the graphics-text survey.

    python -X utf8 tools/timsheet.py work/tims work/sweep        -> work/sweep/small_NN.png

Images are labelled with their entry path. Needs Pillow.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

W, H = 1000, 1400


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rows = [line.split("\t") for line in (src / "index.tsv").read_text(encoding="utf-8").splitlines()]
    sheet, x, y, line_h, n = None, 0, 0, 0, 0

    def flush():
        nonlocal n
        if sheet:
            sheet.save(out / f"small_{n:02d}.png")
            n += 1

    for row in rows:
        if len(row) < 3 or row[2] == "640x480":
            continue
        im = Image.open(src / row[1])
        if im.width > W:
            im = im.resize((W, im.height * W // im.width))
        label = row[1][:-4]
        cw, ch = max(im.width, 6 * len(label)) + 6, im.height + 16
        if sheet and x + cw > W:
            x, y, line_h = 0, y + line_h, 0
        if sheet is None or y + ch > H:
            flush()
            sheet, x, y, line_h = Image.new("RGB", (W, H), (60, 0, 60)), 0, 0, 0
        draw = ImageDraw.Draw(sheet)
        draw.text((x + 2, y), label, fill=(0, 255, 0))
        sheet.paste(im, (x + 2, y + 12))
        x, line_h = x + cw, max(line_h, ch)
    flush()
    print(n, "sheets in", out)


if __name__ == "__main__":
    main()
