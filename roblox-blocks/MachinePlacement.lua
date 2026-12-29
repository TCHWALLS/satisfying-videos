-- Puts machines on the 4-stud block grid and works out what connects to what.
-- cell = Vector3 of whole numbers: the lowest corner of the machine's footprint. Cell (0, 0, 0) spans 0-4 studs from Origin.
-- turns = quarter turns about Y, 0-3 (anticlockwise seen from above). Front of a machine = -Z at 0 turns.
local MachineData = require(script.Parent.MachineData)

local MachinePlacement = {}
local CELL = MachineData.Cell

-- World position of the corner of cell (0, 0, 0). Blocks centred on multiples of 4 (with their base at y = 0) need (-2, 0, -2).
MachinePlacement.Origin = Vector3.new(-2, 0, -2)

local function turn(v, turns)
	for _ = 1, turns % 4 do
		v = Vector3.new(v.Z, v.Y, -v.X)
	end
	return v
end

-- Quarter-stud key for a point. string.format("%d") also turns -0 into 0, which turning a machine produces.
local function key(v)
	return string.format("%d,%d,%d", math.round(v.X * 4), math.round(v.Y * 4), math.round(v.Z * 4))
end

-- Footprint in cells after turning.
function MachinePlacement.size(name, turns)
	local cells = MachineData.ByName[name].cells
	if turns % 2 == 1 then
		return Vector3.new(cells.Z, cells.Y, cells.X)
	end
	return cells
end

-- World position of the machine's origin (bottom centre of its footprint).
function MachinePlacement.position(name, cell, turns)
	local size = MachinePlacement.size(name, turns)
	return MachinePlacement.Origin + Vector3.new(cell.X + size.X / 2, cell.Y, cell.Z + size.Z / 2) * CELL
end

function MachinePlacement.cframe(name, cell, turns)
	return CFrame.new(MachinePlacement.position(name, cell, turns)) * CFrame.Angles(0, math.rad(90 * turns), 0)
end

-- The cell a machine should take when the player points at `hit` on a face with this normal.
function MachinePlacement.snap(name, hit, normal, turns)
	local size = MachinePlacement.size(name, turns)
	local p = (hit + normal * 0.1 - MachinePlacement.Origin) * (1 / CELL)
	local x, y, z = math.floor(p.X), math.floor(p.Y), math.floor(p.Z)
	-- a wide machine grows away from the face it is placed on
	if normal.X < -0.5 then x -= size.X - 1 elseif math.abs(normal.X) < 0.5 then x -= (size.X - 1) // 2 end
	if normal.Y < -0.5 then y -= size.Y - 1 end
	if normal.Z < -0.5 then z -= size.Z - 1 elseif math.abs(normal.Z) < 0.5 then z -= (size.Z - 1) // 2 end
	return Vector3.new(x, y, z)
end

function MachinePlacement.eachCell(name, cell, turns, visit)
	local size = MachinePlacement.size(name, turns)
	for x = 0, size.X - 1 do
		for y = 0, size.Y - 1 do
			for z = 0, size.Z - 1 do
				visit(Vector3.new(cell.X + x, cell.Y + y, cell.Z + z))
			end
		end
	end
end

-- Ports in world space: { kind, at, facing }.
function MachinePlacement.ports(name, cell, turns)
	local origin, list = MachinePlacement.position(name, cell, turns), {}
	for i, port in MachineData.ByName[name].ports do
		list[i] = { kind = port.kind, at = origin + turn(port.at, turns), facing = turn(port.facing, turns) }
	end
	return list
end

local PAIRS = { out = "in", ["in"] = "out", power = "powerOut", powerOut = "power", liquid = "liquid", liftAbove = "liftBelow", liftBelow = "liftAbove" }

-- Two ports connect when they touch, face each other and are a matching pair.
function MachinePlacement.connects(a, b)
	return PAIRS[a.kind] == b.kind and key(a.at) == key(b.at) and key(a.facing) == key(b.facing * -1)
end

-- A grid remembers which cells are taken. Mark your blocks in it as well.
local Grid = {}
Grid.__index = Grid

function MachinePlacement.newGrid()
	return setmetatable({ taken = {}, portAt = {}, machines = {} }, Grid)
end

function Grid:block(cell, value)
	self.taken[key(cell)] = value
end

function Grid:canPlace(name, cell, turns)
	local free = true
	MachinePlacement.eachCell(name, cell, turns, function(c)
		if self.taken[key(c)] then
			free = false
		end
	end)
	return free
end

-- Returns the machine record, with `links`: one { port, machine, otherPort } per connection made.
function Grid:place(name, cell, turns)
	if not self:canPlace(name, cell, turns) then
		return nil
	end
	local machine = { name = name, cell = cell, turns = turns % 4, ports = MachinePlacement.ports(name, cell, turns), links = {} }
	MachinePlacement.eachCell(name, cell, turns, function(c)
		self.taken[key(c)] = machine
	end)
	for _, port in machine.ports do
		local at = key(port.at)
		local here = self.portAt[at] or {}
		self.portAt[at] = here
		for _, other in here do
			if MachinePlacement.connects(port, other.port) then
				table.insert(machine.links, { port = port, machine = other.machine, otherPort = other.port })
				table.insert(other.machine.links, { port = other.port, machine = machine, otherPort = port })
			end
		end
		table.insert(here, { port = port, machine = machine })
	end
	self.machines[machine] = true
	return machine
end

function Grid:remove(machine)
	MachinePlacement.eachCell(machine.name, machine.cell, machine.turns, function(c)
		self.taken[key(c)] = nil
	end)
	for _, port in machine.ports do
		local here = self.portAt[key(port.at)]
		for i = #here, 1, -1 do
			if here[i].machine == machine then
				table.remove(here, i)
			end
		end
	end
	for _, link in machine.links do
		local others = link.machine.links
		for i = #others, 1, -1 do
			if others[i].machine == machine then
				table.remove(others, i)
			end
		end
	end
	self.machines[machine] = nil
end

return MachinePlacement
