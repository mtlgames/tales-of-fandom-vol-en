# Text drawn as graphics

All found as TIM images inside `TOF.BIN` (**verified** by rendering them). Regenerate the views:

    python -X utf8 tools/tofarc.py tims work/tims
    python -X utf8 tools/timsheet.py work/tims work/sweep

Names below are the PNG names (entry path). `-N..M` is a range.

| Group | Images | Text | Seen in |
|---|---|---|---|
| Opening pictures | 1364-5, 1364-6, 1364-13..15 | オールスター, 夢の競演!!, クレーメルラボ, カオベンチャー, カオドラ logos | `opening` |
| Title screen | 0050-0-0-2-* | English logo and PRESS START. The legal line includes いのまたむつみ, visible in work/qa/width/boot/final.png. Redraw this credit. | `title` `opening` |
| Mode menu | 0051-0-0-2-1..6 | カオベンチャー, カオドラ, クレーメルラボ, ギャラリー, オプション, モードをえらんでください | `mode_menu` |
| Adventure menu | 0052-1-0-2-0..4 | mode logo, three story titles, トップメニューにもどる | `venture` `venture_lilith` `venture_detective` |
| Mode wipe | 0020-2-7, 0020-2-8, 0020-2-10, 0020-2-11 | slanted カオベンチャー / カオドラ logos | `venture` `dora` |
| Title banners | 0020-4-0..4 | カオドラ (and オンライン), three story titles | `venture_gem` `venture_lilith` `venture_detective` `dora` `online` |
| Title cards | 0006-65..68 | 宝石の思い出 (アミィ編, クレス編), 晶霊探偵！, リリスがんばります！ | `score10011` `score10531` `card_lilith` `card_detective` |
| Button prompts | 0020-3-*, 0020-5-* | 戻る, 通信切断, 決定, 検索, 隠す, 前へ, 次へ | `venture` `gallery` `online_search` `editor_genre` `dora_replay` |
| Sound effects | 0003-7..13 | バキッ, ズシャ, ガシャーン, ちゅど〜ん, ゴゴゴ, コオオオ, どさっ | `editor_effects` `editor_after` |
| Craymel Lab | 0011-0-11, -12, -25..29, -31, -32, -36..53, -55..60, -67..84, -86, -87, -89..97, -100..108 | names, menus, results, mode labels, rules text, portraits with names; 0011-0-86/87 are glyph atlases for mission sentences | `lab` `lab_menu` `lab_players` `lab_scenario_players` `lab_versus` `lab_time` `lab_play` `lab_pause` `lab_gameover` `lab_ranking` `lab_ranks` `lab_fight` `lab_full_ranks` `lab_full_play` `missions` |
| Craymel Lab results | 0013-0, 0013-1, 0014-0, 0014-1 | 勝ち, 負け, 成功, 失敗 | `lab_fight` `lab_clear` `lab_failed` |
| Craymel Lab online | 0015-0..7 | record confirmation, online entry and ranking, back to top | `lab_online` |
| Online login | 0017-2-6, 0017-2-7 (again at 0054-1-4-2-6, -7) | ユーザーID, パスワード | `dora_login` |
| Kana keyboards | 0022-0, 0022-1, 0022-2 | hiragana, katakana, Latin/symbols input grids | `editor_keyboard` `editor_keys` |
| Editor controls | locate in the editor and keyboard TIMs | カオドラ基本設定, 文字種変更, ゾーン切替, 変換, 削除, 入力, 取消, 範囲変更, 候補選択, 無変換, メニュー. Include the conversion popup and both input states. | `editor_keyboard` `editor_keys` `editor_cut` `editor_text` `editor_warning` |
| Gallery menu | 1365-4 | ギャラリー, トップメニュー | `gallery` |
| Gallery art | 1367-1539 (the sketch sheets) | handwritten production notes inside the artwork | `picture1372` `picture1385` `picture1411` `picture1433` `picture1449` `picture1452` `picture1491` `picture1533` |

`Seen in` names scenes of `tools/ui_tour.py`; the gallery art lists one picture a group, every redrawn picture has a scene.

Already English: GAME OVER, END, Fin., NOW LOADING, namco.

`gfx/survey.tsv` replaces this table as the checked list: every image in the archive, text or none.

## Redraws (phase 6)
`gfx/*.tsv` (rect, style, English per image) and `gfx/styles.json` drive `tools/gfx.py`: `render GROUP` writes before/after sheets
to `gfx/out/`, `check` fails on any image that is neither redrawn nor ruled out. The build calls `gfx.edits(gfx.all_leaves())`
and gets new bytes for each image, same size, palette and VRAM position. Byte-identical copies (0049/0, 1366/2, 1366/3) come
with it. A key like `0021#3478` means: write at that hex offset inside leaf 0021.

