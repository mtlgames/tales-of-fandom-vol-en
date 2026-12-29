-- Craymel Lab's online screens past the login, which need a live server: from frame ONLINE_FROM on, one after the other,
-- the screen's step (player block + 4, tables at 0x800FEA28 and 0x8003D83C) is set to each of ONLINE and two shots are
-- taken (o<step>a.png early, o<step>b.png late). Steps: 0-2 login, 4 online menu, 5 choice of the mode, 6 record to enter.
-- The step's own frame counter (+ 6) starts from 0 each time. Add beside warp.lua on the login screen.
local ffi = require("ffi")
local mem = PCSX.getMemPtr()
local function u32(a) return ffi.cast("uint32_t*", mem + (a % 0x200000)) end

local STEP = 120
L.on_frame(function(n)
  local at = n - (ONLINE_FROM or 2000)
  local state = ONLINE[math.floor(at / STEP) + 1]
  if at < 0 or not state then return end
  if at % STEP == 0 then
    local player = (u32(0x8010A12C)[0] + 0x700) % 0x200000
    mem[player + 4], mem[player + 5] = state, 0
    mem[player + 6], mem[player + 7] = 0, 0
    u32(0x8010A0F8)[0], u32(0x8010A0F4)[0] = 0, 0
    L.log("ONLINE " .. state .. " frame " .. n)
  elseif at % STEP == 40 then
    L.shot("o" .. state .. "a")
  elseif at % STEP == STEP - 10 then
    L.shot("o" .. state .. "b")
  end
end)
