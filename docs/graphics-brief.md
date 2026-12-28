# Graphics brief - Tales of Fandom Vol. 1 (PS1)

You redraw Japanese text drawn as graphics (banners, plates, menu sheets, credits) in English for a fan patch.
Work only on the groups named in your dispatch, one at a time in the order given, each one finished before the next.
Do all the drawing yourself; do not dispatch subagents.

## Read first
1. `work/gfx/<group>.txt` - your rows: source path, size, palette or font class, and the pilot group to copy.
2. The pilot's `gfx/<pilot>.tsv`, and the generator `tools/gfx.py` with its `--help` - how this game's images are
   made. Copy the pilot's approach; don't invent another one.
3. `glossary.md` and `docs/fonts.md` - names exactly as in the glossary; only fonts under `fonts/`.
4. `$SKILL/references/graphics.md` §Edit and re-import, §Lettering, and §When the text is a texture.

## You may write only
- `gfx/<group>.tsv` (the translations), `gfx/out/<group>/` (images), and `tools/gfx_<group>.py` if the shared generator
  can't do something. Don't edit `tools/gfx.py`, the build, `glossary.md` or another group's files; don't run the build
  or an emulator, and don't commit. If you need a change to shared code, describe it in your report.

## Style
- Per label class, the pilot's font, size and fill. Full words: condense (`xscale`) or use the narrow font before
  abbreviating; if it still won't fit, report the shortest wording you'd accept.
- Match the original's colour, outline or glow and position; inpaint over artwork, don't clear it to a flat colour.

## Check every image, offline
- `python -X utf8 $SKILL/scripts/sheet.py EN.png --compare JP.png --zoom 3 --out <scratch>.png` and read it: every
  letter readable, nothing left of the Japanese.
- `python -X utf8 $SKILL/scripts/rectcover.py JP.png x,y,w,h.. --new EN.png` exits 0 (rects cover the Japanese, no
  pixel changed outside them).

## Report (your final message)
Per group: rows done, rows not done and why, new terms (`JP<TAB>EN`), shared-code changes you need.

## This game: gallery art (entries 1367-1539, 640x480 sketches with handwritten Japanese notes)
- Pilot: `gfx/gallery0.tsv` (entries 1374 and 1387), before/after in `gfx/out/gallery0_00.png`. The generator is `tools/gfx.py`: read
  its docstring for the TSV columns and options. No `tools/gfx_<group>.py`, no `sheet.py`: use the commands below.
- `python -X utf8 tools/gfx.py render <group>` draws your rows and writes `gfx/out/<group>_NN.png`, original left, English right.
  A listed problem means a row did not fit.
- The originals are `work/gal/<entry>.png` at 640x480. Read every entry of your range at full size, not only the ones that look
  annotated; crop and enlarge small writing with PIL into `work/gal/<group>/` before you read it.
- Translate what the note says, short enough to sit in the note's own space and near the thing it labels. Style `note` (Patrick Hand),
  `size=` 12 to 18, never under 11. `clear=paper` erases the rect to the paper colour; use several small rects so no line of the
  drawing is erased. Tilted notes: `turn=DEG`. Coloured ink: `fill=#rrggbb`. Leader lines and boxes stay.
- Illegible words: translate what can be read from context and mark the row with a comment line `# UNSURE <entry>: ...` above it.
  Never invent content.
- Leave alone: signatures, dates, Latin text, the Tales of Fandom logo and the yellow line, text that is part of the artwork in the
  games' own invented script.
- Names as in `glossary.md` (Mintche, Keele, Meredy, Klarth...). `script/ui/1366.json` holds the gallery captions, which say what
  each picture shows.
- Also write `gfx/survey_<group>.txt`: one line per entry of your range, `entry<TAB>text<TAB>what` when it has Japanese (all redrawn),
  or `entry<TAB>none<TAB>why` (e.g. "no writing", "signature only").
