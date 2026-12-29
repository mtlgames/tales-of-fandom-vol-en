# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-29 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order, given name first (owner's standing answer for every project). |
| D2 | 2026-12-29 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons (owner's standing answer). |
| D3 | 2026-12-29 | Credits | stay Japanese, translate | English (owner's standing answer). |
| D4 | 2026-12-29 | Abbreviations | engine work first (default), abbreviate | Engine work first: full names and terms (skill default, no other answer given). |
| D5 | 2026-12-29 | Graphics text left in Japanese | none (default), list | None: titles, menus, banners and cards are all redrawn. Only an original Japanese logo with no official English version may stay (owner's standing answer). |
| D6 | 2026-12-29 | Specs and plans | need approval, pre-approved | Pre-approved: keep going through checkpoints; commit and push to main after each phase. No GitHub release, no visibility change; the run ends at a built and verified release zip. |
| D7 | 2026-12-29 | Review agent for independent reviews | claude, codex, opencode, antigravity | codex, through the skill's `review_agent.py` (harness setting). |
| D8 | 2026-12-29 | Existing saves or savestates | - | None provided; the debug tool is built as usual. |
| D9 | 2026-12-29 | Subtitles (字幕表示) are off by default | keep the game's default, default on | Agent's default, the owner was not asked: the English build turns them on, else a player hears Japanese voices with no text. The option stays. |
| D10 | 2026-12-29 | Save editor in the debug tool | build now, build when needed | Agent's default, the owner was not asked: not built in phase 2. Every screen is reached by RAM writes from a cold boot, including the one save-gated screen found (gallery); revisit for phase-8 stress saves. |
| D11 | 2026-12-29 | Story and mode titles without an official English name | - | Agent's default, the owner was not asked: Jeweled Memories, Lilith Does Her Best!, Craymel Detective!, Skit All Stars, Face Venture (カオベンチャー), Face Drama (カオドラ), Craymel Lab. The game never came out in English, so these are ours. |
| D12 | 2026-12-29 | クレス・アルベイン | Cress Albane, Cless Alvein | Agent's default under D2: the official English releases say Cress Albane (Klarth, Max, Rassius Luine and Meredy the same way). Disc and file names keep "Cless Version", the printed title of the disc. |
| D13 | 2026-12-29 | Whole lines in 『』 | quotation marks, parentheses | Agent's default: they are private thoughts, so they come out in parentheses. |
| D14 | 2026-12-29 | Handwritten notes in the gallery art | leave, caption, redraw | Agent's default under D5: redrawn in English in a handwriting font on the paper colour. Signatures, dates and the games' invented scripts stay. |
| D15 | 2026-12-29 | Name-entry keyboards | keep kana, replace | Agent's default: the kana keyboards become lower and upper case Latin letters, since the English build shows no kana elsewhere. |
| D16 | 2026-12-29 | Memory-card titles and default name (full-width only, 9 + 20 characters) | - | Agent's default, the owner was not asked: "My Drama", "Tales of Fandom File" and "New"; "Face Drama" and "User File" do not fit the fields. Typed names use full-width Latin. |
| D17 | 2026-12-29 | The move counter's unit (手) in Craymel Lab | "moves", "mv" | Agent's default, the owner was not asked: "mv". The counter ends 12 px from its box edge and has a two-number form, so "moves" cannot fit. It is the one abbreviation left. |
| D18 | 2026-12-29 | Drama editor's button words | longer words with cut or uncentred labels, words that fit | Agent's default, the owner was not asked: every label keeps 2 px to its button's edge, so 28 words were shortened (Listless, Ponder, Sheepish, Dozing, ..). "TOE 1", "TOP 1" and "TOD" are the original's own labels (ＴＯＥ１, ＴＯＰ１, ＴＯＤ). 建物 on the background buttons is "Town" ("Town/Day"): "Building" does not fit 10 letters. |
| D19 | 2026-12-30 | Triangle key label in the name entry (漢字), which hands the typed letters on to the title box | fix then publish, publish with a known issue, hold | Owner: fix it, then publish. The label is "Done" (Triangle, then Circle, puts the text in the box); "Kanji" gave no hint. The owner's go-ahead to publish v1.0 on mtlgames and make the repo public, replacing that limit in D6. |
