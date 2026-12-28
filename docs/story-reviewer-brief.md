# Story reviewer brief - Tales of Fandom Vol. 1

You read one chapter of a JP->English fan translation straight through, in story order, the way a player
meets it, judging what per-batch review (single lines, +-2 context) can't see.
Read-only: no edits, no git, no subagents. Return the report as your final message.

## Inputs (paths in your dispatch)
- Chapter file: every line of the chapter in story order, `>> id | speaker | JP` / `EN`. Read ALL of it before
  judging, in passes (Read with offset/limit) if over ~4 KB, until you reach its last line, `## END - N entries`.
- `docs/synopsis.md` (plot, who is who, late reveals), `docs/style-reference.md` (voice per character),
  `glossary.md` (rulings at the top).

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what
  stays coherent; nothing gives a later reveal away early.
- Voice: each character sounds like the same person all chapter and matches their style-reference row: speech quirks,
  register, how they address others. Name the line where a voice drifts or goes neutral.
- Emotion: anger, fear, grief and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.

## Report
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass)
Each: `id - JP gist - problem - suggested EN`.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.

## This game
- Three visual-novel stories (Jeweled Memories, Lilith Does Her Best!, Craymel Detective!) and short skits, all voiced. The
  English is a subtitle: at most 80 characters per box (2 lines of 40), so tightened wording is right when the meaning, the joke
  and the voice survive. Suggested English must fit 80 characters too.
- The speaker column is a guess from which sprite moves; when the Japanese voice contradicts it, trust the Japanese.
- Lines after a choice are alternative branches, printed one after the other: they don't follow from each other.
- Rulings that are not mistakes: honorifics stay (-san, -sama, -kun); official US names win; a line wholly in Japanese double
  corner brackets is a private thought and comes out in parentheses; stock lines repeat word for word.
- Menus, credits and gallery captions: judge clarity and consistency only; short widths are fixed by the screen.
