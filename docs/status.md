# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool: not started. No build yet.
- **Done:** Phase 1 (recon): `docs/re/` has the archive, script format, encoding, renderer, font, pointers, free-space
  candidates, graphics-text list and the earlier project. Tools: `tools/tofarc.py`, `tools/font.py`, `tools/timsheet.py`.
  Phase 0 (setup). Emulator, BIOS, mkpsxiso, armips and xdelta3 are in `tools/`; both original discs boot to the
  title screen (`python -X utf8 tools/doctor_check.py`); the emulator self-check passes; the emulator window takes
  keyboard input (D key arrives as Circle, real key event, 2026-12-29); the hook guard blocks `sed -i` in session.
  Both discs are unpacked to `work/{cless,mint}/tree`, and they differ only in `SYSTEM.CNF` and the EXE's file name
  (`docs/re/disc.md`).
- **Next:** Phase 2, the debug tool: warp to any of the 313 scripts (entry 5 ids), the menus, Craymel Lab and its
  results, endings and GAME OVER; a string viewer. Savestates made so far (local, `work/states/`): `title`, `modemenu`,
  `dialogue` (script 10010 with subtitles on). In play.py, menus need held presses (`down*10`, `circle*10`).
- **Engine work ahead (phase 5/7):** the renderer skips ASCII and draws fixed 12 px cells (about 20 per line), so it
  needs a half-width or variable-width patch; turn subtitles on by default (D9).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Notes:
  - The gallery art (entries 1367-1539) has handwritten Japanese production notes inside the drawings. D5 says nothing
    stays Japanese, so the default is to add English captions for them in phase 6; say if the art should stay untouched.
  - The earlier public-domain project has partial English story lines. Default: translate fresh and use it only as a
    reference (`docs/re/prior-work.md`).
