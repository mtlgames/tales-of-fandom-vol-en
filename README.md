# Tales of Fandom Vol. 1 English translation

Unofficial English fan translation of **Tales of Fandom Vol. 1** (PlayStation, Namco, 2002), both the Cless Version and
the Mint Version: the source text and tools that build the patch.

**Work in progress: there is no patch to download yet.** This repository holds no game data you can play; you need your
own dump of the Japanese game.

## What's here

| Path | What it is |
|---|---|
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain. |
| `tests/` | pytest suite (disc-dependent tests skip when the disc is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types for Codex and opencode; Claude Code gets them from the plugin. |

## Supported dumps

Put both in `rom/` under these names (696,530,688 bytes each):

| File | SHA-1 |
|---|---|
| `Tales of Fandom Vol. 1 - Cless Version (Japan).bin` | `675a977fd5a64ef4f148313537dedc77e7e3cb88` |
| `Tales of Fandom Vol. 1 - Mint Version (Japan).bin` | `6a0a0fbb275e067b4be5aa1d101c5c7871801255` |

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text is Namco's and is included only so the translation can be
checked against it. Tales of Fandom Vol. 1 is (c) Namco; this project is not affiliated with them. Do not share patched
discs.

The translation is made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
