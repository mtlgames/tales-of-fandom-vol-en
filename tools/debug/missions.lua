-- Craymel Lab: show every mission sentence. Add beside warp.lua in a lab stage; from frame MISSION_FROM it forces
-- each mission type in turn (with sample numbers, haste and dark on the last two) and shoots m<type>.png.
local ffi = require("ffi")
local mem = PCSX.getMemPtr()
local function u32(a) return ffi.cast("uint32_t*", mem + (a % 0x200000))[0] end

local FROM = tonumber(MISSION_FROM) or 6850
local TYPES = { 0, 1, 2, 3, 4, 5, 6, 8, 9, 10 }  -- 10 repeats type 1 with haste and dark
local STEP = 40
-- MISSION_RESULT = 1 (cleared) or 255 (failed): from FROM on only the result is set (lab block + 0xA9, as 0x8007842C and
-- 0x80078464 do), for its banner.

L.on_frame(function(n)
  local i = math.floor((n - FROM) / STEP) + 1
  if MISSION_RESULT then
    if n == FROM then mem[(u32(0x8010A12C) + 0x7A9) % 0x200000] = MISSION_RESULT end
    return
  end
  if n < FROM or i > #TYPES then return end
  local player = u32(0x8010A14C) % 0x200000
  local lab = (u32(0x8010A12C) + 0x700) % 0x200000
  local kind = TYPES[i] == 10 and 1 or TYPES[i]
  mem[player + 0x128] = kind
  mem[player + 0x0F] = 12
  mem[player + 0x12A] = 3
  mem[player + 0x12B] = 5
  mem[player + 0x12E] = 10
  if kind == 0 or kind == 2 then mem[player + 0x12C] = 0x20 end  -- the colour is the high digit (0x8007B430)
  if TYPES[i] == 10 then mem[lab + 0x94], mem[lab + 0x95] = 1, 1 end
  if (n - FROM) % STEP == STEP - 10 then L.shot("m" .. TYPES[i]) end
end)
