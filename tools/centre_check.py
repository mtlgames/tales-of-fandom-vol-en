"""Text meant to be centred is: every choice and place name of the story tour, and the prompts and buttons in BOXES.

    python -X utf8 tools/centre_check.py

Margins come from the skill's inkbox.py. Story text is drawn in cells of two letters, so a row can sit up to half a cell
off; the original itself sits 2 px to the left (its cells end in a blank column). A row passes when its middle is within
TOLERANCE px of the box's, less that offset. Rows are found by their ink inside the box, so none needs coordinates.
Exit 1 for a row off centre, running into the frame, or a box without ink.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

import story_tour
import textfit
from skill import SCRIPTS

sys.path.append(SCRIPTS)
import inkbox  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TOUR, SCREENS = ROOT / "work/qa/story_tour/en", ROOT / "work/qa/ui_tour/en"
TOLERANCE = 4
OFFSET = -2                      # the original's rows, measured on 30510:1 and 10010:0
CHOICE = (52, 216)               # inside the choice box: x, w; its rows are found (story_tour.panel)
PLACE = (20, 21, 116, 21)       # inside the place-name card: two lines start at one x and are centred as a block
WHITE, BLACK = (255, 255, 255), (16, 16, 16)
# scene/shot: [(x, y, w, h, ink colour)], each the inside of one button or prompt
BOXES = {
    "options_all/f001800": [(88, y, 144, 13, BLACK) for y in (21, 53, 81, 109, 137, 197)],
    "editor_cut/final": [(106, 37 + 28 * i, 108, 13, BLACK) for i in range(6)],
    "editor_cast1/final": [(84, 23 + 24 * i, 72, 13, BLACK) for i in range(7)],
    "editor_warning/final": [(62, 151, 60, 13, BLACK), (195, 151, 62, 13, BLACK)],
    "pause/final": [(120, y, 81, 13, WHITE) for y in (93, 113, 133)],
    "pause_jump/final": [(114, y, 93, 13, WHITE) for y in (83, 103, 123, 143)],
}


def rows(image, box, ink, diff):
    """The bands of ink in a box, as rects of the box's width."""
    width, _, bpp, lines = image
    x, y, w, h = box
    inked = [j for j in range(y, y + h)
             if any(max(abs(a - b) for a, b in zip(lines[j][i * bpp:i * bpp + 3], ink)) <= diff for i in range(x, x + w))]
    bands = []
    for j in inked:
        if bands and j - bands[-1][1] <= 2:
            bands[-1][1] = j
        else:
            bands.append([j, j])
    return [(x, top, w, bottom - top + 1) for top, bottom in bands]


def measure(image, name, box, ink, diff, offset, expected=None):
    if box is None:
        return [f"{name}: no box"]
    found = [r for r in rows(image, box, ink, diff) if r[3] > 2]
    out = [] if found and expected in (None, len(found)) else [f"{name}: {len(found)} rows of ink, not {expected}"]
    for rect in [box] if box == PLACE and found else found:
        left, right, *_ = inkbox.margins(image[3], image[2], rect, diff, None, ink)
        off = (left - right) / 2 - offset
        if abs(off) > TOLERANCE or min(left, right) < 2:
            out.append(f"{name}: row at y {rect[1]} is {off:+.1f} px off centre (margins {left}, {right})")
    return out


def check(job):
    path, kind, arg = job
    if not path.exists():
        return [f"{path.name}: no shot"]
    image = inkbox.read_png(str(path))
    if kind == "choice":
        with Image.open(path) as file:
            rgb = file.convert("RGB")
        found = story_tour.panel(rgb)
        if not found and story_tour.parchment(rgb):  # shown by the viewer, in the dialogue box: nothing to centre
            return []
        return measure(image, path.stem, found and (CHOICE[0], found[0], CHOICE[1], found[1]), WHITE, 60, OFFSET, arg)
    if kind == "location":
        return measure(image, path.stem, PLACE, BLACK, 50, OFFSET, arg)
    return [m for x, y, w, h, ink in arg for m in measure(image, f"{path.parent.name}/{path.stem}", (x, y, w, h), ink, 60, 0)]


def main():
    jobs = []
    for path in sorted((ROOT / "script/story").glob("*.json")):
        for row in json.loads(path.read_text(encoding="utf-8")):
            if row["status"] == "done" and row["box"] in ("choice", "location"):
                shot = TOUR / path.stem / f"{row['id'].replace(':', '_')}.png"
                count = None if row["box"] == "choice" else len(textfit.layout("location", row["en"]))
                jobs.append((shot, row["box"], count))
    jobs += [(SCREENS / f"{shot}.png", "boxes", boxes) for shot, boxes in BOXES.items()]
    with ProcessPoolExecutor(8) as pool:
        wrong = [m for found in pool.map(check, jobs, chunksize=16) for m in found]
    print(*wrong, sep="\n")
    print(f"{len(jobs)} shots, {len(wrong)} problems")
    return bool(wrong)


if __name__ == "__main__":
    sys.exit(main())
