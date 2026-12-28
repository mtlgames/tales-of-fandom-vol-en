# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dumps in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [disc.md](disc.md) | Disc files, how the two versions differ, boot sequence | verified |
| [archive.md](archive.md) | `TOF.BIN` table and containers, what each entry holds | byte-identical repack verified on both discs |
| [text.md](text.md) | Encoding, script format, renderer, font, pointers, free space | verified; free space is candidates |
| [engine.md](engine.md) | Latin hook, insertion, field limits and marker tour | verified on the Cless marker build, offline fixtures identified |
| [graphics.md](graphics.md) | Text drawn as graphics | static sweep and marker tour |
| [debug.md](debug.md) | Tasks, menu modes, script VM, user data; the warp and string viewer | verified |
| [prior-work.md](prior-work.md) | The earlier public-domain English project | read, partly verified |
