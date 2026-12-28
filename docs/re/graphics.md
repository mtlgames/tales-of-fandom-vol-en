# Text drawn as graphics

All found as TIM images inside `TOF.BIN` (**verified** by rendering them). Regenerate the views:

    python -X utf8 tools/tofarc.py tims work/tims
    python -X utf8 tools/timsheet.py work/tims work/sweep

Names below are the PNG names (entry path). `-N..M` is a range.

| Group | Images | Text |
|---|---|---|
| Opening pictures | 1364-5, 1364-6, 1364-13..15 | オールスター, 夢の競演!!, クレーメルラボ, カオベンチャー, カオドラ logos |
| Title screen | 0050-0-0-2-* | English logo and PRESS START. The legal line includes いのまたむつみ, visible in work/qa/width/boot/final.png. Redraw this credit. |
| Mode menu | 0051-0-0-2-1..6 | カオベンチャー, カオドラ, クレーメルラボ, ギャラリー, オプション, モードをえらんでください |
| Adventure menu | 0052-1-0-2-0..4 | mode logo, three story titles, トップメニューにもどる |
| Mode wipe | 0020-2-7, 0020-2-8, 0020-2-10, 0020-2-11 | slanted カオベンチャー / カオドラ logos |
| Title banners | 0020-4-0..4 | カオドラ (and オンライン), three story titles |
| Title cards | 0006-65..68 | 宝石の思い出 (アミィ編, クレス編), 晶霊探偵！, リリスがんばります！ |
| Button prompts | 0020-3-*, 0020-5-* | 戻る, 通信切断, 決定, 検索, 隠す, 前へ, 次へ |
| Sound effects | 0003-7..13 | バキッ, ズシャ, ガシャーン, ちゅど〜ん, ゴゴゴ, コオオオ, どさっ |
| Craymel Lab | 0011-0-11, -12, -25..29, -31, -32, -36..53, -55..60, -67..84, -86, -87, -89..97, -100..108 | names, menus, results, mode labels, rules text, portraits with names; 0011-0-86/87 are glyph atlases for mission sentences |
| Craymel Lab results | 0013-0, 0013-1, 0014-0, 0014-1 | 勝ち, 負け, 成功, 失敗 |
| Craymel Lab online | 0015-0..7 | record confirmation, online entry and ranking, back to top |
| Online login | 0017-2-6, 0017-2-7 (again at 0054-1-4-2-6, -7) | ユーザーID, パスワード |
| Kana keyboards | 0022-0, 0022-1, 0022-2 | hiragana, katakana, Latin/symbols input grids |
| Editor controls | locate in the editor and keyboard TIMs | カオドラ基本設定, 文字種変更, ゾーン切替, 変換, 削除, 入力, 取消, 範囲変更, 候補選択, 無変換, メニュー. Include the conversion popup and both input states. |
| Gallery menu | 1365-4 | ギャラリー, トップメニュー |
| Gallery art | 1367-1539 (the sketch sheets) | handwritten production notes inside the artwork |

Already English: GAME OVER, END, Fin., NOW LOADING, namco.

## Not yet covered
- Non-TIM sprite data (entries 0007, 0009) was not swept: watch for lettering on the in-game tour (phase 8).
- The phase 5 tour confirmed that the title credit and editor prompts survive text insertion. Inspect the rest of the online screens during graphics QA.
- Font-drawn, not graphics: options buttons, dialogs, drama-editor lists.
