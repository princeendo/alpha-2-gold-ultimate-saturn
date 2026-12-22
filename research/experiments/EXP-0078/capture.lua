local machine = manager.machine
local p = machine.devices[":maincpu"].spaces.program
local s = machine.screens[":screen"]
local sys = machine.ioport.ports[":IN2"].fields
local keys = {[1100]="Coin 1", [1150]="1 Player Start"}
local id = tonumber(os.getenv("ID"))
local alpha = emu.romname()=="sfa"
local n = 0
emu.register_frame_done(function()
    n = n+1
    if keys[n] then sys[keys[n]]:set_value(1) end
    if keys[n-4] then sys[keys[n-4]]:clear_value() end
    if n==2400 then
        print("entry",p:read_u16(0xff8000),p:read_u16(0xff8004))
        p:write_u32(0xff8004,0xa0000)
        p:write_u32(0xff8008,0)
        p:write_u8(alpha and 0xffae30 or 0xff8130,id)
        if os.getenv("ALT")=="1" then p:write_u16(0xff8192,1) end
        if alpha and id==13 then p:write_u8(0xff81bf,1) end
    end
    if n>2400 and n%(os.getenv("DENSE") and 1 or 20)==0 then
        local mode = p:read_u32(0xff8004)
        local step = p:read_u16(0xff8008)
        print(n,mode,step,p:read_u32(0xff800c))
        if mode~=0xa0000 or step>2 then machine:exit() return end
        s:snapshot(n..".png")
    end
end)
