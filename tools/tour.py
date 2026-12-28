"""Run the width gate's cold-boot routes (marker_check.ROUTES) on the English disc and put the shots on sheets.

    python -X utf8 tools/build.py
    python -X utf8 tools/tour.py [NAME ..]     shots in work/qa/en/<name>/

The routes that draw marker data themselves (fields, torture) are left out.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from marker_check import ROOT, ROUTES
from skill import SCRIPTS

DISC = ROOT / "build/tof1_cless_en.cue"
OUT = ROOT / "work/qa/en"


def run(name):
    cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(DISC), "--out", str(OUT / name),
           *ROUTES[name]]
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace")
    print(name, "FAILED " + (result.stdout + result.stderr)[-600:] if result.returncode else "ok", flush=True)
    return result.returncode


if __name__ == "__main__":
    names = sys.argv[1:] or [n for n in ROUTES if n not in ("fields", "torture")]
    with ThreadPoolExecutor(6) as pool:
        raise SystemExit(max(pool.map(run, names)))
