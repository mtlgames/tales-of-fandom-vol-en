"""Phase 7 done-when. Exit 0 only when all hold:

both English discs build (build.py re-imports the redrawn graphics and asserts every original string it replaces);
nothing changed that was not planned (verify.py): other disc files byte-identical, every changed EXE byte in a
declared range and in a write recorded with its original and new bytes, every pointer on its own string, every TOF.BIN
leaf the planned one, every copy of a redrawn image redrawn;
no Japanese left in any string the built EXE, the story scripts or the UI entries hold, bar tools/japanese_kept.tsv
(leftovers.py);
tests, text lint (with control codes), graphics check and the story pass on the current text (phase6_check.py);
docs/polish.md has no open line; both discs boot to the title screen.

    python -X utf8 tools/phase7_check.py
"""
import mmap
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

import build
import check
import leftovers
import marker
import tofarc
import verify

ROOT = Path(__file__).resolve().parents[1]
SECTOR = 2352


def run(*args):
    print(">", *args, flush=True)
    return subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT).returncode == 0


def files(track):
    """{name: (first sector, size)} of the disc's root directory."""
    def data(n):
        return track[n * SECTOR + 24:n * SECTOR + 24 + 2048]

    root = data(16)[156:190]
    lba, size = struct.unpack_from("<I", root, 2)[0], struct.unpack_from("<I", root, 10)[0]
    listing = b"".join(data(lba + i) for i in range(size // 2048))
    at, out = 0, {}
    while at < len(listing):
        n = listing[at]
        if not n:
            at = (at // 2048 + 1) * 2048
            continue
        name = listing[at + 33:at + 33 + listing[at + 32]].decode("latin1")
        if len(name) > 1:
            out[name] = (struct.unpack_from("<I", listing, at + 2)[0], struct.unpack_from("<I", listing, at + 10)[0])
        at += n
    return out


def read(track, entry):
    lba, size = entry
    return b"".join(track[(lba + i) * SECTOR + 24:(lba + i) * SECTOR + 24 + 2048]
                    for i in range((size + 2047) // 2048))[:size]


def same_sectors(a, x, b, y):
    """Subheader and data of every sector: the header (the position on disc) moves with the file."""
    count = (x[1] + 2047) // 2048
    return x[1] == y[1] and all(a[(x[0] + i) * SECTOR + 16:(x[0] + i + 1) * SECTOR] ==
                                b[(y[0] + i) * SECTOR + 16:(y[0] + i + 1) * SECTOR] for i in range(count))


def plan(exe, archive):
    """What the build should make of the original EXE and TOF.BIN: (EXE, its writes, TOF.BIN edits)."""
    with TemporaryDirectory() as temp:
        path, log = Path(temp) / "SLPS", []
        path.write_bytes(exe)
        edits = build.english(path, archive, log)
        return path.read_bytes(), log, edits


def writes():
    """[problems] with what the built discs change."""
    rows = verify.done_rows()
    problems, built, planned = [], {}, None
    for version, original in build.DISCS.items():
        with open(original, "rb") as f, open(ROOT / f"build/tof1_{version}_en.bin", "rb") as g:
            a, b = (mmap.mmap(h.fileno(), 0, access=mmap.ACCESS_READ) for h in (f, g))
            old, new = files(a), files(b)
            if set(old) != set(new):
                return [f"{version}: the disc's files changed"]
            exe_name = next(n for n in old if n.startswith("SLPS_"))
            for name in old:
                if name not in (exe_name, "TOF.BIN;1") and not same_sectors(a, old[name], b, new[name]):
                    problems.append(f"{version}: {name} changed")
            exe, patched = read(a, old[exe_name]), read(b, new[exe_name])
            archive, packed = read(a, old["TOF.BIN;1"]), read(b, new["TOF.BIN;1"])
        built[version] = patched, packed
        if planned is None:  # the two originals hold the same EXE and TOF.BIN
            planned = exe, archive, *plan(exe, archive)
        if (exe, archive) != planned[:2]:
            problems.append(f"{version}: the original EXE or TOF.BIN differs between the discs")
        _, _, expected, log, edits = planned
        if patched != expected:
            problems.append(f"{version}: the EXE is not the planned one")
        found = verify.exe(exe, patched, log, rows) + verify.archive(archive, packed, edits, rows)
        problems += [f"{version}: {p}" for p in found]
        print(f"{version}: {len(log)} EXE writes, {len(edits)} TOF.BIN leaves checked, {len(found)} problems")
        japanese = leftovers.check(patched, dict(tofarc.walk(archive)), dict(tofarc.walk(packed)), list(marker.rows()))
        problems += [f"{version}: {p}" for p in japanese]
        print(f"{version}: {len(japanese)} Japanese runs not listed as kept")
    if len(set(built.values())) != 1:
        problems.append("the two discs differ in their EXE or TOF.BIN")
    return problems


def main():
    if not run("tools/build.py"):
        print("phase 7: FAILED build")
        return 1
    # none of these writes what another reads, so they run at the same time as the write check
    steps = {"text, graphics or story pass": ["tools/phase6_check.py"],
             "write tests": check.TESTS[0], "other tests": check.TESTS[1]}
    for version in build.DISCS:
        steps[f"{version} smoke"] = ["tools/skill.py", "emu.py", f"build/tof1_{version}_en.cue", "--out",
                                     f"work/qa/smoke/{version}", "--route", "tools/routes/boot.txt", "--smoke"]
    with ThreadPoolExecutor(len(steps)) as pool:
        results = {name: pool.submit(run, *args) for name, args in steps.items()}
        failed = writes()
        failed += [name for name, result in results.items() if not result.result()]
    if "- [ ]" in (ROOT / "docs/polish.md").read_text(encoding="utf-8"):
        failed.append("docs/polish.md has open lines")
    print("phase 7: " + ("FAILED " + "; ".join(failed) if failed else "ok"))
    return bool(failed)


if __name__ == "__main__":
    raise SystemExit(main())
