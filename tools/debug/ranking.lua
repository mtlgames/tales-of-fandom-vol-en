-- The online ranking panel without a server: fill it as the game's "set entry" routine (0x8008C6D8) does, one case
-- every STEP frames, and shoot r<n>.png. Add beside warp.lua on SCENE='dora_web_list', with emu.py --debugger.
-- --var CASES="{ {layout, status, rank, score, age, genre, series, 'title hex', 'author hex'}, .. }"
-- status 1: under review, 2: popular, else classic. tools/ranking_tour.py writes the cases.

local ffi = require("ffi")
local mem = PCSX.getMemPtr()
local function u32(a) return ffi.cast("uint32_t*", mem + (a % 0x200000))[0] end
local function w8(a, v) mem[a % 0x200000] = v % 256 end
local function w16(a, v) w8(a, v); w8(a + 1, math.floor(v / 256)) end
local function string_at(a, hex, room)
  local i = 0
  for byte in hex:gmatch("%x%x") do w8(a + i, tonumber(byte, 16)); i = i + 1 end
  assert(i <= room, "string longer than the game's field")
  w8(a + i, 0)
end

local FROM, STEP = tonumber(RANKING_FROM) or 2000, 60
local Y = { 0x40, 0x4A, 0x54, 0x40 }  -- the panel's top for each layout, as the game opens it
local frame, filled, ctx = 0, 0, nil

-- global: a collected breakpoint stops firing
RANKING_BREAKPOINT = PCSX.addBreakpoint(0x8008CB60, "Exec", 4, "ranking", function()
  ctx = u32(PCSX.getRegisters().GPR.n.gp + 0x1C6C)
  local n = math.floor((frame - FROM) / STEP) + 1
  if frame < FROM or n > #CASES or n == filled then return end
  filled = n
  local c = CASES[n]
  string_at(ctx + 0x0C, c[8], 32)
  string_at(ctx + 0x34, c[9], 16)
  w8(ctx + 0x22C, c[1])
  w8(ctx + 0x6E, c[2])
  w16(ctx + 0x230, c[3])
  w16(ctx + 0x232, c[4])
  w8(ctx + 0x22D, c[5])
  w8(ctx + 0x22E, c[6])
  w8(ctx + 0x22F, c[7])
  w16(ctx + 0x220, 0x20)
  w16(ctx + 0x222, Y[c[1]])
  w16(ctx + 0x224, 0x100)
  w16(ctx + 0x226, c[1] == 1 and 0x54 or c[1] == 3 and 0x2C or 0x40)
  w8(ctx + 0x4C, bit.bor(u32(ctx + 0x4C), 6))  -- upload the rows, show the panel
  L.log(string.format("RANKING %d ctx %08x pak %08x shown %x", n, ctx, u32(ctx + 0x58), u32(ctx + 0x68)))
end)

L.on_frame(function(n)
  frame = n
  local i = math.floor((n - FROM) / STEP) + 1
  if n >= FROM and i <= #CASES and (n - FROM) % STEP == STEP - 10 then L.shot("r" .. i) end
end)
