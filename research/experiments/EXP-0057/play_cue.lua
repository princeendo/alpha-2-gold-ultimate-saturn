-- Play one QSound cue in X-Men vs. Street Fighter (CAM-022, EXP-0057).
-- Adapted from EXP-0005 capture_arcade.lua: enter Service Mode, then write the
-- Sound & Voice Test packet shape with the cue in GOLD_XVS_CUE (hex) once.
local machine = manager.machine
local cpu = machine.devices[':maincpu'].spaces['program']
local cue = tonumber(assert(os.getenv('GOLD_XVS_CUE')), 16)
local at = tonumber(os.getenv('GOLD_XVS_AT') or '900')
local packet = {{0x618006, 0}, {0x618008, 0}, {0x618000, 0},
                {0x618002, cue}, {0x618004, 0}, {0x61800C, 0},
                {0x61800E, cue}, {0x618010, 0}, {0x618016, 0}, {0x618018, 0},
                {0x618012, 0}, {0x618014, 0}, {0x61801E, 0}}
local service = machine.ioport.ports[':IN2'].fields['Service Mode']
local frame = 0
gold_sound = cpu:install_write_tap(0x618000, 0x61801F, 'qsound-command', function(offset, data, mask)
    if (mask & 0xff) ~= 0 then
        print(string.format('SOUND %d %.6f %06X %04X %04X', frame, machine.time:as_double(), offset, data, mask))
    end
end)
gold_frames = emu.add_machine_frame_notifier(function()
    frame = frame + 1
    if frame == 600 then service:set_value(1) end
    if frame == 604 then service:clear_value() end
    if frame == at then
        print(string.format('CUE %02X %d %.6f', cue, frame, machine.time:as_double()))
        for _, word in ipairs(packet) do cpu:write_u8(word[1] + 1, word[2]) end
    end
end)
