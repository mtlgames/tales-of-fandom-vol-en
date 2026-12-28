# Disc layout

Both discs are one MODE2/2352 track, unpacked with `dumpsxiso` into `work/{cless,mint}/tree` (layout in `layout.xml`).

| File | Bytes | Notes |
|---|---|---|
| `SYSTEM.CNF` | 68 | `BOOT = cdrom:\SLPS_033.75;1` (Cless) or `.76` (Mint); `STACK = 801FFF00`. **verified** |
| `SLPS_033.75` / `SLPS_033.76` | 1,026,048 | EXE. Byte-identical on both discs. **verified** (`tests/test_repo.py`) |
| `FILE.DAT` | 27,648,000 | Identical on both discs. Contents unknown yet. |
| `TOF.BIN` | 130,697,216 | Identical on both discs. Contents unknown yet. |
| `TALESBGM.BIN` | 8,278,784 | Identical on both discs. **guess** (name): music. |
| `TALESXA.BIN` | 501,324,288 | Identical on both discs. **guess** (name, size): XA voice audio. |

- `diff -rq` of the two trees lists only `SYSTEM.CNF` and the EXE's name, so one script serves both builds. **verified**
- How the game tells which version it is running is open: the code is the same, so it must look at something on the
  disc (the EXE's file name or `SYSTEM.CNF`). Find it in phase 1; what the version changes decides how much QA the
  Mint build needs.

## Boot (original, no memory card save)

**verified** in PCSX-Redux qa-3 with SCPH-5500: memory card check, two notice boxes (Circle), Namco logo, opening
pictures with drawn Japanese text (オールスター夢の競演!!, the logo カオベンチャー, a logo scrolling in that ends in
ルーメルラボ, probably more), then the title screen. `tools/routes/boot.txt` ends on the title.
