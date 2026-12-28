"""Build both versions from the verified raw discs. Run python -X utf8 tools/build.py."""
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import check_rom
import tofarc

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
TOOLS = ROOT / "tools/mkpsxiso/mkpsxiso-2.30-win64"
DISCS = {v.lower(): ROOT / f"rom/Tales of Fandom Vol. 1 - {v} Version (Japan).bin"
         for v in ("Cless", "Mint")}


def _build_disc(version, output, edits, transform=None):
    # Run the two tools in the same fresh directory. The XML embeds the -x path.
    with TemporaryDirectory(prefix=f"{version}-", dir=WORK) as scratch:
        subprocess.run([TOOLS / "dumpsxiso.exe", "-q", "-x", "tree", "-s", "layout.xml", DISCS[version]],
                       cwd=scratch, check=True)
        archive = Path(scratch) / "tree/TOF.BIN"
        original = archive.read_bytes()
        if transform:
            edits = transform(next(archive.parent.glob("SLPS_*")), original)
        rebuilt = tofarc.repack(original, edits)
        if not edits and rebuilt != original:
            raise ValueError(f"{version}: TOF.BIN did not roundtrip")
        archive.write_bytes(rebuilt)

        image = output / f"tof1_{version}_en.bin"
        cue = image.with_suffix(".cue")
        subprocess.run([TOOLS / "mkpsxiso.exe", "-q", "-y", "-o", image, "-c", cue, "layout.xml"],
                       cwd=scratch, check=True)
        print(f"Built {cue}")


def build(output=ROOT / "build", edits=None):
    check_rom.check()
    WORK.mkdir(exist_ok=True)
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    for version in DISCS:
        _build_disc(version, output, edits)


if __name__ == "__main__":
    build()
