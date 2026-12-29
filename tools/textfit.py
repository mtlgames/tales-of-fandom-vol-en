"""Line layout of the English text, shared by batches.py and the build.

Every glyph is 6 px wide, so widths are character counts. docs/boxes.tsv holds the measured limit of each layout.
`en` in script/ is stored without wrap breaks: [n] marks only a break the text needs (a list item, a card line)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WIDTH = {g: int(w) for g, _, w, *_ in
         (s.split("\t") for s in (ROOT / "docs/boxes.tsv").read_text(encoding="utf-8").splitlines()
          if s and not s.startswith("#"))}
for g in ("card", "card-prefix", "new"):  # boxes.tsv counts cells; insert.py writes these full-width, two each
    WIDTH[g] //= 2
ROWS = {"dialogue": 2, "location": 2, "caption": 4, "warning": 5}  # wrapped here; one row anywhere else
FIXED = {"choice", "pause"}  # [n] separates menu items: as many as the Japanese
CODE = re.compile(r"\[(?:tab|cr)\]")


def wrap(text, width):
    """Fewest rows, then the most even ones, so no row is left with a single short word."""
    words = text.split()
    if not words:
        return [""]
    best = {len(words): (0, 0, None)}  # start word -> (rows, cost, next start)
    for i in range(len(words) - 1, -1, -1):
        size, options = -1, []
        for j in range(i + 1, len(words) + 1):
            size += len(words[j - 1]) + 1
            if size > width and j > i + 1:
                break
            rows, cost, _ = best[j]
            options.append((rows + 1, cost + max(0, width - size) ** 2, j))
        best[i] = min(options)
    out, i = [], 0
    while i < len(words):
        j = best[i][2]
        out.append(" ".join(words[i:j]))
        i = j
    return out


def layout(group, en):
    """The rows as the box shows them."""
    parts = CODE.sub("", en).split("[n]")
    if group in ROWS or group == "imode":
        return [row for part in parts for row in wrap(part, WIDTH[group])]
    return parts


def problems(group, jp, en):
    rows, out = layout(group, en), []
    limit = WIDTH[group]
    if (longest := max(map(len, rows))) > limit:
        out.append(f"row of {longest}, the {group} box holds {limit}")
    if group in FIXED:
        items = len(CODE.sub("", jp).split("[n]"))
        if len(rows) != items:
            out.append(f"{len(rows)} items, JP has {items}")
    elif group != "imode" and len(rows) > ROWS.get(group, 1):
        out.append(f"{len(rows)} rows of {limit}, the {group} box holds {ROWS.get(group, 1)}")
    return out
