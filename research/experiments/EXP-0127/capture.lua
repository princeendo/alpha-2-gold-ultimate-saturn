-- LIN-001 (EXP-0127): play the arcade set from an input list and log, for each frame,
-- the sound commands the 68000 sends and the QSound samples the Z80 starts.
-- MOVES is "<frame><key>[:<frames held>] ...", STEP the picture interval, LAST the end.
local m = manager.machine
local main = m.devices[":maincpu"].spaces["program"]
local z80 = m.devices[":audiocpu"].spaces["program"]
local keys, down, up = {}, {}, {}
for _, port in pairs(m.ioport.ports) do
    for name, field in pairs(port.fields) do keys[name] = field end
end
local names = {C="Coin 1", S="1 Player Start", L="P1 Left", R="P1 Right", U="P1 Up",
    D="P1 Down", A="P1 Button 1", B="P1 Button 2", E="P1 Button 3"}
for t, k, d in os.getenv("MOVES"):gmatch("(%d+)(%a):?(%d*)") do
    local at = tonumber(t)
    down[at] = down[at] or {}; table.insert(down[at], names[k])
    local off = at + (tonumber(d) or 4)
    up[off] = up[off] or {}; table.insert(up[off], names[k])
end
local n, hi, lo, bank = 0, 0, 0, {}
local out = io.open("log.tsv", "w")
local mail = {}
taps = {
    main:install_write_tap(0x618000, 0x61801f, "mail", function(a, v)
        mail[(a >> 1) & 15] = v & 0xff
        if (a >> 1) & 15 == 15 then
            out:write(("%d\tcommand\t%02X%02X\n"):format(n, mail[0] or 0, mail[1] or 0))
        end
    end),
    z80:install_write_tap(0xd000, 0xd002, "qsound", function(a, v)
        if a == 0xd000 then hi = v elseif a == 0xd001 then lo = v
        elseif v < 0x80 then
            local r, voice, d = v & 7, v >> 3, hi << 8 | lo
            if r == 0 then bank[(voice + 1) & 15] = d & 0x7f
            elseif r == 1 then
                out:write(("%d\tsample\t%02X%04X\t%d\n"):format(n, bank[voice] or 0, d, voice))
            end
        end
    end),
}
local step, last = tonumber(os.getenv("STEP")), tonumber(os.getenv("LAST"))
local from = tonumber(os.getenv("FROM") or 0)
local pose = 0
emu.register_frame_done(function()
    n = n + 1
    for _, k in ipairs(down[n] or {}) do keys[k]:set_value(1) end
    for _, k in ipairs(up[n] or {}) do keys[k]:clear_value() end
    local p = main:read_u32(0xff8380 + 0x1c)
    if p ~= pose then pose = p; out:write(("%d\tpose\t%06X\n"):format(n, p)) end
    if n >= from and n % step == 0 then m.screens[":screen"]:snapshot(n .. ".png") end
    if n >= last then out:close(); m:exit() end
end)
