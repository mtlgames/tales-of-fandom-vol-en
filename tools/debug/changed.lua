-- Flip the subtitles option once, at frame 1450, so the game sees changed settings: it only offers to save then (on
-- both discs). Add beside warp.lua with --var NOSUB=1.
local mem = PCSX.getMemPtr()
L.on_frame(function(n)
  if n == 1450 then mem[0x135DF0] = bit.bxor(mem[0x135DF0], 0x10) end
end)
