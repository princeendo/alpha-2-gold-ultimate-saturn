-- Start an XvSF arcade game and log music commands (CAM-022, EXP-0057).
-- Two coins (one credit; none with GOLD_XVS_ATTRACT=1), Start, then button presses every 20 frames from GOLD_XVS_PRESS_FROM
-- on; optional joystick holds in GOLD_XVS_MOVES ("frame:Field,..."). Logs each
-- QSound command word with the writing PC, and saves screenshots in SHOTS.
local machine = manager.machine
local cpu = machine.devices[':maincpu']
local space = cpu.spaces['program']
local system = machine.ioport.ports[':IN2'].fields
local player = machine.ioport.ports[':IN0'].fields
local presses = {}
if os.getenv('GOLD_XVS_ATTRACT') ~= '1' then
    presses = {[1500] = system['Coin 1'], [1530] = system['Coin 1'],
               [1600] = system['1 Player Start']}
end
local from = tonumber(os.getenv('GOLD_XVS_PRESS_FROM') or '1700')
local last = tonumber(os.getenv('GOLD_XVS_PRESS_TO') or '2600')
for f = from, last, 20 do presses[f] = player['P1 Button 1'] end
for item in string.gmatch(os.getenv('GOLD_XVS_MOVES') or '', '[^,]+') do
    local f, name = string.match(item, '(%d+):(.+)')
    presses[tonumber(f)] = player[name]
end
local shots = {}
for item in string.gmatch(os.getenv('GOLD_XVS_SHOTS') or '', '[^,]+') do
    shots[tonumber(item)] = true
end
local frame = 0
gold_sound = space:install_write_tap(0x618000, 0x618003, 'qsound-command', function(offset, data, mask)
    if frame > 1400 then
        print(string.format('SOUND %d %06X %04X %04X PC=%06X', frame, offset, data, mask,
                            cpu.state['PC'].value))
    end
end)
gold_frames = emu.add_machine_frame_notifier(function()
    frame = frame + 1
    local prior = presses[frame - 4]
    if prior then prior:clear_value() end
    local press = presses[frame]
    if press then press:set_value(1) end
    if shots[frame] then
        assert(not machine.screens[':screen']:snapshot(string.format('frame-%d.png', frame)))
    end
end)
