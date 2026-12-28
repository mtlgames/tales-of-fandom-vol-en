"""String viewer: show any string in the game's own dialogue box, one shot per string.

    python -X utf8 tools/debug/viewer.py 10010:0 10020:5            script 10010, line 0 (its opcode 0x17 lines)
    python -X utf8 tools/debug/viewer.py 10020                      every line of script 10020
    python -X utf8 tools/debug/viewer.py 0020/1/3@0 --out work/qa/v a string of any other TOF.BIN leaf (tofarc.py text)
    python -X utf8 tools/debug/viewer.py 10020 --list               print ids and strings, run nothing

--disc/--tof choose the build (default: the original Cless disc and its unpacked tree). Shots land in OUT as
<id>.png with every other character turned into "_"; exit 1 lists the ids that never appeared.
"""
import argparse
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import tofarc  # noqa: E402
from skill import SKILL  # noqa: E402

DISC = "rom/Tales of Fandom Vol. 1 - Cless Version (Japan).cue"
TOF = "work/cless/tree/TOF.BIN"
HOST = "s10010"
BLOCK = 60  # strings per emulator run: the host script has more dialogue lines than this


def script_lines(blob):
    """Raw bytes of the string of every text instruction (opcode 0x17), in order."""
    count, area = struct.unpack_from("<I", blob, 8)[0], struct.unpack_from("<I", blob, 0x14)[0]
    out = []
    for k in range(count):
        op, param = struct.unpack_from("<II", blob, 0x20 + 8 * k)
        if op == 0x17:
            start = area + param
            out.append(blob[start:blob.index(0, start)])
    return out


def select(data, ids):
    """[(id, bytes)] for the ids asked for."""
    entries = tofarc.top(data)
    scripts = {name: blob for name, blob in tofarc.idpak(entries[5])}
    leaves = None
    out = []
    for i in ids:
        if "@" in i:
            if leaves is None:
                leaves = dict(tofarc.walk(data))
            path, off = i.split("@")
            blob, off = leaves[path], int(off, 0)
            out.append((i, blob[off:blob.index(0, off)]))
            continue
        name, _, n = i.partition(":")
        lines = script_lines(scripts[name])
        picked = [int(n)] if n else range(len(lines))
        out += [(f"{name}:{k}", lines[k]) for k in picked]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--disc", default=str(ROOT / DISC))
    ap.add_argument("--tof", default=str(ROOT / TOF))
    ap.add_argument("--out", default=str(ROOT / "work/qa/viewer"))
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    strings = select(Path(a.tof).read_bytes(), a.ids)
    if a.list:
        for i, b in strings:
            print(i, b.decode("cp932", "replace").replace("\n", "\\n"), sep="\t")
        return 0
    out = Path(a.out).resolve()
    missing = []
    for start in range(0, len(strings), BLOCK):
        block = strings[start:start + BLOCK]
        run = out / f"block{start // BLOCK:03d}"
        run.mkdir(parents=True, exist_ok=True)
        table = "{" + ",".join(f'{{"{i}","{b.hex()}"}}' for i, b in block) + "}"
        (run / "strings.lua").write_text(f"STRINGS = {table}\n", encoding="ascii")
        r = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/emu.py"), a.disc,
                            "--out", str(run), "--debugger", "--script", str(run / "strings.lua"),
                            "--script", str(ROOT / "tools/debug/warp.lua"),
                            "--script", str(ROOT / "tools/debug/viewer.lua"),
                            "--var", f"SCENE='{HOST}'", "--mash", "90", "--frames", str(2000 + 300 * len(block))],
                           capture_output=True, text=True, errors="replace")
        if r.returncode:
            print(r.stdout[-2000:], r.stderr[-2000:], sep="\n")
        for i, _ in block:
            shot = run / ("".join(c if c.isalnum() else "_" for c in i) + ".png")
            if shot.exists():
                shot.replace(out / shot.name)
            else:
                missing.append(i)
    print(f"{len(strings) - len(missing)}/{len(strings)} shown in {out}")
    if missing:
        print("never shown:", " ".join(missing[:40]))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
