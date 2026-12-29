"""The online ranking panel in English (tools/asm/ranking.asm, docs/re/engine.md).

The game cuts its labels out of two rows of glyphs, "題名評価作者題材：…" and "０１２３…名作". The rows and the sprites
cut from them are rebuilt here: every offset is counted from the words below, one letter = 6 px = half a glyph cell.
"""
import json
from pathlib import Path

import latin

ROOT = Path(__file__).resolve().parents[1]
# The two rows, in the order the game uploads them; 40 letters = the 20 cells of the original's widest row.
ROW_A = {"TITLE": "Title:", "RATING": "Rating: ", "AUTHOR": "Author: ", "SUBJECT": "Subject:", "SCORE": "Score ",
         "PERCENT": "%"}
ROW_B = {"DIGITS": "0123456789", "NUMBER": "#", "POINT": ".", "PENDING": "Under review", "POPULAR": "Popular ",
         "CLASSIC": "Classic "}
AGES = ("(under 10)", "(10-19)", "(20-29)", "(30-39)", "(40 or over)")  # values 1..5 of the entry's age group
ROOM = 40  # letters in a row
SLOT_A, SLOT_B = 0x8003CFF8, 0x8003D024  # the Japanese rows; A is replaced in place, B's load is repointed
SPACE = (0x8008D758, 0x8008EA9C)  # the sprite code this replaces, with the new strings behind the new code
LOADS = (0x8008D064, 0x8008D098)  # lui of the two row loads
UPLOADS = (0x8008D0CC, 0x8008D1C0)  # the name uploads this skips


def row(words):
    return "".join(words.values())


def padded(text):
    return text + " " * (len(text) % 2)


def data(text):
    return ",".join(map(str, latin.encode(text) + b"\0"))


def names(group):
    """The English of one of the upload filters' lists (0020/1/<group>: genres, series), in the game's order."""
    rows = json.loads((ROOT / "script/ui/0020.json").read_text(encoding="utf-8"))
    found = {int(r["id"].split("/")[3].split("@")[0]): r["en"] for r in rows if r["id"].startswith(f"0020/1/{group}/")}
    return [found[i] for i in range(len(found))]


def includes():
    """{file: armips source}: the word equates, the row that replaces the first Japanese one, the other strings."""
    out = []
    for words in (ROW_A, ROW_B):
        assert len(row(words)) <= ROOM
        at = 0
        for name, text in words.items():
            out.append(f"{name} equ {at}\n{name}_N equ {len(text)}")
            at += len(text)
    strings = [f"row_b:\n    .byte {data(padded(row(ROW_B)))}"]
    tables = []
    # the names row, in letters: genre 0-9, series 10-19, age 20-39
    for table, texts, room in (("genre", names(15), 10), ("series", names(16), 10), ("age", AGES, 20)):
        for i, text in enumerate(texts):
            assert len(padded(text)) <= room, text
            strings.append(f"{table}{i}:\n    .byte {data(padded(text))}")
        out.append(f"{table.upper()}_COUNT equ {len(texts)}")
        tables.append(f"{table}_table:\n    .word " + ", ".join(f"{table}{i}" for i in range(len(texts))))
    strings += ["    .align 4", *tables]
    return {"ranking.inc": "\n".join(out) + "\n", "ranking_strings.inc": "\n".join(strings) + "\n",
            "ranking_row_a.inc": f"    .byte {data(padded(row(ROW_A)).ljust(ROOM))}\n"}


def patch(folder):
    """Assemble over folder/game.exe."""
    for name, source in includes().items():
        (folder / name).write_text(source, encoding="ascii")
    latin.assemble(folder, "ranking.asm")
