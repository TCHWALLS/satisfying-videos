-- Tanks (ModuleScript, ServerScriptService). Six player plots around the lane, one tank each, ten levels.
-- Level 1 holds 3 fish and every level adds one, so level 10 (the Monster Pond) holds 12.
--
--   local hub = Tanks.newHub(CFrame.new())
--   local slot = Tanks.claim(hub, player)          -- 1 to 6
--   Tanks.setLevel(hub, slot, 4)                   -- becomes the Castle Tank, fish stay in
--   Tanks.setGym(hub, slot, 3)                     -- training zone level
--   Tanks.addFish(hub, slot, "Megalodon", "Golden") -- returns nil when the tank is full
--   Tanks.removeFish(hub, slot, fishModel)
--   Tanks.show(hub, slot, { { "Tuna", "Golden" }, ... })  -- makes the tank hold exactly these
--   Tanks.place(hub, slot, "station")              -- CFrame of that player's training circle
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TankData = require(ReplicatedStorage:WaitForChild("TankData"))
local CastData = require(ReplicatedStorage:WaitForChild("CastData"))
local MoveData = require(ReplicatedStorage:WaitForChild("MoveData"))
local Models = ReplicatedStorage:WaitForChild("Models")

local Tanks = {}
Tanks.Levels = TankData.levels
Tanks.Textures = require(ReplicatedStorage:WaitForChild("TextureIds")).mini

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
local fit
local function renumber(tank)
	for i, fish in tank.fish do
		fish:SetAttribute("Index", i - 1)
		fish:SetAttribute("Count", #tank.fish)
		fit(tank, fish)
	end
end

-- More fish than the tank was built for (Bigger Tank, special fish) swim a little smaller, so nobody bumps into anybody.
function fit(tank, fish)
	local swim = Tanks.Levels[tank.level].swim
	local info = TankData.fish[fish:GetAttribute("Creature")]
	local tight = math.min(1, Tanks.Levels[tank.level].capacity / math.max(1, #tank.fish))
	fish:ScaleTo(swim.fish * tight / info.length)
	fish:SetAttribute("Level", tank.level)
	fish:SetAttribute("Tank", tank.cframe)
	fish:PivotTo(tank.cframe * CFrame.new(0, (swim.lo[2] + swim.hi[2]) / 2, (swim.lo[3] + swim.hi[3]) / 2))
end

-- One hub per server: shared ground plus six plots. A plot has no tank until Tanks.claim gives it to a player.
function Tanks.newHub(cf)
	local folder = Instance.new("Folder")
	folder.Name = "Hub"
	for _, info in TankData.hub do
		local ground = Models[info.model]:Clone()
		ground:PivotTo(cf)
		ground.Parent = folder
	end
	folder.Parent = workspace
	local hub = { folder = folder, cframe = cf, tanks = {} }
	for i, pad in TankData.pads do
		local at = cf * CFrame.new(pad.x, TankData.ground, pad.z) * CFrame.Angles(0, math.rad(pad.yaw), 0)
		local stand = Models[pad.stand.model]:Clone()
		stand:PivotTo(at)
		stand.Parent = folder
		local floor = Instance.new("Part") -- solid ground under the training zone, whatever its level
		floor.Name = "TrainingFloor"
		floor.Size = Vector3.new(18, 1, 26)
		floor.CFrame = at * CFrame.new(-20, -0.5, -18)
		floor.Transparency = 1
		floor.Anchored = true
		floor.Parent = folder
		hub.tanks[i] = { cframe = at, level = 0, fish = {} }
		Tanks.setGym(hub, i, 1)
	end
	return hub
end

-- Gives the player the first free plot and returns its number, or nil when all six are taken.
function Tanks.claim(hub, player)
	for slot, tank in hub.tanks do
		if not tank.owner then
			tank.owner = player
			Tanks.setLevel(hub, slot, 1)
			return slot
		end
	end
	return nil
end

-- Empties a plot when its player leaves.
function Tanks.release(hub, slot)
	local tank = hub.tanks[slot]
	for _, fish in tank.fish do
		fish:Destroy()
	end
	tank.fish = {}
	if tank.model then
		tank.model:Destroy()
	end
	tank.model, tank.owner, tank.level, tank.extra = nil, nil, 0, nil
	Tanks.setGym(hub, slot, 1)
end

-- Where something stands in a plot: "item" (paid item), "station" (training), "upgrade" or "collect".
function Tanks.place(hub, slot, name)
	local at = TankData.yard[name]
	return hub.tanks[slot].cframe * CFrame.new(at[1], at[2], at[3])
end

-- Swaps the training zone in the front right of a plot, levels 1 to 10.
function Tanks.setGym(hub, slot, level)
	local tank = hub.tanks[slot]
	if tank.gym then
		tank.gym:Destroy()
	end
	local gym = Models[CastData.gyms[level].model]:Clone()
	gym.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	gym:PivotTo(tank.cframe)
	local mover = MoveData.moves[level].mover -- the moving machine, driven by TrainingAnimator
	if mover then
		local machine = Models[mover.model]:Clone()
		machine.Name = "Mover"
		machine:PivotTo(tank.cframe)
		if mover.kind == "flash" then
			for _, part in machine:GetDescendants() do
				if part:IsA("BasePart") then
					part.Transparency = 1
				end
			end
		end
		machine.Parent = gym
	end
	gym:SetAttribute("Plot", slot)
	gym:SetAttribute("Level", level)
	CollectionService:AddTag(gym, "TrainingZone")
	gym.Parent = hub.folder
	tank.gym = gym
end

function Tanks.setLevel(hub, slot, level)
	local tank = hub.tanks[slot]
	local info = Tanks.Levels[level]
	if not info or #tank.fish > info.capacity + (tank.extra or 0) then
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
	model.Parent = hub.folder
	tank.model = model
	tank.level = level
	for _, fish in tank.fish do
		fit(tank, fish)
	end
	return true
end

function Tanks.capacity(hub, slot)
	return Tanks.Levels[hub.tanks[slot].level].capacity + (hub.tanks[slot].extra or 0)
end

local function clone(creature, mutation)
	local info = TankData.fish[creature]
	local fish = Models[info.model]:Clone()
	fish.ModelStreamingMode = Enum.ModelStreamingMode.Persistent -- clients animate it, so it must always be whole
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

function Tanks.addFish(hub, slot, creature, mutation)
	local tank = hub.tanks[slot]
	if #tank.fish >= Tanks.capacity(hub, slot) then
		return nil
	end
	local fish = clone(creature, mutation)
	table.insert(tank.fish, fish)
	renumber(tank)
	fish.Parent = hub.folder
	CollectionService:AddTag(fish, "TankFish")
	return fish
end

-- Makes the tank hold exactly these fish, keeping the models that are already right.
function Tanks.show(hub, slot, list)
	local tank = hub.tanks[slot]
	tank.extra = math.max(0, #list - Tanks.Levels[tank.level].capacity)
	local spare = table.clone(tank.fish)
	local missing = {}
	for _, want in list do
		local found = nil
		for i, fish in spare do
			if fish:GetAttribute("Creature") == want[1] and fish:GetAttribute("Mutation") == (want[2] or "None") then
				found = i
				break
			end
		end
		if found then
			table.remove(spare, found)
		else
			table.insert(missing, want)
		end
	end
	for _, fish in spare do
		Tanks.removeFish(hub, slot, fish)
	end
	for _, want in missing do
		Tanks.addFish(hub, slot, want[1], want[2])
	end
end

function Tanks.removeFish(hub, slot, fish)
	local tank = hub.tanks[slot]
	local i = table.find(tank.fish, fish)
	if i then
		table.remove(tank.fish, i)
		fish:Destroy()
		renumber(tank)
	end
end

return Tanks
