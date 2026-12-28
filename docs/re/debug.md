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

## The tool
- `tools/debug/warp.lua`: `SCENE` = `s<script>` (`@n` starts at instruction n), `m<mode>[.<mode>]`, `lab`, or a name
  from its `NAMED` table; `+key,key,frames` presses buttons after the warp.
- `tools/debug/scenes.py` writes `scenes.tsv` (named scenes plus all 313 scripts); `frames.py` measures the run length
  for scripts whose picture is gone at the default (`frames.tsv`).
- `tools/debug/viewer.py`: any script line or `TOF.BIN` string in the dialogue box, one shot each (60 per boot).

## Not reached
- The drama editor past its basic settings (次へ needs a title committed through the kana input; the confirm sequence
  was not found). Its strings are viewable with `viewer.py`.
- Skit All Stars entries are listed but locked; their unlock flags were not found. **guess**: they are among the
  scripts, which all warp.
