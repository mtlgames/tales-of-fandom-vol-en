-- Debug warp: from a cold boot, jump to a script, a menu screen or Craymel Lab. RE notes: docs/re/debug.md.
--   emu.py DISC --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='s10010'" --frames 1700
-- SCENE: s<script id> | m<mode>[.<mode>..] (selectMenu screens, entered in that order) | lab | task<hex address>
-- scene_states.py also passes SCENE_FLAG/SCENE_VAL; SCENE_OK needs that byte and this file's own check.
-- --var NOSUB=1 leaves subtitles as the game set them (the warp turns them on).

local ffi = require("ffi")
local mem = PCSX.getMemPtr()
local function u32(a) return ffi.cast("uint32_t*", mem + (a % 0x200000)) end
local function u8(a) return mem[a % 0x200000] end
local function w8(a, v) mem[a % 0x200000] = v end

local TASK = 0x8012A7A0          -- current task: function, then 5 state words
local SELECT_MENU = 0x800997D8   -- the normal title and menu task
local SCRIPT_RUN = 0x8004E574    -- ScriptTest's "run this script" task
local PUZZLE = 0x800AFABC        -- Craymel Lab
local SCRIPT_ID = 0x80107FFC
local SCRIPT_LIST = 0x80108000   -- 0: SCRIPT_ID is a script number
local MENU_PTR = 0x80109C00      -- -> selectMenu's struct: mode, step, saved mode, -, dirty
local CONFIG = 0x80135DF0        -- option bits; 0x10 = subtitles on
local GALLERY = 0x80135CE0 + 0x1C98  -- unlocked gallery pictures, one bit each

local function start_task(fn)
  for i = 1, 5 do u32(TASK + 4 * i)[0] = 0 end
  u32(TASK)[0] = fn
end

local function menu()
  local p = u32(MENU_PTR)[0]
  if u32(TASK)[0] == SELECT_MENU and p >= 0x80000000 and p < 0x80200000 then return p end
end

local function set_mode(p, m)
  w8(p, m)
  w8(p + 1, 0)
  w8(p + 4, bit.bor(u8(p + 4), 1))
end

-- Named scenes (tools/debug/scenes.tsv lists them, with the RAM flag that proves each one).
local PLAY = "lab+circle,200,circle,200,circle"  -- one-minute score attack
local EDITOR = "m3.18+circle,200,circle,200,circle,200,circle,200"
local NAMED = {
  memcard_notice = "m0", title = "m1", mode_menu = "m3", credits = "m3.6",
  options = "m3.4", options_subtitles = "m3.4+circle", options_lab = "m3.4+down,circle",
  options_screen = "m3.4+down,down,circle", memcard_menu = "m3.5", memcard_load = "m3.5+down,circle",
  memcard_save = "m3.5+down,down,circle",
  gallery = "m3.7", gallery_view = "m3.7+circle", gallery_view_next = "m3.7+circle,right,right",
  venture = "m3.10", venture_gem = "m3.10+circle", venture_gem_play = "m3.10+circle,circle",
  venture_lilith = "m3.10+down,circle", venture_detective = "m3.10+down,down,circle",
  venture_back = "m3.10+down,down,down,circle",
  dora = "m3.12", dora_play = "m3.12+circle", dora_edit = "m3.12+down,circle",
  dora_login = "m3.12+down,down,circle", dora_web_list = "m3.14+down,circle",
  dora_skits = "m3.15", dora_replay = "m3.17",
  dora_no_file = "m3.16", online = "m3.20", online_notice = "m3.20+circle",
  online_no_file = "m3.20+down,down,down,circle", online_search = "m3.21",
  editor_settings = "m3.18+circle", editor_genre = "m3.18+circle,200,circle",
  editor_keyboard = EDITOR .. ",down,circle", editor_background = EDITOR .. ",down,down,circle",
  lab = "lab", lab_players = "lab+circle", lab_scenario_players = "lab+down,circle",
  lab_versus = "lab+down,down,circle", lab_time = "lab+circle,200,circle",
  lab_scenario_talk = "lab+down,circle,200,circle", lab_play = PLAY, lab_pause = PLAY .. ",200,start",
  lab_gameover = PLAY, lab_ranking = PLAY,
}

