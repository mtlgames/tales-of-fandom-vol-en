"""Dialogue lines whose English runs under a portrait or an emotion icon where the Japanese does not.

    python -X utf8 tools/covered.py [--all]

The scripts place portraits partly over the dialogue box, clear of the Japanese that shows with them; a longer English row
can end under one. Reads the finished story tour (both discs), so it sees each line as it stands once typed out. A cell is
covered when the parchment behind it is gone. Prints id, the covered letters in [ ], and the row's room; --all also lists
lines whose Japanese is covered too (the original's own staging). Exit 1 for lines that lose more letters than the
original does and are not listed in docs/covered_ok.tsv (id, reason).
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

import textfit

ROOT = Path(__file__).resolve().parents[1]
TOUR = ROOT / "work/qa/story_tour"
KEPT = ROOT / "docs/covered_ok.tsv"
LEFT, ROWS = 39, (20, 32)  # x of the first letter, y of the two rows
HEIGHT = 11


def covered(path, rows, cell):
    """For each row, the indexes of its letters that something hides."""
    with Image.open(path) as file:
        px = file.convert("RGB").load()
    out = []
    for text, y in zip(rows, ROWS):
        hidden = []
        for i, letter in enumerate(text):
            points = [px[x, j] for x in range(LEFT + cell * i, LEFT + cell * (i + 1)) for j in range(y, y + HEIGHT)]
            ground = sum(140 < r < 180 and 115 < g < 155 and 60 < b < 105 or max(r, g, b) < 12 for r, g, b in points)
            if letter not in " 　" and ground < len(points) * 0.55:
                hidden.append(i)
        out.append(hidden)
    return out


def check(job):
    name, en, jp = job
    shots = [TOUR / disc / name.split(":")[0] / f"{name.replace(':', '_')}.png" for disc in ("en", "jp")]
    if not all(s.exists() for s in shots):
        return None
    english, japanese = textfit.layout("dialogue", en), [r[:20] for r in textfit.CODE.sub("", jp).split("[n]")]
    lost = covered(shots[0], english, 6)
    if sum(map(len, lost)) > 60 * 0.8:  # a line the tour shot in the dark
        return None
    return name, english, lost, sum(map(len, covered(shots[1], japanese, 12)))


def main():
    jobs = [(row["id"], row["en"], row["jp"]) for path in sorted((ROOT / "script/story").glob("*.json"))
            for row in json.loads(path.read_text(encoding="utf-8")) if row["box"] == "dialogue" and row["en"]]
    kept = {line.split("\t")[0] for line in KEPT.read_text(encoding="utf-8").splitlines()} if KEPT.exists() else set()
    with ProcessPoolExecutor(8) as pool:
        results = [r for r in pool.map(check, jobs, chunksize=100) if r]
    bad = 0
    for name, rows, lost, japanese in results:
        letters = sum(map(len, lost))
        worse = letters > 2 * japanese and letters > 1
        if letters and (worse and name not in kept or "--all" in sys.argv):
            bad += worse and name not in kept
            shown = [" ".join("".join(f"[{c}]" if i in hidden else c for i, c in enumerate(row)).replace("][", "").split())
                     for row, hidden in zip(rows, lost)]
            print(name, f"en {letters} jp {japanese}", " / ".join(shown), sep="\t")
    print(f"{len(results)} lines, {bad} with letters hidden that the original keeps clear")
    return bool(bad)


if __name__ == "__main__":
    raise SystemExit(main())
