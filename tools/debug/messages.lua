-- Menu messages and menu lists by number (TOF.BIN 0020/0/<n> and 0020/1/<n>) in the game's own panel: fills the rows and
-- the window as its "set message" routine (0x8008B9CC, window style 1 and the list style at 0x8008C2F8) does, one every
-- STEP frames, and shoots msg<n>.png and menu<n>.png. Add beside warp.lua on a scene whose screen has the panel up, with
-- emu.py --debugger.
--   --var MESSAGES="{7,13,25}" --var MENUS="{0,4,612}" --var MESSAGE_FROM=2000     612: list 12 from its row 6 on

local ffi = require("ffi")
local mem = PCSX.getMemPtr()
local function u32(a) return ffi.cast("uint32_t*", mem + (a % 0x200000))[0] end
local function w32(a, v) ffi.cast("uint32_t*", mem + (a % 0x200000))[0] = v end
local function w16(a, v) ffi.cast("uint16_t*", mem + (a % 0x200000))[0] = v end
local function w8(a, v) mem[a % 0x200000] = v end
local function item(pak, i) return pak + u32(pak + 4 + 4 * i) end

local FROM, STEP = tonumber(MESSAGE_FROM) or 2000, 40
local frame, filled = 0, 0
local shows = {}
for _, n in ipairs(MESSAGES or {}) do shows[#shows + 1] = { "msg", n } end
for _, n in ipairs(MENUS or {}) do shows[#shows + 1] = { "menu", n % 100, math.floor(n / 100) } end

local function rows_of(pak, n, at, limit, first)  -- the row pointers of one leaf list, at most `limit`; returns their number
  local list = item(pak, n)
  first = first or 0
  local count = math.min(u32(list) - first, limit)
  for i = 0, count - 1 do w32(at + 4 * i, item(list, first + i)) end
  return count
end

local function height(rows) return (rows - 1) * 8 + rows * 12 + 12 end

L.on_exec(0x8008CB60, function()
  local n = math.floor((frame - FROM) / STEP) + 1
  if frame < FROM or n > #shows then return end
  local ctx = u32(PCSX.getRegisters().GPR.n.gp + 0x1C6C)
  local kind, number = shows[n][1], shows[n][2]
  local count
  if kind == "msg" then  -- every frame: the screen's own code puts its message back
    count = rows_of(u32(ctx + 0x54), number, ctx + 0x234, 7)
    w8(ctx + 0x274, number)
    w8(ctx + 0x276, count)
    w8(ctx + 0x215, 0xFF)
    w8(ctx + 0x214, 0)
    local y = 0x70 - 10 * count
    w16(ctx + 0x430, 0x20); w16(ctx + 0x432, y); w16(ctx + 0x434, 0x100); w16(ctx + 0x436, height(count))
    w16(ctx + 0x448, 0x26); w16(ctx + 0x44A, y + 6)
  else
    count = rows_of(u32(ctx + 0x58), number, ctx + 0x84, 6, shows[n][3])  -- longer lists scroll in windows of 6 rows
    w8(ctx + 0x274, 13)
    w8(ctx + 0x276, rows_of(u32(ctx + 0x54), 13, ctx + 0x234, 1))
    w8(ctx + 0x215, number)
    w8(ctx + 0x214, count)
    w8(ctx + 0x2E0, 0); w8(ctx + 0x2E1, count); w8(ctx + 0x2E2, 0)
    w16(ctx + 0x430, 0x20); w16(ctx + 0x432, 0x20); w16(ctx + 0x434, 0x100); w16(ctx + 0x436, 0x18)
    w16(ctx + 0x448, 0x26); w16(ctx + 0x44A, 0x26)
    w16(ctx + 0x218, 0x32); w16(ctx + 0x21A, 0x40); w16(ctx + 0x21C, 0xDC); w16(ctx + 0x21E, height(count))
  end
  if filled ~= n then
    filled = n
    w8(ctx + 0x4C, bit.bor(mem[(ctx + 0x4C) % 0x200000], 4))  -- upload the rows
    L.log(string.format("%s %d rows %d", kind, number, count))
  end
end)

L.on_frame(function(n)
  frame = n
  local i = math.floor((n - FROM) / STEP) + 1
  if n >= FROM and i <= #shows and (n - FROM) % STEP == STEP - 8 then
    L.shot(string.format("%s%04d", shows[i][1], shows[i][2] + 100 * (shows[i][3] or 0)))
  end
end)
