# English renderer and width tests

Run `python -X utf8 tools/marker_check.py` at the repository root. The test verifies
the dumps, rebuilds Cless under `work/qa/width`, boots with no card and runs the
measurement tour. It generates `text.tsv` beside the cue. The table in
[boxes.tsv](../boxes.tsv) uses 6 px units. The `shot` column is relative to the
repo. To repeat individual jobs on an existing disc, pass names such as
`story choice torture` to marker_check.py. Only the no-argument run is the gate.
Normal build.py still produces the phase 3 identity pair.

## The English build (phase 7, `tools/insert.py`)

- Scripts may grow by whole sectors (`marker.pack_story(grow=True)`); `tofarc.repack(resize=True)` rewrites the offset
  tables. TOF.BIN grew 8 sectors, TALESXA moved with it; the game opens its files by name. `0x80085804` looks up both
  audio files at boot and every playback adds that sector. `tools/debug/audio.lua` logs each start: the same sectors
  inside the file on both discs, and `phase7_check.py` finds the files identical.
- EXE strings that outgrow their slot move to the pool at 0x800F8954 (kanji bank) and their pointers follow.
- `tools/asm/labels.asm` replaces the menu label allocator at 0x80062498: one shelf for every width, since English
  widths overflowed the per-width shelves (two labels landed on one slot). It also drops a label's trailing blanks, so
  labels sit in the middle of their button.
- The drama editor's button lists are records at 0x800E5F40 to 0x800E6450, 12 bytes: pointer to {items, count}, then
  halfwords w, h, x, rows. `labels.asm` widens the background lists and moves their column. `verify.fits` checks every
  label against its button.
- Menu windows: message at 0x8008B9CC, its window by style (jump table at context `+0x78`), list window at 0x8008C2F8. The
  code replaced by `ranking.asm` ends in a path that every window with a choice list takes: its exit must reload `a0`
  (jump to 0x8008EAF0, not 0x8008EAF4), or each Yes/No prompt freezes.
- Craymel Lab sprite records cut words out of the atlases by position: a word drawn wider than its record is cut, and one
  that starts early shows in its neighbour. Records may also sit outside the main table (the ranking header at 0x6D2).
- `tools/verify.py` (run by `phase7_check.py` on the built discs, by `tests/test_writes.py` in memory): every EXE write
  is recorded with its original and new bytes (`romdiff.py --writes`), every pointer must read its own translation, no
  reference may change unlisted or still read a moved string, and every TOF.BIN leaf must be the planned one.
- Padding stops at the measured box: a few Japanese message lines are 21 cells wide and run into the frame.
- The online ranking panel (drawer in 0x8008D3A0) cuts its labels out of the glyph rows at 0x8003CFF8 and 0x8003D024
  by cell position. `tools/asm/ranking.asm` + `tools/ranking.py` replace the sprite code (0x8008D758-0x8008EA9C) and the
  genre, series and age uploads with an English layout. Fields: context = `gp+0x1C6C`; title +0x0C (32 bytes), author
  +0x34 (16), layout byte +0x22C (1-4), status +0x6E (1 pending, 2 popular, else classic), rank +0x230, score +0x232
  (hundredths), age +0x22D (1-5), genre +0x22E, series +0x22F. No server exists: `tools/ranking_tour.py` fills the panel
  on the web list screen and shoots every layout.

## Verified on the marker disc

The 7,816 translatable rows have unique markers. Most numbers are zero-based
indices in the combined JSON traversal. Short slots have two base-36 digits,
without brackets if only a single pair fits. Look them up in text.tsv. Excluded
rows are 755 blanks and 210 lookup or formatting records. The last seven menu
strings are keyboard symbol banks. Leave these and their mirrors intact when
inserting prose. The EXE patch also changes new-save options at 800910A8 from
2F to 3F. The normal boot checks RAM at frame 3800 without the warp's subtitle
override. The option remains editable.

### Drawing pairs

