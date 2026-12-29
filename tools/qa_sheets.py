"""Contact sheets for the visual review: every tile is one shot, English on the left, the original disc's twin on the right.

    python -X utf8 tools/story_tour.py; python -X utf8 tools/story_tour.py --jp     (tools/ui_tour.py the same)
    python -X utf8 tools/qa_sheets.py [story] [ui]

work/qa/sheets/story/text_NNN.png    dialogue, the text box at twice its size, 16 lines a sheet in script order
work/qa/sheets/story/other_NNN.png   choices, places and captions, whole screens
work/qa/sheets/ui/<scene>_N.png      the menus: each distinct screen of a scene, at twice its size (long lists at 1:1)
A line always keeps its place, so a new tour changes only the sheets whose shots changed. Exit 1 if a shot is missing.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

import ui_tour

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / "work/qa"
OUT = QA / "sheets"
TEXT = (24, 14, 296, 50)  # the dialogue box
LABEL, GAP = 12, 4
MOST = 30  # screens of one scene
SMALL = ("gallery", "messages", "menus", "names")


def tile(name, english, japanese, box=None, zoom=1):
    """A labelled pair; a missing English shot is a red box."""
    images = []
    for path in (english, japanese):
        if path.exists():
            with Image.open(path) as image:
                image = image.convert("RGB")
            image = image.crop(box) if box else image
        else:
            image = Image.new("RGB", images[0].size if images else (320, 240), (160, 0, 0) if path == english else (60, 60, 60))
        images.append(image)
    images = [i.resize((i.width * zoom, i.height * zoom), Image.Resampling.NEAREST) for i in images]
    out = Image.new("RGB", (sum(i.width for i in images) + GAP, max(i.height for i in images) + LABEL), (40, 0, 60))
    ImageDraw.Draw(out).text((2, 0), name, fill=(255, 255, 0))
    out.paste(images[0], (0, LABEL))
    out.paste(images[1], (images[0].width + GAP, LABEL))
    return out


def sheet(path, tiles, columns):
    """tiles: arguments of tile()."""
    images = [tile(*t) for t in tiles]
    width, height = max(i.width for i in images) + 2 * GAP, max(i.height for i in images) + GAP
    rows = -(-len(images) // columns)
    out = Image.new("RGB", (width * columns, height * rows), (40, 0, 60))
    for i, image in enumerate(images):
        out.paste(image, (i % columns * width, i // columns * height))
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path)


def story():
    text, other = [], []
    for path in sorted((ROOT / "script/story").glob("*.json")):
        for row in json.loads(path.read_text(encoding="utf-8")):
            if row["status"] == "blank" or row["box"] == "score":
                continue
            shot = f"{path.stem}/{row['id'].replace(':', '_')}.png"
            pair = row["id"], QA / "story_tour/en" / shot, QA / "story_tour/jp" / shot
            text.append((*pair, TEXT, 2)) if row["box"] == "dialogue" else other.append(pair)
    return ([(OUT / f"story/text_{i // 16:03}.png", text[i:i + 16], 1) for i in range(0, len(text), 16)]
            + [(OUT / f"story/other_{i // 8:03}.png", other[i:i + 8], 2) for i in range(0, len(other), 8)])


def differ(a, b):
    """The share of pixels that differ clearly."""
    if a.size != b.size:
        return 1.0
    return sum(ImageChops.difference(a, b).histogram()[48:]) / (a.width * a.height)


def screens(folder):
    """The distinct shots of a scene, without those in the middle of a fade."""
    paths = sorted(p for p in folder.glob("*.png") if p.stem != "final")
    images = [Image.open(p).convert("L") for p in paths]
    kept = []
    for i, image in enumerate(images):
        low, high = image.getextrema()
        around = [differ(image, images[j]) for j in (i - 1, i + 1) if 0 <= j < len(images)]
        if high - low < 40 or len(around) == 2 and min(around) > 0.6:
            continue
        if all(differ(image, other) > 0.0012 for _, other in kept):
            kept.append((paths[i], image))
    step = max(1, -(-len(kept) // MOST))
    return [p for p, _ in kept][::step]


def scene(name):
    small = name.startswith(SMALL)
    english, japanese = QA / "ui_tour/en" / name, QA / "ui_tour/jp" / name
    tiles = [(f"{name} {p.stem}", p, japanese / p.name, None, 1) for p in screens(english)]
    if not tiles:
        return [(OUT / f"ui/{name}_0.png", [(name, english / "missing", japanese / "missing")], 1)]
    if not small and "picture" not in name:
        tiles = [(*t[:4], 2) for t in tiles]
    size, columns = (8, 2) if small else (2 if "picture" in name else 3, 1)
    return [(OUT / f"ui/{name}_{i // size}.png", tiles[i:i + size], columns) for i in range(0, len(tiles), size)]


def main(parts):
    with ProcessPoolExecutor(8) as pool:
        jobs = story() if "story" in parts else []
        if "ui" in parts:
            jobs += [job for found in pool.map(scene, ui_tour.scenes()) for job in found]
        for part in parts:
            wanted = {job[0] for job in jobs}
            for old in (OUT / part).glob("*.png"):
                if old not in wanted:
                    old.unlink()
        list(pool.map(sheet, *zip(*jobs), chunksize=4))
    missing = [t[0] for _, tiles, _ in jobs for t in tiles if not t[1].exists()]
    print(f"{len(jobs)} sheets in {OUT}, {sum(len(tiles) for _, tiles, _ in jobs)} tiles; missing: {' '.join(missing) or 'none'}")
    return bool(missing)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:] or ["story", "ui"]))
