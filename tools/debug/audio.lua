-- Logs every start of streamed audio: AUDIO <frame> <voice|music> <sector inside its file>. Needs --debugger.
-- The offsets must be the same on both discs, wherever the build put the files (docs/re/engine.md).
local ffi = require("ffi")
local mem = PCSX.getMemPtr()
local function u32(a) return ffi.cast("uint32_t*", mem + (a % 0x200000))[0] end
local PLAY = 0x80086854   -- (disc sector, ..)
local VOICE, MUSIC = 0x80109B8C, 0x80109B90  -- first sectors, looked up by file name at boot

L.on_exec(PLAY, function()
  local at, voice, music = tonumber(PCSX.getRegisters().GPR.n.a0), u32(VOICE), u32(MUSIC)
  local first = at >= music and (music > voice or at < voice) and music or voice
  L.log(string.format("AUDIO %d %s %d", L.frame, first == voice and "voice" or "music", at - first))
end)
