# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| tools/latin.py FACE | Original artwork in this repository, phase 5 | MIT | Yes | Paired 6 px Latin letters for the PS1 text renderer | Five ink columns, one clear column, 11 scanlines with descenders |

The assembler reads the 1,045-byte file generated from FACE at build time. No OS font or external bitmap is needed.
