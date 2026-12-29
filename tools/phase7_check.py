"""Phase 7 done-when. Exit 0 only when all hold:

both English discs build (build.py re-imports the redrawn graphics and asserts every original string it replaces);
nothing outside the allowed ranges changed: other disc files byte-identical, EXE writes only in the engine patches,
the relocation pool, the name-entry tables and the text slots of script/ (with the pointers to moved strings), TOF.BIN
leaves only where script/ and gfx/ say (romdiff.py over the EXE);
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
import insert
import marker
import tofarc

ROOT = Path(__file__).resolve().parents[1]
BASE = insert.BASE
SECTOR = 2352
# (RAM address, length): tools/asm/{latin,labels,mission}.asm, the relocation pool, name-entry pages 0 and 1
ENGINE = [(0x800910A8, 4), (0x80064640, 4), (0x800F9D54, 0x600), (0x80062498, 0x154), (0x8007B600, 4),
          (0x8007B61C, 4), (0x800F8154, 0x800), (insert.POOL[0], insert.POOL[1] - insert.POOL[0]), (0x800E7388, 0x1E0)]
# leaves the build changes beyond those named by script/ and gfx/: mission and panel sprite records, the widened box
EXTRA_LEAVES = {"0010", "0051/0/3/3/7", "0051/0/3/3/8", *insert.JUNK.values()}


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


def exe_ranges(old, new, rows):
    """File ranges the build may write. A moved string's pointers count only when they now point into the pool."""
    ranges = [(at - BASE, at - BASE + n - 1) for at, n in ENGINE]
    for row in rows:
        if not row["id"].startswith("exe:"):
            continue
        start = row["offset"]
        ranges.append((start, start + row["max"] - 1))
        for site in row.get("ptr", []):
            target, = struct.unpack_from("<I", new, site - BASE)
            if target == start + BASE or insert.POOL[0] <= target < insert.POOL[1]:
                ranges.append((site - BASE, site - BASE + 3))
        for site in row.get("lo", []):
            at, _ = insert.load(old, site)
            high, = struct.unpack_from("<H", new, at)
            low, = struct.unpack_from("<h", new, site - BASE)
            target = (high << 16) + low
            if target == start + BASE or insert.POOL[0] <= target < insert.POOL[1]:
                ranges += [(at, at + 1), (site - BASE, site - BASE + 1)]
    return ranges


def allowed_leaves(rows):
    out = set(EXTRA_LEAVES)
    for row in rows:
        key = row["id"]
        if "@" in key:
            out.add(key.split("@")[0])
            out.update([row["mirror"]] if "mirror" in row else [])
        elif not key.startswith("exe:"):
            out.add("0005/" + key.split(":")[0])
    for table in sorted((ROOT / "gfx").glob("*.tsv")):
        for line in table.read_text(encoding="utf-8").splitlines():
            if line[:1].isdigit() and "\t" in line:
                out.add(line.split("\t")[0].split("#")[0])
    return out


def writes():
    """[problems] with what the built discs change."""
    rows = [r for r in marker.rows() if r["status"] == "done"]
    problems, built = [], {}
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

        with TemporaryDirectory() as temp:
            (Path(temp) / "old").write_bytes(exe)
            (Path(temp) / "new").write_bytes(patched)
            ranges = [f"0x{lo:X}-0x{hi:X}" for lo, hi in exe_ranges(exe, patched, rows)]
            diff = subprocess.run([sys.executable, "-X", "utf8", "tools/skill.py", "romdiff.py", f"{temp}/old",
                                   f"{temp}/new", *ranges], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
            report = (diff.stdout + diff.stderr).strip().splitlines()
            print(f"{version} EXE:", *report[-12:], sep="\n  ")
            if len(exe) != len(patched) or diff.returncode:
                problems.append(f"{version}: EXE writes outside the allowed ranges")

        before, after = dict(tofarc.walk(archive)), dict(tofarc.walk(packed))
        if set(before) != set(after):
            problems.append(f"{version}: TOF.BIN entries appeared or vanished")
            continue
        # a leaf that grew takes its pak's padding with it: compare without trailing zeros
        changed = {p for p in before if before[p].rstrip(b"\0") != after[p].rstrip(b"\0")}
        allowed = allowed_leaves(rows)
        copies = {before[p] for p in allowed if p in before}
        stray = sorted(p for p in changed - allowed if before[p] not in copies)
        if stray:
            problems.append(f"{version}: TOF.BIN leaves changed with no text or graphics row: {', '.join(stray[:10])}")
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
