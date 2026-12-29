-- A second player for Craymel Lab's versus mode: the emulator leaves port 2 empty, so this fills the game's own buffer for
-- it just before the game reads it (0x800A63CC). Player 2 presses circle for 8 of every PAD2 frames from frame PAD2_FROM on.
-- Needs --debugger.
local mem = PCSX.getMemPtr()
local BUFFER = 0x138688
local frame = 0
L.on_frame(function(n) frame = n end)
PAD2_BREAKPOINT = PCSX.addBreakpoint(0x800A63CC, "Exec", 4, "pad2", function()
  local pressed = frame >= (PAD2_FROM or 0) and frame % (PAD2 or 40) < 8
  mem[BUFFER], mem[BUFFER + 1], mem[BUFFER + 2], mem[BUFFER + 3] = 0, 0x41, 0xFF, pressed and 0xDF or 0xFF
end)
