"""Build both versions from the verified raw discs. Run python -X utf8 tools/build.py."""
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import check_rom
import insert
import latin
import ranking
import tofarc

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
TOOLS = ROOT / "tools/mkpsxiso/mkpsxiso-2.30-win64"
DISCS = {v.lower(): ROOT / f"rom/Tales of Fandom Vol. 1 - {v} Version (Japan).bin"
         for v in ("Cless", "Mint")}


def changes(old, new, writer):
    """The runs of bytes a patch changed, as (offset, new bytes, writer)."""
    assert len(old) == len(new), writer
    return [(m.start(), new[m.start():m.end()], writer)
            for m in re.finditer(rb"[^\0]+", bytes(a ^ b for a, b in zip(old, new)))]


def engine(exe, log):
    """The engine patches (tools/asm) on one disc's EXE, in place; returns the patched bytes."""
    before = exe.read_bytes()
    latin.patch(exe)
    program = exe.parent / "game.exe"
    program.write_bytes(exe.read_bytes())
    log += changes(before, program.read_bytes(), "latin.asm")
    for name, step in (("mission.asm", None), ("labels.asm", None), ("ranking.asm", ranking.patch)):
        before = program.read_bytes()
        step(exe.parent) if step else latin.assemble(exe.parent, name)
        log += changes(before, program.read_bytes(), name)
    return program.read_bytes()


def english(exe, archive, log=None):
    """Patch one disc's EXE in place; returns the TOF.BIN leaves to replace (text, graphics, sprite records).
    log, if given, receives every EXE write as (file offset, bytes, writer)."""
    log = [] if log is None else log
    patched = bytearray(engine(exe, log))
    leaves = dict(tofarc.walk(archive))
    edits = insert.text(patched, leaves, log)
    edits.update(insert.pictures({**leaves, "_archive": archive}))
    exe.write_bytes(patched)
    return edits


def _build_disc(version, output, edits, transform=None, resize=False):
    # Run the two tools in the same fresh directory. The XML embeds the -x path.
    with TemporaryDirectory(prefix=f"{version}-", dir=WORK) as scratch:
        subprocess.run([TOOLS / "dumpsxiso.exe", "-q", "-x", "tree", "-s", "layout.xml", DISCS[version]],
                       cwd=scratch, check=True)
        archive = Path(scratch) / "tree/TOF.BIN"
        original = archive.read_bytes()
        if transform:
            edits = transform(next(archive.parent.glob("SLPS_*")), original)
        rebuilt = tofarc.repack(original, edits, resize)
        if not edits and rebuilt != original:
            raise ValueError(f"{version}: TOF.BIN did not roundtrip")
        archive.write_bytes(rebuilt)

        image = output / f"tof1_{version}_en.bin"
        cue = image.with_suffix(".cue")
        subprocess.run([TOOLS / "mkpsxiso.exe", "-q", "-y", "-o", image, "-c", cue, "layout.xml"],
                       cwd=scratch, check=True)
        print(f"Built {cue}")


def build(output=ROOT / "build", edits=None, transform=None):
    """With no transform and no edits, the identity pair."""
    check_rom.check()
    WORK.mkdir(exist_ok=True)
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    for version in DISCS:
        _build_disc(version, output, edits, transform, resize=transform is english)


if __name__ == "__main__":
    build(transform=english)
