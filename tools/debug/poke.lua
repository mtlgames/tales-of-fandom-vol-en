-- RAM words written at given frames, for screens that hang on saved progress. Add beside warp.lua.
--   --var POKES="{{2100,0x80109E68,1}}"    {frame, address, value}
--   {.., "flip"} toggles the bits of value instead
-- Known: 0x80109E68 = 1 pause menu with Scene Jump; 0x80109E70 = 2 the short one; 0x80135DF0 flip 0x10 the subtitles
-- option (the game only offers to save once a setting changed).
local ffi = require("ffi")
L.on_frame(function(n)
  for _, p in ipairs(POKES or {}) do
    if p[1] == n then
      local word = ffi.cast("uint32_t*", PCSX.getMemPtr() + p[2] % 0x200000)
      word[0] = p[4] and bit.bxor(tonumber(word[0]), p[3]) or p[3]
      L.log(string.format("POKE %d %08x = %x", n, p[2], tonumber(word[0])))
    end
  end
end)
