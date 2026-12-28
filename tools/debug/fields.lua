-- Exercise fields that otherwise need an online response or console system UI.
-- Borrow one dialogue draw per sample, keeping the game's cursor and font.
local ffi = require("ffi")
local mem = PCSX.getMemPtr()
local function word(p) return ffi.cast("uint32_t*",mem + p%0x200000)[0] end
local function half(p) return ffi.cast("uint16_t*",mem + p%0x200000) end
local at, due, next_id = 0, nil, nil
L.on_exec(0x80049e84, function()
  local g = PCSX.getRegisters().GPR.n
  if g.ra ~= 0x80055974 or due then return end
  at = at + 1
  local field = FIELDS[at - 2]
  if not field then return end
  local addr, desc = field[2], field[3]
  if type(addr) == "string" then
    local head = word(word(0x80107ff8)+12)
    local p = head + word(head+20)
    local i = 0
    for code in addr:gmatch("%x%x") do
      mem[p%0x200000+i] = tonumber(code,16)
      i = i+1
    end
    mem[p%0x200000+i] = 0
    addr = p
  end
  if desc then
    -- Same (pixel width + 3) >> 2 as 800aa0d8. Use the profile field's
    -- real one-row dimensions in the viewer, not the host's 240x24.
    half(g.gp+0x1eb4)[0] = math.floor((half(desc+4)[0]+3)/4)
    half(g.gp+0x1ec0)[0] = half(desc+6)[0]
  end
  g.a0 = addr
  next_id, due = field[1], 20
end)
L.on_frame(function()
  if not due then return end
  due = due-1
  if due == 0 then
    L.shot(next_id)
    L.log("FIELD " .. next_id)
    due = nil
    if at-2 == #FIELDS then L.stop() end
  end
end)
