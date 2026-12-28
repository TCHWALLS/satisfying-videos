-- Builds landmarks out of the block and object sets.
-- ModuleScript "Landmarks" in ReplicatedStorage, next to "LandmarkData" and the "Blocks" and "Objects" folders.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local LandmarkData = require(ReplicatedStorage:WaitForChild("LandmarkData"))

local Landmarks = {}
local CELL = LandmarkData.Cell

-- Calls visit(blockName, x, y, z) for every block. Use this to write a landmark into your own world grid.
function Landmarks.eachBlock(name, visit)
	local data = assert(LandmarkData.ByName[name], "Unknown landmark: " .. tostring(name))
	for _, run in data.blocks do
		for i = 0, run[4] - 1 do
			visit(data.palette[run[5]], run[1] + i, run[2], run[3])
		end
	end
end

local function findObject(name)
	local body = ReplicatedStorage:WaitForChild("Objects"):FindFirstChild(name, true)
	assert(body and body:IsA("Model"), "Missing object model: " .. name)
	return body
end

-- cframe is the ground under the landmark's middle cell. Line it up with your 4-stud grid and
-- turn it only in 90 degree steps, so the blocks stay on the grid.
function Landmarks.build(name, cframe, parent)
	local blocks = ReplicatedStorage:WaitForChild("Blocks")
	local model = Instance.new("Model")
	model.Name = name
	local sources, count = {}, 0
	Landmarks.eachBlock(name, function(blockName, x, y, z)
		local source = sources[blockName] or blocks:FindFirstChild(blockName, true)
		assert(source, "Missing block: " .. blockName)
		sources[blockName] = source
		local block = source:Clone()
		local nudge = LandmarkData.Nudge[blockName] or Vector3.new(0, 0, 0)
		block.CFrame = cframe * CFrame.new(Vector3.new(x * CELL, (y + 0.5) * CELL, z * CELL) + nudge)
		block.Anchored = true
		block.Parent = model
		count += 1
		if count % 400 == 0 then task.wait() end
	end)
	for _, item in LandmarkData.ByName[name].objects do
		local object = findObject(item.name):Clone()
		local box = object:GetBoundingBox()
		local target = cframe * CFrame.new(item.centre) * CFrame.Angles(0, math.rad(item.turn), 0)
		object:PivotTo(target * box:Inverse() * object:GetPivot())
		object.Parent = model
	end
	model.Parent = parent or workspace
	return model
end

return Landmarks
