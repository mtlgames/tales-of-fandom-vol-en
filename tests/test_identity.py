"""Phase 3. Rebuild both raw tracks from scratch, including nested TOF.BIN tables."""
import filecmp
import mmap
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import build  # noqa: E402
import tofarc  # noqa: E402


def sample_archive():
    """Two nested offset paks and an ID pak, separated by empty top entries."""
    sector = tofarc.SECTOR
    header = struct.pack("<8I", 1, 6, 0, 1, 1, 1, 1, 1)
    # Inner header ends in a non-offset word. Outer header has an explicit end.
    inner = struct.pack("<4I", 2, 16, 20, 0xDEADBEEF) + b"one!two!"
    outer = struct.pack("<3I", 1, 12, 12 + len(inner)) + inner
    script = struct.pack("<3I", 1, 12, 16) + b"text"
    ids = struct.pack("<5I", 2, 10020, 32, 90100, 32 + len(script))
    return (header.ljust(sector, b"H") + outer.ljust(sector, b"P")
            + (ids.ljust(32, b"G") + script).ljust(sector, b"T"))


def test_nested_edits_preserve_gaps_and_tails():
    data = sample_archive()
    assert tofarc.repack(data) == data
    leaves = dict(tofarc.walk(data))
    assert leaves["0000/0/1"] == b"two!"
    assert leaves["0005/10020"].endswith(b"text")
    edits = {"0000/0/1": b"new!", "0005/10020": leaves["0005/10020"][:-4] + b"line"}
    expected = bytearray(data)
    for old, new in ((b"two!", b"new!"), (b"text", b"line")):
        pos = data.index(old)
        expected[pos:pos + 4] = new
    assert tofarc.repack(data, edits) == expected


def test_reject_unapplied_or_resized_edits():
    with pytest.raises(ValueError, match="unknown"):
        tofarc.repack(sample_archive(), {"0005/12345": b"?"})
    with pytest.raises(ValueError, match="expected 4 bytes"):
        tofarc.repack(sample_archive(), {"0000/0/1": b"too long"})


def test_three_file_sound_bank_takes_precedence_over_id_guess():
    # Like entry 0215, the first file starts with words that could close an ID table.
    bank = struct.pack("<5I", 3, 20, 32, 36, 40) + b"XABp" + struct.pack("<I", 40) + b"datafilelast"
    assert tofarc.idpak(bank) is not None
    assert tofarc.children(bank) == [("0", bank[20:32]), ("1", b"file"), ("2", b"last")]


@pytest.mark.slow
def test_disc_identity(tmp_path):
    # Clean up the images immediately, even when pytest retains its last three runs.
    with TemporaryDirectory(dir=tmp_path) as temp:
        output = Path(temp)
        build.build(output)
        for version in ("cless", "mint"):
            image = output / f"tof1_{version}_en.bin"
            assert filecmp.cmp(build.DISCS[version], image, shallow=False), version
            cue = image.with_suffix(".cue").read_text().split()
            assert cue == ["FILE", f'"{image.name}"', "BINARY", "TRACK", "01", "MODE2/2352",
                           "INDEX", "01", "00:00:00"]

        # An XML pointing at the pristine tree would also pass the comparison.
        marker = b"TOF-test-script-10020"
        build._build_disc("cless", output, {"0005/10020": marker.ljust(32768, b"\0")})
        with (output / "tof1_cless_en.bin").open("rb") as f:
            with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as track:
                assert track.find(marker) >= 0
