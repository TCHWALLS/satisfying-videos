-- Run in Studio after SetupInStudio:  print(require(game.ServerStorage.CheckInStudio:Clone()))
-- Lists everything that is missing or imported the wrong way. "0 problems" means the game is ready to press Play.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local problems = {}
local function problem(text)
	table.insert(problems, text)
end

local function data(name)
	local module = ReplicatedStorage:FindFirstChild(name)
	if not module then
		problem("script missing: ReplicatedStorage." .. name)
		return nil
	end
	return require(module)
end
local RigData, TankData, CastData, MoveData, ShopData = data("RigData"), data("TankData"), data("CastData"), data("MoveData"), data("ShopData")
for _, name in { "CreatureAnimator", "CatchMoves", "CatchData", "CatchRules", "CatchAnimator", "Mutations", "TextureIds", "Casting", "ShopIds", "GameUI" } do
	if not ReplicatedStorage:FindFirstChild(name) then
		problem("script missing: ReplicatedStorage." .. name)
	end
end
for _, name in { "Tanks", "Training", "Catch", "Profiles", "Shop", "Game" } do
	if not game:GetService("ServerScriptService"):FindFirstChild(name) then
		problem("script missing: ServerScriptService." .. name)
	end
end
local starter = game:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
for _, name in { "CastClient", "TankFish", "TrainingAnimator", "ZoneMood" } do
	if not starter or not starter:FindFirstChild(name) then
		problem("script missing: StarterPlayerScripts." .. name)
	end
end
if not (RigData and TankData and CastData and MoveData and ShopData) then
	return table.concat(problems, "\n") .. "\n" .. #problems .. " problems"
end

local function vector(t)
	return Vector3.new(t[1], t[2], t[3])
end

local function sized(where, part, size)
	local off = (part.Size - vector(size)).Magnitude
	if off > 0.05 * vector(size).Magnitude then
		problem(where .. ": " .. part.Name .. " is " .. tostring(part.Size) .. ", should be " .. table.concat(size, ", "))
	end
end

for i, name in RigData._order do
	local zone = workspace:FindFirstChild(name)
	local ground = zone and zone:FindFirstChild("Ground_1")
	if not ground then
		problem("zone missing: " .. name)
	else
		local c = RigData._zones[name].center
		sized(name, ground, RigData._zones[name].size)
		if (ground.Position - Vector3.new(c[1], c[2], c[3] - (i - 1) * 150)).Magnitude > 1 then
			problem(name .. " is in the wrong place")
		end
	end
end

-- A creature whose parts sit the right way round, but whose meshes were turned during import, would look folded in on itself.
local creatures = ReplicatedStorage:FindFirstChild("Creatures")
local turned, count = 0, 0
for name, info in RigData do
	if string.sub(name, 1, 1) ~= "_" then
		local model = creatures and creatures:FindFirstChild(name)
		if not model then
			problem("creature missing: " .. name)
		else
			count = count + 1
			local body, bodyInfo = nil, nil
			for _, mesh in info.meshes do
				local part = model:FindFirstChild(mesh.name)
				if not part then
					problem(name .. ": mesh missing: " .. mesh.name)
				elseif mesh.name == "Body_1" then
					body, bodyInfo = part, mesh
					sized(name, part, mesh.size)
				end
			end
			if body then
				local worst = 0
				for _, mesh in info.meshes do
					local part = model:FindFirstChild(mesh.name)
					if part then
						local offset = body.CFrame:PointToObjectSpace(part.Position)
						worst = math.max(worst, (offset - (vector(mesh.center) - vector(bodyInfo.center))).Magnitude)
					end
				end
				if worst > 0.5 then
					turned = turned + 1
				end
			end
		end
	end
end
if turned > 0 then
	problem(turned .. " creatures have parts facing the wrong way. Import again with World Forward set to Back (or try each option on one creature)")
end

local models = ReplicatedStorage:FindFirstChild("Models")
local function template(info)
	local model = models and models:FindFirstChild(info.model)
	if not model then
		problem("model missing: " .. info.model)
		return
	end
	local part = model:FindFirstChild(info.ref.mesh)
	if not part then
		problem(info.model .. ": mesh missing: " .. info.ref.mesh)
	else
		sized(info.model, part, info.ref.size)
	end
end
for _, list in { TankData.hub, TankData.levels, TankData.fish, CastData.gyms, CastData.rods, ShopData.icons, MoveData.props } do
	for _, info in list do
		template(info)
	end
end
for _, pad in TankData.pads do
	template(pad.stand)
end
for _, move in MoveData.moves do
	if move.mover then
		template(move.mover)
	end
end

local ids = ReplicatedStorage:FindFirstChild("ShopIds") and require(ReplicatedStorage.ShopIds)
local unset = 0
for _, list in ids or {} do
	for _, id in list do
		unset = unset + (id == 0 and 1 or 0)
	end
end
table.insert(problems, #problems .. " problems. " .. count .. " of 110 creatures ready. " .. unset .. " shop ids still to fill in (free in Studio until then)")
return table.concat(problems, "\n")
