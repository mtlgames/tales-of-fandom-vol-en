# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release complete (v1.0 built and verified).
- **Done:** Phase 9 (`python -X utf8 tools/release.py --version 1.0 --force` exited 0).
  - Release package built and verified at `release/Tales_of_Fandom_Vol1_EN_v1.0.zip` (3,419,436 bytes, SHA-1
    `7ffb058b54d8f085ef230f7112b3a02f24ed62fd`), containing `Tales_of_Fandom_Vol1_EN_v1.0_Disc1.xdelta` (Cless,
    1.6 MB), `Tales_of_Fandom_Vol1_EN_v1.0_Disc2.xdelta` (Mint, 1.6 MB), and `README.md`.
  - Both patches re-applied cleanly to clean original dumps and reproduced `build/tof1_cless_en.bin` (SHA-1
    `c391554d168b3a5232e4a46f1dfc005ce835e4fe`) and `build/tof1_mint_en.bin` (SHA-1
    `e197a4a1c4329288b5c9fb6efb1a18dac82b0946`) byte-for-byte; both passed `patchaudit.py` (0 original data carried,
    2.0 MB carried of their own).
  - All release gates passed: build, tests/lint/graphics (`tools/check.py`), smoke on both discs, `jp_left` /
    `verify.py` on both discs (0 problems, 0 unlisted Japanese), `qa_gate.py` (833 visual QA sheets + 29 story
    chapters, 0 stale), `qa_gate.py scope` (`0 scenes to re-tour`), 4 page screenshots committed in
    `docs/screenshots/`, `textcover` (7,815/7,815 strings shown, 0 waived, 0 mismatches), `boxes.py` on the English
    build (`0 problems`), `docs/polish.md` and `docs/bugs.md` fully ticked, `README.md` and `docs/release/README.md`
    complete with Redump hashes, and `debug_off`.
  - Agent playtesting completed across 6 sessions (~220 turn-by-turn `play.py` steps) covering cold boot, menus,
    Options, Memory Card save/load, Gallery, Face Venture (*Jeweled Memories*, *Lilith Does Her Best!*, *Craymel
    Detective!*), Face Drama (skits, editor, Latin keyboards), and Craymel Lab (Rankings, Scenario mode, puzzle play,
    Pause menu). Credits unlocks after clearing a story and was verified in Phase 8 via `ui_tour`. All 5 minor
    observations were verified against the original Japanese disc / prior rulings and closed in `docs/bugs.md` (0 real
    translation bugs or blockers).
  - Phases 0 to 8: setup, recon (`docs/re/`), debug tool (`docs/re/debug.md`), identity build (`docs/re/archive.md`),
    extraction (`docs/re/text.md`), engine spike and marker disc (`docs/re/engine.md`, `docs/boxes.tsv`), translation,
    insertion and its checks (`tools/phase7_check.py`), emulator QA (`tools/phase8_check.py`).
- **Next:** Ready for owner review and optional publishing (`gh release create`, not run automatically).
- **Not seen in the game:** answers of the i-mode network (the service is gone; its messages are shown through
  `messages.lua`), and the strings in `docs/text_unshown.tsv` (empty).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Notes:
  - Decisions D11 to D18 in `docs/decisions.md` are the agent's defaults (story and mode titles, Cress, thoughts in
    parentheses, gallery notes redrawn in English, Latin keyboards, memory-card titles, "mv" for moves, shortened words on
    the drama editor's buttons). Say if any should change.
  - Some staff-name readings in the credits are unverified: 塚田聖, 角康昭, the suffix of MIT Gathering, and Sho Yuki,
    Mitsumasa Fujita, Masako Ogami, Natsuki Isaki, Takeshi Yaegashi.
  - About 30 gallery notes are best readings of blurred handwriting (marked UNSURE in `gfx/gallery*.tsv`).
  - The script is a fresh translation, not based on the earlier public-domain project (`docs/re/prior-work.md`).
