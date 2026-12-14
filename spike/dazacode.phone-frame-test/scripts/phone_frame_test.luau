--!strict
-- phone-kit spike: how fast can VISE swap pictures? F9 starts and stops the test.
--
-- Each tick it loads the next of 60 JPEG frames (512 x 1024) with vise.gameui.picture_load
-- under a new name, draws it as a game sprite, and releases pictures older than KEEP frames
-- with picture_release (a release VISE refuses is retried every tick and counted).
-- Every 5 s it logs to vise.log: frames shown per second, script ticks per second, load and
-- release times, and how many releases are still pending (a growing number = a leak).

local D = require("ui_kit_draw")

local FRAMES = 60
local KEEP = 2 -- frames kept before release, in case the GPU still reads them
local KEY = "F9"
local PERIOD = 5
local AUTO_AFTER = 15 -- seconds after load: run once by itself
local AUTO_FOR = 20
local loaded_at = vise.time.clock()
local auto_state = "waiting" -- waiting, running, done

local running = false
local counter = 0
local loaded: { { key: string, name: string } } = {} -- oldest first
local pending: { string } = {} -- releases VISE refused, retried every tick
local current: { key: string, name: string }? = nil
local stats = { t0 = 0, ticks = 0, shown = 0, load_ms = 0, load_max = 0, rel_ms = 0, rel_n = 0,
    load_fail = 0, rel_fail = 0, why = "" }

local clock = vise.time.clock
local function log(s: string) vise.log("[phone-kit test] " .. s) end

local function reset_stats()
    stats.t0, stats.ticks, stats.shown = clock(), 0, 0
    stats.load_ms, stats.load_max, stats.rel_ms, stats.rel_n = 0, 0, 0, 0
    stats.load_fail, stats.rel_fail, stats.why = 0, 0, ""
end

local function release(key: string): boolean
    local t = clock()
    local ok, res, why = pcall(vise.gameui.picture_release, key)
    stats.rel_ms += (clock() - t) * 1000
    stats.rel_n += 1
    if ok and res == true then return true end
    stats.rel_fail += 1
    stats.why = tostring(if ok then why else res)
    return false
end

local function retry_pending()
    local still = {}
    for _, key in pending do
        if not release(key) then table.insert(still, key) end
    end
    pending = still
end

local function step()
    counter += 1
    local name = "pkt_" .. counter
    local path = string.format("phone_frame_test/f%02d.jpg", counter % FRAMES)
    local t = clock()
    local ok, key, why = pcall(vise.gameui.picture_load, path, name)
    local ms = (clock() - t) * 1000
    stats.load_ms += ms
    stats.load_max = math.max(stats.load_max, ms)
    if not ok or type(key) ~= "string" then
        stats.load_fail += 1
        stats.why = tostring(if ok then why else key)
        return
    end
    local p = { key = key, name = name }
    table.insert(loaded, p)
    current = p
    stats.shown += 1
    while #loaded > KEEP do
        local old = table.remove(loaded, 1) :: any
        if not release(old.key) then table.insert(pending, old.key) end
    end
end

local function report()
    local secs = clock() - stats.t0
    if secs < PERIOD then return end
    local loads = stats.shown + stats.load_fail
    log(string.format(
        "%.1f frames/s shown, %.1f ticks/s | load avg %.2f ms max %.2f ms | release avg %.2f ms | " ..
        "load fails %d, release refusals %d, pending %d%s",
        stats.shown / secs, stats.ticks / secs,
        if loads > 0 then stats.load_ms / loads else 0, stats.load_max,
        if stats.rel_n > 0 then stats.rel_ms / stats.rel_n else 0,
        stats.load_fail, stats.rel_fail, #pending,
        if stats.why ~= "" then " (last reason: " .. stats.why .. ")" else ""))
    reset_stats()
end

local function stop()
    running = false
    current = nil
    for _, p in loaded do
        if not release(p.key) then table.insert(pending, p.key) end
    end
    loaded = {}
    log(string.format("stopped; %d release(s) still pending", #pending))
end

vise.on_tick(function(dt)
    local now = clock()
    if auto_state == "waiting" and now - loaded_at > AUTO_AFTER and not running then
        auto_state = "running"
        running = true
        reset_stats()
        log("automatic run started (" .. AUTO_FOR .. " s)")
    elseif auto_state == "running" and now - loaded_at > AUTO_AFTER + AUTO_FOR then
        auto_state = "done"
        if running then
            report()
            stop()
        end
    end
    if vise.input.just_pressed(KEY) then
        if running then
            stop()
        else
            running = true
            reset_stats()
            log("started (" .. KEY .. " stops)")
        end
    end
    if #pending > 0 then retry_pending() end
    if not running then return end
    stats.ticks += 1
    step()
    D.begin_frame(dt)
    local p = current
    if p ~= nil and D.backend() == "game" then
        local h = D.height() * 0.3
        local w = h / 2
        D.image(p :: any, D.width() - w - 20, 20, w, h)
    end
    D.end_frame()
    report()
end)

log("loaded; press " .. KEY .. " in game to start")
