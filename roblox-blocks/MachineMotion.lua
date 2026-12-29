-- Moves a machine's parts. Call MachineMotion.apply every frame on the client.
-- time = seconds the machine has been working (stop counting when it has nothing to do),
-- progress = how far the current job is, 0-1, or nil when idle; job = number of jobs finished so far.
local MachineData = require(script.Parent.MachineData)

local MachineMotion = {}
local ONE = Vector3.new(1, 1, 1)

local function at(keys, progress)
	local last = keys[1]
	for _, k in keys do
		if progress <= k[1] then
			local span = k[1] - last[1]
			return if span > 0 then last[2] + (k[2] - last[2]) * (progress - last[1]) / span else k[2]
		end
		last = k
	end
	return last[2]
end

-- offset (studs), axis and angle (radians) about the pivot, scale from the pivot, visible
function MachineMotion.pose(part, time, progress, job)
	local offset, axis, angle, scale, visible = Vector3.new(0, 0, 0), Vector3.new(0, 1, 0), 0, ONE, true
	local p = progress or 0
	if part.spin then
		axis, angle = part.spin.axis, time * part.spin.turns * math.pi * 2
	end
	if part.swing then
		axis, angle = part.swing.axis, math.sin(time / part.swing.seconds * math.pi * 2) * math.rad(part.swing.degrees)
	end
	if part.tip then
		axis, angle = part.tip.axis, math.rad(at(part.tip.keys, p))
	end
	if part.slide then
		offset += part.slide.axis * (part.slide.studs * (1 - math.cos(time / part.slide.seconds * math.pi * 2)) / 2)
	end
	if part.move then
		local keys = part.move.keys
		local value = at(keys, p)
		if part.alternate and job % 2 == 1 then
			value = keys[#keys][2] - value
		end
		offset += part.move.axis * value
	end
	if part.grow then
		scale = ONE * at(part.grow, p)
	end
	if part.stretch then
		local a = part.stretch.axis
		scale += Vector3.new(math.abs(a.X), math.abs(a.Y), math.abs(a.Z)) * (at(part.stretch.keys, p) - 1)
	end
	if part.show then
		visible = progress ~= nil and p >= part.show[1] and p < part.show[2]
	end
	return offset, axis, angle, scale, visible
end

-- parts = { [part name] = MeshPart }, origin = the machine's CFrame (MachinePlacement.cframe)
function MachineMotion.apply(name, parts, origin, time, progress, job)
	for partName, part in MachineData.ByName[name].parts do
		local mesh = parts[partName]
		if mesh and (part.spin or part.swing or part.slide or part.move or part.grow or part.stretch or part.show) then
			local offset, axis, angle, scale, visible = MachineMotion.pose(part, time, progress, job)
			if part.during and not (progress and progress >= part.during[1] and progress < part.during[2]) then
				angle = 0
			end
			mesh.LocalTransparencyModifier = if visible then 0 else 1
			mesh.Size = (part.size * scale):Max(Vector3.new(0.05, 0.05, 0.05))
			mesh.CFrame = origin * CFrame.new(part.pivot + offset) * CFrame.fromAxisAngle(axis, angle) * CFrame.new((part.centre - part.pivot) * scale)
		end
	end
end

return MachineMotion
