"""The phase-6 gates: a story verdict needs a report on the current text, and redrawn graphics lose no text and leave none."""
import hashlib
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402
import review  # noqa: E402


def test_report_on_an_older_chapter_is_refused(tmp_path):
    for d in ("chapters", "reports", "verdicts"):
        (tmp_path / d).mkdir()
    chapter, report, verdict = (tmp_path / p for p in ("chapters/01_a.txt", "reports/01_a.md", "verdicts/01_a.tsv"))
    polish = tmp_path / "polish.md"
    chapter.write_bytes(b"one\n")
    body = "### Issues\n#### Minor\nNone.\n### Assessment\nok - fine\n"
    report.write_text(body, encoding="utf-8")
    assert review.stale(tmp_path) == [chapter]  # no stamp: nobody knows which text it read
    report.write_text(review.STAMP.format(hashlib.sha1(b"one\n").hexdigest()) + body, encoding="utf-8", newline="\n")
    assert review.stale(tmp_path) == [] and review.unread(tmp_path) == ["01_a"]
    verdict.write_text("01_a\tok\t\n", encoding="utf-8")
    assert review.unread(tmp_path) == []
    os.utime(verdict, (1, 1))
    assert review.unread(tmp_path) == ["01_a"]  # the report is newer than the verdict
    chapter.write_bytes(b"two\n")
    verdict.unlink()
    assert review.unread(tmp_path) == ["01_a"]
    assert review.verdicts([], tmp_path, polish) == 1 and not verdict.exists()


class Picture:
    """A 40x20 image on white paper, enough of gfx.Tim for apply() and leftovers()."""
    w, h, rgb = 40, 20, [(248, 248, 248), (0, 0, 0)]
    holes, clear = set(), None

    def __init__(self, ink=()):
        self.index, self.cleared = bytearray(self.w * self.h), []
        for x, y in ink:
            self.index[y * self.w + x] = 1

    def nearest(self, colour):
        return int(sum(colour) < 372)


@pytest.mark.parametrize("ink, kinds", [
    ([(12, y) for y in range(6, 14)], ["spill"]),  # a stroke that ends 2 px under the rect
    ([(12, y) for y in range(6, 20)], ["art"]),  # a line that runs on
    ([(12, 8), (14, 13)], ["stray"]),
    ([(12, 8)], []),
])
def test_leftover_strokes(ink, kinds):
    old, new = Picture(ink), Picture(ink)
    gfx.apply(new, "8,4,10,8", "note", "", {"clear": "paper"})
    assert [kind for _, kind, _ in gfx.leftovers(old, new)] == kinds


def test_text_cut_at_the_edge_fails(monkeypatch):
    from PIL import Image
    monkeypatch.setattr(gfx, "draw", lambda text, style, opts, room: Image.new("RGBA", (12, 4), (0, 0, 0, 255)))
    gfx.apply(Picture(), "0,0,12,8", "note", "x", {"clear": "paper", "align": "l"})
    with pytest.raises(ValueError, match="loses 8 pixels"):
        gfx.apply(Picture(), "0,0,12,8", "note", "x", {"clear": "paper", "align": "l", "dx": "2"})
    gfx.apply(Picture(), "0,0,12,8", "note", "x", {"clear": "paper", "align": "l", "wide": "20", "from": "4"})
