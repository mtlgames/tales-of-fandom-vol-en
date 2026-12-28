# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon: not started. No build yet.
- **Done:** Phase 0 (setup). Emulator, BIOS, mkpsxiso, armips and xdelta3 are in `tools/`; both original discs boot to the
  title screen (`python -X utf8 tools/doctor_check.py`); the emulator self-check passes; the emulator window takes
  keyboard input (D key arrives as Circle, real key event, 2026-12-29); the hook guard blocks `sed -i` in session.
  Both discs are unpacked to `work/{cless,mint}/tree`, and they differ only in `SYSTEM.CNF` and the EXE's file name
  (`docs/re/disc.md`).
- **Next:** Phase 1. Look for earlier patches and docs; find what `FILE.DAT` and `TOF.BIN` hold (archive table,
  compression), the text encoding, control codes and pointer tables; find how the game tells Cless from Mint; survey text
  drawn as graphics (the opening pictures already show some); check for voiced scenes or movies that need subtitles.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
