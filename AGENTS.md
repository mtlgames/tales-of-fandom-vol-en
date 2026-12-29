# Tales of Fandom Vol. 1 (PS1) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json); `python tools/skill.py` prints its folder and `python tools/skill.py <script>.py <args>` runs one of its scripts from any shell. Read its SKILL.md before ROM, text or QA work.

## Commands (run from repo root)
- Setup:    `python -X utf8 tools/doctor_check.py` (phase-0 check: doctor, guard, smoke of both original discs); fresh clone: `git config core.hooksPath tools/hooks`, then the `fetch_emu.py` targets under Paths
- Build:    `python -X utf8 tools/build.py`        -> the English build/tof1_{cless,mint}_en.cue (checks the dumps against `rom.sha1` first); all of phase 7: `tools/phase7_check.py`; every menu screen: `tools/tour.py`
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- QA tours: `python -X utf8 tools/phase8_check.py` checks all of phase 8 without replaying; what to run after a change: `docs/re/debug.md` (Tours)
- Markers:  `python -X utf8 tools/marker_check.py` (Cless diagnostic disc, cold boots and widths under work/qa/width, see docs/re/engine.md)
- Smoke:    `python -X utf8 tools/skill.py emu.py build/tof1_cless_en.cue --out work/qa/smoke --route tools/routes/boot.txt --smoke` (ends on the title screen; same for mint)
- Release:  `python -X utf8 tools/release.py --version X.Y` (patch + verify; never publish without the user)
- Debug:    any scene from a cold boot: `tools/skill.py emu.py DISC --script tools/debug/warp.lua --var "SCENE='s10920'"`; any string: `python -X utf8 tools/debug/viewer.py 10010:5`; all scene states: the phase-2 check in `docs/status.json` (`docs/re/debug.md`)

## Paths
- Original discs: `rom/Tales of Fandom Vol. 1 - {Cless,Mint} Version (Japan).{bin,cue}` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Unpacked trees: `work/{cless,mint}/tree` (dumpsxiso).
- Tools (gitignored, version and URL in each `SOURCE.txt`): `tools/pcsx/` (PCSX-Redux QA fork qa-3), `tools/bios/` (SCPH-5500), `tools/mkpsxiso/` (2.30), `tools/armips/`, `tools/xdelta3/`: `python tools/skill.py fetch_emu.py pcsx|psx-bios|mkpsxiso|armips|xdelta3`. Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/` (`tools/batches.py`). Redrawn graphics: `gfx/` (`tools/gfx.py render GROUP`, `check`). Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- The two discs differ only in `SYSTEM.CNF` and the EXE's file name (SLPS_033.75 Cless, SLPS_033.76 Mint); the EXE and all data files are byte-identical. One script, two builds: never fork the text.
- Circle confirms. A cold boot without a memory card shows two notices before the logos.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
