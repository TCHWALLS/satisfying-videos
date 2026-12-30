-- LocalScript, StarterPlayerScripts. Swims every tank fish around its tank in evenly spaced loops.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TankData = require(ReplicatedStorage:WaitForChild("TankData"))

-- Position and heading of fish i of n (i starts at 0) in tank space at time t.
local function swimPose(swim, i, n, t)
	local lo, hi, layers, size = swim.lo, swim.hi, swim.layers, swim.fish
	local layer = i % layers
	local count = math.ceil((n - layer) / layers)
	local k = math.floor(i / layers)
	local w, h, d = hi[1] - lo[1], hi[2] - lo[2], hi[3] - lo[3]
	local r = d / 2 - size * 0.28
	local a = math.max(0, w / 2 - size * 0.3 - r)
	local arc = math.pi * r
	local loop = 4 * a + 2 * arc
	local s = ((k / count + layer * 0.37) * loop + t * (1.1 + size * 0.16)) % loop
	local x, z, dx, dz
	if s < 2 * a then
		x, z, dx, dz = -a + s, -r, 1, 0
	elseif s < 2 * a + arc then
		local q = (s - 2 * a) / r
		x, z, dx, dz = a + math.sin(q) * r, -math.cos(q) * r, math.cos(q), math.sin(q)
	elseif s < 4 * a + arc then
		x, z, dx, dz = a - (s - 2 * a - arc), r, -1, 0
	else
		local q = (s - 4 * a - arc) / r
		x, z, dx, dz = -a - math.sin(q) * r, math.cos(q) * r, -math.cos(q), -math.sin(q)
	end
	local y = lo[2] + h * (layer + 0.5) / layers + math.sin(t * 1.3 + i) * 0.06 * size
	local yaw = math.atan2(-dx, -dz) + math.sin(t * 5 + i * 2) * 0.09
	return (lo[1] + hi[1]) / 2 + x, y, (lo[3] + hi[3]) / 2 + z, yaw
end

local fishes = {}
local function add(model)
	local rig = { parts = {}, rest = {} }
	local pivot, scale = model:GetPivot(), model:GetScale()
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") then
			table.insert(rig.parts, p)
			table.insert(rig.rest, pivot:ToObjectSpace(p.CFrame))
		end
	end
	rig.scale = scale
	fishes[model] = rig
end
CollectionService:GetInstanceAddedSignal("TankFish"):Connect(add)
CollectionService:GetInstanceRemovedSignal("TankFish"):Connect(function(model)
	fishes[model] = nil
end)
for _, model in CollectionService:GetTagged("TankFish") do
	add(model)
end

RunService.RenderStepped:Connect(function()
	local now = workspace:GetServerTimeNow() % 100000
	local eye = workspace.CurrentCamera.CFrame.Position
	local parts, frames = {}, {}
	for model, rig in fishes do
		local tank, level = model:GetAttribute("Tank"), model:GetAttribute("Level")
		if tank and level and (tank.Position - eye).Magnitude < 250 then
			local scale = model:GetScale() / rig.scale
			local x, y, z, yaw = swimPose(TankData.levels[level].swim, model:GetAttribute("Index"), model:GetAttribute("Count"), now)
			local at = tank * CFrame.new(x, y, z) * CFrame.Angles(0, yaw, 0)
			for i, p in rig.parts do
				local rest = rig.rest[i]
				table.insert(parts, p)
				table.insert(frames, at * (rest.Rotation + rest.Position * scale))
			end
		end
	end
	if #parts > 0 then
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end)
