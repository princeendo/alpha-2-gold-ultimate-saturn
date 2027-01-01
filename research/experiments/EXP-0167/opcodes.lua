-- Writes an arcade game's decrypted program as opcodes.bin (EXP-0167)
local machine, frame = manager.machine, 0
emu.register_frame_done(function()
    frame = frame + 1
    if frame ~= 5 then return end
    local space = machine.devices[":maincpu"].spaces["opcodes"]
    local file = io.open("opcodes.bin", "wb")
    for at = 0, 0x3ffffe, 2 do file:write(string.pack(">I2", space:read_u16(at))) end
    file:close()
    machine:exit()
end)
