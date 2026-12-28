-- LIN-001 (EXP-0127): hold the 68000 in a loop and send every sound command to the Z80
-- in turn, logging the QSound samples each one starts (sample address, pitch, volume).
local m = manager.machine
local cpu = m.devices[":maincpu"]
local main = cpu.spaces["program"]
local z80 = m.devices[":audiocpu"].spaces["program"]
local first, last = tonumber(os.getenv("FIRST")), tonumber(os.getenv("LAST_COMMAND"))
local out = io.open("commands.tsv", "w")
local n, hi, lo, bank, pitch, cmd = 0, 0, 0, {}, {}, nil
local HOLD = 90
tap = z80:install_write_tap(0xd000, 0xd002, "qsound", function(a, v)
    if a == 0xd000 then hi = v elseif a == 0xd001 then lo = v
    elseif v < 0x80 and cmd then
        local r, voice, d = v & 7, v >> 3, hi << 8 | lo
        if r == 0 then bank[(voice + 1) & 15] = d & 0x7f
        elseif r == 2 then pitch[voice] = d
        elseif r == 1 then
            out:write(("%04X\t%d\t%02X%04X\t%d\n"):format(cmd, (n - 600) % HOLD, bank[voice] or 0, d, voice))
        elseif r == 6 and d > 0 then
            out:write(("%04X\t%d\tvolume\t%d\t%04X\t%04X\n"):format(cmd, (n - 600) % HOLD, voice, d, pitch[voice] or 0))
        end
    end
end)
local function send(a, b)
    for i, v in ipairs({a, b, 0, 0, 0, 0, 0, 0x10, 0, 0, 0, 0, 0}) do
        main:write_u8(0x618001 + 2 * (i - 1), v)
    end
    main:write_u8(0x61801f, 0)
end
emu.register_frame_done(function()
    n = n + 1
    if n == 500 then
        main:write_u16(0xffff00, 0x60fe)
        cpu.state["SR"].value = 0x2700
        cpu.state["PC"].value = 0xffff00
    elseif n >= 600 then
        local k, t = (n - 600) // HOLD, (n - 600) % HOLD
        if t == 0 then
            if first + k > last then out:close(); m:exit(); return end
            cmd = first + k
            send(cmd >> 8, cmd & 0xff)
        elseif t == HOLD - 6 then cmd = nil; send(0xff, 0) end
    end
end)
