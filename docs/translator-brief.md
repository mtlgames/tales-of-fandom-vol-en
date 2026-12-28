# Translator brief - Tales of Fandom Vol. 1 (PlayStation, 2002)

You translate part of the Japanese script of Tales of Fandom Vol. 1 into English for a fan patch. It is a crossover fan
disc for the first three Tales games (Phantasia, Destiny, Eternia): voiced adventure stories and short comedy skits,
shown as character portraits with two lines of subtitles. The tone is light and anime-like, with a few sad scenes.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents.
Read files over ~4 KB in parts (Read with offset/limit); a whole read of a big file may come back cut.

## Read first
1. `docs/style-reference.md` - character voices. Match them.
2. `build/terms_<batch>.txt` - binding glossary rows for this batch (rulings and full tables in `glossary.md`).
3. `docs/synopsis.md` - your story's section: plot, who is who, late reveals. Don't give a reveal away early.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>form<TAB>limit<TAB>Japanese`. Lines are in script order. `[n]` is a line break in the Japanese box.
- `speaker` is a **guess** by a scan of sprite commands: often right, sometimes the previous speaker, a listener or
  empty. Decide the speaker from the wording and the conversation.
- Order is the order in the file. After a `choice`, the answers' branches follow one another, so two neighbouring lines
  can be alternatives. Work out the branches before translating them.
- `limit` is rows x characters per row. `dialogue` is 2x40: at most 80 characters, and less in practice because words
  wrap whole. Aim for 70 or under. The line is voiced, so it can't be split over two boxes.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `--`.
- Write dialogue, locations and captions as running text **without** `[n]`: the build wraps them. Use `[n]` in them only
  where a break carries meaning.
- `choice` and `pause`: `[n]` separates the menu items. Keep exactly as many items, in the same order.
- Everything else is a single row.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.
Dry-run a line with `python -X utf8 tools/batches.py fit --id 10010:6 "the English text"`.
The check can't see a wrong meaning, so reread each scene once against the Japanese before moving on.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes). To fit, tighten the phrasing first; never drop a clue, a
  name or a joke.
- Subtitles for spoken lines: natural spoken English, contractions, short sentences. It should read as if written in
  English. Avoid stock translationese ("As expected of...", "It can't be helped", "I'll do my best!" every time).
- Keep the speaker audible. Register markers must turn into English devices, not vanish: old men's じゃ/のう/わし ("eh?",
  "my boy"), rough ぜ/ねぇ ("ain't", "ya", clipped grammar), feminine かしら/わよ, whines and drawls (stretched words).
  A line any speaker could have said is a mistake.
- Names and terms exactly as in the glossary. Never abbreviate to fit. If a line can't fit without losing meaning, use
  the best fitting version and report it as `LONG: id - what was lost`.
- Honorifics kept and hyphenated (Mint-san); names in Western order. Family words are English: お兄ちゃん "big brother",
  or the brother's name where English would use it. 『』 and 「」 -> "..." (nested '...'), but a whole line in 『』 that is
  the speaker's private thought -> `(...)`. ・・・ and …… -> `...`, ！？ -> `!?`, ～ on a drawn-out word -> repeat a letter ("Heeey!"), ――  -> `--`, ☆ and ♪ -> `~` or nothing.
- A line of only `…………。` -> `...`. A line of only `！！` -> `!!`.
- Battle cries of artes: use the glossary's English arte name.

## Consistency
Never edit `glossary.md`, `tools/` or `script/`. For a recurring name or term not in the glossary, pick a form, use it
consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
