"""Shoot every screen that is not a story script: menus, options, memory card, editor, gallery, credits, Craymel Lab.

    python -X utf8 tools/build.py
    python -X utf8 tools/ui_tour.py [SCENE ..] [--jp] [--jobs 8]

Shots: work/qa/ui_tour/<en|jp>/<scene>/f<frame>.png, taken on the same frames of both discs, near-repeats dropped from the
sheets (tools/qa_sheets.py). textlog.lua logs every row of text drawn, which tools/coverage.py counts.
A scene unchanged since its last run (disc, scripts, route) is skipped.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import build
import marker_check
import ranking_tour
import latin
from skill import SCRIPTS

sys.path.append(SCRIPTS)
from pool import run_cmd, run_pool  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "work/qa/ui_tour"
DEBUG = ROOT / "tools/debug"
UI = json.loads((ROOT / "script/ui/0020.json").read_text(encoding="utf-8"))


def lists(half):
    """The numbers of the messages (half 0) or menu lists (half 1) with English in them."""
    ids = (row["id"].split("@")[0].split("/") for row in UI if row["status"] == "done")
    return sorted({int(i[2]) for i in ids if i[1] == str(half)})


MESSAGES, MENUS = lists(0), lists(1)
GALLERY = [18, 8, 18, 7, 7, 7, 11, 9, 17, 9, 9, 14, 19, 7, 6, 7]  # pictures behind each thumbnail
NO_DEBUGGER = {"m3.21", "online_search"}  # the emulator's debugger never gets past this screen's phone check (JP too)


def warp(scene, frames, every=60, start=1440, scripts=(), **variables):
    """A warp.lua scene shot every `every` frames from `start` on."""
    return {"scene": scene, "frames": frames, "shots": range(start, frames + 1, every), "scripts": scripts,
            "vars": variables}


def viewer(**lists):
    """messages.lua shows each message or menu list for 40 frames and shoots it itself."""
    count = sum(map(len, lists.values()))
    return warp("online_notice", 2040 + 40 * count, 40, 2040 + 40 * count, ["messages.lua"],
                **{name: "{%s}" % ",".join(map(str, numbers)) for name, numbers in lists.items()})


def keys(key, count):
    return ",".join([key] * count)


def scenes():
    out = {}
    for line in (DEBUG / "scenes.tsv").read_text(encoding="utf-8").splitlines():
        name, _, frames = (line.split("\t") + ["", ""])[:3]
        if not line.startswith("#") and not name[1:].isdigit():
            out[name] = warp(name, int(frames), 150)
    m = marker_check
    out.update({
        "credits": warp("credits", 9600, 150, 1500),
        "pause": warp("s10010+700,start,60,down,down", 2700, 60, 2200),
        "bookmark": warp("s10010+700,start,160,down,circle", 3000, 100, 2400, ["measure.lua"], BOOKMARK=1),
        "caption": warp("s90026", 1500, 60),
        "options_all": warp("m3.4+down,down,down,down,up,up,up,up,right,left", 2700),
        "memcard_new": warp("m3.5+down,down,circle,300,up,circle,400,circle,300,circle,200", 3600, 60, 1500,
                            ["changed.lua"], NOSUB=1),
        "memcard_no": warp("m3.5+down,down,circle,300,circle,300,circle,300,circle,200", 3400, 60, 1500,
                           ["changed.lua"], NOSUB=1),
        "editor_cut": warp(m.EDIT + "triangle,down,down,down,down", 7500, 60, 5000),
        "editor_backgrounds": warp(m.TITLE + "circle,circle,circle,250,down,circle,180,circle,100," + keys("down", 24),
                                   8600, 70, 4600),
        "editor_warning": warp(m.EDIT + "down,circle,250,circle", 7400, 60, 6300, ["measure.lua"], STYLE=1),
        "editor_keys": warp(m.KEYS + "right,right,down,down,select,100,select,100,select,100", 5200, 60, 3200),
        "search_values": warp("m3.21+" + ",down,".join([keys("right", 7)] * 3 + [keys("right", 3)]), 3800, 70, 1700),
        "missions": warp("lab+down,circle,200,circle,200,circle", 7300, 40, 6860, ["missions.lua"], MASH=1),
        "menus": viewer(MENUS=MENUS),
    })
    third = -(-len(MESSAGES) // 3)
    for i in range(3):
        out[f"messages{i + 1}"] = viewer(MESSAGES=MESSAGES[i * third:(i + 1) * third])
    redrawn = {int(line.split("\t")[0]) for path in ROOT.glob("gfx/gallery*.tsv")
               for line in path.read_text(encoding="utf-8").splitlines() if line[:1].isdigit()}
    for i, pictures in enumerate(GALLERY):  # 4 thumbnails a row; right shows the caption of the group's next picture
        moves = ["right"] * (i % 4) + ["down"] * (i // 4) + ["circle", "200"]
        first = 1500 + 70 * (i % 4 + i // 4)
        out[f"gallery{i + 1:02}"] = warp("gallery+" + ",".join(moves + ["right"] * (pictures - 1)),
                                         first + 500 + 70 * pictures, 70, first)
        for n in range(pictures):  # each picture with redrawn notes, opened, its caption hidden
            entry = 1367 + sum(GALLERY[:i]) + n
            if entry in redrawn:
                last = first + 270 + 70 * n + 270 + 350
                out[f"picture{entry}"] = warp("gallery+" + ",".join(moves + ["right"] * n + ["circle", "200", "triangle"]),
                                              last, 40, last)
    cases = ",".join("{%s,'%s','%s'}" % (",".join(map(str, c[:7])), latin.encode(c[7]).hex(), latin.encode(c[8]).hex())
                     for c in ranking_tour.CASES)
    out["ranking"] = warp("dora_web_list", 2000 + 60 * len(ranking_tour.CASES), 60, 2050, ["ranking.lua"],
                          CASES="{%s}" % cases)
    return out


def command(scene, disc, out):
    cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(disc), "--out", str(out),
           "--frames", str(scene["frames"]), "--shots", ",".join(map(str, scene["shots"])),
           "--var", f"SCENE='{scene['scene']}'"]
    log = scene["scene"].split("+")[0] not in NO_DEBUGGER
    if log:
        cmd.append("--debugger")
    for name, value in scene["vars"].items():
        cmd += ["--mash", "30", "--mash-key", "circle"] if name == "MASH" else ["--var", f"{name}={value}"]
    for path in ("warp.lua", *["textlog.lua"] * log, *scene["scripts"]):
        cmd += ["--script", str(DEBUG / path)]
    return cmd


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scenes", nargs="*")
    parser.add_argument("--jp", action="store_true", help="the original disc, for the reviewers to compare with")
    parser.add_argument("--jobs", type=int, default=8)
    args = parser.parse_args()
    disc = build.DISCS["cless"] if args.jp else ROOT / "build/tof1_cless_en.bin"
    stamp = hashlib.sha256(disc.read_bytes()).hexdigest()
    folder = OUT / ("jp" if args.jp else "en")
    table = scenes()
    names = args.scenes or [n for n in table if not (args.jp and n == "ranking")]

    def run(name):
        out = folder / name
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("*.png"):
            old.unlink()
        return run_cmd(command(table[name], disc.with_suffix(".cue"), out), out / "emu.txt", timeout=600)

    def key(name):
        files = [DEBUG / p for p in ("warp.lua", "textlog.lua", *table[name]["scripts"])]
        parts = [stamp, repr(sorted(table[name].items(), key=str))] + [p.read_text(encoding="utf-8") for p in files]
        return hashlib.sha256("\0".join(parts).encode()).hexdigest()

    results = run_pool(names, run, workers=args.jobs, key=key, marker=lambda n: folder / n / "done",
                       cost=lambda n: table[n]["frames"])
    failed = {n: r for n, r in results.items() if r.startswith("FAIL")}
    print(f"{len(names)} scenes in {folder}; failed: {failed or 'none'}")
    return bool(failed)


if __name__ == "__main__":
    raise SystemExit(main())
