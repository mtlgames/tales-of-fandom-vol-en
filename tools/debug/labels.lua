-- Log every glyph the game uploads to VRAM: caller, x, y and code. Add beside warp.lua with emu.py --debugger.
-- Menu labels sit in fixed texture slots, so two uploads at one x,y explain a label showing another's text.
local ffi = require("ffi")
local mem = PCSX.getMemPtr()

-- global: a collected breakpoint stops firing
LABEL_BREAKPOINT = PCSX.addBreakpoint(0x80064620, "Exec", 4, "glyph", function()
  local r = PCSX.getRegisters().GPR.n
  local rect = r.a2 % 0x200000
  L.log(string.format("GLYPH %08x x %d y %d %04x", r.ra, mem[rect] + 256 * mem[rect + 1],
    mem[rect + 2] + 256 * mem[rect + 3], r.a0 % 0x10000))
end)
