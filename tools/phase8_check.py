"""Phase 8 done-when. Exit 0 only when all hold:

both English discs boot to the title screen;
every story line and every other screen was shot on the current build (story_tour.py, ui_tour.py) and is on a sheet that
has an ok or fixed verdict from the read-only reviewer (qa_sheets.py, qa_gate.py);
every translated string was drawn letter for letter, bar the ones docs/text_unshown.tsv lists with a reason (coverage.py);
no dialogue line hides behind a portrait where the Japanese does not, bar docs/covered_ok.tsv (covered.py);
choices, place names, prompts and buttons are centred (centre_check.py);
every row of the drawn-text survey in docs/re/graphics.md names tour scenes that show it.

    python -X utf8 tools/phase8_check.py

It replays only the two boots. After a change: build.py, story_tour.py and ui_tour.py (both also with --jp), qa_sheets.py,
qa_gate.py init and todo, vqa.py (docs/re/debug.md, "Tours").
"""
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import ui_tour

ROOT = Path(__file__).resolve().parents[1]
STEPS = {
    "cless smoke": ["tools/skill.py", "emu.py", "build/tof1_cless_en.cue", "--out", "work/qa/smoke/cless",
                    "--route", "tools/routes/boot.txt", "--smoke"],
    "mint smoke": ["tools/skill.py", "emu.py", "build/tof1_mint_en.cue", "--out", "work/qa/smoke/mint",
                   "--route", "tools/routes/boot.txt", "--smoke"],
    "story shots": ["tools/story_tour.py", "--stale"],
    "screen shots": ["tools/ui_tour.py", "--stale"],
    "visual QA": ["tools/skill.py", "qa_gate.py", "check", "work/qa/manifest.tsv", "work/qa/verdicts"],
    "text coverage": ["tools/coverage.py"],
    "covered text": ["tools/covered.py"],
    "centring": ["tools/centre_check.py"],
}


def run(args):
    result = subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    return result.returncode, (result.stdout + result.stderr).strip()


def survey():
    """The rows of the survey table whose "Seen in" names no scene, or one the tour does not have."""
    text = (ROOT / "docs/re/graphics.md").read_text(encoding="utf-8")
    table = text.split("| Group | Images | Text | Seen in |")[1].split("\n\n")[0].splitlines()[2:]
    scenes, out = ui_tour.scenes(), []
    for line in table:
        group, *_, seen = [cell.strip() for cell in line.strip("| ").split("|")]
        names = re.findall(r"`([^`]+)`", seen)
        lost = [n for n in names if n not in scenes]
        if lost or not names:
            out.append(f"{group}: {lost or 'no scene'}")
    return out


def main():
    with ThreadPoolExecutor(len(STEPS)) as pool:
        results = dict(zip(STEPS, pool.map(run, STEPS.values())))
    failed = []
    for name, (code, output) in results.items():
        print(f"{name}: {'ok' if code == 0 else 'FAILED'}  {output.splitlines()[-1] if output else ''}")
        if code:
            failed.append(name)
            print("\n".join(output.splitlines()[-15:-1]))
    if lost := survey():
        failed.append("drawn text without a scene: " + "; ".join(lost))
    print("phase 8: " + ("FAILED " + ", ".join(failed) if failed else "ok"))
    return bool(failed)


if __name__ == "__main__":
    raise SystemExit(main())
