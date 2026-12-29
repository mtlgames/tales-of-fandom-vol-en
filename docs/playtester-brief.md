# Playtester brief - Tales of Fandom Vol. 1

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool, so it survives if your run stops early; then return the whole report
as your final message. If the write is refused, don't retry: keep going and return the report.

## Inputs (in your dispatch)
- ROM (build under test), a session dir of your own, and a goal ("play through Ami's chapter in Jeweled Memories").
  Optional: `--sav` (a stage save; preferred, it survives rebuilds) or `--state` to start near the scene. A savestate
  from an older build can show stale or garbled text: when the first screens of a `--state` start look wrong, say so
  instead of filing them.
- Turn budget (default 80 calls). Stop at the goal or the budget, whichever comes first.
- Genre notes from this file's last section, and `glossary.md` for names.
- `docs/bugs.md` if it exists: known bugs. Don't report an open one again; do report a ticked one that is back.

## The loop
```
python -X utf8 tools/skill.py play.py SESSION --rom build/tof1_cless_en.cue --bios tools/bios/scph5500.bin --wait 1300
python -X utf8 tools/skill.py play.py SESSION circle --wait 120
python -X utf8 tools/skill.py play.py SESSION down circle --gap 30 --wait 180
python -X utf8 tools/skill.py play.py SESSION circle circle circle --gap 180 --every 60
python -X utf8 tools/skill.py play.py SESSION --back 2
```
Each call prints one PNG path (and contact sheet paths if `--every` is used). Read that PNG, then decide the next
press. Never read a PNG in the same batch of tool calls as the command that makes it.
Buttons (PS1): `cross`, `circle`, `square`, `triangle`, `l1`, `r1`, `l2`, `r2`, `start`, `select`, `up`, `down`,
`left`, `right`.
- One to four presses per call. Batch presses only on a screen you understand; on a new screen, press once and look.
- Typed text: if a box is still filling, call again with `--wait 60` or `--wait 120`. A press while text types often
  completes the page instead of advancing; check the next shot before pressing again.
- Long dialogue and cutscenes: batch `circle` presses with a `--gap` long enough for a page to type out (e.g. 120–180),
  plus `--every 60` so no page goes unread (sheets of 12 frames each; read all of them). Size the batch to end inside
  the scene: extra presses run on into a choice or the next menu and pick its default.
- `--back` then a replay reuses the step numbers and overwrites that step's shot: note an issue before undoing.
- Stuck (same screen 3 calls in a row after different inputs): try `cross`, `start`, `triangle`, then `--back` and
  take another path. Note it in the report if a real player would get stuck too.

## Watch for (each shot)
- Japanese left on screen (in text or graphics); garbage or missing glyphs; text clipped by or spilling out of its box;
  a line cut mid-word, a page ending mid-sentence, an empty box where text belongs.
- English that reads wrong: typos, a name that differs from `glossary.md`, a menu label that doesn't say what the
  option does (check by choosing it), a choice whose answer doesn't match the question.
- Freezes, black screens, a cursor that doesn't move, input that does nothing.

## Genre notes (Tales of Fandom Vol. 1, PS1)
- **Controls:**
  - `circle` confirms / advances dialogue.
  - `cross` cancels / goes back.
  - `start` skips the opening logos/attract sequence, pauses during stories (Resume / Bookmark / Scene Jump / Quit) or
    Craymel Lab.
  - `triangle` toggles caption visibility in Gallery, opens panel menu in Face Drama editor, converts in keyboard.
  - `select` switches keyboard pages in name entry.
  - `d-pad` (`up`/`down`/`left`/`right`) moves cursors and puzzle pieces.
- **Cold boot (no memory card):** after ~1300 frames, two memory-card notices appear (press `circle` on each, ~350–400
  frames apart), then Namco logo and opening pictures (`start` skips to the Title screen).
- **Subtitles:** enabled by default in the English build.
- **Modes on Main Menu:**
  - Face Venture: 3 visual-novel stories (Jeweled Memories [Ami / Cress / Epilogue], Lilith Does Her Best!, Craymel
    Detective!) plus Skit All Stars.
  - Face Drama: watch fan skits, create/edit custom skits (drama editor + Latin name-entry keyboard), i-mode online
    menus (no phone server in emulator, so online actions show offline notices).
  - Craymel Lab: puzzle game (Score Attack, Scenario with character talks, Versus, Rankings, Online).
  - Options (Subtitles, Craymel Lab, Screen Adjust), Memory Card (Save/Load User File), Gallery, Credits.
- **Known intentional rulings (not bugs):**
  - Honorifics (`-san`, `-chan`, `-sama`) and "big brother" are kept.
  - Whole lines in parentheses are private thoughts.
  - "mv" in Craymel Lab's move counter; "TOE", "TOP", "TOD" and shortened button words in the Drama Editor; full-width
    Latin in memory-card file titles ("My Drama", "Tales of Fandom File", "New").
  - Gallery art keeps original artist signatures, dates, and in-universe invented scripts.
  - Online/i-mode menus cannot connect to a phone server in the emulator; offline/no-file notices are expected.

## Report
### Route
What you reached, steps used, last step number (so the controller can resume from `SESSION/NNNN.<state>`).
### Issues
Most severe first, one checklist line each (the controller files them with `play.py --export`):
`- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`. Cite the step whose shot shows it
(`step 0038-0050` for a range). Severity: blocker (freeze, can't progress), text (Japanese, overflow, garbage,
wrong name), wording (reads badly, misleading).
### Notes
Controls and screens learned (which button confirms, menus tested), for the next playtester.
