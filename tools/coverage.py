"""Text coverage from the tours' draw logs: which English strings the game drew, and that it drew what script/ says.

    python -X utf8 tools/coverage.py

Reads work/qa/story_tour/en and work/qa/ui_tour/en (textlog.lua: every row of glyph cells). Writes work/qa/cover/strings.tsv
(each string with a number for an address) and one log per tour folder with "TEXT <number>" lines, then runs the skill's
textcover.py on them with docs/text_unshown.tsv, the strings no screen of the game can show, with reasons.
A string counts as drawn when all its rows were, letter for letter: a story line in its own script, right after the game
fetched it; anything else on any screen. Exit 1 for a string never drawn or drawn wrong.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import build
import marker
import story_tour
import textfit
import tofarc
from skill import SCRIPTS

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / "work/qa"
OUT = QA / "cover"
WAIVED = ROOT / "docs/text_unshown.tsv"


def decode(data):
    """The letters of a row of glyph cells; anything that is not a Latin pair is a gap."""
    out = ""
    cells = bytes.fromhex(data[:len(data) // 4 * 4])  # a stopped run can leave its last line half written
    for lo, hi in zip(cells[::2], cells[1::2]):  # logged as the game loads them, low byte first
        y = lo - (0x40 if lo < 0xA0 else 0xA0)
        if 0xA0 <= hi < 0xD0 and 0 <= y < 95:
            out += chr(32 + (hi - 0xA0) * 2 + (lo >= 0xA0)) + chr(32 + y)
        else:  # full-width Latin (memory card titles)
            wide = ord(bytes([hi, lo]).decode("cp932", "replace")[0])
            out += " " if wide == 0x3000 else chr(wide - 0xFEE0) if 0xFF01 <= wide <= 0xFF5E else "\0"
    return out


def rows_of(row):
    """The rows a string draws, without the padding of its field."""
    return [text for line in textfit.layout(marker.group(row), row["en"]) if (text := line.strip())]


def tour_logs(folder):
    return sorted(folder.rglob("log.txt"))


def events(paths):
    """(kind, fields) of every ROW and LINE."""
    for path in paths:
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            kind, *fields = line.split()
            if kind in ("ROW", "LINE"):
                yield kind, fields


def story(name, rows, blob, folder):
    """({ids drawn}, [lines drawn wrong]) of one script."""
    offsets = {}
    for row in rows:
        for site in row["ptr"] if isinstance(row["ptr"], list) else [row["ptr"]]:
            if row["status"] == "done" and row["box"] != "score":
                offsets[int.from_bytes(blob[site:site + 4], "little")] = row
    drawn, wrong, now, text, everything = set(), {}, None, [], []

    def close():
        if now is None or not text:
            return
        want = [" ".join(r.split()) for r in rows_of(now)]
        have = [" ".join(t.split()) for t in text if t.strip()]
        if "".join(have).replace(" ", "").startswith("".join(want).replace(" ", "")):  # the log can split a row in two
            drawn.add(now["id"])
        else:
            wrong[now["id"]] = f"{now['id']}: script {want}, drawn {have[:4]}"

    for kind, fields in events(tour_logs(folder) + tour_logs(QA / "ui_tour/en" / ("score" + name))):
        if kind == "LINE":
            close()
            now = offsets.get(int(fields[2], 16)) if fields[1] == name else None
            text = []
        elif len(fields) == 3:
            text.append(decode(fields[2]))
            everything.append(text[-1])
    close()
    shown = "\n".join(everything)
    drawn |= {r["id"] for r in rows if r["box"] == "score" and r["status"] == "done" and all(t in shown for t in rows_of(r))}
    return drawn, [message for i, message in wrong.items() if i not in drawn]


def main():
    archive = story_tour.disc_files(ROOT / "build/tof1_cless_en.bin")[1]
    leaves = dict(tofarc.walk(archive))
    numbers, wrong = {}, []
    OUT.mkdir(parents=True, exist_ok=True)

    def log(folder, ids):
        (OUT / folder).mkdir(exist_ok=True)
        lines = (f"TEXT {numbers[i]:x}\n" for i in sorted(ids))
        (OUT / folder / "log.txt").write_text("".join(lines), encoding="ascii")

    stories = [(p.stem, json.loads(p.read_text(encoding="utf-8"))) for p in sorted((ROOT / "script/story").glob("*.json"))]
    others = [r for p in sorted((ROOT / "script").rglob("*.json")) if p.parent.name != "story"
              for r in json.loads(p.read_text(encoding="utf-8")) if r["status"] == "done"]
    done = [r["id"] for _, rows in stories for r in rows if r["status"] == "done"] + [r["id"] for r in others]
    numbers.update({i: n for n, i in enumerate(dict.fromkeys(done), 1)})
    (OUT / "strings.tsv").write_text("".join(f"{i}\t{n:x}\n" for i, n in numbers.items()), encoding="utf-8")
    for name, rows in stories:
        drawn, bad = story(name, rows, leaves[f"0005/{name}"], QA / "story_tour/en" / name)
        wrong += bad
        log("story_" + name, drawn)
    shown = "\n".join(decode(f[2]) for _, f in events(tour_logs(QA / "ui_tour/en") + tour_logs(QA / "story_tour/en"))
                      if len(f) == 3)
    shown = re.sub("\0+", "\n", shown)
    joined = re.sub(r"\s+", "", shown)  # a long text can wrap in the box by itself, at other places than its stored rows

    def seen(row):
        whole = re.sub(r"\s+|\[n\]", "", row["en"])
        return all(t in shown for t in rows_of(row)) or len(whole) > 12 and whole in joined

    log("ui", {r["id"] for r in others if seen(r)})
    print(*wrong[:40], sep="\n")
    print(f"{len(wrong)} story lines drawn differently from script/")
    cover = subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "textcover.py"), str(OUT),
                            str(OUT / "strings.tsv"), "--waive", str(WAIVED)], cwd=ROOT)
    return bool(wrong) or cover.returncode


if __name__ == "__main__":
    raise SystemExit(main())
