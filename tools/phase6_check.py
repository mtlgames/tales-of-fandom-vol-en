"""Phase 6 done-when: every line translated and clean, every graphics image English or ruled out, every chapter's
story-pass verdict ok or fixed on the current text. Exit 0 only when all hold.

The chapter files are regenerated first, so an edited script makes its chapter's verdict stale. A verdict counts only when
the report behind it carries the SHA-1 of the current chapter text (tools/review.py)."""
import subprocess
import sys
from pathlib import Path

import review

ROOT = Path(__file__).resolve().parents[1]
STORY = "work/qa/story"


def start(*args):
    return subprocess.Popen([sys.executable, "-X", "utf8", *args], cwd=ROOT)


def main():
    running = {"text lint": start("tools/batches.py", "lint"), "graphics": start("tools/gfx.py", "check")}
    failed = []
    for args in (["tools/batches.py", "chapters"],
                 ["tools/skill.py", "qa_gate.py", "init", f"{STORY}/manifest.tsv", f"{STORY}/chapters", "--glob", "*.txt"],
                 ["tools/skill.py", "qa_gate.py", "check", f"{STORY}/manifest.tsv", f"{STORY}/verdicts"]):
        if start(*args).wait():
            failed.append("story pass: " + " ".join(args[:3]))
            break
    unread = review.unread()
    if unread:
        failed.append("story pass, no verdict from a report on the current text: " + ", ".join(unread))
    failed += [name for name, process in running.items() if process.wait()]
    print("phase 6: " + ("FAILED " + ", ".join(failed) if failed else "ok"))
    return bool(failed)


if __name__ == "__main__":
    raise SystemExit(main())
