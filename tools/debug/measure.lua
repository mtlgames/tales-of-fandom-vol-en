-- Raw text surfaces before the game's sprite composer. No VRAM writes.
if BOOKMARK then
  L.on_exec(0x80058434, function()
    local g = PCSX.getRegisters().GPR.n
    -- Seed five chapters in the display loop, keeping five empty rows.
    if g.s4 >= 5 and g.s4 <= 9 then g.v0 = 10 - g.s4 end
  end)
end
if STYLE then
  L.on_exec(0x8005feb4, function()
    local g = PCSX.getRegisters().GPR.n
    if g.v0 < 0x226 or g.v0 > 0x228 then return end
    -- Switch a 21-cell line to the 20-cell Shout style.
    g.v0 = 0x228
    local mem = PCSX.getMemPtr()
    local p = g.s1 % 0x200000 + 9
    for i=0,40,2 do mem[p+i], mem[p+i+1] = 0x82,0x60 end
    mem[p+42] = 0
    L.log("STYLE triggered")
  end)
end
L.on_frame(function(n)
  if n == VRAM_FRAME then L.dump_ppu("text") end
  if DEFAULTS and n == 3800 then
    L.log(string.format("OPTIONS %02x", PCSX.getMemPtr()[0x135df0]))
  end
end)
