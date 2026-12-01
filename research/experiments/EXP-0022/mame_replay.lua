local machine = manager.machine
local screen = machine.screens[':screen']
local presses = {}
local snapshots = {}
local releases = {}
local schedule = assert(os.getenv('EX_REPLAY'))
for line in io.lines(schedule) do
    local at, port, field = line:match('^(%d+)%s+(%S+)%s+(.+)$')
    if port == 'shot' then
        snapshots[tonumber(at)] = field
    elseif port then
        local frame = tonumber(at)
        local duration, held_field = field:match('^%+(%d+) (.+)$')
        local last = frame + (tonumber(duration) or 4)
        field = held_field or field
        local control = assert(machine.ioport.ports[port].fields[field], line)
        presses[frame] = presses[frame] or {}
        table.insert(presses[frame], control)
        releases[last] = releases[last] or {}
        table.insert(releases[last], control)
    else
        assert(line:match('^%s*$') or line:match('^#'), line)
    end
end

local frame = 0
ex_replay = emu.add_machine_frame_notifier(function()
    frame = frame + 1
    for _, control in ipairs(releases[frame] or {}) do control:clear_value() end
    for _, control in ipairs(presses[frame] or {}) do control:set_value(1) end
    local name = snapshots[frame]
    if name then
        assert(not screen:snapshot(name .. '.png'))
    end
end)
