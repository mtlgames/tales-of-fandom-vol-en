# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build. No English inserted yet.
- **Done:** Phase 4. `tools/extract.py` reads the verified original into `script/` and preserves existing files.
  All 8,781 rows roundtrip, including 88 score labels, 24 CRLF messages in 0018 and 507 EXE rows.
  `docs/re/text.md` records both score pointers, the six traced EXE references, duplicate menu writes
  and unused Japanese in padding. Treat sprite-based speaker names as hints.
  Phase 3 (identity build). `tools/build.py` rebuilds both discs from verified dumps, including the
  TOF.BIN tables and padding. Both BINs match byte for byte and boot to the title screen
  (`work/qa/smoke_identity_{cless,mint}/final.png`). `tests/test_identity.py` also checks that a script
  edit reaches a temporary disc. The writer accepts same-size edits only (`docs/re/archive.md`).
  Phase 2 (debug tool, `docs/re/debug.md`): `tools/debug/warp.lua` reaches all 313 scripts (GAME OVER and the
  endings are scripts), every menu, the credits, gallery (unlocked) and Craymel Lab to its result screens, each from a
  cold boot; `viewer.py` shows any string in the dialogue box. The phase check writes 359 states (7.6 GB) to
  `work/states/`; delete them when disk is short. Phase 1 (recon): `docs/re/`. Phase 0 (setup).
- **Next:** Phase 5. Choose and prove the Latin renderer, test load buffers and relocation, insert ID markers
  for each text group and measure boxes in cold-boot shots. Run the skill's `boxes.py` gate. The JSON
  `max` values are original byte lengths. Check data rows and any remaining Japanese during the tour.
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
