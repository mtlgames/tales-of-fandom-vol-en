# Bugs

Tick `- [x] (fixed in <build>)` once re-checked from the cited state.

## 2026-12-29 playtest - tof1_cless_en.cue sha1 5ca56fffd838
Evidence: `work/playtest/pt_menus-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0011 - wording - Options > Screen Position - missing space between triangle symbol and "button", and awkward "OK, Quit" phrasing - "△button: Reset Position" / "START button: OK, Quit" (waived: matches original JP layout `△ボタン：デフォルト位置` / `ＳＴＡＲＴボタン：決定、終了` in `work/qa/ui_tour/jp/options_screen/final.png`; `0051/0/4/0/3@4` is at its exact 22-char max)

## 2026-12-29 playtest - tof1_cless_en.cue sha1 5ca56fffd838
Evidence: `work/playtest/pt_drama_lab-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0015-0023 - wording - Face Drama Latin name-entry keyboard - triangle button is labeled "Kanji" on the English Latin keyboard, even though pressing it (then O "Enter") is required to commit typed letters from the middle buffer to the top title box (and Start does nothing); an English player won't know to press "Kanji" to confirm Latin text - "Kanji" (fixed in v1.0 as released: the key reads "Done", D19; the reviewer of the new label also found the smeared "Delete" (now "Erase") and "Enter", an old shadow stroke, a leftover dash and key caps with broken outlines, all redrawn)

## 2026-12-29 playtest - tof1_cless_en.cue sha1 5ca56fffd838
Evidence: `work/playtest/pt_lilith-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0035 - wording - Forest clearing (Dymlos off-screen outburst) - Quotation marks drop mid-outburst: Dymlos's first off-screen complaint has quotes, while the immediately following two off-screen lines before his portrait appears have none - `"Raaagh! How long do you intend to leave me out here in the wind and rain!?"` followed by `I call and I call, and still you do not hear!` and `Are those ears of yours just for show!? Stahn!` (waived: matches original Japanese `script/story/20060.json` where `20060:6` has `『...』` and `20060:7`–`8` have no brackets)

## 2026-12-29 playtest - tof1_cless_en.cue sha1 5ca56fffd838
Evidence: `work/playtest/pt_detective-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0021 - text - Craymel Detective! (Hyura's reveal) - Hyura's persistent `...` emote bubble renders above the subtitle box and completely obscures the end of "Zeibel." for the entire duration of the line (also covers the trailing `!` of "clock tower!" on the prior line and slightly touches "end." later) - "...Heh. / It would seem I've lost, Keele Ze[ibel.]" (waived: original engine Z-order in `work/qa/story_tour/jp/30015/30015_61.png`; already ruled in `docs/covered_ok.tsv` for `30015:61` — bubble clears while the line remains)
- [x] step 0022 - text - Craymel Detective! (Lunaria's interview) - Primula's sweatdrop emote bubble renders above the subtitle box and covers the middle of the second line for its entire duration (likely original engine Z-order behavior whenever a portrait sits high under the box) - "W-Well, you know, / it was a piece of ca[ke, a]s usual!" (waived: original engine Z-order in `work/qa/story_tour/jp/30015/30015_77.png`; already ruled in `docs/covered_ok.tsv` for `30015:77` — bubble clears while the line remains)
