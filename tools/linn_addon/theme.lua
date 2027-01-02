-- Play the music of the arcade's first stage for as long as MAME runs (LIN-024).
-- The 68000 is held in a loop, and the sound program is sent the music's number, 7.
local m = manager.machine
local cpu = m.devices[":maincpu"]
local main = cpu.spaces["program"]
local n = 0
emu.register_frame_done(function()
    n = n + 1
    if n == 500 then
        main:write_u16(0xffff00, 0x60fe)
        cpu.state["SR"].value = 0x2700
        cpu.state["PC"].value = 0xffff00
    elseif n == 600 then
        for i, v in ipairs({0, 7, 0, 0, 0, 0, 0, 0x10, 0, 0, 0, 0, 0}) do
            main:write_u8(0x618001 + 2 * (i - 1), v)
        end
        main:write_u8(0x61801f, 0)
    end
end)