-- After "+", comma-separated steps run once warped: a key (held 10 frames, then 60 idle) or a number of idle frames.
-- A named scene takes further steps too: "gallery+right,circle".
local name, more = (SCENE or ""):match("^([^+]*)%+?(.*)$")
local target = NAMED[name] and NAMED[name] .. (more ~= "" and (NAMED[name]:find("+", 1, true) and "," or "+") .. more or "")
local scene, steps = (target or SCENE or ""):match("^([^+]*)%+?(.*)$")
local script_id, start_pc = scene:match("^s(%d+)@?(%d*)$")
script_id, start_pc = tonumber(script_id), tonumber(start_pc)
local VM_PTR = 0x80107FF8        -- -> script VM object: +0xC script header, +0x25C instruction index
local task_addr = scene == "lab" and PUZZLE or tonumber(scene:match("^task(%x+)$") or "", 16)
local modes = {}
if scene:match("^m%d") then
  for m in scene:gmatch("%d+") do modes[#modes + 1] = tonumber(m) end
end
if scene ~= "" and not (script_id or task_addr or #modes > 0) then error("warp.lua: no scene " .. scene) end

local SETTLE = 300  -- frames a menu screen gets before the next jump
local seen, warped, step, due, last = nil, scene == "", 1, nil, nil

local loaded = false  -- the script asked for has been running

local function here()
  if steps ~= "" then return true end  -- the steps move on from the warp target; the RAM flag alone proves the scene
  if script_id then
    local running = u32(TASK)[0] == SCRIPT_RUN and u32(TASK + 4)[0] == 1
    -- the id word changes as soon as the script queues its successor, while its own picture is still up
    loaded = loaded or (running and u32(SCRIPT_ID)[0] == script_id)
    return running and loaded
  end
  if task_addr then return u32(TASK)[0] == task_addr end
  -- menu screens: several move on by themselves (mode 10 -> 11), so the RAM flag holds the mode they settle in
  if #modes > 0 then return menu() ~= nil end
  return true
end

L.on_frame(function(n)
  if menu() and (SCENE or ""):match("^gallery") then u32(GALLERY)[0] = 0xFFFFFFFF end  -- else only the first opens
  if not warped and menu() then
    seen = seen or n
    if script_id and n >= seen + 10 then
      u32(SCRIPT_ID)[0] = script_id
      u32(SCRIPT_LIST)[0] = 0
      start_task(SCRIPT_RUN)
      warped = true
    elseif not script_id and n >= (due or seen + SETTLE) then
      if task_addr then
        start_task(task_addr)
        warped = true
      else
        set_mode(menu(), modes[step])
        step = step + 1
        due = n + SETTLE
        warped = step > #modes
      end
    end
    if warped then
      L.log("WARP " .. scene .. " frame " .. n)
      -- This scene targets the unsaved-options prompt (mode 9). Turning on
      -- subtitles only changes a setting on the Japanese disc. Toggle once
      -- from either default so the prompt stays open on both builds.
      if SCENE == "venture_back" and not NOSUB then w8(CONFIG, bit.bxor(u8(CONFIG), 0x10)) end
      if steps ~= "" then L.press("-", SETTLE) end
      for k in steps:gmatch("[^,]+") do
        if tonumber(k) then
          L.press("-", tonumber(k))
        else
          L.press(k, 10)
          L.press("-", 60)
        end
      end
    end
  end
  -- "@n": once the script is running, move its instruction pointer and empty the VM's stacks
  if warped and start_pc and here() and n >= (PC_AFTER or 0) then
    local vm = u32(VM_PTR)[0]
    if vm >= 0x80000000 and vm < 0x80200000 and u32(vm + 0x25C)[0] > 0 then
      u32(vm + 0x25C)[0] = start_pc
      u32(vm + 0x14)[0] = 0xFFFFFFFF
      u32(vm + 0x218)[0] = 0xFFFFFFFF
      start_pc = nil
      L.log("PC set frame " .. n)
    end
  end
  -- A script warp runs before the game has set its option bytes: give it the defaults (0x2F) plus subtitles.
  if warped and not NOSUB and SCENE ~= "venture_back" then
    w8(CONFIG, bit.bor(u8(CONFIG) == 0 and 0x2F or u8(CONFIG), 0x10))
  end
  if warped and n % 100 == 0 then  -- what a new scene's RAM flag can be read from
    local p = menu()
    L.log(string.format("AT frame %d task %08x step %d mode %d", n, u32(TASK)[0], u32(TASK + 4)[0], p and u8(p) or -1))
  end
  if WATCH_ID and warped and script_id and loaded ~= "queued" then  -- for tools/debug/frames.py
    here()
    if loaded and u32(SCRIPT_ID)[0] ~= script_id then
      L.log("QUEUED frame " .. n)
      loaded = "queued"
    end
  end
  if SCENE_FLAG then
    local ok = warped and u8(SCENE_FLAG) == SCENE_VAL and here()
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. scene .. " frame " .. n)
      last = ok
    end
  end
end)
