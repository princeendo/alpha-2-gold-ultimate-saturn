-- Dump work RAM 60 frames after each music request (CAM-022, EXP-0057).
-- Attract mode only (no inputs). Music = command word 00xx with xx 01-2B.
local machine = manager.machine
local cpu = machine.devices[':maincpu']
local space = cpu.spaces['program']
local frame, high, pending = 0, nil, {}
gold_sound = space:install_write_tap(0x618000, 0x618003, 'qsound-command', function(offset, data, mask)
    if offset == 0x618000 then high = data & 0xff end
    if offset == 0x618002 and high == 0 then
        local cue = data & 0xff
        if cue >= 1 and cue <= 0x2B then pending[frame + 60] = cue end
    end
end)
gold_frames = emu.add_machine_frame_notifier(function()
    frame = frame + 1
    local cue = pending[frame]
    if cue then
        local f = io.open(string.format('ram-%06d-%02X.bin', frame, cue), 'wb')
        for a = 0xFF0000, 0xFFFFFE, 2 do
            local w = space:read_u16(a)
            f:write(string.char(w >> 8, w & 0xff))
        end
        f:close()
        assert(not machine.screens[':screen']:snapshot(string.format('cue-%06d-%02X.png', frame, cue)))
    end
end)
