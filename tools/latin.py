"""Original 5-pixel Latin face and the two-letter code used by the PSX hook."""

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = 0x8000F800

# Five-bit scanlines in base 32. Each row of the table is eight consecutive
# characters, starting at space. Row 1 is the cap line, 7 the baseline.
FACE = """
0000000 4444404 aa00000 aavavaa 4fk4lu4 op248j3 cia8ldj 4440000
2488842 8422248 0a4v4a0 004v400 00000048 000v000 0000004 112448g
ehjlphe 4c4444e eh1248v u11611u 26aiv22 vggu11u egguhhe v124888
ehhehhe ehhf11e 0040040 0040048 1248421 00v0v00 g84248g eh12404
ehlnmge ehhvhhh uhhuhhu ehggghe uhhhhhu vgguggv vgguggg ehgnhhf
hhhvhhh e44444e 72222ic hikokih ggggggv hvllhhh hpljjhh
ehhhhhe uhhuggg ehhhlid uhhukih fgge11u v444444 hhhhhhe hhhhha4
hhhllla hha4ahh hha4444 v1248gv e88888e gg84421 e22222e 4ah0000 0000000v
8400000 00e1fhf gguhhhu 00eggge 11fhhhf 00ehvge 348u888 00ehhhf1e
gguhhhh 40c444e 20622222c ggikoki c44444e 00qllll 00uhhhh 00ehhhe
00uhhhugg 00fhhhf11 00mpggg 00fge1u 88u8886 00hhhhf 00hhha4 00hhlla
00ha4ah 00hhhhf1e 00v248v 348g843 4444444 o42124o 09m0000
"""


def font():
    patterns = FACE.split()
    assert len(patterns) == 95
    result = bytearray()
    for pattern in patterns:
        assert 7 <= len(pattern) <= 9
        result.extend([0, 0])
        result.extend(int(digit, 32) for digit in pattern.ljust(9, "0"))
    return bytes(result)


def encode(line):
    """One line. A0-CF selects a pair of left letters. Trail 40-9E or A0-FE selects parity."""
    out = bytearray()
    for left, right in zip(line[::2], (line + " ")[1::2]):
        x, y = ord(left) - 32, ord(right) - 32
        if not (0 <= x < 95 and 0 <= y < 95):
            raise ValueError(f"unsupported Latin pair {left + right!r}")
        out.extend((0xA0 + x // 2, 0x40 + (x % 2) * 96 + y))
    return bytes(out)


def assemble(folder, source):
    """Run one tools/asm file over folder/game.exe."""
    subprocess.run([ROOT / "tools/armips/armips.exe", ROOT / "tools/asm" / source, "-erroronwarning"],
                   cwd=folder, check=True)


def patch(path):
    """Assemble in a private build directory. Never patch the unpacked source."""
    raw = path.read_bytes()
    offset = 0x800F9D54 - BASE
    assert raw[0x80064640-BASE:0x80064644-BASE] == bytes.fromhex("4490010c")
    (path.parent / "latin.dat").write_bytes(font())
    (path.parent / "game.exe").write_bytes(raw)
    assemble(path.parent, "latin.asm")
    patched = (path.parent / "game.exe").read_bytes()
    assert len(raw) == len(patched) and patched[offset:offset+4] == bytes.fromhex("ff008830")
    path.write_bytes(patched)
