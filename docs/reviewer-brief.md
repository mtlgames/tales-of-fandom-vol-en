# Translation reviewer brief - Tales of Fandom Vol. 1

You review one batch of a JP->English fan translation. Read-only: no edits, no git, no subagents.
The check tool already enforced ids, control codes, encoding, width, glossary spellings and stub lines: judge
translation quality. Return the report as your final message; the controller saves it.

## Inputs (paths in your dispatch)
- Pairs file: every translated entry as `>> id | JP` / `EN` with +-2 context lines. Read ALL of it, in passes
  (Read with offset/limit) if over ~4 KB, until you reach its last line, `## END - N entries`; state N in your report.
- `glossary.md` (rulings at the top), `docs/style-reference.md`, the translator's report (unverified claims).

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker or addressee, reversed meaning. Quote the JP and say
  what it means.
- Consistency: glossary names exactly (one-letter slips; Grep `glossary.md` for a name before calling it unlisted);
  honorific relationships stable within a scene.
- Jokes and wordplay that lost their punch; abbreviated names or terms (unless the rulings allow them); stock
  phrases that read awkwardly in English ("... GET!").
- Voice, against each speaker's style-reference row: quirks (〜っス, 〜ぞい, 〜ニャ, ござる, drawn-out 〜ぉ/〜ぅ,
  katakana robot speech), register (a king's formality, a thug's swagger, a child's cuteness) and emotional intensity
  must come through, not be normalised into neutral prose. Register markers flatten most often: old-man じゃ/のう/わし,
  rough ぜ/ねぇ/っス, feminine かしら/わよ/のね.
- Naturalness, against the glossary's Style rules: register per scene, calques of an earlier translation (a
  second-language pass copies English phrasing).

## Report
### Issues
#### Critical (meaning reversed, broken placeholder grammar, wrong speaker)
#### Important (clear mistranslation, glossary inconsistency, abbreviation, a character's voice flattened: quirk, register or emotional beat lost, joke dead)
#### Minor (style - these are deferred to one polish pass)
Each: `id - JP gist - problem - suggested EN`.
### Assessment
Approved | Needs fixes - one sentence why.

## This game
- Three visual-novel stories (Jeweled Memories, Lilith Does Her Best!, Craymel Detective!) and short skits, all voiced. The
  English is a subtitle: at most 80 characters per box (2 lines of 40), so tightened wording is right when the meaning, the joke
  and the voice survive. Suggested English must fit 80 characters too.
- The speaker column is a guess from which sprite moves; when the Japanese voice contradicts it, trust the Japanese.
- Lines after a choice are alternative branches, printed one after the other: they don't follow from each other.
- Rulings that are not mistakes: honorifics stay (-san, -sama, -kun); official US names win; a line wholly in Japanese double
  corner brackets is a private thought and comes out in parentheses; stock lines repeat word for word.
- Menus, credits and gallery captions: judge clarity and consistency only; short widths are fixed by the screen.
