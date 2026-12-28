"""Find the run length for script scenes whose proof shot is black or has moved on at the default length.

    python -X utf8 tools/debug/frames.py s10900 s10920 ...     prints and merges tools/debug/frames.tsv

Each script runs once with a shot every 40 frames. The chosen length is the last shot that is not black before the
script queues its successor (or up to 320 frames after, for pictures that stay up). scenes.py reads frames.tsv.
"""
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

DISC = ROOT / "rom/Tales of Fandom Vol. 1 - Cless Version (Japan).cue"
END = 2400


def probe(name):
    out = ROOT / "work/qa/frames" / name
    number = re.fullmatch(r"s(\d+)", name).group(1)
    subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/emu.py"), str(DISC), "--out", str(out),
                    "--script", str(ROOT / "tools/debug/warp.lua"), "--var", f"SCENE='{name}'",
                    "--var", "WATCH_ID=true", "--frames", str(END), "--shot-every", "40"],
                   capture_output=True, check=True)
    log = (out / "log.txt").read_text(encoding="utf-8", errors="replace")
    warp = int(re.search(rf"WARP s{number} frame (\d+)", log).group(1))
    queued = re.search(r"QUEUED frame (\d+)", log)
    end = int(queued.group(1)) if queued else END
    bright = []
    for shot in sorted(out.glob("f[0-9]*.png")):
        frame = int(shot.stem[1:])
        # lit pixels, not mean brightness: an end card is a small text box on black
        grey = Image.open(shot).convert("L")
        low, high = grey.getextrema()  # low == high: a flat black or white transition frame
        if frame > warp and low != high and sum(grey.histogram()[90:]) > 300:
            bright.append(frame)
    inside = [f for f in bright if f <= end] or [f for f in bright if f <= end + 320]
    return name, inside[-1] if inside else None


def main():
    path = ROOT / "tools/debug/frames.tsv"
    known = {}
    if path.exists():
        known = dict(line.split("\t") for line in path.read_text(encoding="utf-8").splitlines())
    with ThreadPoolExecutor(8) as ex:
        for name, frame in ex.map(probe, sys.argv[1:]):
            print(name, frame)
            if frame:
                known[name] = str(frame)
    path.write_text("".join(f"{k}\t{v}\n" for k, v in sorted(known.items())), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
