"""Play every story script from a cold boot to its end and shoot each of its lines in its own scene.

    python -X utf8 tools/build.py
    python -X utf8 tools/story_tour.py [SCRIPT ..] [--jp] [--jobs 8]

Shots: work/qa/story_tour/<en|jp>/<script>/<script>_<line>.png, the same names on both discs, so every English shot has
its Japanese twin. A menu that comes back gets its next option each time (textlog.lua). A script that still has unseen
lines is played again from other options (PICK), then jumping from one unseen line to the next (NEED), again from a cold
boot whenever a jump runs into the end of the script. A line whose shot does not show its text (jumped to while the scene
was dark) is shot again in the dialogue box of another scene (viewer.lua).
A script whose text, engine and player are unchanged since its last run is skipped. Prints the lines never shown; exit 1
if there are any.
"""
import argparse
import hashlib
import json
import mmap
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

import build
import phase7_check
import tofarc
from skill import SCRIPTS

sys.path.append(SCRIPTS)
from pool import current, run_cmd, run_pool  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "work/qa/story_tour"
PLAYER = [ROOT / "tools/debug/warp.lua", ROOT / "tools/debug/textlog.lua"]


def disc_files(path):
    """(EXE, TOF.BIN) of a disc's raw track."""
    with open(path, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as track:
        found = phase7_check.files(track)
        return [phase7_check.read(track, found[n]) for n in (next(n for n in found if n.startswith("SLPS_")), "TOF.BIN;1")]


def lines(blob, rows):
    """{offset in the string area: (shot name, box)} of a script's rows with text in the box, as this disc stores them."""
    out = {}
    for row in rows:
        if row["box"] == "score" or row["status"] == "blank":
            continue
        for site in row["ptr"] if isinstance(row["ptr"], list) else [row["ptr"]]:
            out[struct.unpack_from("<I", blob, site)[0]] = row["id"].replace(":", "_"), row["box"]
    return out


def starts(blob):
    """{offset in the string area: (instruction that opens the text box before it, first instruction of its draw)}."""
    area, = struct.unpack_from("<I", blob, 20)
    ops = list(struct.iter_unpack("<II", blob[32:area]))
    out, opened = {}, None
    for i, (op, param) in enumerate(ops):
        if ops[i:i + 3] == [(3, 0), (0x11, 1), (0x12, 12)]:  # function 12: the box shows (0) or hides (1)
            opened = i
        if op == 0x17:
            draw = i - 4 if ops[i - 1] == (0x12, 11) else i  # function 11, two arguments: which box
            out[param] = draw if opened is None else opened, draw
    return out


def letters(path, floor=90):
    """The lit pixels of a caption, inside the screen's frame (which has more ink than "The End"). Captions stand on
    black and have little ink: anything else is the scene after it."""
    with Image.open(path) as image:
        grey = image.convert("L").crop((12, 22, image.width - 12, image.height - 22))
    lit = {i for i, v in enumerate(grey.tobytes()) if v > floor}
    return lit if sum(grey.histogram()[:16]) > 0.6 * grey.width * grey.height and len(lit) < 5000 else set()


def typed_out(shots, before=frozenset()):
    """The last of a caption's shots before it fades: no later one has more ink. before: the lit pixels of the caption
    before it, which can still be fading out in the first shots."""
    lit = [letters(p) for p in shots]
    start = next((i for i, now in enumerate(lit) if len(now & before) < 0.7 * len(now) or not now), 0)
    if not any(lit[start:]):
        start = 0
    most = max(map(len, lit[start:]))
    return [p for p, now in list(zip(shots, lit))[start:] if len(now) >= 0.98 * most][-1]


def near(pixel, colour, reach):
    return all(abs(a - b) < reach for a, b in zip(pixel, colour))


def panel(image):
    """(first row, rows) of the choice box: where its olive ground runs from side to side; None if it is not open."""
    px, best, run = image.load(), (0, 0), 0
    for y in range(40, 220):
        ground = sum(near(px[x, y], (82, 74, 34), 34) for x in (54, 57, 60, 63, 66, 254, 257, 260, 264, 267))
        run = run + 1 if ground >= 9 else 0
        best = max(best, (run, y - run + 1))
    return (best[1], best[0]) if best[0] >= 24 else None


def parchment(image):
    """Whether the dialogue box is up and holds ink."""
    px = image.load()
    ground = sum(110 < px[x, y][0] < 215 and px[x, y][0] > px[x, y][2] + 25 for x in range(36, 286, 5) for y in (19, 45))
    return ground > 70 and sum(max(px[x, y]) < 60 for x in range(36, 288) for y in range(18, 46)) > 2  # "!" is 6


def readable(path, box, viewed):
    """Whether a shot shows its text. A jump can land while the scene has faded to black or its box is not open, or
    draw a menu's rows into the dialogue box. viewed: taken by viewer.lua, which shows everything in the dialogue box."""
    if box not in ("dialogue", "choice"):
        return True
    with Image.open(path) as file:
        image = file.convert("RGB")
    return parchment(image) if box == "dialogue" or viewed else panel(image) is not None


class Script:
    def __init__(self, name, blob, disc, folder, engine):
        self.name, self.blob, self.disc, self.folder = name, blob, disc, folder
        rows = json.loads((ROOT / f"script/story/{name}.json").read_text(encoding="utf-8"))
        self.lines = lines(blob, rows)
        self.key = hashlib.sha256(engine + blob + b"".join(p.read_bytes() for p in PLAYER)).hexdigest()

    def missing(self):
        return [o for o, (shot, _) in sorted(self.lines.items()) if not (self.folder / f"{shot}.png").exists()]

    def play(self, run, scene, *extra):
        """One cold boot, shots in its own folder under _run."""
        out = self.folder / "_run" / run
        out.mkdir(parents=True, exist_ok=True)
        table = ",".join(f'[{o}]={{"{shot}","{box}"}}' for o, (shot, box) in self.lines.items())
        (out / "lines.lua").write_text(f"LINES = {{{table}}}\n", encoding="ascii")
        cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(self.disc), "--out", str(out), "--debugger",
               "--frames", "60000", "--var", f"SCENE='{scene}'", "--var", "PLAY=1", *extra, "--script", str(out / "lines.lua")]
        for path in PLAYER:
            cmd += ["--script", str(path)]
        return run_cmd(cmd, out / "emu.txt", timeout=400)

    def collect(self, run):
        out, before = self.folder / "_run" / run, set()
        for _, (shot, box) in sorted(self.lines.items()):
            if box == "caption" and (frames := sorted(out.glob(f"{shot}~*.png"))):
                typed_out(frames, before).replace(out / f"{shot}.png")
                before = letters(out / f"{shot}.png")
            if (out / f"{shot}.png").exists() and not (self.folder / f"{shot}.png").exists():
                (out / f"{shot}.png").replace(self.folder / f"{shot}.png")
        for left in out.glob("*.png"):
            left.unlink()

    def tour(self):
        """0, or the exit code of a run that failed."""
        for old in self.folder.glob("*.png"):
            old.unlink()
        shutil.rmtree(self.folder / "_run", ignore_errors=True)  # an older build's logs would count as coverage
        scene = f"s{self.name}"
        codes = [self.play("main", scene)]
        self.collect("main")
        log = (self.folder / "_run/main/log.txt").read_text(encoding="utf-8", errors="replace")
        rows = [int(line.split()[3]) for line in log.splitlines() if line.startswith("CHOICE")]
        picks = range(1, max(rows)) if rows and not any(codes) and self.missing() else ()
        with ThreadPoolExecutor(3) as pool:  # emu.py holds back runs past the machine's emulator limit
            codes += pool.map(lambda n: self.play(f"pick{n}", scene, "--var", f"PICK={n}"), picks)
        for n in picks:
            self.collect(f"pick{n}")
        place, ended = starts(self.blob), {}  # ended: lines whose jump led to the end of the script, and how often
        for n in range(1, 25):
            left = sorted(self.missing(), key=lambda o: ended.get(o, 0))
            if any(codes) or not left or ended.get(left[0], 0) > 5:
                break
            need = ",".join("{%d,%d,%d}" % (o, place[o][o in ended], place[o][1]) for o in left)
            pick = (n - 1) % max(rows, default=1)  # some options end the script before a jump can happen
            codes.append(self.play(f"jump{n}", scene, "--var", f"NEED={{{need}}}", "--var", f"PICK={pick}"))
            self.collect(f"jump{n}")
            log = (self.folder / f"_run/jump{n}/log.txt").read_text(encoding="utf-8", errors="replace")
            jumps = [int(line.split()[2], 16) for line in log.splitlines() if line.startswith("JUMP")]
            last = jumps[-1] if jumps else left[0]
            ended[last] = ended.get(last, 0) + 1
        return max(codes)

    def hidden(self):
        """The lines whose shot does not show their text."""
        viewed = self.viewed()
        shots = {o: self.folder / f"{shot}.png" for o, (shot, _) in self.lines.items()}
        return sorted(o for o, path in shots.items()
                      if path.exists() and not readable(path, self.lines[o][1], path.stem in viewed))

    def viewed(self):
        """The shots that viewer.lua took in this tour."""
        table = self.folder / "_run/viewed.txt"
        return set(table.read_text(encoding="ascii").split()) if table.exists() else set()

    def reshoot(self):
        """Shoot the hidden lines again in the dialogue box of a visible scene (viewer.lua). How many are still hidden."""
        area, = struct.unpack_from("<I", self.blob, 20)
        strings = {o: self.blob[area + o:self.blob.index(b"\0", area + o)] for o in self.hidden()}
        if not strings:
            return 0
        out = self.folder / "_run/viewer"
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        table = ",".join(f'{{"{self.lines[o][0]}","{data.hex()}"}}' for o, data in strings.items())
        (out / "strings.lua").write_text(f"STRINGS = {{{table}}}\n", encoding="ascii")
        run_cmd([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(self.disc), "--out", str(out),
                 "--debugger", "--mash", "90", "--frames", str(2000 + 300 * len(strings)), "--var", "SCENE='s10010'",
                 "--script", str(out / "strings.lua"), "--script", str(PLAYER[0]),
                 "--script", str(ROOT / "tools/debug/viewer.lua")], out / "emu.txt", timeout=400)
        taken = self.viewed()
        for shot, _ in self.lines.values():
            if (out / f"{shot}.png").exists():
                (out / f"{shot}.png").replace(self.folder / f"{shot}.png")
                taken.add(shot)
        (self.folder / "_run/viewed.txt").write_text(" ".join(sorted(taken)), encoding="ascii")
        return len(self.hidden())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scripts", nargs="*")
    parser.add_argument("--jp", action="store_true", help="the original disc, for the reviewers to compare with")
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--stale", action="store_true", help="run nothing; exit 1 if any shot is of an older build")
    args = parser.parse_args()
    disc = build.DISCS["cless"] if args.jp else ROOT / "build/tof1_cless_en.bin"
    exe, archive = disc_files(disc)
    leaves = dict(tofarc.walk(archive))
    engine = hashlib.sha256(exe).digest()
    folder = OUT / ("jp" if args.jp else "en")
    scripts = {}
    for path in sorted((ROOT / "script/story").glob("*.json")):
        if not args.scripts or path.stem in args.scripts:
            scripts[path.stem] = Script(path.stem, leaves[f"0005/{path.stem}"], disc.with_suffix(".cue"),
                                        folder / path.stem, engine)
    scripts = {n: s for n, s in scripts.items() if s.lines}
    if args.stale:
        stale = [n for n, s in scripts.items() if not current(folder / n / "done", s.key) or s.missing()]
        print(f"story tour: {len(scripts)} scripts, not shot on the current build: {' '.join(stale) or 'none'}")
        return bool(stale)
    results = run_pool(list(scripts), lambda n: scripts[n].tour(), workers=args.jobs, key=lambda n: scripts[n].key,
                       marker=lambda n: folder / n / "done", cost=lambda n: len(scripts[n].lines))
    failed = [f"{n} {r}" for n, r in results.items() if r.startswith("FAIL")]
    with ThreadPoolExecutor(args.jobs) as pool:
        # a line can fall on a transition of the host scene: the next pass, with fewer lines, shows it elsewhere
        for name, still in zip(scripts, pool.map(lambda n: next((0 for _ in range(3) if not scripts[n].reshoot()), 1), scripts)):
            if still:
                failed.append(f"{name}: shots without their text {[scripts[name].lines[o][0] for o in scripts[name].hidden()]}")
    never = [scripts[n].lines[o][0] for n in scripts for o in scripts[n].missing()]
    total = sum(len(s.lines) for s in scripts.values())
    print(f"{len(scripts)} scripts, {total - len(never)}/{total} lines shot in {folder}; failed: {failed or 'none'}")
    if never:
        print("never shown:", " ".join(never))
    return bool(never or failed)


if __name__ == "__main__":
    raise SystemExit(main())
