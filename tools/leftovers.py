"""Japanese still shown by a built EXE and TOF.BIN (phase7_check.py, tests/test_leftovers.py).

jp_left.py (--sjis --dbcs --kanji-runs --min 2) walks every string the game can reach:
  exe      what any pointer word or lui + low-half pair of the built EXE points at, and every extracted EXE string,
           data rows included, where its pointers now lead;
  scripts  every string operand of every story script;
  ui       every extracted UI entry and its mirror, data rows included.
Every run it finds must have its own line in tools/japanese_kept.tsv (where, text, why), and every line its run.
"""
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import insert
import verify

ROOT = Path(__file__).resolve().parents[1]
KEPT = ROOT / "tools/japanese_kept.tsv"
RECORDS = (0x801095B4, 0x801095B4 + 157 * 8)  # the keyboard's (string, variant count) records


def is_text(data, at):
    """Do the bytes from at to their NUL read as a Japanese game string: strict Shift-JIS, no half-width kana (which
    is what a Latin pair, holding no Japanese, decodes to) and no control codes but tabs and line breaks?"""
    try:
        text = data[at:data.index(b"\0", at)].decode("cp932")
    except ValueError:  # no NUL, or not Shift-JIS
        return False
    return all(c in "\t\r\n" or c.isprintable() and not "｡" <= c <= "ﾟ" for c in text)


def exe_strings(built, rows):
    """[(slot, target)]: offsets in the built EXE.

    Every extracted string is listed where its pointers and loads now lead, and so are the ranking panel's names,
    whatever they hold. A reference nothing extracted is a string only if it reads as one (the rest point at tables,
    code and pixels). A keyboard record's string is read only when a key page points at the record.
    """
    references = verify.references(built)
    read = set(references.values())

    def unused(site):
        address = site + insert.BASE
        return RECORDS[0] <= address < RECORDS[1] and address not in read

    listed = []
    for row in rows:
        if not row["id"].startswith("exe:"):
            continue
        sites = [s - insert.BASE for s in row.get("ptr", [])]
        listed += [(s, struct.unpack_from("<I", built, s)[0] - insert.BASE) for s in sites if not unused(s)]
        loads = [s - insert.BASE for s in row.get("lo", [])]
        listed += [(s, references[s] - insert.BASE) for s in loads if s in references]
        # read where it lies, or by a load whose lui is out of reach (data rows only: insert.py moves no such row)
        if not sites and (not loads or any(s not in references for s in loads)):
            listed.append((row["offset"], row["offset"]))
    listed += [slot for table in verify.name_tables(built) for slot in table]
    extracted = {t for _, t in listed}
    found = [(s, a - insert.BASE) for s, a in references.items() if not unused(s)]
    return listed + [(s, t) for s, t in found
                     if 0 <= t < len(built) and t not in extracted and is_text(built, t)]


def script_strings(leaves):
    """[(name, bytes)] of every string operand of every story script."""
    out = []
    for path, blob in leaves.items():
        if not path.startswith("0005/"):
            continue
        area, = struct.unpack_from("<I", blob, 20)
        ops = list(struct.iter_unpack("<II", blob[32:area]))
        for i, (op, param) in enumerate(ops):
            if (op, param) == (0x12, 28) and ops[i - 4] == (3, 6):  # the score label call
                param = ops[i - 2][1]
            elif op != 0x17:
                continue
            start = area + param
            out.append((f"{path}+{param:X}", blob[start:blob.index(b"\0", start)]))
    return out


def ui_strings(original, leaves, rows):
    """[(name, bytes)] of every UI entry; original: the leaves the row ids were taken from."""
    out = []
    for row in rows:
        if "@" not in row["id"]:
            continue
        path, offset = row["id"].split("@")
        for leaf in [path] + ([row["mirror"]] if "mirror" in row else []):
            out.append((f"{leaf}@{offset}", verify.ui_string(leaf, original[leaf], leaves[leaf], int(offset))))
    return out


def scan(data, slots, program=False):
    """[(offset, text)] jp_left.py finds in data; slots: [(slot, target)]. program: data is the game's own file, so
    also report text stored one character per record, which no slot names (meaningless over strings laid end to end)."""
    with TemporaryDirectory() as temp:
        (Path(temp) / "data").write_bytes(data)
        (Path(temp) / "slots").write_text("\n".join(f"{s:X} {t:X}" for s, t in slots), encoding="ascii")
        result = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/jp_left.py"), f"{temp}/data", "--sjis",
                                 "--dbcs", "--kanji-runs", "--min", "2", "--limit", "0", "--slots", f"{temp}/slots"],
                                capture_output=True, text=True, encoding="utf-8")
    assert result.returncode in (0, 1), result.stderr
    out = []
    for line in result.stdout.splitlines()[:-1]:
        offset, size, rest = line.split(None, 2)
        if size != "spaced,":
            out.append((int(offset, 16), rest.split("  <- ")[0]))
        elif program:
            out.append((int(offset, 16), rest.split("  ", 1)[1]))
    return out


def japanese(built_exe, original, built, rows):
    """{(where, text)} of every Japanese run; original, built: TOF.BIN leaves."""
    out = set()
    for offset, text in scan(built_exe, exe_strings(built_exe, rows), program=True):
        out.add((f"exe:{offset + insert.BASE:08X}", text))
    named = script_strings(built) + ui_strings(original, built, rows)
    data, starts, slots = bytearray(), [], []
    for name, raw in named:
        starts.append((len(data), name))
        slots.append((len(data), len(data)))
        data += raw + b"\0"
    for offset, text in scan(bytes(data), slots):
        at, name = max(s for s in starts if s[0] <= offset)
        out.add((name, text))
    return out


def kept():
    """{(where, text): why} from japanese_kept.tsv."""
    out = {}
    for line in KEPT.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            where, text, why = line.split("\t")
            out[where, text] = why
    return out


def check(built_exe, original, built, rows):
    found, listed = japanese(built_exe, original, built, rows), kept()
    return ([f"Japanese at {where}: {text}" for where, text in sorted(found - listed.keys())]
            + [f"japanese_kept.tsv: nothing at {where} reads {text}" for where, text in sorted(listed.keys() - found)])
