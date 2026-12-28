-- Simple placeholder movement: legs step, wings flap, tails sway, heads bob.
-- ModuleScript "CreatureMotion". Call it from a LocalScript: CreatureMotion.play(model)
-- Set the model's "Moving" attribute to true while it walks. Returns a function that stops it.
local RunService = game:GetService("RunService")
local CreatureMotion = {}

local function pose(name, t, moving)
	-- Glow and glass pieces already follow the part they are attached to.
	if name:match("Glow$") or name:match("Glass$") then return nil end
	local side = name:match("([LR])%d*$")
	local sign = side == "R" and -1 or 1
	local digit = tonumber(name:match("(%d+)$")) or 0
	if name:match("^Leg") then
		if not moving then return nil end
		local phase = (side == "R" and math.pi or 0) + (name:match("^LegB") and math.pi or 0) + digit * math.pi
		local swing = math.sin(t * 9 + phase) * 0.5
		if digit > 0 then return CFrame.Angles(0, swing * 0.6, 0) end
		return CFrame.Angles(swing, 0, 0)
	elseif name:match("^Arm") then
		return CFrame.Angles(math.sin(t * (moving and 9 or 1.5) + (side == "L" and math.pi or 0)) * (moving and 0.4 or 0.05), 0, 0)
	elseif name:match("^Wing") or name:match("^Tip") or name:match("^Fin") then
		return CFrame.Angles(0, 0, sign * math.sin(t * (moving and 12 or 5)) * 0.45)
	elseif name:match("^Tail") or name:match("^Body%d") or name:match("^Stem") then
		return CFrame.Angles(0, math.sin(t * 3 - digit * 0.7) * 0.15, 0)
	elseif name == "Head" then
		return CFrame.Angles(math.sin(t * 2) * 0.05, 0, 0)
	elseif name == "Drill" then
		return CFrame.Angles(0, 0, t * 14)
	end
	return nil
end

function CreatureMotion.play(model)
	local motors = {}
	for _, item in model:GetDescendants() do
		if item:IsA("Motor6D") then table.insert(motors, item) end
	end
	local start = os.clock() - math.random() * 5
	local connection
	connection = RunService.PreSimulation:Connect(function()
		if not model.Parent then
			connection:Disconnect()
			return
		end
		local t, moving = os.clock() - start, model:GetAttribute("Moving")
		for _, motor in motors do
			motor.Transform = pose(motor.Name, t, moving) or CFrame.new()
		end
	end)
	return function() connection:Disconnect() end
end

return CreatureMotion
