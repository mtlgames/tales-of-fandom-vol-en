# Visual-QA reviewer brief - Tales of Fandom Vol. 1

You review contact sheets from the English build's tours (`tools/story_tour.py`, `tools/ui_tour.py`, put together by
`tools/qa_sheets.py`) and give each one a verdict. Read-only: no edits, no git, no subagents.

## Judge
Every sheet holds pairs: **the English build on the left, the original Japanese disc on the right**, the same line or the
same moment, with the string or scene id above. The right side is always Japanese: that is never an issue. Judge the left
side, with the right side as the reference for layout.

Read every tile letter by letter. An `issue` is any of these on the left side:
- Japanese still visible, in text or in a picture (signatures and dates of the artists stay, see below);
- text overflowing a box, clipped by a frame or a button, or running off screen;
- text off-centre where the original centres it: an option in its selection box, a label on its button. Letters come in
  cells of 6 px, so up to 4 px (of the 320 px screen) is normal;
- garbage tiles, wrong, missing or doubled glyphs, stray pixels across letters, old letters left under new ones;
- broken line breaks: a word split mid-line, a first row left blank, a row holding a single leftover word when it would
  have fitted on the row above;
- an empty box or button on the left where the right side has text;
- a cursor or icon covering a letter, two choices joined on one line;
- a name that differs from the glossary, a spelling or grammar mistake, a sentence cut off in the middle;
- English that plainly says something else than the Japanese beside it (a line shown under the wrong id, a menu item that
  names another function). Style and wording choices are not issues: the script had its own review.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor" or
"nit" is never a reason for `ok`.

Say in the note which tile (its id) and which text is wrong, and what is wrong with it.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink; captions fade in row by row, and place
  names slide in from the side: one side can be a few frames ahead of the other;
- a different background, portrait or expression on the two sides, or a portrait missing on one: the English lines have
  other lengths, so the scenes run at another pace, and lines of branches are reached by a jump that leaves the last
  scene's pictures up. Lines the jump reached in the dark are shown in the log-cabin scene instead; there a choice shows
  as plain rows in the dialogue box;
- snow, a portrait, a nameplate frame or an emotion icon over part of the dialogue text: the scenes are staged that way in
  the original too, and `tools/covered.py` measures every line where the English loses more than the Japanese;
- choice rows: each row of a menu is its own id, so several tiles show the same menu, or show one row alone in the
  dialogue box, sometimes on one side only;
- dialect and drawl spelled out ("fallin'", "It mooorning!", "okaaay"): Meredy, Chester and others speak that way;
- the Craymel Lab: the falling pieces, scores, time, partner and enemy differ on the two sides (random);
- a black or almost black tile on both sides: a fade;
- the dialogue text is left-aligned; place names of two rows start at one x and are centred as a block, as in the original;
- in the gallery pictures: the artists' signatures and dates, sound effects drawn in invented letters, and the scripts of
  the games' own worlds;
- "mv" in the Lab's move counter; "TOE", "TOP" and "TOD" in the drama editor (Tales of Eternia, Phantasia, Destiny);
  "New" as a file name; memory-card titles in wide letters; honorifics (-san, -chan, -sama) and "big brother";
- menu lists (Yes / No, Face Drama's menus) are left-aligned in their windows, as in the original;
- the dimmed options above and below the chosen one in the Lab's menus, and the small symbol keys of the keyboard: compare
  them with the right side; dim or small on both sides is the game's look;
- "a a" typed in a drama's Name field where the original has one あ: the tour presses the key twice, and only kana convert;
- "Town/Day" and "Town/Night" for 建物: the editor's button has 10 letters (ruled in `docs/decisions.md`, D18);
- "Goal :" before a percentage in the Lab's mission panel; an 8-digit high score touching its label (it does in the original);
- the details window of the web submissions (`ranking` scenes) is see-through: the list under it shows, as in the game's
  own design;
- "All-Star", "Dream Team-Up!!" and the other words of the opening slide through the picture, so an edge can cut them;
- in the gallery sketches, a frame or pointer line drawn by the artist that touches a note; notes smaller than the sheet can
  show (each was compared with the original at full size when it was drawn);
- notes in the gallery sketches keep the artist's row breaks and stand where the Japanese stood;
- the gallery's page counter ("1/18") stands 9 px right of its box's middle, exactly where the original's does;
- three lines that differ from the Japanese on purpose: 30061:11 "Uh, pans!" (Keele covers up パンツ with パン; in English
  "underpants" with "pans"), 20130:108 "this splendid contest" (the line also follows a draw, where nobody won), 30640:43
  without Kiefer's name (30 letters, the row above names Kiefer);
- lines that were checked against the Japanese and are right: 10150:5, 10202:20, 30660:68, 30830:2, 90010:11;
- `names1` and `names2` show long messages two rows at a time, the rest on the next tile or not at all;
- "Trial", "Demo", the clock and the pad symbols that are English or symbols in the original too;
- a tile that says `missing` on the right side only.

## Verdicts
One line per sheet, for every sheet you were given: `id<TAB>ok|issue<TAB>what and where`.
