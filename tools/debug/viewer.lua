-- String viewer (run through tools/debug/viewer.py): each dialogue line the host script draws is replaced by the
-- next string of STRINGS ({ {"id", "hex bytes"}, .. }), shot once it is on screen. Needs warp.lua and --debugger.

local ffi = require("ffi")
local mem = PCSX.getMemPtr()
local function u32(a) return ffi.cast("uint32_t*", mem + (a % 0x200000))[0] end

local DRAW_LINE = 0x80049E84  -- (string, buffer, ..): draws one string of a text box
local FROM_DIALOGUE = 0x80055974
local VM_PTR = 0x80107FF8

local nxt, shot_at, shot_name, skip = 1, nil, nil, 2

L.on_exec(DRAW_LINE, function()
  local g = PCSX.getRegisters().GPR.n
  if g.ra ~= FROM_DIALOGUE or nxt > #STRINGS or shot_at then return end
  if skip > 0 then skip = skip - 1 return end  -- the host's place-name card, narrower than a dialogue box
  local head = u32(u32(VM_PTR) + 0xC)
  local buf = head + u32(head + 0x14)  -- start of the host's string area, at least 1,300 bytes
  local id, hex = STRINGS[nxt][1], STRINGS[nxt][2]
  local i = 0
  for byte in hex:gmatch("%x%x") do
    mem[buf % 0x200000 + i] = tonumber(byte, 16)
    i = i + 1
  end
  mem[buf % 0x200000 + i] = 0
  g.a0 = buf
  shot_name = id
  nxt = nxt + 1
  shot_at = true
end)

L.on_frame(function(n)
  if shot_at == true then
    shot_at = n + 20
  elseif shot_at and n >= shot_at then
    L.shot((shot_name:gsub("[^%w]", "_")))
    L.log("SHOWN " .. shot_name .. " frame " .. n)
    shot_at = nil
    if nxt > #STRINGS then L.stop() end
  end
end)
