# Debug tool: warps, unlocks, string viewer

Addresses are RAM addresses in `SLPS_033.75`. All **verified** in PCSX-Redux by `scene_states.py regen
tools/debug/scenes.tsv` (a cold boot per scene), unless marked.

## Tasks
- The main loop calls the current task, `0x8012A7A0`: function, then five state words. `0x8004DB18(team, index)` sets
  it from the developer table at `0x800E4914` (teams named after programmers: ScriptTest, PuzzleMain, XATest,
  SoundTest, selectMenu, saDebugMenu, mcardMenuTest, baMenuTest). Boot runs team 4, `selectMenu` (`0x800997D8`).
- A leftover launcher menu is at `0x8004DBB4`, and ScriptTest (`0x8004E0A0`) picks a script number. Unused by the warp
  beyond its "run" task: `0x8004E574` runs script `*0x80107FFC` when `*0x80108000` is 0. Its step word is 1 while it
  runs, 2 if the load failed.
- Craymel Lab is task `0x800AFABC`.

## selectMenu screens
`*0x80109C00` points to `{mode, step, saved mode, -, dirty}` (at `0x80109FE8` in every run). Writing mode, step 0 and
dirty |= 1 switches screens. Mode table `0x800FBAEC`. Modes: 1 title, 3 mode menu, 4 options, 5 memory card, 6 credits,
7 gallery, 8 boot memory card notice, 10 Kaoventure (settles as 11), 12 Kaodora (13), 14 play, 15 lists, 17 replay
prompt, 18 edit and drama editor, 19 online login, 20-23 online.

## Script VM
- Object `*0x80107FF8`: `+0x0C` script header, `+0x25C` instruction index, `+0x14` and `+0x218` stack indices
  (-1 = empty), `+0x554` background id. Runs in `0x800552D0`.
- Stack machine: opcode 3 pushes, `0x11 n` + `0x12 f` calls function f with n arguments. Call (1, 9) goes to a script.
- Script header word `+4` is the starting background, an image number of `TOF.BIN` entry 6 (52 GAME OVER, 53 END,
  54 Fin, 55-60 ending art, 65-68 chapter cards). So GAME OVER and every ending are ordinary scripts (10920, 10910,
  10900, ...). Loader `0x80044B10(image, buffer)`.
- Text lines draw through `0x80049E84(string, buffer, ..)`, called from `0x80055974`; the viewer swaps the string there.

## User data
`*0x80109BB8` = `0x80135CE0`. `+0x110` option bits (`0x2F` default, `0x10` subtitles). `+0x1C98` gallery unlock mask.
A warp from a cold boot runs before the game sets the options, so `warp.lua` writes the defaults plus subtitles.
The exception is `venture_back`. It tests mode 9, the unsaved-options prompt on leaving the adventure
menu. The warp toggles subtitles once so that both the original and the marker default produce a
change. With unchanged settings the shortcut goes straight back to an uninitialized main menu and
PCSX pauses at frame 1981 on both discs. For that return path use the normal boot route instead.
From the title, press Start, wait 360 frames, press Circle, wait 360, press Down three times with
60 frames between presses, then Circle. Verified back at the main menu on the marker build.

## The tool
- `tools/debug/warp.lua`: `SCENE` = `s<script>` (`@n` starts at instruction n), `m<mode>[.<mode>]`, `lab`, or a name
  from its `NAMED` table; `+key,key,frames` presses buttons after the warp.
- `tools/debug/scenes.py` writes `scenes.tsv` (named scenes plus all 313 scripts); `frames.py` measures the run length
  for scripts whose picture is gone at the default (`frames.tsv`).
- `tools/debug/viewer.py`: any script line or `TOF.BIN` string in the dialogue box, one shot each (60 per boot).
- To reach a choice, use SCENE='s10020@975' and PC_AFTER=1410 with 2,800 frames. An earlier PC write can be lost to the opening scene setup.
- For the drama editor, reuse the EDIT route in tools/marker_check.py. Choose the first genre and
  subject, enter the title screen, press Circle three times to pick あ, then Triangle and Circle to
  accept the conversion, R2 to move zones and Cross to close. Select a background, Next and a
  cut type. The cut, background and warning jobs exercise those paths from cold boots. The warning
  hook seeds 21 cells when selecting Shout so the game shows the truncation prompt.

