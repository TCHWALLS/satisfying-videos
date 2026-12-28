-- Builds a jointed creature from the imported meshes.
-- ModuleScript "CreatureRig" in ReplicatedStorage, next to "CreatureData" and the "Creatures" folder.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CreatureData = require(ReplicatedStorage:WaitForChild("CreatureData"))

local CreatureRig = {}

-- cframe is the point on the ground where the creature stands.
function CreatureRig.new(name, cframe)
	local data = assert(CreatureData.ByName[name], "Unknown creature: " .. tostring(name))
	local folder = ReplicatedStorage:WaitForChild("Creatures")
	local model = Instance.new("Model")
	model.Name = name
	local parts, scale, rootName = {}, 1, nil

	for partName, joint in data.joints do
		local source = folder:FindFirstChild(name .. "_" .. partName, true)
		assert(source, "Missing mesh: " .. name .. "_" .. partName)
		parts[partName] = source:Clone()
		if not joint.parent then
			rootName = partName
			scale = source.Size.Y / joint.size.Y
		end
	end

	local base = data.joints[rootName]
	local root = Instance.new("Part")
	root.Name = "HumanoidRootPart"
	root.Size = Vector3.new(1, 1, 1)
	root.Transparency = 1
	root.CanCollide = false
	root.Anchored = true
	root.CFrame = cframe * CFrame.new(base.pivot * scale)
	root.Parent = model
	model.PrimaryPart = root

	for partName, joint in data.joints do
		local part = parts[partName]
		part.Name = partName
		part.Anchored = false
		part.CanCollide = false
		part.Massless = true
		part.CFrame = cframe * CFrame.new(joint.centre * scale)
		if joint.glow then
			part.TextureID = ""
			local surface = part:FindFirstChildOfClass("SurfaceAppearance")
			if surface then surface:Destroy() end
			part.Material = Enum.Material.Neon
			part.Color = joint.glow
		elseif partName:match("Glass$") then
			part.Transparency = 0.5
		end
		part.Parent = model

		local motor = Instance.new("Motor6D")
		motor.Name = partName
		motor.Part0 = joint.parent and parts[joint.parent] or root
		motor.Part1 = part
		local from = joint.parent and data.joints[joint.parent].centre or base.pivot
		motor.C0 = CFrame.new((joint.pivot - from) * scale)
		motor.C1 = CFrame.new((joint.pivot - joint.centre) * scale)
		motor.Parent = part
	end

	-- Mounts get a Seat where the rider sits.
	if data.seat then
		local seat = Instance.new("Seat")
		seat.Name = "RiderSeat"
		seat.Size = Vector3.new(1.4, 0.2, 1.4)
		seat.Transparency = 1
		seat.CanCollide = false
		seat.Massless = true
		seat.CFrame = cframe * CFrame.new(data.seat * scale)
		seat.Parent = model
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = parts[rootName]
		weld.Part1 = seat
		weld.Parent = seat
	end

	local controller = Instance.new("AnimationController")
	controller.Parent = model
	Instance.new("Animator").Parent = controller
	model:SetAttribute("CreatureId", data.id)
	model:SetAttribute("Moving", false)
	return model
end

return CreatureRig
