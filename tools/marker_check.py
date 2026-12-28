"""Exercise the marker disc from cold boots, then run the width gate."""

import hashlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

from marker import DISC, OUT, ROOT, build_marker, markers
from skill import SCRIPTS
import latin

ROUTES = {
    "boot": ["--route", "tools/routes/boot.txt", "--smoke", "--shots", "1250,1640",
             "--script", "tools/debug/measure.lua", "--var", "DEFAULTS=1"],
}


def warp(scene, frames=2600, *args):
    return ["--script", "tools/debug/warp.lua", "--var", f"SCENE='{scene}'",
            "--frames", str(frames), *args]


for name in ("options options_lab options_screen options_subtitles memcard_menu gallery_view "
             "dora_login dora_play dora_skits dora_web_list online online_search online_notice dora_replay").split():
    ROUTES[name] = warp(name)
ROUTES["editor_settings"] = warp("editor_settings", 4600)
ROUTES["story"] = warp("s10010", 2200, "--shots", "1080,1650", "--script", "tools/debug/measure.lua",
                       "--var", "VRAM_FRAME=1650")
ROUTES["pause"] = warp("s10010+700,start", 2550)
ROUTES["caption"] = warp("s90026", 1800)
ROUTES["choice"] = warp("s10020@975", 2800, "--var", "PC_AFTER=1410")
ROUTES["bookmark"] = warp("s10010+700,start,160,down,circle", 3000, "--debugger",
                          "--script", "tools/debug/measure.lua", "--var", "BOOKMARK=1")
KEYS = "m3.18+circle,200,circle,200,circle,200,circle,200,down,circle,300,circle,120,"
TYPE = KEYS + "circle,120,circle,120,"
TITLE = TYPE + "triangle,circle,160,r2,160,cross,250,down,circle,180,"
EDIT = TITLE + "circle,circle,250,down,circle,180,circle,450,"
ROUTES["cut"] = warp(EDIT + "triangle", 7100, "--shots", "5500,6100")
ROUTES["background"] = warp(TITLE + "circle,circle,circle,250,down,circle,180,circle", 6800)
ROUTES["warning"] = warp(EDIT + "down,circle,250,circle", 7400, "--shots", "6590",
                         "--debugger", "--script", "tools/debug/measure.lua", "--var", "STYLE=1")
ROUTES["credits"] = warp("credits", 7500, "--shots", "2600,3400,5000,5800,7400")


def torture():
    data = [b"\n".join(map(latin.encode, line.split("\n"))) for line in LINES]
    entries = ",".join(f'{{"test{i}","{b.hex()}"}}' for i, b in enumerate(data))
    return warp("s10010", 4300, "--debugger", "--script", "tools/debug/viewer.lua",
                "--var", "STRINGS={" + entries + "}", "--mash", "90")


LINES = ["".join(map(chr, range(32, 72))), "".join(map(chr, range(72, 112))),
         "".join(map(chr, range(112, 127))) + "  Wide MM ii WW  1234567",
         "M" * 40 + "\n" + "W" * 40]
ROUTES["torture"] = torture()


def fields():
    samples = ['{"card",0x8003cf94}', '{"prefix",0x8003cf50}', '{"new",0x800e7378}',
               '{"country",0x80109c30,0x800fea88}', '{"region",0x8003d77c,0x800fea9a}',
               '{"age",0x8003d7ac,0x800fea9a}']
    ids = {"0018@104": "imode", "0054/1/0/0/3@4": "search", "0054/1/1/0/8@4": "subject",
           "0054/1/2/0/2@4": "years", "0054/1/3/0/0@4": "voted"}
    for row, _, data, _ in markers():
        if row["id"] in ids:
            samples.append('{"%s","%s"}' % (ids[row["id"]], data.hex()))
    assert len(samples) == 6 + len(ids)
    # A transition hides the tenth host draw.
    samples.insert(9, '{"transition",0x800e7378}')
    return warp("s10010", 6200, "--debugger", "--script", "tools/debug/fields.lua",
                "--var", "FIELDS={" + ",".join(samples) + "}", "--mash", "90")


ROUTES["fields"] = fields()


def run(name):
    folder = OUT / name
    cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(DISC),
           "--out", str(folder), *ROUTES[name]]
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(name + "\n" + result.stdout[-1200:] + result.stderr[-1200:])
    print(name, "ok", flush=True)


def ink(line):
    font = latin.font()
    for y in range(11):
        yield bytes(bool(font[(ord(c)-32)*11+y] & (16 >> x)) for c in line for x in range(6))


