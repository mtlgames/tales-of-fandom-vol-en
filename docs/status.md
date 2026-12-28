# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert the English, fit it, check it.
- **Done:** Phase 6. `python -X utf8 tools/phase6_check.py` passed: of 8,781 rows, 7,815 have English, 755 are blank, 210 are data
  and one is the triangle button's glyph; lint is clean. All 29 chapters have a story-pass `ok` on the current text (codex), and all
  765 images are redrawn (201) or listed as having no Japanese (`gfx/survey.tsv`). Every batch was reviewed by codex and its
  findings fixed, ruled out or listed in `docs/polish.md`. The chapter files, reports and verdicts are under `work/qa/story/`
  (gitignored). Each report carries the SHA-1 of the chapter text it read, and the check refuses any other. After a script edit:
  `tools/batches.py chapters`, `qa_gate.py init work/qa/story/manifest.tsv work/qa/story/chapters --glob "*.txt"`, `tools/review.py
  story`, `tools/review.py verdicts`. The release gate (phase 9) must run `review.unread()` too. The harness's phase-6 review
  (stale story reviews, abbreviations, a cut title, strokes left in the gallery art) is fixed. Nothing is inserted yet: `build.py` still makes identity discs, so none of the English text or
  graphics has been seen in the game.
  Phases 0 to 5: setup, recon (`docs/re/`), debug tool (`docs/re/debug.md`), identity build (`docs/re/archive.md`), extraction
  (`docs/re/text.md`), engine spike and marker disc (`docs/re/engine.md`, `docs/boxes.tsv`). The 359 states in `work/states/`
  (7.6 GB) belong to the marker disc.
- **Next (phase 7):**
  1. Text: put the English through `latin.encode` and the relocating script writer of the marker build. Tight scripts that must
     grow past their sectors: 10650, 10691, 20064, 10700, 30570, 90010, 10160, 10550, 30590, 30010, 56010, 30840, 10693, 84070.
     "New Bookmark" keeps its trailing newline. Memory-card save titles must be full-width Shift-JIS.
  2. Graphics: write `gfx.edits(gfx.all_leaves())` into the archive; a key like `0021#3478` is an offset inside a leaf. Then the
     Lab sprite rectangles in leaf 0010 and the English word order of the mission sentences (EXE 0x8007B508,
     `gfx/mission_fragments.txt`), and the character table behind the name-entry keyboards. All in `docs/re/graphics.md`.
  3. Tick everything in `docs/polish.md` (shortened labels to widen, story-pass Minors), re-review the changed chapters, then set
     the phase-7 check. When chapters 14 to 26 are re-reviewed anyway, move the wrong speaker labels listed in
     `docs/synopsis.md` into `tbl/speakers.tsv` first: reviewers keep reporting them.
- **Engine work ahead:** pad fixed textures and account for control bytes and script sectors. Check the reused kanji range
  against input and old saves. Recheck the viewer-only fields in their native contexts. Rerun the warps after EXE changes.
  JSON `max` is the source byte count. One shared script for both discs.
- **Debug tool gaps:** locked Skit All Stars entries, live network responses and player saves. Build a save editor in phase 8 if
  the stress cases require it (D10).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Notes:
  - Decisions D11 to D15 in `docs/decisions.md` are the agent's defaults (story and mode titles, Cress, thoughts in
    parentheses, gallery notes redrawn in English, Latin keyboards). Say if any should change.
  - Some staff-name readings in the credits are unverified: 塚田聖, 角康昭, the suffix of MIT Gathering, and Sho Yuki, Mitsumasa
    Fujita, Masako Ogami, Natsuki Isaki, Takeshi Yaegashi.
  - About 30 gallery notes are best readings of blurred handwriting (marked UNSURE in `gfx/gallery*.tsv`).
  - The script is a fresh translation, not based on the earlier public-domain project (`docs/re/prior-work.md`).
