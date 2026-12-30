-- Tanks (ModuleScript, ServerScriptService). Player bases with six tanks, ten levels each.
-- Level 1 holds 3 fish and every level adds one, so level 10 (the Monster Pond) holds 12.
--
--   local base = Tanks.newBase(CFrame.new(0, 0, 200))
--   Tanks.setLevel(base, 1, 4)                  -- tank 1 becomes the Castle Tank, fish stay in
--   Tanks.addFish(base, 1, "Megalodon", "Golden") -- returns nil when the tank is full
--   Tanks.removeFish(base, 1, fishModel)
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TankData = require(ReplicatedStorage:WaitForChild("TankData"))
local Models = ReplicatedStorage:WaitForChild("Models")

local Tanks = {}
Tanks.Levels = TankData.levels
Tanks.Textures = {} -- Tanks.Textures.Megalodon = { Golden = "rbxassetid://..." } from the *_Mini_*.png files

local function pane(info, cf, parent)
	local lo, hi = info.lo, info.hi
	local p = Instance.new("Part")
	p.Name = info.kind
	p.Size = Vector3.new(hi[1] - lo[1], hi[2] - lo[2], hi[3] - lo[3])
	p.CFrame = cf * CFrame.new((lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2, (lo[3] + hi[3]) / 2)
	p.Anchored = true
	p.CanCollide = info.kind == "glass"
	p.CastShadow = false
	if info.kind == "glass" then
		p.Material = Enum.Material.Glass
		p.Transparency = 0.85
		p.Color = Color3.fromRGB(225, 247, 255)
	else
		p.Material = Enum.Material.SmoothPlastic
		p.Transparency = 0.8
		p.Color = Color3.fromRGB(53, 184, 255)
	end
	p.Parent = parent
end

-- Tells every client how many fish share the tank, so they stay evenly spaced.
local function renumber(tank)
	for i, fish in tank.fish do
		fish:SetAttribute("Index", i - 1)
		fish:SetAttribute("Count", #tank.fish)
	end
end

local function fit(tank, fish)
	local swim = Tanks.Levels[tank.level].swim
	local info = TankData.fish[fish:GetAttribute("Creature")]
	fish:ScaleTo(swim.fish / info.length)
	fish:SetAttribute("Level", tank.level)
	fish:SetAttribute("Tank", tank.cframe)
	fish:PivotTo(tank.cframe * CFrame.new(0, (swim.lo[2] + swim.hi[2]) / 2, (swim.lo[3] + swim.hi[3]) / 2))
end

function Tanks.newBase(cf)
	local folder = Instance.new("Folder")
	folder.Name = "Base"
	local ground = Models[TankData.base.model]:Clone()
	ground:PivotTo(cf)
	ground.Parent = folder
	folder.Parent = workspace
	local base = { folder = folder, cframe = cf, tanks = {}, spots = {} }
	local function place(info)
		local at = cf * CFrame.new(info.x, TankData.base.ground, info.z) * CFrame.Angles(0, math.rad(info.yaw), 0)
		local stand = Models[info.stand.model]:Clone()
		stand:PivotTo(at)
		stand.Parent = folder
		return at, stand
	end
	-- base.spots.robux and base.spots.training: free areas either side of the lane entrance
	for name, info in TankData.spots do
		local at, stand = place(info)
		base.spots[name] = { cframe = at, stand = stand, item = info.item, stations = info.stations }
	end
	for i, pad in TankData.pads do
		local at = place(pad)
		base.tanks[i] = { cframe = at, level = 0, fish = {} }
		Tanks.setLevel(base, i, 1)
	end
	return base
end

function Tanks.setLevel(base, slot, level)
	local tank = base.tanks[slot]
	local info = Tanks.Levels[level]
	if not info or #tank.fish > info.capacity then
		return false
	end
	if tank.model then
		tank.model:Destroy()
	end
	local model = Models[info.model]:Clone()
	model:PivotTo(tank.cframe)
	for _, p in info.panes do
		pane(p, tank.cframe, model)
	end
	model.Parent = base.folder
	tank.model = model
	tank.level = level
	for _, fish in tank.fish do
		fit(tank, fish)
	end
	return true
end

function Tanks.capacity(base, slot)
	return Tanks.Levels[base.tanks[slot].level].capacity
end

local function clone(creature, mutation)
	local info = TankData.fish[creature]
	local fish = Models[info.model]:Clone()
	fish:SetAttribute("Creature", creature)
	fish:SetAttribute("Mutation", mutation or "None")
	local texture = mutation and Tanks.Textures[creature] and Tanks.Textures[creature][mutation]
	for _, p in fish:GetDescendants() do
		if p:IsA("MeshPart") then
			local hex = string.match(p.Name, "_Glow_(%x%x%x%x%x%x)")
			if hex and mutation and info.glow[hex] and info.glow[hex][mutation] then
				p.Color = Color3.fromHex(info.glow[hex][mutation])
			elseif not hex and texture then
				p.TextureID = texture
			end
		end
	end
	return fish
end

-- A light copy of a creature for display, length studs long. Not counted in any tank.
function Tanks.display(creature, mutation, length)
	local model = clone(creature, mutation)
	model:ScaleTo(length / TankData.fish[creature].length)
	return model
end

function Tanks.addFish(base, slot, creature, mutation)
	local tank = base.tanks[slot]
	if #tank.fish >= Tanks.capacity(base, slot) then
		return nil
	end
	local fish = clone(creature, mutation)
	table.insert(tank.fish, fish)
	fit(tank, fish)
	renumber(tank)
	fish.Parent = base.folder
	CollectionService:AddTag(fish, "TankFish")
	return fish
end

function Tanks.removeFish(base, slot, fish)
	local tank = base.tanks[slot]
	local i = table.find(tank.fish, fish)
	if i then
		table.remove(tank.fish, i)
		fish:Destroy()
		renumber(tank)
	end
end

return Tanks
