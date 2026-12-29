"""Phase 7 done-when. Exit 0 only when all hold:

both English discs build (build.py re-imports the redrawn graphics and asserts every original string it replaces);
nothing changed that was not planned (verify.py): other disc files byte-identical, every EXE write recorded with its
original and new bytes, every pointer on its own string, every TOF.BIN leaf the planned one;
no Japanese left in the strings the engine loads from data rows (the ranking panel's glyph rows);
tests, text lint (with control codes), graphics check and the story pass on the current text (phase6_check.py);
docs/polish.md has no open line; both discs boot to the title screen.

    python -X utf8 tools/phase7_check.py
"""
import mmap
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import build
import ranking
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


def japanese_loads(patched):
    """jp_left.py over the glyph rows the ranking panel loads, and the places of the Japanese ones."""
    slots = [f"{slot - verify.BASE:X} {slot - verify.BASE:X}" for slot in (ranking.SLOT_A, ranking.SLOT_B)]
    for lui in ranking.LOADS:
        high, = struct.unpack_from("<H", patched, lui - verify.BASE)
        low, = struct.unpack_from("<h", patched, lui + 4 - verify.BASE)
        slots.append(f"{lui - verify.BASE:X} {(high << 16) + low - verify.BASE:X}")
    with TemporaryDirectory() as temp:
        (Path(temp) / "exe").write_bytes(patched)
        (Path(temp) / "slots").write_text("\n".join(slots), encoding="ascii")
        return run("tools/skill.py", "jp_left.py", f"{temp}/exe", "--sjis", "--dbcs", "--kanji-runs", "--min", "2",
                   "--slots", f"{temp}/slots")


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
        if not japanese_loads(patched):
            problems.append(f"{version}: Japanese in a string the engine loads")
    if len(set(built.values())) != 1:
        problems.append("the two discs differ in their EXE or TOF.BIN")
    return problems


def main():
    if not run("tools/build.py"):
        print("phase 7: FAILED build")
        return 1
    failed = writes()
    if not run("tools/phase6_check.py"):
        failed.append("text, graphics or story pass")
    if not run("-m", "pytest", "-q", "-m", "not slow", "tests"):
        failed.append("tests")
    if "- [ ]" in (ROOT / "docs/polish.md").read_text(encoding="utf-8"):
        failed.append("docs/polish.md has open lines")
    for version in build.DISCS:
        if not run("tools/skill.py", "emu.py", f"build/tof1_{version}_en.cue", "--out", f"work/qa/smoke/{version}",
                   "--route", "tools/routes/boot.txt", "--smoke"):
            failed.append(f"{version} smoke")
    print("phase 7: " + ("FAILED " + "; ".join(failed) if failed else "ok"))
    return bool(failed)


if __name__ == "__main__":
    raise SystemExit(main())
