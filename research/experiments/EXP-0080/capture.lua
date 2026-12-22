local machine = manager.machine
local p = machine.devices[":maincpu"].spaces.program
local s = machine.screens[":screen"]
local sys = machine.ioport.ports[":IN2"].fields
local keys = {[1100]="Coin 1", [1150]="1 Player Start"}
local id = tonumber(os.getenv("ID"))
local n = 0
emu.register_frame_done(function()
    n = n+1
    if keys[n] then sys[keys[n]]:set_value(1) end
    if keys[n-4] then sys[keys[n-4]]:clear_value() end
    if n==2400 then
        print("entry",p:read_u16(0xff8000),p:read_u16(0xff8004))
        p:write_u32(0xff8004,0xa0000)
        p:write_u32(0xff8008,0)
        p:write_u8(0xff8130,id)
    end
    local target=({[1]=3399,[5]=3095,[6]=2823,[8]=3619})[id]
    if n>=target-(os.getenv("TRIAL")=="long" and 13 or 4) and n<=target+2 then
        s:snapshot(n..".png")
        local f=io.open(n..".bin","wb")
        for _,r in ipairs({{0x800100,0x100},{0x700000,0x2000},{0x708000,0x2000},{0x900000,0x30000}}) do
            for i=r[1],r[1]+r[2]-1,2 do f:write(string.pack(">I2",p:read_u16(i))) end
        end
        f:close()
    end
    if n==target then
        local trial=os.getenv("TRIAL")
        if trial=="clear" then
            local offset=id==1 and 0x908000 or 0x904000
            local tile=id==1 and 0x0900 or 0xa420
            for j=0,4095 do p:write_u32(offset+4*j,tile<<16) end
        elseif trial=="mark" then
            for j=0,4095 do p:write_u32(0x908000+4*j,0x09ba0100) end
        elseif trial=="cells" then
            if id==1 then
                for j=1,3 do p:write_u32(0x908000+32*j,0x09000000) end
            else
                p:write_u32(0x908008,0x09ba0100)
            end
        elseif trial=="one" then
            p:write_u32(0x904010,0xa4200000)
        end
    end
    if n==target+2 then machine:exit() end
end)
