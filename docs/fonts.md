# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| tools/latin.py FACE | Original artwork in this repository, phase 5 | MIT | Yes | Paired 6 px Latin letters for the PS1 text renderer | Five ink columns, one clear column, 11 scanlines with descenders |
| fonts/TitanOne-Regular.ttf | github.com/google/fonts, ofl/titanone | SIL OFL 1.1 | Yes, drawn into images | Mode logos, menu labels, banners | None |
| fonts/LilitaOne-Regular.ttf | github.com/google/fonts, ofl/lilitaone | SIL OFL 1.1 | Yes, drawn into images | Story titles, Lab mode labels | None |
| fonts/Bangers-Regular.ttf | github.com/google/fonts, ofl/bangers | SIL OFL 1.1 | Yes, drawn into images | Craymel Lab logo, sound-effect lettering | None |
| fonts/PatrickHand-Regular.ttf | github.com/google/fonts, ofl/patrickhand | SIL OFL 1.1 | Yes, drawn into images | Handwritten notes in the gallery | None |
| fonts/Tiny5.ttf | github.com/google/fonts, ofl/tiny5 | SIL OFL 1.1 | Yes, drawn into images | Title-screen credit, name-entry key help | None |
| fonts/LiberationSans-Bold.ttf | Liberation Fonts 2.1.5 | SIL OFL 1.1 | Yes, drawn into images | Lab buttons, login labels | None |
| fonts/LiberationSansNarrow-Bold.ttf | Liberation Sans Narrow 1.07 | GPL 2 with font exception (fonts/LICENSE-LiberationNarrow.txt) | Yes: only rendered pixels go into the patch, the font file stays in the repository with its licence | Button prompts, name-entry keyboards, Lab panels, mission sentences | None |

The assembler reads the 1,045-byte file generated from FACE at build time. No OS font or external bitmap is needed.
