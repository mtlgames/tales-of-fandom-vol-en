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
import extract
import insert
import latin
import story_tour
import tofarc
from skill import SCRIPTS

sys.path.append(SCRIPTS)
from pool import current, run_cmd, run_pool  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "work/qa/ui_tour"
DEBUG = ROOT / "tools/debug"
UI = json.loads((ROOT / "script/ui/0020.json").read_text(encoding="utf-8"))


def lists(half):
    """The numbers of the messages (half 0) or menu lists (half 1) with English in them."""
    ids = (row["id"].split("@")[0].split("/") for row in UI if row["status"] == "done")
    return sorted({int(i[2]) for i in ids if i[1] == str(half)})


MESSAGES = lists(0)
MENUS = [*lists(1), 612, 1212, 1812, 2412, 613]  # the two lists over 6 rows go on from row 6, 12, ..
GALLERY = [18, 8, 18, 7, 7, 7, 11, 9, 17, 9, 9, 14, 19, 7, 6, 7]  # pictures behind each thumbnail
CAST = [7, 7, 8, 8, 8, 5, 7, 8]  # characters in each of the editor's groups
PLACE = marker_check.TITLE + "60,"  # the background picker, open
PANEL = marker_check.TITLE + "circle,circle,250,down,circle,180,"  # the kind of the first panel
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


