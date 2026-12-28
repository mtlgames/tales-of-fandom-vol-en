# Disc layout

Both discs are one MODE2/2352 track, unpacked with `dumpsxiso` into `work/{cless,mint}/tree` (layout in `layout.xml`).

| File | Bytes | Notes |
|---|---|---|
| `SYSTEM.CNF` | 68 | `BOOT = cdrom:\SLPS_033.75;1` (Cless) or `.76` (Mint); `STACK = 801FFF00`. **verified** |
| `SLPS_033.75` / `SLPS_033.76` | 1,026,048 | EXE. Byte-identical on both discs. **verified** (`tests/test_repo.py`) |
| `FILE.DAT` | 27,648,000 | All zeros (13,500 sectors). **verified** |
| `TOF.BIN` | 130,697,216 | The data archive, see archive.md. **verified** |
| `TALESBGM.BIN` | 8,278,784 | XA audio. **guess** (name): music. |
| `TALESXA.BIN` | 501,324,288 | XA audio, voices. |

- The raw disc has no STR video sectors: no movies to subtitle. XA audio is in 30 (file, channel, coding) streams.
  **verified** (sector subheader scan)
- The raw discs differ in three sectors only: the volume creation date (16), the EXE's directory record (22) and
  `SYSTEM.CNF` (23). **verified**
- The game does not tell the versions apart: the EXE and data are identical and neither names `SYSTEM.CNF` or
  `SLPS_033.76`; memory card files are `BISLPS-03375...` on both. The versions differ only as products. **verified**
  (string search; the dates and file name are all that differ). So one script, one QA pass, and a smoke test for Mint.

## Boot (original, no memory card save)

**verified** in PCSX-Redux qa-3 with SCPH-5500: memory card check, two notice boxes (Circle), Namco logo, opening
pictures with drawn Japanese text (オールスター夢の競演!!, the logo カオベンチャー, a logo scrolling in that ends in
ルーメルラボ, probably more), then the title screen. `tools/routes/boot.txt` ends on the title.
