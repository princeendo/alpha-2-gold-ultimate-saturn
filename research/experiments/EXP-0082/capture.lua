local m = manager.machine
local s = m.screens[":screen"]
local keys, events = {}, {}
for tag,port in pairs(m.ioport.ports) do
    for name,field in pairs(port.fields) do
        keys[name] = field
        print(tag,name)
    end
end
local names = {C="Coin 1",S="1 Player Start",L="P1 Left",R="P1 Right",U="P1 Up",D="P1 Down",A="P1 Button 1",H="P1 Button 3",K="P1 Button 6",B="P2 Button 1",T="2 Players Start",I="Coin 2"}
local x=emu.romname()=="xmvsf"
local moves=x and '1400R 1420U 1650A 1750L 1800A 1880A 1960A' or '1700C 1750S 1920R 1940R 1960R 2000D 2160A 2250A 2340A 2430A'
for t,k in ("1100C 1150S "..moves):gmatch("(%d+)(%a)") do events[tonumber(t)] = names[k] end
if os.getenv("INITIALS") then
    for _,t in ipairs({30600,30620,30640}) do events[t]=names.A end
end
local n=0
local p=m.devices[":maincpu"].spaces.program
local function dump()
    local f=assert(io.open(n..".ram","wb"))
    for i=0xff0000,0xfffffe,2 do f:write(string.pack(">I2",p:read_u16(i))) end
    f:close()
end
emu.register_frame_done(function()
    n=n+1
    if os.getenv("HIT") and n==tonumber(os.getenv("STOP")) then
        for _,k in ipairs({"R","L","H"}) do keys[names[k]]:clear_value() end
    end
    if not os.getenv("DUMP") and n>=(x and 2520 or 4350) and n<tonumber(os.getenv("STOP") or "90000") then
        local function lower(a)
            local v=p:read_u16(a)
            if v>0 and v<=144 and v~=tonumber(os.getenv("VALUE") or "0") then
                local value=tonumber(os.getenv("VALUE") or "0")
                print(n,string.format("%06x %04x -> %04x",a,v,value))
                p:write_u16(a,value)
            end
        end
        if x then lower(0xff4610) lower(0xff4e10)
        elseif p:read_u16(0xff8004)==4 then lower(0xff8850) end
    end
    if events[n] then keys[events[n]]:set_value(1) end
    if events[n-4] then keys[events[n-4]]:clear_value() end
    if os.getenv("HIT") and n>=4350 and n<tonumber(os.getenv("STOP") or "90000") then
        local fight=p:read_u16(0xff8004)==4
        keys[names.H]:set_value(fight and n%10<4 and 1 or 0)
        local right=p:read_u16(0xff8410)<=p:read_u16(0xff8810)
        keys[names.R]:set_value(fight and right and 1 or 0)
        keys[names.L]:set_value(fight and not right and 1 or 0)
    end
    if n>=1200 and (n%tonumber(os.getenv("STEP"))==0 or n>=tonumber(os.getenv("FIRST") or "999999")) then
        s:snapshot(n..".png")
        if os.getenv("DUMP") then dump() end
    end
    if n>=tonumber(os.getenv("LAST")) then m:exit() end
end)