def offline(jp):
    """Scenes of viewer.lua, which shows strings in the dialogue box: the ones only a live phone connection or the
    console's own card screen shows (home regions, server messages, card titles), two rows a shot."""
    table = extract.japanese()
    out, regions = [], []
    for path in ("exe.json", "ui/0018.json", "ui/0054.json"):
        for row in json.loads((ROOT / "script" / path).read_text(encoding="utf-8")):
            if row["status"] != "done" or row["box"] not in ("profile", "card", "imode") and "0054/1/" not in row["id"]:
                continue
            japanese = table.encode(row["jp"])
            both = [d.replace(b"\r", b"").strip(b"\n").split(b"\n") for d in (insert.encode(row, japanese), japanese)]
            rows = both[jp]
            if row["box"] == "profile" and "ptr" in row:
                regions.append(rows[0] + ("　".encode("cp932") if jp else latin.encode("  ")) * (6 - len(rows[0]) // 2))
            else:
                rows += [b"\x81\x40"] * (max(map(len, both)) - len(rows))  # the same shots on both discs
                out += [(f"{row['id']}_{i}", rows[i:i + 2]) for i in range(0, len(rows), 2)]
    lines = [b"".join(regions[i:i + 3]) for i in range(0, len(regions), 3)]
    out += [(f"regions{i:02}", lines[i:i + 2]) for i in range(0, len(lines), 2)]
    tables = ["{%s}" % ",".join('{"%s","%s"}' % (name, b"\n".join(rows).hex()) for name, rows in out[i:i + 45])
              for i in range(0, len(out), 45)]
    return {f"names{i + 1}": warp("s10010", 14000, 1, 14001, ["viewer.lua"], MASH=90, STRINGS=t)
            for i, t in enumerate(tables)}


def scenes(jp=False):
    out = {}
    for line in (DEBUG / "scenes.tsv").read_text(encoding="utf-8").splitlines():
        name, _, frames = (line.split("\t") + ["", ""])[:3]
        if not line.startswith("#") and not name[1:].isdigit():
            out[name] = warp(name, int(frames), 150)
    m = marker_check
    out.update({
        "credits": warp("credits", 9600, 150, 1500),
        "pause": warp("s10010+700,start,60,down,down", 2700, 60, 2200),
        "pause_jump": warp("s10010+700,start,60,down,down", 2700, 60, 1800, ["poke.lua"], POKES="{{1500,0x80109E68,1}}"),
        "pause_short": warp("s10010+700,start,60,down", 2700, 60, 1800, ["poke.lua"], POKES="{{1500,0x80109E70,2}}"),
        "bookmark": warp("s10010+700,start,160,down,circle", 3000, 100, 2400, ["measure.lua"], BOOKMARK=1),
        "options_all": warp("m3.4+down,down,down,down,up,up,up,up,right,left", 2700),
        "memcard_new": warp("m3.5+down,down,circle,300,up,circle,400,circle,300,circle,200", 3600, 60, 1500,
                            ["poke.lua"], NOSUB=1, POKES="{{1450,0x80135DF0,0x10,1}}"),
        "memcard_no": warp("m3.5+down,down,circle,300,circle,300,circle,300,circle,200", 3400, 60, 1500,
                           ["poke.lua"], NOSUB=1, POKES="{{1450,0x80135DF0,0x10,1}}"),
        "editor_cut": warp(m.EDIT + "triangle,down,down,down,down", 7500, 60, 5000),
        "editor_backgrounds": warp(m.TITLE + "circle,circle,circle,250,down,circle,180,circle,100," + keys("down", 24),
                                   8600, 70, 4600),
        "editor_outdoors": warp(PLACE + "down,60,circle,60,down,60,down,60,down,60", 5700, 40, 5000),
        "editor_indoors": warp(PLACE + "down,60,down,60,circle,60,down,60,down,60", 5700, 40, 5000),
        "editor_effects": warp(m.EDIT + "down,down,circle,120,down,down,right,down,down,circle,120", 6700, 60, 5950),
        "editor_after": warp(m.EDIT + "down,down,down,circle,120,up,120", 6500, 60, 6000),
        "editor_text": warp(PANEL + "down,circle,450,circle,120,down,down,circle,120", 6700, 60, 5400),
        "editor_sound": warp(PANEL + "down,down,circle,450,circle,120,down,down,circle,120", 6800, 60, 5400),
        **{f"editor_cast{i + 1}": warp(m.EDIT + "circle,120," + "down," * i + "circle,120," + keys("down", count),
                                       6100 + 70 * (i + count) + 900, 70, 6000 + 70 * i)
           for i, count in enumerate(CAST)},
        "editor_warning": warp(m.EDIT + "down,circle,250,circle", 7400, 60, 6300, ["measure.lua"], STYLE=1),
        "editor_keys": warp(m.KEYS + "right,right,down,down,r1,100,r1,100,r1,100,circle,100,triangle,100", 5200, 60, 3200),
        "search_values": warp("m3.21+" + ",down,".join([keys("right", 7)] * 3 + [keys("right", 3)]), 3800, 70, 1700),
        "opening": warp("m3.1", 4600, 70, 1700),
        "lab_menu": warp("lab+" + ",".join(["down,40"] * 6), 2300, 110, 1490),
        "lab_ranks": warp("lab+down,down,down,circle,300,down,200,down,200,circle", 3000, 130, 1650),
        "lab_fight": warp("lab+down,down,circle,200", 9000, 200, 1900, ["pad2.lua"], PAD2_FROM=1900, MASH=30),
        "lab_online": warp("lab+down,down,down,down,circle", 2800, 1, 2801, ["labonline.lua"], ONLINE_FROM=1950,
                           ONLINE="{4,5,6,7,8,9}"),
        **{f"lab_{name}": warp("lab+down,circle,200,circle,200,circle", 7200, 40, 6880, ["missions.lua"], MASH=30,
                               MISSION_RESULT=result) for name, result in (("clear", 1), ("failed", 255))},
        "lab_full_ranks": warp("lab+down,down,down,circle,300,circle", 2700, 60, 2640, ["labscores.lua"]),
        "lab_full_play": warp("lab+circle,200,circle,200,circle,200", 3000, 60, 2940, ["labscores.lua"]),
        "missions": warp("lab+down,circle,200,circle,200,circle", 7300, 40, 6860, ["missions.lua"], MASH=30),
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
    for name in ("10011", "10531", "10810"):  # scripts with a score label and no line of their own
        out["score" + name] = warp("s" + name, 2000, 40, 900)
    for name, script in (("lilith", 20012), ("detective", 30020), ("gameover", 10920), ("end", 10910), ("fin", 10900)):
        out["card_" + name] = warp(f"s{script}", 1700, 40, 900)  # title cards 67, 68; the cards of 10011, 10531 are above
    out.update(offline(jp))
    cases = ",".join("{%s,'%s','%s'}" % (",".join(map(str, c[:7])), latin.encode(c[7]).hex(), latin.encode(c[8]).hex())
                     for c in ranking_tour.CASES)
    out["ranking"] = warp("dora_web_list", 2000 + 60 * len(ranking_tour.CASES), 60, 2050, ["ranking.lua"],
                          CASES="{%s}" % cases)
    return out


def command(scene, disc, out):
    cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(disc), "--out", str(out),
           "--frames", str(scene["frames"]), "--var", f"SCENE='{scene['scene']}'"]
    if scene["shots"]:  # viewer.lua shoots by itself
        cmd += ["--shots", ",".join(map(str, scene["shots"]))]
    log = scene["scene"].split("+")[0] not in NO_DEBUGGER
    if log:
        cmd.append("--debugger")
    for name, value in scene["vars"].items():
        cmd += ["--mash", str(value), "--mash-key", "circle"] if name == "MASH" else ["--var", f"{name}={value}"]
    for path in ("warp.lua", *["textlog.lua"] * log, *scene["scripts"]):
        cmd += ["--script", str(DEBUG / path)]
    return cmd


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scenes", nargs="*")
    parser.add_argument("--jp", action="store_true", help="the original disc, for the reviewers to compare with")
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--stale", action="store_true", help="run nothing; exit 1 if any scene is of an older build")
    args = parser.parse_args()
    disc = build.DISCS["cless"] if args.jp else ROOT / "build/tof1_cless_en.bin"
    exe, archive = story_tour.disc_files(disc)
    leaves = dict(tofarc.walk(archive))
    scripts = {name[5:]: hashlib.sha256(blob).hexdigest() for name, blob in leaves.items() if name.startswith("0005/")}
    shared = hashlib.sha256(exe)
    for name in sorted(leaves):
        if not name.startswith("0005/"):
            shared.update(name.encode() + leaves[name])
    stamp = shared.hexdigest()  # a scene in a story script adds that script's own
    folder = OUT / ("jp" if args.jp else "en")
    table = scenes(args.jp)
    names = args.scenes or [n for n in table if not (args.jp and n == "ranking")]

    def run(name):
        out = folder / name
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("*.png"):
            old.unlink()
        return run_cmd(command(table[name], disc.with_suffix(".cue"), out), out / "emu.txt", timeout=600)

    def key(name):
        files = [DEBUG / p for p in ("warp.lua", "textlog.lua", *table[name]["scripts"])]
        story = table[name]["scene"].split("+")[0]
        parts = [stamp, scripts.get(story[1:], ""), repr(sorted(table[name].items(), key=str))] + [p.read_text(encoding="utf-8") for p in files]
        return hashlib.sha256("\0".join(parts).encode()).hexdigest()

    if args.stale:
        stale = [n for n in names if not current(folder / n / "done", key(n))]
        print(f"UI tour: {len(names)} scenes, not shot on the current build: {' '.join(stale) or 'none'}")
        return bool(stale)
    results = run_pool(names, run,workers=args.jobs, key=key, marker=lambda n: folder / n / "done",
                       cost=lambda n: table[n]["frames"])
    failed = {n: r for n, r in results.items() if r.startswith("FAIL")}
    print(f"{len(names)} scenes in {folder}; failed: {failed or 'none'}")
    return bool(failed)


if __name__ == "__main__":
    raise SystemExit(main())
