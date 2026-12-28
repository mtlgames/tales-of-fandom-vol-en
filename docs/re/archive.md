# TOF.BIN, the data archive

Read with `tools/tofarc.py` (`list`, `text`, `tims OUTDIR`). `TOF.BIN` is the only data archive: `FILE.DAT` is all zeros.

## Top table (**verified**, `tests/test_recon.py`)
- `u32 header_sectors` (4), `u32 count` (1540), then `count` `u32` sector offsets relative to the end of the header.
  Entry i runs to the next offset; the last one to the end of the file. Empty and all-zero entries are normal.
- The game reads this table from the disc at run time (copy in RAM at 0x801FDFA0 during a scene), so entries may
  grow and move if the table is rewritten. **verified** (RAM dump); a moved entry is still to be boot-tested (phase 5).
- The EXE opens `\TOF.BIN;1` by name; `TALESXA` and `TALESBGM` likewise.

## Nested containers (walked by `tofarc.walk`)
- **offset pak:** `u32 count`, `count` `u32` offsets, sometimes one end-of-data word, zero or junk padding to the first
  file. **verified** on the UI text blocks (every string is reached as a leaf).
- **id pak:** `u32 count`, `count` pairs `(u32 id, u32 offset)`; the last pair only closes the list. Entries 5, 7, 9.
  **verified** for entry 5 (scripts).
- Entries 215, 283, 367, 495, 635 and 643 also pass the ID check. Their three offsets lead to
  `XABp`, `pBAV` and `pQES` signatures. Use offset paks for these. Stop at each script under 0005,
  since the script header can look like another offset pak.

## Repacking (**verified**, `tests/test_identity.py`)
`tofarc.repack(data, edits)` accepts replacement bytes keyed by paths from `walk`, such as
`0005/10020`. It recalculates sector and member offsets, preserving header gaps, closing IDs,
and bytes after explicit end offsets. A word outside the valid end range (entry 0032) stays
untouched. The walker stops at depth four and treats unrecognized data as a single leaf.
The writer rejects unknown paths and length changes pending in-game load buffer checks.

## What is where
| Entry | Holds |
|---|---|
| 0000 | 8×8 ASCII debug/HUD font (TIM) |
| 0001-0004 | scene UI, sound-effect words, effects |
| 0005 | 313 story scripts (id pak), see text.md |
| 0006, 0008 | backgrounds, title cards, GAME OVER / END |
| 0007, 0009 | character sprite and animation data (not TIM; no text found, not swept) |
| 0011 | Craymel Lab (puzzle mode) UI |
| 0017, 0020, 0049, 0051, 0054, 0056, 1366 | menu text strings and labels (0049 repeats 0020's strings) |
| 0018 | 24 i-mode messages with CRLF and halfword-aligned offsets. Handled as one leaf by the archive walker |
| 0022 | kana input keyboards |
| 0024 | high-entropy block, probably sound (**guess**) |
| 1363-1365 | opening pictures, gallery menu |
| 1367-1539 | gallery art (640×480) |

Compression: none found. Every string the game showed in the emulator is stored plain, the script in RAM is byte-identical
to the disc file, and no block matched the usual Namco `type, packed size, unpacked size` header.
