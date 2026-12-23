-- X-Men vs. Street Fighter (MAME, xmvsfu): Versus, P2 point character Cammy
-- confirmed with P2 button GOLD_BUTTON (1-6). Saves snapshots and the CPS-2
-- graphics RAM (0x900000-0x92FFFF, palettes included) during the fight.
-- The menu inputs are EXP-0057's versus_pick.lua (vs-c: P1 Right, P2 Up).
local machine = manager.machine
local space = machine.devices[':maincpu'].spaces['program']
local coin = machine.ioport.ports[':IN2'].fields
local pad = machine.ioport.ports[':IN0'].fields
local kicks = machine.ioport.ports[':IN1'].fields
local function field(name) return pad[name] or kicks[name] or coin[name] end
local cammy = assert(field('P2 Button ' .. (os.getenv('GOLD_BUTTON') or '1')))
local presses = {
    [1500] = coin['Coin 1'], [1530] = coin['Coin 1'],
    [1560] = coin['Coin 1'], [1590] = coin['Coin 1'],
    [1620] = coin['1 Player Start'], [1680] = coin['2 Players Start'],
    [1760] = pad['P2 Up'], [1770] = field('P1 Right'),
    [1800] = cammy, [1840] = pad['P2 Button 1'],
    [1820] = pad['P1 Button 1'], [1860] = pad['P1 Button 1'],
}
for f = 1900, 2400, 20 do
    presses[f], presses[f + 10] = pad['P1 Button 1'], pad['P2 Button 1']
end
local frame = 0
gold_frames = emu.add_machine_frame_notifier(function()
    frame = frame + 1
    if presses[frame - 4] then presses[frame - 4]:clear_value() end
    if presses[frame] then presses[frame]:set_value(1) end
    if frame == 1830 or (frame >= 2600 and frame <= 3200 and frame % 200 == 0) then
        machine.screens[':screen']:snapshot(string.format('f%d.png', frame))
    end
    if frame == 3000 then
        local out = assert(io.open('gfxram.bin', 'wb'))
        for at = 0x900000, 0x92fffe, 2 do out:write(string.pack('>I2', space:read_u16(at))) end
        out:close()
    end
    if frame == 3210 then machine:exit() end
end)
