-- Puts armor, wings, boots, accessories and boss masks on an R15 character.
-- ModuleScript "Wearables" in ReplicatedStorage, next to "WearableData" and the "WearableModels" folder.
-- Call equip and unequip from a server Script. Call flap from a LocalScript.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local WearableData = require(ReplicatedStorage:WaitForChild("WearableData"))

local Wearables = {}

-- Body part sizes the pieces were modelled on. Other body sizes are scaled from these.
local FITTED = {
	UpperTorso = Vector3.new(2, 1.6, 1), LowerTorso = Vector3.new(2, 0.4, 1),
	UpperArm = Vector3.new(1, 1.1, 1), LowerArm = Vector3.new(1, 1, 1),
	UpperLeg = Vector3.new(1, 1.1, 1), LowerLeg = Vector3.new(1, 1, 1),
}

local function fit(character, bodyPart)
	local size = bodyPart.Size
	if bodyPart.Name == "Head" then
		local top = bodyPart:FindFirstChild("HatAttachment")
		local face = bodyPart:FindFirstChild("FaceFrontAttachment")
		local y = top and top.Position.Y / 0.6 or size.Y / 1.2
		local z = face and -face.Position.Z / 0.6 or size.Z / 1.2
		return Vector3.new(z, y, z)
	end
	local fitted = FITTED[bodyPart.Name:gsub("^Left", ""):gsub("^Right", "")]
	if bodyPart.Name == "LowerTorso" then
		-- The hips are thin, so take the height of skirts and belts from the chest.
		return Vector3.new(size.X / 2, character.UpperTorso.Size.Y / 1.6, size.Z)
	elseif fitted then
		return Vector3.new(size.X / fitted.X, size.Y / fitted.Y, size.Z / fitted.Z)
	end
	return Vector3.new(1, 1, 1) * ((size.X + size.Z) / 2)
end

-- Takes off whatever is in a slot: Head, Torso, Legs, Back, Feet, Shield, Ring, Neck, Hands, Waist or Face.
function Wearables.unequip(character, slot)
	local old = character:FindFirstChild("Worn" .. slot)
	if old then old:Destroy() end
end

function Wearables.equip(character, name)
	local data = assert(WearableData.ByName[name], "Unknown wearable: " .. tostring(name))
	Wearables.unequip(character, data.slot)
	local folder = ReplicatedStorage:WaitForChild("WearableModels")
	local worn = Instance.new("Folder")
	worn.Name = "Worn" .. data.slot
	for gearName, gear in data.gear do
		local source = folder:FindFirstChild(name .. "_" .. gearName, true)
		assert(source, "Missing mesh: " .. name .. "_" .. gearName)
		local bodyPart = assert(character:FindFirstChild(gear.bodyPart), "Character has no " .. gear.bodyPart)
		local scale = fit(character, bodyPart)
		local piece = source:Clone()
		piece.Name = gearName
		piece.Size = gear.size * scale
		piece.CFrame = bodyPart.CFrame * CFrame.new(gear.offset * scale)
		piece.Anchored = false
		piece.CanCollide = false
		piece.CanQuery = false
		piece.Massless = true
		if gear.glow then
			piece.TextureID = ""
			local surface = piece:FindFirstChildOfClass("SurfaceAppearance")
			if surface then surface:Destroy() end
			piece.Material = Enum.Material.Neon
			piece.Color = gear.glow
		end
		local joint = Instance.new(gear.motor and "Motor6D" or "WeldConstraint")
		if gear.motor then
			joint.Name = gear.motor
			joint.C0 = CFrame.new(gear.pivot * scale)
			joint.C1 = CFrame.new((gear.pivot - gear.offset) * scale)
		end
		joint.Part0 = bodyPart
		joint.Part1 = piece
		joint.Parent = piece
		piece.Parent = worn
	end
	worn:SetAttribute("WearableId", data.id)
	worn.Parent = character
	return worn
end

-- setName is a metal ("Copper" ... "Voidglass") or a class set ("Starweaver" ...).
function Wearables.equipSet(character, setName)
	for _, name in assert(WearableData.Sets[setName], "Unknown set: " .. tostring(setName)) do
		Wearables.equip(character, name)
	end
end

-- Flaps the wings on a character. Set the character's "Flying" attribute to flap harder.
-- Returns a function that stops it.
function Wearables.flap(character)
	local connection
	connection = RunService.PreSimulation:Connect(function()
		if not character.Parent then
			connection:Disconnect()
			return
		end
		local back = character:FindFirstChild("WornBack")
		if not back then return end
		local flying = character:GetAttribute("Flying")
		local angle = math.sin(os.clock() * (flying and 14 or 2)) * (flying and 0.6 or 0.12)
		for _, item in back:GetDescendants() do
			if item:IsA("Motor6D") then
				item.Transform = CFrame.Angles(0, item.Name == "WingL" and angle or -angle, 0)
			end
		end
	end)
	return function() connection:Disconnect() end
end

return Wearables
