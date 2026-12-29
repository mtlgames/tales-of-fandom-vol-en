-- Text log: every row of glyphs the game draws, and every script line by its place in the script. Needs --debugger.
-- With warp.lua and PLAY=1 it also plays a script warp to its end (tools/story_tour.py):
--   ROW <frame> <caller> <hex>        a row of two-byte cells drawn side by side by one caller
--   LINE <frame> <script> <offset>    a script string (hex offset in the script's string area) went to its box
--   CHOICE <frame> <offset> <rows> <picked>   a menu, by its first row: each visit takes the next option, from PICK on
--   END <frame> <why>                 queued: the script handed over to its successor; idle: nothing new for IDLE frames
-- LINES = {[offset] = {"shot name", "box"}, ..}: the script's strings. Each is shot once, when its box is whole.

local ffi = require("ffi")
local mem = PCSX.getMemPtr()
local function u32(a) return ffi.cast("uint32_t*", mem + (a % 0x200000))[0] end
local function i16(a) return ffi.cast("int16_t*", mem + (a % 0x200000))[0] end

local GLYPH = 0x80064620      -- (code, work buffer, rect, colour)
local DRAW_LINE = 0x80049E84  -- (string, buffer, ..)
local FROM_SCRIPT = 0x80055974
local VM_PTR, SCRIPT_ID = 0x80107FF8, 0x80107FFC
local IDLE = IDLE or 1500

local row, from, x, y, began = {}, nil, nil, nil, 0
local function flush()
  if #row > 0 then L.log(string.format("ROW %d %08x %s", began, from, table.concat(row))) end
  row = {}
end

L.on_exec(GLYPH, function()
  local g = PCSX.getRegisters().GPR.n
  local rect, ra = g.a2, tonumber(g.ra)
  local rx, ry = i16(rect), i16(rect + 2)
  if ra ~= from or ry ~= y or rx ~= x + 3 then
    flush()
    from, began = ra, L.frame
  end
  x, y = rx, ry
  row[#row + 1] = string.format("%04x", tonumber(g.a0) % 0x10000)
end)

local WAIT = { dialogue = 20, location = 110, choice = 60, caption = 700 }
local own = PLAY and tonumber((SCENE or ""):match("^s(%d+)"))
local playing, ending, last = false, nil, 0
local due, waiting = nil, {}         -- the lines on screen without a shot yet, and when to take it
local menu, rows, visits = nil, 0, {}  -- the choice on screen: its first row, how many
local seen, jumped, shown = {}, 0, 0
local caption = nil                  -- a caption types itself out and fades: shot every 60 frames as <name>~<frame>

local function w32(a, v) ffi.cast("uint32_t*", mem + (a % 0x200000))[0] = v end

local function shoot()
  for _, name in ipairs(waiting) do L.shot(name) end
  due, waiting = nil, {}
end

L.on_exec(DRAW_LINE, function()
  local g = PCSX.getRegisters().GPR.n
  if tonumber(g.ra) ~= FROM_SCRIPT then return end
  flush()
  local head = u32(u32(VM_PTR) + 0xC)
  local script, offset = u32(SCRIPT_ID), tonumber(g.a0) - head - u32(head + 0x14)
  L.log(string.format("LINE %d %d %x", L.frame, script, offset))
  local known = own and (script == own or playing) and LINES[offset]
  if not known then  -- a blank line, or the next script
    if due then shoot() end
    return
  end
  local name, box = known[1], known[2]
  if box ~= "choice" then
    if due then shoot() end  -- the next line came before the last one's shot: its box is still up
    menu, rows = nil, 0
  elseif menu then
    rows = rows + 1
  else
    if due then shoot() end
    menu, rows = offset, 1
  end
  playing, shown = true, L.frame
  caption = box == "caption" and name or nil
  if not seen[offset] then
    seen[offset], last = true, L.frame
    if not caption then waiting[#waiting + 1] = name end
  end
  due = L.frame + (WAIT[box] or 20)
end)

L.on_frame(function(n)
  if n % 30 == 0 then flush() end
  if not own then return end
  if u32(SCRIPT_ID) ~= own and playing then ending = ending or n end
  if due and (n >= due or ending) then
    shoot()
    if menu and not ending then
      local pick = ((visits[menu] or 0) + (PICK or 0)) % rows
      visits[menu] = (visits[menu] or 0) + 1
      L.log(string.format("CHOICE %d %x %d %d", n, menu, rows, pick))
      for _ = 1, pick do
        L.press("down", 6)
        L.press("-", 18)
      end
      menu, rows = nil, 0
    end
  end
  if caption and n % 60 == 0 then L.shot(string.format("%s~%05d", caption, n)) end
  -- NEED = {{offset, instruction that opens its box, instruction that draws it}, ..}: lines no branch led to. Once the
  -- script shows text, and whenever it has stopped showing any, move its instruction pointer to the next; three tries
  -- each, the last two straight at the line.
  if NEED and playing and not due and n >= jumped + 240 and (n >= shown + 240 or n >= last + 600 and n >= jumped + 600) then
    while NEED[1] and (seen[NEED[1][1]] or NEED[1].tries == 3) do table.remove(NEED, 1) end
    if not NEED[1] then
      L.log("END " .. n .. " nothing left")
      playing = false
      L.stop()
      return
    end
    local vm = u32(VM_PTR)
    NEED[1].tries = (NEED[1].tries or 0) + 1
    w32(vm + 0x25C, NEED[1].tries == 1 and NEED[1][2] or NEED[1][3])
    w32(vm + 0x14, 0xFFFFFFFF)
    w32(vm + 0x218, 0xFFFFFFFF)
    jumped = n
    L.log(string.format("JUMP %d %x", n, NEED[1][1]))
  end
  if not playing then
    if n > 2600 then
      L.log("END " .. n .. " never")
      L.stop()
    end
    return
  end
  if ending and n > ending + 40 or n > last + IDLE then
    L.log("END " .. n .. (ending and " queued" or " idle"))
    playing = false
    L.stop()
  elseif not due and L.route_done() then
    L.press("circle", 6)
    L.press("-", 18)
  end
end)
