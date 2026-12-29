# Tales of Fandom Vol. 1 English Translation

Unofficial English fan translation of **Tales of Fandom Vol. 1** (PlayStation, Namco, 2002), supporting both the
**Cless Version** (`SLPS-03375`) and **Mint Version** (`SLPS-03376`). This repository contains only the translation
source text, redrawn graphics metadata, and build tools — no game data or pre-patched disc images are included.

## Translation status

| Area | Status | Notes |
|---|---|---|
| Dialogue & story scripts | Translated | All 6,174 story lines across Face Venture (*Jeweled Memories*, *Lilith Does Her Best!*, *Craymel Detective!*), *Skit All Stars*, *Craymel Lab* scenario talks, and fan contest skits. |
| Menus, prompts & UI | Translated | Main menus, options, memory card prompts, Face Drama editor, i-mode/online UI, and Craymel Lab menus and mission text. |
| Graphics text | Redrawn in English | Title credit, opening banners, mode logos, story titles, chapter cards, button prompts, sound effects, Craymel Lab panels/results, and gallery sketch notes (artist signatures, dates, and in-universe invented scripts are preserved). |
| Name entry | Translated | Hiragana/katakana pages replaced with lowercase and uppercase Latin keyboards; outputs full-width Latin. Memory-card titles use full-width Latin (`My Drama`, `Tales of Fandom File`, `New`). |
| Credits | Translated | Staff roles and names in English. |
| Voices & subtitles | Original Japanese audio, English subtitles | Subtitles are turned on by default in the English build (can still be toggled in Options). |

## Supported dumps (Redump)

Both versions are single-track MODE2/2352 PlayStation disc images (696,530,688 bytes each). Put clean dumps in `rom/`
to build from source, or apply the matching `.xdelta` patch from a release archive to your `.bin`:

| Version | File name | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|---|
| Cless Version (`SLPS-03375`) | `Tales of Fandom Vol. 1 - Cless Version (Japan).bin` | 696,530,688 | `A785DE55` | `bc94670a38507e8b1e0b9b0a0d2582ed` | `675a977fd5a64ef4f148313537dedc77e7e3cb88` |
| Mint Version (`SLPS-03376`) | `Tales of Fandom Vol. 1 - Mint Version (Japan).bin` | 696,530,688 | `02103F15` | `ec524ebdb2e2150f40ed69a3079f6fde` | `6a0a0fbb275e067b4be5aa1d101c5c7871801255` |

The two versions carry byte-identical executables and game data; only `SYSTEM.CNF`, the executable filename, and the
disc creation timestamp differ.

## How to patch and play

1. Apply the matching `.xdelta` patch to your clean `.bin` image using [xdelta3](https://github.com/jmacd/xdelta) or
   Delta Patcher:
   ```
   xdelta3 -d -B 696530688 -s "Tales of Fandom Vol. 1 - Cless Version (Japan).bin" Tales_of_Fandom_Vol1_EN_v1.0_Disc1.xdelta tof1_cless_en.bin
   xdelta3 -d -B 696530688 -s "Tales of Fandom Vol. 1 - Mint Version (Japan).bin" Tales_of_Fandom_Vol1_EN_v1.0_Disc2.xdelta tof1_mint_en.bin
   ```
   (Use `-B 696530688` with command-line `xdelta3` so it can match sectors across the full disc.)
2. Create a `.cue` sheet next to the patched `.bin`:
   ```
   FILE "tof1_cless_en.bin" BINARY
     TRACK 01 MODE2/2352
       INDEX 01 00:00:00
   ```
   (Replace the filename with `tof1_mint_en.bin` for the Mint Version.)
3. **Cold boot:** always start from a fresh boot rather than loading a savestate from the Japanese disc (savestates
   retain old code and VRAM). In-game memory card saves (`BISLPS-03375...`) are compatible across builds.
4. **Controls:** Circle confirms, Cross cancels, Start pauses/skips the opening. When typing a name in Face Drama, Circle
   types each letter; Triangle (Done), then Circle, puts the word in the title box.

Tested in **PCSX-Redux** (QA fork qa-3) with the Japanese `SCPH-5500` BIOS.

## Known issues & translation notes

- **Style choices:** Honorifics (`-san`, `-chan`, `-sama`) and Western given-name-first order are kept; private thoughts
  enclosed in `『』` appear in parentheses; official English series names are used (e.g., Cress Albane, Klarth, Max,
  Meredy), while disc filenames keep the printed "Cless Version" title.
- **Fixed-width fields:** The Craymel Lab move counter uses `mv` (fixed 12 px cell next to the counter). Drama Editor
  buttons use concise whole words (`Type`, `Name`, `Area`, `Game`, `Next`, `Out`/`In`, `Town/Day`, `TOE`/`TOP`/`TOD`)
  to keep clean margins inside fixed buttons. PlayStation memory-card headers use full-width Shift-JIS (`My Drama`,
  `Tales of Fandom File`, `New`).
- **Online / i-mode features:** The original mobile network service is no longer active; online menus and error
  messages are translated, though live server responses cannot be reached without a server.
- **Handwritten notes & credits:** About 30 gallery sketch notes were transcribed from low-resolution handwritten scans
  (marked `UNSURE` in `gfx/gallery*.tsv`), and a few staff-name readings in the credits are best-effort romanizations.

## Repository layout

| Path | What it is |
|---|---|
| `script/` | Extracted and translated text (JSON). |
| `gfx/` | Graphics redraw tables and styles. |
| `glossary.md` | Binding names, terms, and style rules. |
| `tools/` | Python build, check, QA, and release chain. |
| `tests/` | pytest suite (disc-dependent tests skip when the dumps are absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress; phase checks. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |

## Credits & acknowledgements

- **Fonts:** Custom 6 px paired Latin bitmap font (`tools/latin.py`, MIT), Google Fonts (`Titan One`, `Lilita One`,
  `Bangers`, `Patrick Hand`, `Tiny5` under SIL OFL 1.1), and Liberation Fonts (`Liberation Sans Bold`, `Liberation Sans
  Narrow Bold`). See [docs/fonts.md](docs/fonts.md) for full sources and licences.
- **Prior reference:** [lifebottle/Tales-of-Fandom-Vol.1](https://github.com/lifebottle/Tales-of-Fandom-Vol.1) (public
  domain) — consulted for `TOF.BIN` archive and script format notes; the English script here is a fresh translation.
- **AI assistance:** This translation and its tooling were built with extensive AI assistance (Claude by Anthropic,
  Codex by OpenAI, and Gemini by Google). Corrections and bug reports are very welcome.

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text is Namco's and is included in the repository only so the
translation can be checked against it. *Tales of Fandom Vol. 1* is (c) Namco; this project is unofficial and not
affiliated with Bandai Namco. Do not share pre-patched ROMs or disc images.
