# Text: encoding, scripts, renderer, font, pointers, free space

Addresses are RAM addresses in `SLPS_033.75`; file offset = address - 0x8000F800.

## Encoding (**verified**: on-screen lines match the decoded script)
- Shift-JIS (cp932), NUL-terminated. Control bytes inside script text: `0x0A` newline (2,611) and `0x09` (5,098, mostly
  mid-line; the renderer skips it, meaning unknown, **guess**: a pause or voice-timing mark). Two literal `\N` in 10692.

## Extracting from the original

`python -X utf8 tools/extract.py` checks both BIN hashes, reads the shared files from Cless
(LBA 24 and 4069), then fills missing files in `script/`. Use `--out work/fresh` to compare a new
dump with an edited tree. The phase check is `python -X utf8 -m pytest -q tests/test_extract.py`.
It compares the committed source fields and every encoded string to the original, including
both physical copies of the menus. It also checks all known pointer tables and scans for
names and runs of four kana. Short isolated glyphs, text assembled by code and pictures
can evade these scans. Check those during the marker tour.

The 8,781 JSON rows comprise 7,816 candidates for translation, 755 blanks and 210 data rows.
Phase 5 reclassified the seven symbol banks at 0020/1/21 as input data, including their mirrors.
`max` starts as the original payload length in bytes, excluding NUL and padding. Measure actual
box limits in phase 5. Keep `blank` and `data` byte-exact during the marker build. These include
empty lines, spacing, 34 square placeholders, input and formatting tables. The keyboards
and ranking glyphs are data rows the engine work replaces (their order and indices matter): see
[engine.md](engine.md).

`tools/tbl.py` uses CP932 pairs, printable ASCII and `tbl/jp.tbl`. The tokens are `[tab]`, `[n]`
and `[cr]`. `[8540]` represents a game glyph absent from CP932. Keep the two literal `\N`
sequences distinct from newlines. The extractor decodes exact spans and excludes terminators.

## Story scripts: `TOF.BIN` entry 5 (**verified**, `tests/test_extract.py`; on screen from 10010)
- 313 files. Header: `+0x08` instruction count, `+0x14` string area offset (= 0x20 + 8 × count), `+0x18` asset count,
  `+0x1C` asset table offset.
- Instructions from 0x20: `(u32 opcode, u32 param)`. Opcode `0x17` shows the string at `string area + param`.
- 6,864 text instructions, about 209 KB of Japanese. Longest file 55,296 bytes. A script loads verbatim.
- `script/story/<id>.json` uses viewer IDs `<id>:<line>`. `offset` and `ptr` are file offsets in that
  script, respectively the payload and the word holding its relative pointer.
- 88 more strings are score labels (`<id>:label`). Two calls to function 28 with arguments
  (6, 0, offset) and (7, 28, offset) share each label. Patch **both** words listed in `ptr`.
  20030, 20080 and 20172 put the label between lines. All others put it first.
- Function 11 selects the box. First arguments 0, 2, 3 and 8 give 6,479 dialogue, 104 location,
  263 choice and 18 caption rows respectively. All choices agree with opcode 0x1A through 0x18/19.
  **Guess** for the speaker. `actor` tracks the first argument to sprite calls 2, 4 and 23,
  respecting arithmetic in coordinates. Function 12 with 0, non-dialogue and blank lines clear
  the hint. The opening exchange in 10010 matches Chester and Ami. Movement, props and branches
  can mislead this linear scan. Check `speaker` in context before using it.
- The string pool ends at the asset table with 0-3 zero bytes. After the asset IDs (4 bytes each),
  sector padding can contain old script fragments, even whole Japanese lines. Preserve this tail.
- Most lines are voiced. Text shows only with the option 字幕表示 (subtitles) set to する; **the default is しない**.

## Other text (**verified** against the disc)

UI IDs are `leaf@byteOffset` from `tofarc.walk`. Each row represents one leaf except in 0018.
`xy` records the two leading halfwords for positioned strings. EXE IDs use the RAM address.