- **The check also fails on** text cut at the edge of its rect (split texts, `wide=`, must be complete across their images) and on
  original strokes left within 5 px of a cleared rect. `gfx/leftovers.txt` lists the marks that belong to the picture (frames,
  leader lines, button icons, TM), each compared with the original. After a rect changes, look at the marks before updating it.
- **0021 and 0023 are packs** the walker does not split (name entry, drama editor). `gfx.PACKS` lists the images with text.
- **0024** holds 27 more images, 80x52 background thumbnails, no text.
- TIMs in 0017/6, 0051/0/0/6, 0051/0/1/6/0, 0052/1/0/6 and 0054/1/4/6 are leftovers of an older build in padding: not drawn.
- The EXE holds only NOW LOADING.
- Left as they are in the gallery: signatures, dates, invented scripts, and the brush emblem in 1390 (box and
  engine badges). Notes marked UNSURE in `gfx/gallery*.tsv` are best readings of blurred handwriting.

## Craymel Lab sprites (leaf 0010)
Leaf 0010 holds the Lab's sprite records, 18 bytes each: x, y, w, h, CLUT x, CLUT y, 16, 1, 0. **x counts VRAM words**
(4 pixels of a 4bpp image); its top nibble is a signed pixel offset, so `u = (x & 0x3F) * 4 + (x >> 12)` (0x800ADFAC).
The main table starts at 0x1734. Widening or moving a label is an edit here, not in code. A record may show only part of
a Japanese word (0x900 shows 晶霊石 out of 融合晶霊石), so check sub-rects after a redraw. `insert.goal_panel` points
0x900 at "Stone" and 0xA20 (段) at "rows", drawn into the free corner of 0011/0/86. Panel layouts are lists of
(record, x, y) halfwords ending in -1, in the EXE from 0x800FED48 to 0x800FF020.

### Mission sentences (scenario mode)
The rules text is put together from word sprites. Two sets of 24 records: 12 px in play (leaf 0010 + 0x2718, image 0011/0/86) and
20 px on the briefing (+ 0x28C8, image 0011/0/87). Records 24 and 25 of the 20 px set are 制限時間 and 制限.
0x8007B508 draws a sentence: mission type (0-9) in the byte at +0x128, a jump table at 0x80039D80, each fragment placed by code.
The atlases are redrawn with English fragments whose rects are in `gfx/mission_fragments.txt`. The build writes those rects
into leaf 0010 (trimmed to the ink), and `tools/asm/mission.asm` draws each type in English order from an item list.
`tools/debug/missions.lua` forces every type in a running stage. N is a number, [c] a colour icon:

| Type | Code | Japanese | English |
|---|---|---|---|
| 0 | 8007B794 | 枠内を[c]の色で満たそう | Fill the frame with [c] |
| 1 | 8007B844 | 線を越えずに / N手耐えよう | Last N moves without / crossing the line |
| 2 | 8007B8F8 | [c]の色を反応させずに / N手耐えよう | Last N moves without / reacting [c] |
| 3 | 8007BA6C | N連鎖しよう | Make a N -chain! |
| 4 | 8007BAF0 | N個以上 / 同時吸込しよう | Drain N / or more at once |
| 5 | 8007BBCC | N個以上同時吸込と / N連鎖をしよう | Drain N or more at once / and a N -chain! |
| 6, 7 | 8007BD74 | [c]→[c]の色の順に / 反応させよう | React in order: / [c]→[c] |
| 8 | 8007BE08 | N回 / 晶霊石を反応させよう | React stones / N times |
| 9 | 8007BEE0 | [c][c]の色を同時に / 反応させよう | React at once: / [c][c] |

The player block is at `*(0x8010A14C)`. Bytes 0x94 and 0x95 of the lab block (`*(0x8010A12C) + 0x700`) add 加速状態 /
闇状態: "Haste:" and "Dark:", on a third line (the sentence moves up 4 px and tightens to 12 px lines).
The 20 px form is the briefing before a scenario stage (0x8006F6F4).
`SCENE='lab+down,circle,200,circle,200,circle'` with circle pressed for 15,000 frames reaches type 6.

### Name-entry keyboards
0022/0 (hiragana) is redrawn as lower case and 0022/1 (katakana) as upper case, 12 columns x 5 rows of 18x16 px; the layout is in
`gfx/keyboard.tsv`. 0022/2 already is Latin. What a key types comes from three 12x5 tables of record pointers at
0x800E7388, +0xF0 and +0x1E0; a record is (string pointer, variant count), entry 128 of 0x801095B4 is blank.
`insert.keyboards` gives pages 0 and 1 new records with full-width letters. △ converts and □ keeps the typed text, as in
the original.

## Not yet covered
- Non-TIM sprite data (entries 0007, 0009) was not swept: watch for lettering on the in-game tour (phase 8).
- The phase 5 tour confirmed that the title credit and editor prompts survive text insertion. Inspect the rest of the online screens during graphics QA.
- Font-drawn, not graphics: options buttons, dialogs, drama-editor lists.
