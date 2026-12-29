# Tales of Fandom Vol. 1 — English Translation Patch (v{VERSION})

Unofficial English fan translation of **Tales of Fandom Vol. 1** (PlayStation, Namco, 2002), supporting both the
**Cless Version** (`SLPS-03375`) and **Mint Version** (`SLPS-03376`).

This archive contains only xdelta3 patches and this README — no game data or pre-patched disc images are included.

## Included patches

- `Tales_of_Fandom_Vol1_EN_v{VERSION}_Disc1.xdelta` — for **Cless Version** (`SLPS-03375`)
- `Tales_of_Fandom_Vol1_EN_v{VERSION}_Disc2.xdelta` — for **Mint Version** (`SLPS-03376`)

The two versions contain identical game data; apply the patch that matches your clean disc dump.

## Translation status

- **Dialogue & story scripts:** 100% translated (all 6,174 story lines across Face Venture, Skit All Stars, Craymel Lab
  scenario talks, and fan contest skits).
- **Menus, prompts & UI:** 100% translated (main menus, options, memory card prompts, Face Drama editor, i-mode/online
  menus, Craymel Lab menus and mission sentences).
- **Graphics text:** Redrawn in English (title credit, opening banners, mode logos, story titles, chapter cards, button
  prompts, sound effects, Craymel Lab graphics/results, and gallery sketch notes; original artist signatures, dates, and
  in-universe invented scripts preserved).
- **Name entry:** Lowercase and uppercase Latin keyboards replace the hiragana/katakana pages; full-width Latin output.
- **Credits:** Translated to English.
- **Voices & subtitles:** Original Japanese voices preserved; English subtitles are enabled by default (toggleable in
  Options).

## Checksums

### Clean original dumps (Redump, MODE2/2352)
{BASE}

- Cless Version MD5: `bc94670a38507e8b1e0b9b0a0d2582ed`
- Mint Version MD5: `ec524ebdb2e2150f40ed69a3079f6fde`

### Patched disc images (v{VERSION})
{PATCHED}

## How to patch

Use [xdelta3](https://github.com/jmacd/xdelta) (with `-B 696530688` so sectors across the entire disc are matched) or
Delta Patcher:

```
xdelta3 -d -B 696530688 -s "Tales of Fandom Vol. 1 - Cless Version (Japan).bin" Tales_of_Fandom_Vol1_EN_v{VERSION}_Disc1.xdelta tof1_cless_en.bin
xdelta3 -d -B 696530688 -s "Tales of Fandom Vol. 1 - Mint Version (Japan).bin" Tales_of_Fandom_Vol1_EN_v{VERSION}_Disc2.xdelta tof1_mint_en.bin
```

Create a matching `.cue` sheet in the same folder as your patched `.bin`:

```
FILE "tof1_cless_en.bin" BINARY
  TRACK 01 MODE2/2352
    INDEX 01 00:00:00
```
(Replace `tof1_cless_en.bin` with `tof1_mint_en.bin` for the Mint Version.)

## Playing notes

- **Cold boot:** Always cold-boot the patched disc. Do not load a savestate taken from the Japanese disc (savestates
  carry old VRAM and code). In-game memory card saves (`BISLPS-03375...`) work normally.
- **Controls:** Circle confirms, Cross cancels, Start skips the opening or pauses during stories / Craymel Lab.
- **Typing a name (Face Drama):** Circle types each letter; Triangle (Done), then Circle, puts the word in the title box.
- **Tested in:** PCSX-Redux (QA fork qa-3) with Japanese `SCPH-5500` BIOS.

## Known issues & translation notes

- Honorifics (`-san`, `-chan`, `-sama`) and Western given-name-first order are kept; private thoughts appear in
  parentheses; official English series names are used (Cress Albane, Klarth, Max, Meredy).
- The Craymel Lab move counter uses `mv` (fixed 12 px cell). Drama Editor buttons use concise whole words to fit fixed
  button widths. PlayStation memory-card titles use full-width Shift-JIS (`My Drama`, `Tales of Fandom File`, `New`).
- The original i-mode mobile service is discontinued; online menus and error messages are translated, though live server
  responses are unavailable without a server.
- About 30 gallery sketch notes were transcribed from low-resolution handwritten scans, and a few staff-name readings in
  the credits are best-effort romanizations.

## Credits & disclaimer

- Fonts: Custom 6 px paired Latin font (MIT), Google Fonts (Titan One, Lilita One, Bangers, Patrick Hand, Tiny5 — SIL
  OFL 1.1), Liberation Fonts (Liberation Sans Bold, Liberation Sans Narrow Bold).
- Prior format reference: `lifebottle/Tales-of-Fandom-Vol.1` (public domain). Script is a fresh translation.
- Built with extensive AI assistance (Claude by Anthropic, Codex by OpenAI, Gemini by Google).
- Unofficial fan translation. *Tales of Fandom Vol. 1* is (c) Namco. Do not distribute pre-patched ROMs or disc images.
