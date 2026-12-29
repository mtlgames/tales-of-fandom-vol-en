-- Craymel Lab with full high-score tables, the largest numbers an entry can hold (score 67108863, chain 63, drain 127), next
-- to the redrawn labels. Add beside warp.lua.
-- Four tables (1, 3, 10 minutes, 10 minutes turbo) of ten entries at *(0x80138C70 + 4 * mode). An entry starts with FFFF and
-- a key; the rest is XORed with key ^ FFFF (0x800AB9CC), so a key of FFFF leaves it plain: +4 score (26 bits),
-- +8 chain << 10, +A drain << 9.
local ffi = require("ffi")
local mem = PCSX.getMemPtr()
local function u32(a) return ffi.cast("uint32_t*", mem + (a % 0x200000)) end
local SIZE = { 0x40, 0x80, 0x100, 0x100 }

L.on_frame(function(n)
  if n < 1300 or n % 50 ~= 0 then return end
  for mode, size in ipairs(SIZE) do
    local list = u32(0x80138C70 + 4 * (mode - 1))[0]
    if list < 0x80010000 or list >= 0x80200000 then return end  -- the Lab has not set them up yet
    for i = 0, 9 do
      local entry = u32(list + i * size)
      entry[0], entry[1] = 0xFFFFFFFF, 0x03FFFFFF
      entry[2] = bit.lshift(63, 10) + bit.lshift(127, 25)
    end
  end
end)
