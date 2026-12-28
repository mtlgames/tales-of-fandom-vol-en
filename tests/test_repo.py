"""Repo wiring that every phase relies on."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CLESS = ROOT / "work/cless/tree"
MINT = ROOT / "work/mint/tree"


def test_status_phases_pass_in_order():
    passes = [p["passes"] for p in json.loads((ROOT / "docs/status.json").read_text(encoding="utf-8"))["phases"]]
    assert passes == sorted(passes, reverse=True)


@pytest.mark.skipif(not (CLESS / "SLPS_033.75").is_file() or not (MINT / "SLPS_033.76").is_file(),
                    reason="discs not unpacked")
def test_both_discs_share_one_exe():
    """One script builds both versions only while this holds."""
    assert (CLESS / "SLPS_033.75").read_bytes() == (MINT / "SLPS_033.76").read_bytes()
