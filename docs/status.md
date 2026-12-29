# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release.
- **Done:** Phase 8. `python -X utf8 tools/phase8_check.py` passed: both English discs boot to the title screen; every
  one of the 6,174 story lines and 166 other screens was shot on the current build beside the original
  (`tools/story_tour.py`, `tools/ui_tour.py`); all 833 sheets have an `ok` from the read-only reviewer (Codex);
  every string was drawn letter for letter, bar the ones `docs/text_unshown.tsv` lists with a reason; no line hides
  behind a portrait where the Japanese does not; choices, prompts and buttons are centred.
  Found and fixed on the way: every menu window with a choice list froze the game; stray letters in a gallery note; labels
  cut off in the drama editor and the Lab; page counters, bookmarks and logos off centre; the colour missing from a
  Lab mission; English rows running under portraits.
  Voices play right after TALESXA's move on the disc, Lab results, pause, rankings, memory-card screens and full-score
  screens are seen with data. How the tours work and what to run after a change: `docs/re/debug.md` (Tours).
  Phases 0 to 7: setup, recon (`docs/re/`), debug tool (`docs/re/debug.md`), identity build (`docs/re/archive.md`),
  extraction (`docs/re/text.md`), engine spike and marker disc (`docs/re/engine.md`, `docs/boxes.tsv`), translation,
  insertion and its checks (`tools/phase7_check.py`).
- **Next (phase 9):**
  1. `tools/release.py` (from the skill's `assets/release.py`): build, tests, smoke, `jp_left.py`, both QA gates, four page
     screenshots in `docs/screenshots/`, coverage, polish ticked, README, debug tool off, patch re-applied, zip.
     Two discs: one patch each (xdelta), and `patchaudit.py` on both.
  2. Agent playtesters on the release candidate (skill `references/emulator-qa.md`, Agent playtest); every report line fixed
     or ruled in `docs/bugs.md`.
  3. README: hashes of both original discs, how to patch.
  4. After a script edit: `batches.py chapters`, `qa_gate.py init work/qa/story/manifest.tsv work/qa/story/chapters
     --glob "*.txt"`, `tools/review.py story`, `init` again, `tools/review.py verdicts NN` (appends the Minors to
     `docs/polish.md`), then the tours. A change to the EXE re-runs all 294 story scripts (about 35 minutes).
- **Not seen in the game:** answers of the i-mode network (the service is gone; its messages are shown through
  `messages.lua`), and the strings in `docs/text_unshown.tsv`.
- **Open bugs:** none. Open Minor: the box width gate (`boxes.py`) runs only in the marker check.
- **Waiting on the user:** nothing blocking. Notes:
  - Decisions D11 to D18 in `docs/decisions.md` are the agent's defaults (story and mode titles, Cress, thoughts in
    parentheses, gallery notes redrawn in English, Latin keyboards, memory-card titles, "mv" for moves, shortened words on
    the drama editor's buttons). Say if any should change.
  - Some staff-name readings in the credits are unverified: 塚田聖, 角康昭, the suffix of MIT Gathering, and Sho Yuki,
    Mitsumasa Fujita, Masako Ogami, Natsuki Isaki, Takeshi Yaegashi.
  - About 30 gallery notes are best readings of blurred handwriting (marked UNSURE in `gfx/gallery*.tsv`).
  - The script is a fresh translation, not based on the earlier public-domain project (`docs/re/prior-work.md`).
