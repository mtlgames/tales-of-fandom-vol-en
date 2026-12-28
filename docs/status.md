# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build: not started. No build yet.
- **Done:** Phase 2 (debug tool, `docs/re/debug.md`): `tools/debug/warp.lua` reaches all 313 scripts (GAME OVER and the
  endings are scripts), every menu, the credits, gallery (unlocked) and Craymel Lab to its result screens, each from a
  cold boot; `viewer.py` shows any string in the dialogue box. The phase check writes 359 states (7.6 GB) to
  `work/states/`; delete them when disk is short. Phase 1 (recon): `docs/re/`. Phase 0 (setup).
- **Next:** Phase 3, the identity build: `tools/build.py` (unpack, repack with mkpsxiso, byte-identical to both discs)
  and its test. The TOF.BIN writer must reproduce every container's padding (`docs/re/archive.md`).
- **Engine work ahead (phase 5/7):** the renderer skips ASCII and draws fixed 12 px cells (about 20 per line), so it
  needs a half-width or variable-width patch; turn subtitles on by default (D9; option bits in `docs/re/debug.md`).
- **Debug tool gaps:** the drama editor past its basic settings and the locked Skit All Stars entries (`debug.md`, "Not
  reached"); no save editor yet (D10), build one in phase 8 if stress saves need it. The warps poke RAM addresses of the
  original EXE: after an EXE patch, rerun the phase-2 check against the build.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Notes:
  - The gallery art (entries 1367-1539) has handwritten Japanese production notes inside the drawings. D5 says nothing
    stays Japanese, so the default is to add English captions for them in phase 6; say if the art should stay untouched.
  - The earlier public-domain project has partial English story lines. Default: translate fresh and use it only as a
    reference (`docs/re/prior-work.md`).
