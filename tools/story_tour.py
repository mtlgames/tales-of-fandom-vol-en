"""Play every story script from a cold boot to its end and shoot each of its lines in its own scene.

    python -X utf8 tools/build.py
    python -X utf8 tools/story_tour.py [SCRIPT ..] [--jp] [--jobs 8]

Shots: work/qa/story_tour/<en|jp>/<script>/<script>_<line>.png, the same names on both discs, so every English shot has
its Japanese twin. A menu that comes back gets its next option each time (textlog.lua). A script that still has unseen
lines is played again from other options (PICK), then jumping from one unseen line to the next (NEED), again from a cold
boot whenever a jump runs into the end of the script.
A script whose text, engine and player are unchanged since its last run is skipped. Prints the lines never shown; exit 1
if there are any.
"""
import argparse
import hashlib
import json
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
from pool import run_cmd, run_pool  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "work/qa/story_tour"
PLAYER = [ROOT / "tools/debug/warp.lua", ROOT / "tools/debug/textlog.lua"]


def disc_files(path):
    """(EXE, TOF.BIN) of a disc's raw track."""
    track = path.read_bytes()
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


def typed_out(shots):
    """The last of a caption's shots before it fades: no later one has more ink. Captions stand on black: a frame that
    is not mostly dark is the scene after it."""
    def ink(path):
        with Image.open(path) as image:
            grey = image.convert("L").histogram()
        return sum(grey[160:]) if sum(grey[:16]) > 0.6 * sum(grey) else 0
    most = max(map(ink, shots))
    return [p for p in shots if ink(p) >= 0.98 * most][-1]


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
        out = self.folder / "_run" / run
        for shot, box in self.lines.values():
            if box == "caption" and (frames := sorted(out.glob(f"{shot}~*.png"))):
                typed_out(frames).replace(out / f"{shot}.png")
            if (out / f"{shot}.png").exists() and not (self.folder / f"{shot}.png").exists():
                (out / f"{shot}.png").replace(self.folder / f"{shot}.png")
        for left in out.glob("*.png"):
            left.unlink()

    def tour(self):
        """0, or the exit code of a run that failed."""
        for old in self.folder.glob("*.png"):
            old.unlink()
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
            if any(codes) or not left or ended.get(left[0], 0) > 1:
                break
            need = ",".join("{%d,%d,%d}" % (o, place[o][o in ended], place[o][1]) for o in left)
            codes.append(self.play(f"jump{n}", scene, "--var", f"NEED={{{need}}}"))
            self.collect(f"jump{n}")
            log = (self.folder / f"_run/jump{n}/log.txt").read_text(encoding="utf-8", errors="replace")
            jumps = [int(line.split()[2], 16) for line in log.splitlines() if line.startswith("JUMP")]
            last = jumps[-1] if jumps else left[0]
            ended[last] = ended.get(last, 0) + 1
        return max(codes)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scripts", nargs="*")
    parser.add_argument("--jp", action="store_true", help="the original disc, for the reviewers to compare with")
    parser.add_argument("--jobs", type=int, default=8)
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
    results = run_pool(list(scripts), lambda n: scripts[n].tour(), workers=args.jobs, key=lambda n: scripts[n].key,
                       marker=lambda n: folder / n / "done", cost=lambda n: len(scripts[n].lines))
    failed = [f"{n} {r}" for n, r in results.items() if r.startswith("FAIL")]
    never = [scripts[n].lines[o][0] for n in scripts for o in scripts[n].missing()]
    total = sum(len(s.lines) for s in scripts.values())
    print(f"{len(scripts)} scripts, {total - len(never)}/{total} lines shot in {folder}; failed: {failed or 'none'}")
    if never:
        print("never shown:", " ".join(never))
    return bool(never or failed)


if __name__ == "__main__":
    raise SystemExit(main())
