-- Dresses Roblox's own R15 character as one of the townsfolk.
-- ModuleScript "Townsfolk" in ReplicatedStorage, next to "TownsfolkData", the "TownsfolkOutfits"
-- folder, and "TownsfolkRig": the R15 rig from Studio's Rig Builder that you want everyone to use.
-- Call it from a server Script.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TownsfolkData = require(ReplicatedStorage:WaitForChild("TownsfolkData"))

local Townsfolk = {}

-- Roblox's standard R15 animations. Swap these for your own if you like.
Townsfolk.Animations = {
	idle = "rbxassetid://507766388",
	walk = "rbxassetid://507777826",
}

-- Body part sizes the outfits were modelled on. Other body sizes are scaled from these.
local FITTED = {
	Head = Vector3.new(1.2, 1.2, 1.2),
	UpperTorso = Vector3.new(2, 1.6, 1),
	LowerTorso = Vector3.new(2, 0.4, 1),
}

local COLOR_OF = {
	Head = "skin", UpperTorso = "shirt", LowerTorso = "pants",
	UpperArm = "shirt", LowerArm = "cuffs", Hand = "hands",
	UpperLeg = "pants", LowerLeg = "pants", Foot = "boots",
}

local function fit(rig, bodyPart)
	local size = bodyPart.Size
	local fitted = FITTED[bodyPart.Name]
	if bodyPart.Name == "Head" then
		local top = bodyPart:FindFirstChild("HatAttachment")
		local face = bodyPart:FindFirstChild("FaceFrontAttachment")
		local y = top and top.Position.Y / 0.6 or size.Y / fitted.Y
		local z = face and -face.Position.Z / 0.6 or size.Z / fitted.Z
		return Vector3.new(z, y, z)
	elseif fitted then
		-- The hips are thin, so take the height of skirts and belts from the chest.
		local chest = rig:FindFirstChild("UpperTorso")
		return Vector3.new(size.X / fitted.X, (chest or bodyPart).Size.Y / (chest and 1.6 or fitted.Y), size.Z / fitted.Z)
	end
	return Vector3.one * ((size.X + size.Z) / 2)
end

local function playAnimations(humanoid)
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = humanoid
	end
	local tracks = {}
	for name, id in Townsfolk.Animations do
		local animation = Instance.new("Animation")
		animation.AnimationId = id
		tracks[name] = animator:LoadAnimation(animation)
		tracks[name].Looped = true
	end
	tracks.idle:Play()
	humanoid.Running:Connect(function(speed)
		if speed > 0.5 then
			if not tracks.walk.IsPlaying then tracks.walk:Play(0.2) end
			tracks.walk:AdjustSpeed(speed / 16)
		else
			tracks.walk:Stop(0.2)
		end
	end)
end

-- cframe is the point on the ground where the person stands.
function Townsfolk.new(name, cframe)
	local data = assert(TownsfolkData.ByName[name], "Unknown townsperson: " .. tostring(name))
	local template = ReplicatedStorage:FindFirstChild("TownsfolkRig")
	assert(template, "Add an R15 rig from Rig Builder to ReplicatedStorage and name it TownsfolkRig")
	local outfits = ReplicatedStorage:WaitForChild("TownsfolkOutfits")
	local rig = template:Clone()
	local humanoid = rig:FindFirstChildOfClass("Humanoid")
	local root = rig:FindFirstChild("HumanoidRootPart")
	assert(humanoid and root and rig:FindFirstChild("UpperTorso"), "TownsfolkRig must be an R15 rig")
	rig.Name = name
	humanoid.DisplayName = data.displayName

	for _, item in rig:GetChildren() do
		if item:IsA("Accessory") or item:IsA("Clothing") or item:IsA("ShirtGraphic") or item:IsA("BodyColors") then
			item:Destroy()
		elseif item:IsA("BasePart") then
			local colorName = COLOR_OF[item.Name] or COLOR_OF[item.Name:gsub("^Left", ""):gsub("^Right", "")]
			if colorName then item.Color = data.colors[colorName] end
			item.Anchored = false
		end
	end

	for gearName, gear in data.gear do
		local source = outfits:FindFirstChild(name .. "_" .. gearName, true)
		assert(source, "Missing mesh: " .. name .. "_" .. gearName)
		local bodyPart = assert(rig:FindFirstChild(gear.bodyPart), "Rig has no " .. gear.bodyPart)
		local scale = fit(rig, bodyPart)
		local piece = source:Clone()
		piece.Name = gearName .. "Outfit"
		piece.Size = gear.size * scale
		piece.CFrame = bodyPart.CFrame * CFrame.new(gear.offset * scale)
		piece.Anchored = false
		piece.CanCollide = false
		piece.Massless = true
		if gear.glow then
			piece.TextureID = ""
			local surface = piece:FindFirstChildOfClass("SurfaceAppearance")
			if surface then surface:Destroy() end
			piece.Material = Enum.Material.Neon
			piece.Color = gear.glow
		end
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = bodyPart
		weld.Part1 = piece
		weld.Parent = piece
		piece.Parent = rig
	end

	rig:SetAttribute("TownsfolkId", data.id)
	rig.PrimaryPart = root
	rig:PivotTo(cframe * CFrame.new(0, humanoid.HipHeight + root.Size.Y / 2, 0))
	rig.Parent = workspace
	playAnimations(humanoid)
	return rig
end

return Townsfolk
