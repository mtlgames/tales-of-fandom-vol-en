"""Release-gate helper commands called by tools/release.py.

    python -X utf8 tools/release_checks.py smoke
    python -X utf8 tools/release_checks.py jp_left
    python -X utf8 tools/release_checks.py boxes
    python -X utf8 tools/release_checks.py debug_off
"""
import subprocess
import sys
from pathlib import Path

import build
import marker
import phase7_check
import story_tour
import textfit
import tofarc
from skill import SCRIPTS

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-X", "utf8"]


def smoke():
    for version in build.DISCS:
        cmd = PY + [f"{SCRIPTS}/emu.py", f"build/tof1_{version}_en.cue", "--out",
                    f"work/qa/release-smoke/{version}", "--route", "tools/routes/boot.txt", "--smoke"]
        r = subprocess.run(cmd, cwd=ROOT)
        if r.returncode:
            print(f"{version} smoke failed (exit {r.returncode})")
            return r.returncode
    return 0


def jp_left():
    problems = phase7_check.writes()
    for p in problems[:40]:
        print(p)
    if problems:
        print(f"jp_left/verify: {len(problems)} problems")
    return 1 if problems else 0


def boxes():
    lines = ["# id\tgroup\tjp\ten"]
    for row in marker.rows():
        if row["status"] in ("data", "blank"):
            continue
        group = marker.group(row)
        jp = row["jp"].replace("[tab]", "").replace("[cr]", "").replace("[n]", r"\n")
        if row["box"] in ("message", "imode"):
            # Original 21st cells run into the frame (docs/re/engine.md).
            jp = r"\n".join(s[:20] for s in jp.split(r"\n"))
        en = row["en"]
        if group in ("card", "card-prefix", "new"):
            # Written as full-width Shift-JIS (two cells per letter) to match docs/boxes.tsv.
            en_out = "".join("\u3000" if c == " " else chr(ord(c) + 0xFEE0) for c in en)
        else:
            en_out = r"\n".join(textfit.layout(group, en))
        lines.append("\t".join([row["id"], group, jp, en_out]))
    out = ROOT / "build/text.tsv"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return subprocess.run(PY + [f"{SCRIPTS}/boxes.py", str(out), "docs/boxes.tsv"], cwd=ROOT).returncode


def debug_off():
    """Confirm no debug launcher or marker text is compiled into either built disc, and qa_gate scope is clean."""
    problems = []
    for version, orig in build.DISCS.items():
        built = ROOT / f"build/tof1_{version}_en.bin"
        orig_exe, _ = story_tour.disc_files(orig)
        built_exe, built_arc = story_tour.disc_files(built)
        # Task table (0x800E4914) and debug launcher (0x8004DBB4) must stay untouched.
        for label, addr, size in (("task table", 0x800E4914, 0x100), ("debug launcher", 0x8004DBB4, 0x40)):
            off = addr - 0x8000F800
            if built_exe[off:off + size] != orig_exe[off:off + size]:
                problems.append(f"{version}: {label} at {addr:08X} was modified")
        leaves = dict(tofarc.walk(built_arc))
        if b"quick brown fox" in leaves["0005/10010"] or b"[0000]" in leaves["0005/10010"]:
            problems.append(f"{version}: marker text found in story script 0005/10010")
    scope = subprocess.run(PY + [f"{SCRIPTS}/qa_gate.py", "scope", "work/qa/manifest.tsv"],
                           cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if scope.returncode or scope.stdout.strip() or "0 scenes to re-tour" not in scope.stderr:
        problems.append(f"qa_gate.py scope not clean: {(scope.stdout + scope.stderr).strip()}")
    for p in problems:
        print(p)
    if not problems:
        print("debug_off: ok (no debug hooks or marker text; 0 scenes to re-tour)")
    return 1 if problems else 0


COMMANDS = {"smoke": smoke, "jp_left": jp_left, "boxes": boxes, "debug_off": debug_off}


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        sys.exit(f"usage: {sys.argv[0]} {'|'.join(COMMANDS)}")
    raise SystemExit(COMMANDS[sys.argv[1]]())