Use `latin.encode` on a printable ASCII line. The original CPU readers treat a
high lead byte as a two-byte cell. For character indices x and y from 0 to 94,
store A0 + floor(x / 2) and 40 hex + 96 decimal × (x mod 2) + y. The first
byte stays out of the Japanese double-byte lead ranges. The second byte avoids
NUL, LF, CR and tab. An odd line ends in a space. Pair after composing the
whole line so that padding cannot split a word. Keep control bytes between
cells. For a timing mark at odd parity, move the mark to an adjacent cell
boundary and check the voice timing. Preserve choice LFs and i-mode CRLFs.

All seven callers of 80064620 use its one call at 80064640. The new leaf routine
composes an 11-row mask in RAM. The original colour expansion and VRAM upload
remain in place. A non-pair takes the original lookup at 80064110. The marker
gate compares every printable character, two consecutive spaces, an odd line
and two solid 40-letter rows against captured pixels on the interpreter.
The score test decodes both 4 bpp VRAM strips before sprite composition.
Each of the 52 proof images must contain an intact ID belonging to its group.
Console card titles use full-width Shift-JIS and their own two reference masks.

An apparent hole at 80105D00 contained 800DEE88 by frame 750 and the first
patch there hung before drawing the card notice. The assembler instead uses
1,536 bytes ending just before 800FA354 in the kanji bank. This sacrifices
the last part of that bank in the marker disc. No marker requires those glyphs.
Before a player build, check legacy saves, user input and remaining Japanese
references against the overwritten range. Preserve or relocate any glyph
still in use. The original Japanese debug viewer should run on the original.

### Script capacity

The VM reads script text directly at 80055958. The packer keeps each script
within its original sector extent. It changes relative operands, including
both references to a score label, aligns the asset list to four bytes and
updates header +1C. The list contents and the following unused bytes beyond
the new occupied range are preserved. Growth consumes sector padding, which
can include old text. A 10010 test grows the string pool to just over twice
its size and still loads the actors, background, score, location and dialogue.
This proves relocation within an extent. Cross-sector expansion remains
untested. Check the sum of encoded lines, controls, terminators, alignment
and assets per script when fitting English. Never treat the original JSON
`max` as a dialogue width.

The switch at 80049B3C sets surface dimensions. Dialogue is 60 VRAM words by
24 scanlines, location 30 by 24, choices 45 by 48 and caption 48 by 120.
The marker tour proves 40×2, 20×2, four separate 30-character choices and
32×4 respectively. The auto-wrap at 80049F74 is blind to word boundaries.
Pre-wrap dialogue. The warning at 8005F028 advances in rows of twenty pairs
and has no stored newlines. Use spaces to pad each internal row. The bookmark
test supplies all five chapter IDs in the display loop and leaves five empty
slots. Chapter text must occupy 26 bytes before the appended timer.

### Menus, fields and coverage

The two menu paths at 8008A560 and 8008A888 upload strlen / 2 cells.
80061B54 walks halfwords until NUL. Shortening a label can leave old pixels
in a fixed sprite. Pad fixed atlas slots with spaces. Respect both the box
and each positioned field's separate texture allocation. Do not grow past
the next atlas x at the same y. A VRAM word spans four screen pixels.
The editor stores 90 bytes per speech at 8004D974, with a 40-byte limit for
Shout. The cut and warning routes reach the actual style and warning windows.

Card notices start at x38 in a 256 px frame. JP leaves 0020/0/60/1, 71/0,
75/0 and 112/1 have a 21st full cell in the border. In 0018 the same issue
affects offsets 1360 and 1480. The diagnostic export counts the first 20 fully
visible JP cells in these fields. The complete source is in the JSON. Markers
stop at 40 Latin cells or insert CRLF. Reflow the actual translations across
available rows. Do not clip English to fit.

Rows tagged Viewer in boxes.tsv are **offline fixtures**. fields.lua uses
the game's draw call in a cold-boot viewer. It reads card titles and the
default new name from the patched EXE. The copy sites at 80088340, 800890E4
and 80089438 constrain card header lengths independently of screen space.
The profile selectors use the 24 px and 60 px descriptors at 800FEA88 and
800FEA9A. The age column uses 60 px with a 12 px inset for shorter labels
at 800AB040. Search labels and a CRLF notice use the marked archive bytes.
The viewer proves those strings render. It cannot prove placement in a
live network response or the console's card browser. Keep their existing
field sizes until those screens can be tested. A passing width check
samples one or more markers per layout, not every string on every route.
