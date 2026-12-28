# Earlier work

[lifebottle/Tales-of-Fandom-Vol.1](https://github.com/lifebottle/Tales-of-Fandom-Vol.1) (Unlicense, public domain;
read at commit c6c4d47, 2026-12-13). An unfinished English patch project for the Cless disc: no patch released.

- `tools/codebase/untof.py`: the `TOF.BIN` table and the script format. Table, header and opcode `0x17` confirmed on our
  dump (archive.md, text.md).
- Its speaker tracking (opcodes 0x2/0x3 push, 0x12 param 2/4/23 takes the speaker, 0x12/11 box type, 0x1A choice) and
  its speaker id → name table are **not yet verified**: check them in phase 4, they give translators the speaker.
- `2_translated/story/*.xml`: about 1,584 of 7,583 entries have English. `menu/*.xml`: almost none.
- `2_translated/graphic/`: PNG dumps of the TIMs.

We extract from our own dump with our own tools. Its English lines are reference material only (names, readings), not
text to paste in. Names: official English first (docs/decisions.md D2), then this project's spellings.

No released patch in any language was found by web search (2026-12-29).
