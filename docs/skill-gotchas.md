# Skill gotchas

One line each: the skill reference file it belongs in, then the fact.

- `emulator-qa.md` (Hooks): a PCSX-Redux breakpoint kept only in a local Lua table stops firing once collected; hold it in a global.
- `platform-ps1.md` (sprites): a sprite record's x can be VRAM words with the pixel offset in its top nibble; and a record may show part of a word, so check sub-rects after a redraw.
- `platform-ps1.md` (menus): menu text can be packed into texture shelves chosen by label width; longer English labels overwrite each other until the allocator is changed.
- `setup.md` (GUI keyboard check): PCSX-Redux qa-3 drops keys posted with PostMessage; it needs a real key event while its window is in front (`humanqa.bring_to_front`), and `pad.getButton` only changes once the game polls the pad, so send keys after the first interactive screen (here frame 1,000+), not during the BIOS boot.
- `setup.md` (PCSX-Redux launch): `pcsx-redux.exe` is a launcher; the window and the emulation belong to its child `pcsx-redux.main`. Killing only the launcher's PID leaves the child running: use `taskkill /T` on the launcher's PID, and look windows up by the child's PID.
- `emulator-qa.md` (play.py): this game's menus ignore a default 6-frame press; hold it (`down*10`, `circle*10`).
- `emulator-qa.md` (play.py): the call that creates a session ignores the presses on its command line; press on the next call.
- `emulator-qa.md` (Debug tool): a warp from a cold boot can run before the game sets its option bytes, so "set the subtitle bit only if options are non-zero" left every box hidden; write the defaults.
- `emulator-qa.md` (scene_states.py): scene names become file names, so long press sequences need short aliases in warp.lua.
- `emulator-qa.md` (scene_states.py): a "latest non-black frame" picker must also reject flat white transition frames.
- `emulator-qa.md` (scene_states.py): 360 PS1 states take 7.6 GB; check free disk before a full regen.
- `pipeline.md` (Identity build): two container formats can both roundtrip the same bytes. Six three-file sound banks passed the ID-table check too. Check signatures at member offsets and stop recursion at known script headers.
- `pipeline.md` (Extract): entry 0018 uses halfword-aligned offsets and CRLF without NULs. A four-kana scan independent of terminators found the entire missing bank.
- `platform-ps1.md` (pointers): the EXE font contains aligned words matching real string addresses. Restrict repointing to confirmed tables and code sites.
- `platform-ps1.md` (free space): verify blank EXE spans in RAM before the first glyph. The BIOS or startup code overwrote 80105D00 before the boot notice.
- `pipeline.md` (width gate): wait for the last letter of a typewriter caption. An early shot of 90026 looked like a two-line cap but the full four lines appeared by frame 1800.
- `pipeline.md` (boxes.py): prefix a TSV header with # or the word group becomes another required box.
- `emulator-qa.md` (warps): a prompt that depends on changed options can vanish after patching defaults. Toggle from the loaded value and test the unchanged path with normal input.
- `graphics.md` (Survey): a TIM walker that follows container tables misses packs whose offsets are not tables (0021, 0023, 0024 here). Also scan every non-image leaf for the raw TIM signature and render each hit; most of the rest were leftovers in padding.
- `graphics.md` (Survey): list every image of the game in the survey, text or none, and fail on an unlisted one. A list of the images with text can't show what nobody looked at.
- `graphics.md` (Parallel redraws): a pilot of two images plus "render, read the sheet, fix" was enough brief for five agents on 173 pictures. A `turn=` option (rect and text rotated together) handles tilted handwriting.
- `graphics.md` (When the text is a texture): rules text can be assembled from word sprites with the word order in code. Find the sprite drawer, then its callers: a jump table by sentence type gives every form without playing to it.
- `translation.md` (Review): reviewers don't know the width limits, so many UI suggestions can't fit. Give each menu row its limit in the pairs file.
- `translation.md` (Batches): subagents share the scratchpad; one agent's `dis.py` there shadowed the standard library module for every other script run from that folder.
- `translation.md` (Story pass): a verdict's time only shows it is newer than the text, not that its report read that text. Reports written before the last fixes were turned into `ok` verdicts afterwards. Stamp each report with the SHA-1 of the chapter it was given and refuse a mismatch.
- `graphics.md` (Edit and re-import): `rectcover.py` fails on frames and leader lines around handwritten notes. Sort the marks by where the stroke ends (in the margin, past it, or touching nothing), fix the small ones and keep a reviewed list of the rest.
- `graphics.md` (Edit and re-import): a text offset applied after fitting pushes the last letter out of its rect. Take the offset from the room before fitting, and fail on opaque pixels cut at the edge.
- `platform-ps1.md` (Engine patching): armips symbols are case-insensitive (an `equ NUMBER` collides with a label `number`), and labels defined inside a `.macro` are local to the expansion: put generated data in an `.include` file instead.
- `pipeline.md` (Checks): a write check that only allows ranges accepts the right bytes at the wrong pointer. Record each write (original and new bytes) and read every string back through its own pointer.
- `pipeline.md` (Extract): glyph rows that code cuts labels out of by position look like lookup tables, get marked "data" and stay Japanese. Follow every "data" string to its consumer.
- `pipeline.md` (Checks): run `jp_left.py` over every pointer of the built EXE, not a listed few. Treat an unlisted target as a string only if it decodes strictly to its NUL; its spaced-text scan gives false hits on strings concatenated into one file.