## Tours (phase 8)
Every command also takes `--jp` for the original disc, whose shots are the reviewers' reference. Scenes whose inputs did
not change since their last run are skipped; `--stale` only lists the ones that need a run.
1. `python -X utf8 tools/story_tour.py [SCRIPT ..]`: plays each script to its end and shoots every line. Unseen branches are reached
   by jumping (`textlog.lua`, `NEED`), lines jumped to in the dark are shot again through `viewer.lua`.
2. `python -X utf8 tools/ui_tour.py [SCENE ..]`: every other screen, from the scene table in the file. `messages.lua` shows each
   menu message and list, `ranking.lua` the online ranking, `poke.lua` sets RAM words for screens that hang on progress.
3. `python -X utf8 tools/coverage.py`: every string drawn letter for letter? Reads the glyph logs of both tours. Strings no
   screen can show go to `docs/text_unshown.tsv` with the reason.
4. `python -X utf8 tools/centre_check.py`: choices, place names, prompts and buttons are centred.
   `python -X utf8 tools/covered.py`: no line ends under a portrait where the Japanese does not (`docs/covered_ok.tsv`: kept ones).
5. `python -X utf8 tools/qa_sheets.py`, then `python tools/skill.py qa_gate.py init work/qa/manifest.tsv work/qa/sheets --glob "*.png"
   --build build/tof1_cless_en.bin`, `qa_gate.py todo work/qa/manifest.tsv work/qa/verdicts --out-dir work/qa/chunks`, and
   `vqa.py codex work/qa/chunks/chunk_*.txt --verdicts work/qa/verdicts --brief docs/visual-qa-brief.md --glossary glossary.md`.
6. `python -X utf8 tools/phase8_check.py`: all of it at once, without replaying the tours.

Facts the tours rest on:
- Glyphs: `0x80064620(code, buffer, rect, colour)`, one two-byte cell a call, the code as a little-endian halfword (a log has the
  low byte first). Script lines: `0x80049E84` called from `0x80055974`. Script VM: `*0x80107FF8`, instruction at `+0x25C`.
- Mode 21 (online search) never gets past its phone check with the emulator's `--debugger`, on the original disc too. It is
  toured without it, so it has no glyph log.
- The game only offers to save once a setting changed (option bits at `0x80135DF0`).
- Pause menu: `0x80109E68` = 1 adds Scene Jump, `0x80109E70` = 2 leaves Resume and Quit.
- Gallery: 16 thumbnails, four a row, with 18, 8, 18, 7, 7, 7, 11, 9, 17, 9, 9, 14, 19, 7, 6 and 7 pictures (entries 1367 to
  1539). Circle opens the caption, right goes on to the next, circle again opens the picture, triangle hides the caption.
- Craymel Lab: entry loader `0x80080068(entry, buffer)`, entry table `0x800FE6CC`, image groups per screen `0x800FE70C`. The
  lab block is `*0x8010A12C + 0x700`; its `+0xA9` is the stage result (1 clear, 255 failed). The player block
  `*0x8010A14C` holds the mission: `+0x128` type, `+0x12B` moves left, `+0x12E` rows or limit, `+0x12F` progress.
- Lab online: top state `*0x8010A164`, the screen's step in the player block of `labonline.lua` (`+4`, frame counter `+6`):
  0-2 login, 4 online menu, 5 mode choice, 6 record to enter. No phone answers in the emulator, so the script sets it.
- Lab rankings: `*(0x80138C70 + 4 * mode)`, ten entries of 0x40, 0x80, 0x100 and 0x100 bytes, reader `0x800AB9CC`. An
  entry whose key words are FFFF is plain; `labscores.lua` writes full tables that way (stress screens).
- Pads: raw buffers `0x80138608` (first) and `0x80138688` (second), parsed at `0x800A63CC`. The emulator has no second pad
  plugged in, so `pad2.lua` fills the buffer there (needs `--debugger`).
- An emotion bubble over the dialogue box is gone within a second; a portrait stays for the whole line.
- Home regions, server messages and memory-card titles need a phone or the console's own card screen: `ui_tour.py` shows
  them in the dialogue box (scenes `names1`, `names2`).

## Not reached
- Skit All Stars entries are listed but locked; their unlock flags were not found. **guess**: they are among the
  scripts, which all warp.
