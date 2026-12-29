"""Shoot the online ranking panel with sample entries (tools/debug/ranking.lua): every layout, a pending entry, the
longest title and author the game's fields hold, every age group.

    python -X utf8 tools/build.py
    python -X utf8 tools/ranking_tour.py       shots in work/qa/en/ranking/
"""
import latin
from marker_check import warp
from skill import SCRIPTS

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# layout, status (1 pending, 2 popular, 3 classic), rank, score, age, genre, series, title, author
CASES = [
    (1, 2, 1, 4567, 3, 1, 1, "Cress and the Lost Ring", "Arche"),
    (1, 1, 0, 0, 1, 4, 2, "W" * 32, "M" * 16),
    (1, 3, 9999, 10000, 5, 3, 4, "Night Watch", "Chester"),
    (2, 2, 12, 5, 2, 2, 3, "Meredy's Cooking", "Keele"),
    (3, 2, 1, 1, 4, 6, 0, "Farah's Day Off", "Farah"),
    (4, 1, 0, 0, 4, 5, 1, "Unread", "Rassius"),
    (1, 2, 100, 9999, 2, 1, 1, "Ten to Nineteen", "Mint"),
]
OUT = ROOT / "work/qa/en/ranking"


def main():
    cases = ",".join("{%s,'%s','%s'}" % (",".join(map(str, c[:7])), latin.encode(c[7]).hex(), latin.encode(c[8]).hex())
                     for c in CASES)
    args = warp("dora_web_list", 2000 + 60 * len(CASES), "--debugger", "--script", "tools/debug/ranking.lua",
                "--var", "CASES={" + cases + "}")
    return subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"),
                           str(ROOT / "build/tof1_cless_en.cue"), "--out", str(OUT), *args], cwd=ROOT).returncode


if __name__ == "__main__":
    raise SystemExit(main())