def verify_ink(image, line, x, y):
    for dy, row in enumerate(ink(line)):
        actual = bytes(image.getpixel((x+i, y+dy)) < 32 for i in range(len(row)))
        if actual != row:
            raise ValueError(f"glyph mismatch at {x},{y+dy}: {line!r}")


def visible(frame, tags):
    """Look for one intact ID in a flat ink colour against varying backgrounds."""
    w, h = frame.size
    pixels = frame.tobytes()
    glyphs = {tuple(ink(c)): c for c in "[]0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
    # Locate the first glyph once even in groups with thousands of candidate IDs.
    for first in sorted({s[0] for s in tags}):
        offsets = [y*w+x for y, row in enumerate(ink(first)) for x, v in enumerate(row) if v]
        for pos in range((h-10)*w):
            colour = pixels[pos+offsets[0]]
            if pixels[pos] == colour or pixels[pos+offsets[-1]] != colour:
                continue
            if not all(pixels[pos+i] == colour for i in offsets):
                continue
            for size in (2, 4, 6):
                if pos % w + size*6 > w:
                    continue
                cells = pixels[pos:pos+11*w]
                mask = [bytes(c == colour for c in cells[i*w:i*w+size*6]) for i in range(11)]
                decoded = "".join(glyphs.get(tuple(line[i:i+6] for line in mask), "?")
                                  for i in range(0, size*6, 6))
                if decoded in tags:
                    return True
    return False


def verify_groups(text):
    tags = {}
    for line in text[1:]:
        key, group, jp, en = line.split("\t")
        tags.setdefault(group, set()).add(en.split("]")[0] + "]" if en.startswith("[") else en[:2])
    for line in (ROOT / "docs/boxes.tsv").read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            continue
        group, _, _, path, _ = line.split("\t")
        with Image.open(ROOT / path) as image:
            frame = image.convert("L")
        if frame.width == 640:
            frame = frame.crop((1, 0, 641, 480)).resize((320, 240), Image.Resampling.NEAREST)
        if group.startswith("card"):
            # The six SJIS glyphs [0010] and [0011] seen in the viewer.
            expected = {"card": "addf27d4697e3367e31f1cc7f5ef470becaf2fbd08cf77d3b4e5b9108de8945d",
                        "card-prefix": "63b86727c583c06fc4266f63e09ab6a82e3990d92a88a6f623249017f1dac549"}
            bits = bytes(i < 32 for i in frame.crop((40, 20, 112, 32)).tobytes())
            if hashlib.sha256(bits).hexdigest() != expected[group]:
                raise ValueError(f"missing Shift-JIS marker in {path}")
        elif not visible(frame, tags[group]):
            raise ValueError(f"no {group} marker visible in {path}")


def check_shots():
    if "OPTIONS 3f" not in (OUT / "boot/log.txt").read_text(encoding="utf-8"):
        raise ValueError("new user did not start with subtitles on")
    for i, test in enumerate(LINES):
        with Image.open(OUT / f"torture/test{i}.png") as frame:
            for n, line in enumerate(test.split("\n")):
                verify_ink(frame.convert("L"), line, 40, 20 + n*12)
    text = (OUT / "text.tsv").read_text(encoding="utf-8").splitlines()
    marked = {key: en for key, _, _, en in (s.split("\t") for s in text[1:])}
    with Image.open(OUT / "story/f001650.png") as frame:
        for n, line in enumerate(marked["10010:2"].split(r"\n")):
            verify_ink(frame.convert("L"), line, 40, 20 + n*12)
    # Two palettes of the same score label. The GPU stores four pixels per word.
    raw = (OUT / "story/text.vram.bin").read_bytes()
    pixels = bytes(0 if sample else 255 for y in range(340, 364)
                   for byte in raw[y*2048+1920:y*2048+1992] for sample in (byte & 15, byte >> 4))
    score = Image.frombytes("L", (144, 24), pixels)
    for y in (0, 12):
        verify_ink(score, marked["10010:label"], 0, y)
    score.save(OUT / "story/score.png")
    verify_groups(text)
    print("Printable ASCII, double space, odd padding, relocated dialogue and both score draws match")
    subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "boxes.py"),
                    str(OUT / "text.tsv"), "docs/boxes.tsv"], cwd=ROOT, check=True)


if __name__ == "__main__":
    if not sys.argv[1:]:
        build_marker()
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(run, sys.argv[1:] or ROUTES))
    if not sys.argv[1:]:
        check_shots()
