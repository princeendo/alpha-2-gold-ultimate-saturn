local machine = manager.machine
local cpu = machine.devices[':maincpu'].spaces['program']
local screen = machine.screens[':screen']
-- Full low-byte packet from Sound & Voice Test code 0010.
local stage_packet = {{0x618006, 0}, {0x618008, 0}, {0x618000, 0},
                      {0x618002, 0x10}, {0x618004, 0}, {0x61800C, 0},
                      {0x61800E, 0x10}, {0x618010, 0}, {0x618016, 0}, {0x618018, 0},
                      {0x618012, 0}, {0x618014, 0}, {0x61801E, 0}}
local system = machine.ioport.ports[':IN2'].fields
local player = machine.ioport.ports[':IN0'].fields
local trial = assert(os.getenv('GOLD_MAME_TRIAL'))
local presses, shots

if trial == 'match' then
    presses = {[2087] = system['Coin 1'], [2137] = system['1 Player Start'],
               [2427] = player['P1 Button 1'], [2547] = player['P1 Button 1']}
    shots = {3274, 3368, 3424, 3428, 3497, 4000, 4500, 4700, 4900, 5200,
             5400, 5700, 6000, 6300, 6900, 7300, 7900}
else
    assert(trial == 'isolated' or trial == 'soundtest')
    presses = {[600] = system['Service Mode'], [730] = player['P1 Down'],
               [747] = player['P1 Down'], [775] = player['P1 Button 1']}
    if trial == 'soundtest' then
        presses[950] = player['P1 Right']
        presses[1000] = player['P1 Button 1']
    end
    shots = {850, 995, 1005, 1090}
end

local frame = 0
local screenshot_at = {}
for _, at in ipairs(shots) do screenshot_at[at] = true end
-- Retain both handles for the lifetime of the run.
gold_sound = cpu:install_write_tap(0x618000, 0x61801F, 'qsound-command', function(offset, data, mask)
    if frame >= 600 and (mask & 0xff) ~= 0 then
        print(string.format('SOUND %d %.6f %06X %04X %04X', frame, machine.time:as_double(), offset, data, mask))
    end
end)
gold_frames = emu.add_machine_frame_notifier(function()
    frame = frame + 1
    local prior = presses[frame - 4]
    if prior then prior:clear_value() end
    local press = presses[frame]
    if press then press:set_value(1) end
    if trial == 'isolated' and frame == 1000 then
        for _, word in ipairs(stage_packet) do
            cpu:write_u8(word[1] + 1, word[2])
        end
    end
    if screenshot_at[frame] then
        print(string.format('SHOT %d %.6f', frame, machine.time:as_double()))
        assert(not screen:snapshot(string.format('frame-%d.png', frame)))
    end
end)
