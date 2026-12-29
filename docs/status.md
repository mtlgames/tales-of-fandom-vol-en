# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9 done. v1.0 is published (2026-12-30): https://github.com/mtlgames/tales-of-fandom-vol-en/releases/tag/v1.0
  (public repo, tag `v1.0`).
- **Done:** all nine phases.
  - Release zip `release/Tales_of_Fandom_Vol1_EN_v1.0.zip`, SHA-1 `3449d2fee8f85ce2b311940a1d047481ab3620db`: one xdelta per
    disc and the README. The public download was applied to both clean dumps and gave the tested builds:
    `tof1_cless_en.bin` SHA-1 `82ca3a714703fb30d492c398db5710e2b543805c`, `tof1_mint_en.bin` SHA-1
    `9806dd1b58c2bd5a0ce4edbe8ad586aef9a54af3`.
  - Last change before the release: the name-entry keyboard (D19). Both tours were re-shot on that build; 834 visual sheets
    and 29 story chapters pass, 6,174/6,174 story lines shown.
- **After the clean-up:** `build/`, tour shots, unpacked trees and the downloaded emulator, armips and xdelta3 are deleted. To
  work on it again: the `fetch_emu.py` targets in AGENTS.md (Paths), unpack the trees, then `python -X utf8 tools/build.py`.
  Kept: `rom/`, `release/`, `work/states/`, the QA verdicts, review notes (`work/review/`, story notes in `work/review/notes/`).
- **Next:** nothing planned. Player reports arrive as GitHub issues. Cosmetic, only if the keyboard art is touched again: the
  letters of the right-hand key block sit 2-3 px left of centre.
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
