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
for t,k in ("1100C 1150S "..os.getenv("MOVES")):gmatch("(%d+)(%a)") do
    events[tonumber(t)] = names[k]
end
local n = 0
emu.register_frame_done(function()
    n = n+1
    if events[n] then keys[events[n]]:set_value(1) end
    if events[n-4] then keys[events[n-4]]:clear_value() end
    if os.getenv("ATTACK") and n>=2500 then
        keys["P1 Right"]:set_value(1)
        if n%10==0 then keys[names[os.getenv("ATTACK")]]:set_value(1) end
        if n%10==4 then keys[names[os.getenv("ATTACK")]]:clear_value() end
    end
    if (n>=1200 and n%tonumber(os.getenv("STEP"))==0) or (n>=12720 and n<=12840) then s:snapshot(n..".png") end
    if n>=tonumber(os.getenv("LAST")) then m:exit() end
end)
