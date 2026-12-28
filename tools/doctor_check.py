"""Phase 0 check: the skill's doctor with --guard, plus a smoke boot of both original discs to the title screen.

    python -X utf8 tools/doctor_check.py
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-X", "utf8"]


def smoke(version):
    return PY + ["tools/skill.py", "emu.py", f"rom/Tales of Fandom Vol. 1 - {version} Version (Japan).cue",
                 "--out", f"work/qa/smoke_jp_{version.lower()}", "--route", "tools/routes/boot.txt", "--smoke"]


if __name__ == "__main__":
    jobs = [PY + [str(Path(SKILL, "scripts", "doctor.py")), str(ROOT), "--guard"], smoke("Cless"), smoke("Mint")]
    with ThreadPoolExecutor(len(jobs)) as pool:
        codes = list(pool.map(lambda job: subprocess.run(job, cwd=ROOT).returncode, jobs))
    print("doctor, smoke Cless, smoke Mint exit codes:", codes)
    sys.exit(any(codes))
