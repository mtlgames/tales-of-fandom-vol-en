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
