# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator.
- **Done:** Phase 7. `python -X utf8 tools/phase7_check.py` passed: `build.py` makes the two English discs (text,
  redrawn graphics, engine changes), nothing outside the allowed ranges changes, every chapter has a story-pass `ok` on
  the current text, `docs/polish.md` has no open line and both discs boot to the title screen. The phase-5 marker check
  still passes. Seen in the game: the 25 routes of `tools/tour.py`, every Craymel Lab mission sentence and its briefing,
  Latin name entry, the seven scripts that grew past their sectors.
  The failed phase-7 review's four Important findings are fixed: the online ranking panel is English
  (`tools/ranking_tour.py`, seen offline with sample entries in every layout), padding stops at the box, and
  `tools/verify.py` checks every EXE write, pointer and TOF.BIN leaf against the plan (`tests/test_writes.py`).
  The second review's three Important findings are fixed: EXE changes must lie in ranges `tools/verify.py` declares
  itself, besides matching the write log; every copy of a redrawn image must show the redraw, found from the original
  archive; `tools/leftovers.py` scans every EXE, script and UI string for Japanese, with the deliberate runs listed in
  `tools/japanese_kept.tsv`. `romdiff.py` and `jp_left.py` are copied into `tools/`.
  Open Minors: `missions.lua` seeds no target colour for mission types 0 and 2, the box width gate (`boxes.py`) runs
  only in the marker check, choice `30640:43` drops the term 晶霊術, and "mv" (D17) has no owner approval.
  Phases 0 to 6: setup, recon (`docs/re/`), debug tool (`docs/re/debug.md`), identity build (`docs/re/archive.md`),
  extraction (`docs/re/text.md`), engine spike and marker disc (`docs/re/engine.md`, `docs/boxes.tsv`), translation.
- **Next (phase 8):**
  1. Set the phase-8 check, then tour every scene on the English discs (`scene_states.py`, `tools/tour.py`) and run
     read-only visual QA on the sheets (`work/qa/manifest.tsv`). The `warp.lua` scene list was written for the marker
     disc: check each still lands.
  2. Not yet seen or heard: **voice playback** (TALESXA moved 8 sectors on the disc), Lab results, pause and ranking
     panels with the redrawn words ("Points"), memory-card screens with a real card (titles, default name), the search
     results and the web list's own rows with data.
  3. Stress saves need a save editor (D10).
  4. After a script edit: `batches.py chapters`, `qa_gate.py init work/qa/story/manifest.tsv work/qa/story/chapters
     --glob "*.txt"`, `tools/review.py story`, `init` again, `tools/review.py verdicts`. `verdicts` appends the Minors to
     `docs/polish.md` on every run: remove the duplicates.
- **Debug tool gaps:** locked Skit All Stars entries, live network responses and player saves. The states in
  `work/states/` were deleted (7.6 GB, disk full); the phase-2 check command regenerates them.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Notes:
  - Decisions D11 to D17 in `docs/decisions.md` are the agent's defaults (story and mode titles, Cress, thoughts in
    parentheses, gallery notes redrawn in English, Latin keyboards, memory-card titles, "mv" for moves). Say if any
    should change.
  - Some staff-name readings in the credits are unverified: 塚田聖, 角康昭, the suffix of MIT Gathering, and Sho Yuki,
    Mitsumasa Fujita, Masako Ogami, Natsuki Isaki, Takeshi Yaegashi.
  - About 30 gallery notes are best readings of blurred handwriting (marked UNSURE in `gfx/gallery*.tsv`).
  - The script is a fresh translation, not based on the earlier public-domain project (`docs/re/prior-work.md`).
