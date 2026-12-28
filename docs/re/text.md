# Text: encoding, scripts, renderer, font, pointers, free space

Addresses are RAM addresses in `SLPS_033.75`; file offset = address - 0x8000F800.

## Encoding (**verified**: on-screen lines match the decoded script)
- Shift-JIS (cp932), NUL-terminated. Control bytes inside script text: `0x0A` newline (2,611) and `0x09` (5,098, mostly
  mid-line; the renderer skips it, meaning unknown, **guess**: a pause or voice-timing mark). Two literal `\N` in 10692.

## Story scripts: `TOF.BIN` entry 5 (**verified**, `tests/test_recon.py`; on screen from 10010)
- 313 files. Header: `+0x08` instruction count, `+0x14` string area offset (= 0x20 + 8 × count), `+0x18` asset count,
  `+0x1C` asset table offset.
- Instructions from 0x20: `(u32 opcode, u32 param)`. Opcode `0x17` shows the string at `string area + param`.
- 6,864 text instructions, about 209 KB of Japanese. Longest file 55,296 bytes. A script loads verbatim.
- Speaker and box type come from earlier opcodes (see prior-work.md): **guess** until checked in phase 4.
- Most lines are voiced. Text shows only with the option 字幕表示 (subtitles) set to する; **the default is しない**.

## Other text
| Where | Strings (kana only counted) |
|---|---|
| EXE | 210: bookmark menu, names, drama-editor word lists (genres, places, emotions), kana input tables |
| entry 0020 and 0049 (same strings) | 722 (396 distinct): memory card, drama maker, online messages |
| 1366 | 440 (158 distinct): gallery captions |
| 0056 | 79: credits |
| 0054 / 0051 / 0017 | 22 / 19 / 7: drama editor, options menu, online login |

Kanji-only strings are not in these counts: phase 4 must extract by structure, not by the kana filter.

## Pointers
- Scripts: `param` of opcode `0x17`, relative to the string area. **verified**
- UI blocks: each string is a file inside nested offset paks; no code pointers. **verified** (structure walk)
- EXE: tables of absolute 32-bit words; 204 of 210 strings have one. Some tables are built into code with
  `lui`/`addiu` (0x80010468 from 0x800583D4; 0x800E4C18 from 0x8005865C). **verified** (static disassembly).
  The other 6 are unresolved: find their references before moving them.

## Renderer (**verified**: read watchpoint on the line, then disassembly)
- Line draw loop 0x80049EF4-0x8004A0EC: a byte with bit 7 set is a two-byte glyph, `0x0A` is a newline, **every other
  byte is skipped, ASCII included**. Cursor advances 3 VRAM units (12 px) per glyph, 12 px per line.
- Glyph call 0x80064620 (code, work buffer, rect, colour): `LoadImage` of one 12×12 4bpp cell into VRAM. Also called
  from 0x8005F144, 0x80061B8C, 0x80065D10, 0x8006612C, 0x8008A5E4, 0x8008A95C.
- So English needs a renderer patch (half-width or variable width); phase 5 decides.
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
