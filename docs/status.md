# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate the script and redraw the graphics.
- **Done:** Phase 5. `python -X utf8 tools/marker_check.py` passed. A separate Cless marker disc
  under `work/qa/width/` boots with subtitles on. All 7,816 candidates have IDs. Seven symbol
  rows were reclassified as input data. The gate checks 52 groups, proof images, all printable
  ASCII and relocation in a script with twice the original text. See `docs/re/engine.md` and
  `docs/boxes.tsv` for limits, offline viewer fixtures and remaining risks. The drama editor
  is now reachable through the cut and warning screens. Normal build.py still makes identity discs.
  All 359 states under `work/states/` now belong to the marker disc. The first run passed 358.
  The corrected `venture_back` setup passed on both discs (original and marker), and its state
  regenerated separately. Checked all 359 final RAM flags and shot and state timestamps.
  Phase 4. `tools/extract.py` reads the verified original into `script/` and preserves existing files.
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
- **Next:** Phase 6. Set up batches and briefs, use `marker.group` and the width table, translate and
  review every chapter, and redraw the graphics in `docs/re/graphics.md`. The harness selects Codex
  for independent reviews. Keep the shared script for both discs. JSON `max` is the source byte count.
- **Engine work ahead:** use `latin.encode` for each line, pad fixed textures and account for control
  bytes and script sectors. Check the reused kanji range against input and old saves. Recheck the
  viewer-only fields in their native contexts when accessible. Rerun the warps after EXE changes.
- **Debug tool gaps:** locked Skit All Stars entries, live network responses and player saves. Build a
  save editor in phase 8 if the stress cases require it (D10).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Notes:
  - The gallery art (entries 1367-1539) has handwritten Japanese production notes inside the drawings. D5 says nothing
    stays Japanese, so the default is to add English captions for them in phase 6; say if the art should stay untouched.
  - The earlier public-domain project has partial English story lines. Default: translate fresh and use it only as a
    reference (`docs/re/prior-work.md`).
