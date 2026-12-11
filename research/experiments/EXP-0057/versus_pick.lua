local machine = manager.machine
local cpu = machine.devices[':maincpu']
local space = cpu.spaces['program']
local sys = machine.ioport.ports[':IN2'].fields
local p1 = machine.ioport.ports[':IN0'].fields
local p2 = machine.ioport.ports[':IN0'].fields
local names = {}
for k, _ in pairs(p2) do names[#names + 1] = k end
print('P2 FIELDS ' .. table.concat(names, '|'))
local s = {}
for k, _ in pairs(sys) do s[#s + 1] = k end
print('SYS FIELDS ' .. table.concat(s, '|'))
local presses = {[1500] = sys['Coin 1'], [1530] = sys['Coin 1'], [1560] = sys['Coin 1'], [1590] = sys['Coin 1'],
                 [1620] = sys['1 Player Start'], [1680] = sys['2 Players Start'],
                 [1800] = p2['P2 Button 1'], [1840] = p2['P2 Button 1'],
                 [1820] = p1['P1 Button 1'], [1860] = p1['P1 Button 1']}
local mv = os.getenv('GOLD_VS_P2') or 'P2 Up'
if mv ~= 'none' then presses[1760] = p2[mv] end
local mv1 = os.getenv('GOLD_VS_P1')
if mv1 then presses[1770] = machine.ioport.ports[':IN1'].fields[mv1] or p1[mv1] end
for f = 1900, 2400, 20 do presses[f] = p1['P1 Button 1']; presses[f + 10] = p2['P2 Button 1'] end
local frame, high = 0, nil
gold_sound = space:install_write_tap(0x618000, 0x618003, 'qsound-command', function(offset, data, mask)
    if offset == 0x618000 then high = data & 0xff end
    if offset == 0x618002 and high == 0 and frame > 1400 then print(string.format('MUSIC %d %02X', frame, data & 0xff)) end
end)
gold_frames = emu.add_machine_frame_notifier(function()
    frame = frame + 1
    local prior = presses[frame - 4]
    if prior then prior:clear_value() end
    local press = presses[frame]
    if press then press:set_value(1) end
    if frame % 100 == 0 and frame >= 1600 and frame <= 3400 then
        assert(not machine.screens[':screen']:snapshot(string.format('vs-%d.png', frame)))
    end
end)
