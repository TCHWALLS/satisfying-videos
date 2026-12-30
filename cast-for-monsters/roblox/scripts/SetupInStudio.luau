-- Run once in Studio (edit mode) after importing the .glb files into Workspace. Safe to run again after importing more:
--   require(game.ServerStorage.SetupInStudio:Clone())
-- or paste this whole file into the Command Bar. Then run CheckInStudio the same way.
-- Anchors everything, makes the glowing bricks Neon, lines the ten zones up,
-- adds the water, the black outline and the bloom, and stores every creature in ReplicatedStorage.Creatures.
local WATER = { "25E0F0", "2FF0D8", "22C98A", "1450E8", "1FA08C", "5FD0F8", "8AE01F", "FFA01F", "2FE0D0", "6A3BF0" }
local LENGTH = 150
local RigData = require(game:GetService("ReplicatedStorage"):WaitForChild("RigData"))
local ZONES = RigData._order

-- The Importer wraps every glTF mesh in a Model of its own and adds "_Node" to one of the two names.
-- This puts the meshes straight into the model under their real names, plainly textured and facing the designed way.
local function tidy(model)
	local first = nil
	for _, part in model:GetDescendants() do
		if part:IsA("MeshPart") then
			part.Name = string.gsub(part.Name, "_Node$", "")
			part.Parent = model
			first = first or part
			local skin = part:FindFirstChildOfClass("SurfaceAppearance")
			if skin then
				pcall(function()
					part.TextureID = skin.ColorMap
				end)
				skin:Destroy()
			end
		end
	end
	for _, child in model:GetChildren() do
		if child:IsA("Model") then
			child:Destroy()
		end
	end
	if first then
		model:PivotTo(first.CFrame.Rotation:Inverse() * model:GetPivot())
	end
end

local function imported(name)
	local model = workspace:FindFirstChild(name) or workspace:FindFirstChild(name .. "_Node") or workspace:FindFirstChild(name .. ".glb")
	if model and model:IsA("Model") and not model:GetAttribute("Placed") then
		model.Name = name
		tidy(model)
	end
	return model
end

-- Rescales an import to its designed size, using one mesh whose real size is known.
local function fixScale(model, meshName, size)
	local part = model:FindFirstChild(meshName, true)
	if not part then
		warn(model.Name .. ": mesh " .. meshName .. " not found. Import with meshes kept separate.")
		return nil
	end
	local ratio = Vector3.new(size[1], size[2], size[3]).Magnitude / part.Size.Magnitude
	if math.abs(ratio - 1) > 0.01 then
		model:ScaleTo(model:GetScale() * ratio)
	end
	return part
end

local function prepare(model, collide)
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") then
			p.Anchored = true
			p.CanCollide = collide and string.match(p.Name, "^Ground") ~= nil
			local hex = string.match(p.Name, "_Glow_(%x%x%x%x%x%x)")
			if hex then
				p.Material = Enum.Material.Neon
				p.Color = Color3.fromHex(hex)
				p.CastShadow = false
			end
			if p:IsA("MeshPart") and p.CanCollide then
				p.CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition
			end
		end
	end
end

-- Zones: line each one up so it starts where the previous one ends.
for i, name in ZONES do
	local zone = imported(name)
	if zone and not zone:GetAttribute("Placed") then
		prepare(zone, true)
		local info = RigData._zones[name]
		local ground = fixScale(zone, "Ground_1", info.size)
		if ground then
			local c = info.center
			local goal = Vector3.new(c[1], c[2], c[3] - (i - 1) * LENGTH)
			zone:PivotTo(zone:GetPivot() + (goal - ground.Position))
		end
		zone:SetAttribute("Placed", true)
		local water = Instance.new("Part")
		water.Name = "Water"
		water.Size = Vector3.new(60, 0.4, LENGTH)
		water.Position = Vector3.new(0, -0.2, -(i - 0.5) * LENGTH)
		water.Anchored = true
		water.CanCollide = false
		water.Material = Enum.Material.Glass
		water.Transparency = 0.35
		water.Color = Color3.fromHex(WATER[i])
		water.Parent = zone
	end
end
local creatures = game:GetService("ReplicatedStorage"):FindFirstChild("Creatures") or Instance.new("Folder")
creatures.Name = "Creatures"
creatures.Parent = game:GetService("ReplicatedStorage")
for name in RigData do
	local model = string.sub(name, 1, 1) ~= "_" and imported(name)
	if model and not model:GetAttribute("Creature") then
		prepare(model, false)
		for _, info in RigData[name].meshes do
			if info.name == "Body_1" then
				fixScale(model, "Body_1", info.size)
			end
		end
		local outline = Instance.new("Highlight")
		outline.Name = "Outline"
		outline.FillTransparency = 1
		outline.OutlineColor = Color3.new(0, 0, 0)
		outline.OutlineTransparency = 0
		outline.DepthMode = Enum.HighlightDepthMode.Occluded
		outline.Parent = model
		model:SetAttribute("Creature", name)
		model.Parent = creatures
	end
end

-- Base, tanks and tank fish: resize, set the pivot to the design origin and store as templates.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local dataModule = ReplicatedStorage:FindFirstChild("TankData")
if dataModule then
	local TankData = require(dataModule)
	local store = ReplicatedStorage:FindFirstChild("Models") or Instance.new("Folder")
	store.Name = "Models"
	store.Parent = ReplicatedStorage
	local function template(info, collide)
		local model = imported(info.model)
		if not model then
			return
		end
		prepare(model, collide)
		local part = fixScale(model, info.ref.mesh, info.ref.size)
		if part then
			local c = info.ref.center
			model.PrimaryPart = nil
			model.WorldPivot = CFrame.new(part.Position - Vector3.new(c[1], c[2], c[3]))
			model.Parent = store
		end
	end
	for _, info in TankData.hub do
		template(info, true)
	end
	for _, pad in TankData.pads do
		template(pad.stand, true)
	end
	for _, info in TankData.levels do
		template(info, false)
	end
	for _, info in TankData.fish do
		template(info, false)
	end
	local CastData = require(ReplicatedStorage:WaitForChild("CastData"))
	for _, info in CastData.gyms do
		template(info, false)
	end
	for _, info in CastData.rods do
		template(info, false)
	end
	for _, info in require(ReplicatedStorage:WaitForChild("ShopData")).icons do
		template(info, false)
	end
	local MoveData = require(ReplicatedStorage:WaitForChild("MoveData"))
	for _, info in MoveData.props do
		template(info, false)
	end
	for _, move in MoveData.moves do
		if move.mover then
			template(move.mover, false)
		end
	end
end

-- Punchy lighting: neon that blooms and saturated colour. Skies per zone are in ZoneMood.
local Lighting = game:GetService("Lighting")
local function effect(class, props)
	local e = Lighting:FindFirstChildOfClass(class) or Instance.new(class)
	for key, value in props do
		e[key] = value
	end
	e.Parent = Lighting
end
effect("BloomEffect", { Intensity = 0.9, Size = 26, Threshold = 1.1 })
effect("ColorCorrectionEffect", { Saturation = 0.18, Contrast = 0.08, Brightness = 0.02 })
effect("Atmosphere", { Density = 0.25, Offset = 0.1 })
Lighting.Brightness = 3
Lighting.OutdoorAmbient = Color3.fromRGB(150, 150, 165)
Lighting.EnvironmentDiffuseScale = 0.5
Lighting.EnvironmentSpecularScale = 0.2
print("Cast for Monsters: setup done")
return true