| Where | Rows and format |
|---|---|
| EXE | 507 including the input tables, bookmark menu, card titles, editor words, profiles and fixed alphabet |
| 0020 and 0049 | 207 messages and 117 menu rows. Write each edit to its `mirror` too |
| 1366 | 173 gallery entries × 4 fields, including blank captions and page numbers |
| 0056 | 205 positioned credit lines |
| 0054 / 0051 / 0017 | 38 / 30 / 9 positioned drama editor, option and login strings |
| 0018 | 24 i-mode messages. Count and 25 byte offsets, halfword alignment, CRLF, no NUL |

The last 0020 message (0/117/1) occupies 36 bytes including NUL and alignment. The next
19,420 bytes contain fragments of earlier messages and gallery records beyond the final indexed
string. The test pins this tail by hash in both copies. Preserve it during insertion.

## Pointers
- Scripts use offsets relative to the string area for both pointer forms above. UI uses nested
  offset paks. For 0018, `ptr` points to the offset word within that leaf.
- EXE `ptr` lists RAM sites of 651 absolute pointers in six tables (`extract.POINTERS`).
  Some glyph bitmaps also match aligned addresses. Never repoint by global search.
  `lo` lists RAM sites of instructions using the low half. Recover the base and check all
  sharing and copy lengths before relocating. Card names are copied into save headers.
- **Verified** by disassembly and tests. All six unresolved strings from recon have
  `lui` / `addiu` references. The addresses below are in RAM.

| String | LUI | ADDIU |
|---|---|---|
| 800104CC | 8005860C | 80058610 |
| 8003CF50 | 80088338 | 80088340 |
| 8003CF94 | 800890E0 | 800890E4 |
| 8003CFC0 | 80089434 | 80089438 |
| 800E6528 | 8005AFE4 | 8005AFE8 |
| 800E7200 | 8006005C | 80060060 |

## Renderer (**verified**: read watchpoint on the line, then disassembly)
- Line draw loop 0x80049EF4-0x8004A0EC: a byte with bit 7 set is a two-byte glyph, `0x0A` is a newline, **every other
  byte is skipped, ASCII included**. Cursor advances 3 VRAM units (12 px) per glyph, 12 px per line.
- Glyph call 0x80064620 (code, work buffer, rect, colour): `LoadImage` of one 12×12 4bpp cell into VRAM. Also called
  from 0x8005F144, 0x80061B8C, 0x80065D10, 0x8006612C, 0x8008A5E4, 0x8008A95C.
- The [marker build](engine.md) hooks the shared glyph lookup for paired Latin letters.
- The dialogue box holds about 20 full-width cells on 2 lines (4,547 one-line, 2,315 two-line strings).

## Font (**verified**: `tools/font.py` renders it)
- In the EXE, fixed 1bpp glyphs: 11 rows × one little-endian halfword (22 bytes); 12 pixel masks at 0x800FA4A0.
- Code → index at 0x80064110 / 0x800641EC, with a 14-entry substitution at 0x80064760.
  Kana/symbol/Latin block 0x800E777C (Shift-JIS 0x8140-0x84BE), level-1 kanji 0x800EA484 (0x889F-0x9872),
  0x800FA354 (0x8540-0x8796).
- No BIOS font calls.
- The kanji block (about 65 KB) is the obvious room for a Latin font once no Japanese is left. **guess**: confirm every
  font user first.

## Free space
- EXE zero runs, **candidates only** (not trap-tested): 0x80105CF1 (4,203 bytes), 0x8000F87B (1,929), 0x8010704C
  (1,105), 0x800C0220 (1,024). The unused kanji glyphs are a further candidate.
- Disc: `FILE.DAT`, 27 MB of zeros that no code names (**guess** that it is padding: trap-test before using it).
  `TOF.BIN` entries can grow through the sector table.
