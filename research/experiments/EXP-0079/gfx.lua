local g=manager.machine.memory.regions[":gfx"]
print(g.size)
local f=io.open("gfx.bin","wb")
for i=0,g.size-1,8192 do
    local t={}
    for j=0,8191,4 do t[#t+1]=string.pack("<I4",g:read_u32(i+j)) end
    f:write(table.concat(t))
end
f:close()
manager.machine:exit()
