-- CatchRules (ModuleScript, ReplicatedStorage). Reel in or let it swim: the rules, with every number from CatchData.
-- The server rolls. The client uses the same functions to show the odds, so what the player sees is what is rolled.
local CatchData = require(script.Parent:WaitForChild("CatchData"))
local RigData = require(script.Parent:WaitForChild("RigData"))
local CatchRules = {}

local roster = {} -- [zone][rarity] = { creature names }
for name, data in RigData do
	if type(data) == "table" and data.rarity then
		roster[data.zone] = roster[data.zone] or {}
		roster[data.zone][data.rarity] = roster[data.zone][data.rarity] or {}
		table.insert(roster[data.zone][data.rarity], name)
	end
end
for _, zone in roster do
	for _, names in zone do
		table.sort(names)
	end
end
CatchRules.roster = roster

-- rng: a function returning a number from 0 up to 1
function CatchRules.pick(list, key, rng)
	local all = 0
	for _, entry in list do
		all = all + entry[key]
	end
	local q = rng() * all
	for i, entry in list do
		q = q - entry[key]
		if q < 0 then
			return i
		end
	end
	return #list
end

local function some(names, rng)
	return names[math.floor(rng() * #names) + 1]
end

-- A new fish on the hook. size, mutation, rarity and omen are positions in the CatchData lists.
function CatchRules.hook(zone, rng)
	local rarity = CatchRules.pick(CatchData.rarity, "chance", rng)
	local creature = some(roster[zone][rarity], rng)
	return { creature = creature, zone = zone, rarity = rarity, size = 1, mutation = 1, round = 1, omen = CatchRules.pick(CatchData.omen, "chance", rng) }
end

-- Cash per second in the tank
function CatchRules.worth(fish)
	return 25 ^ (fish.zone - 1) * CatchData.rarity[fish.rarity].income * CatchData.size[fish.size].income * CatchData.mutation[fish.mutation].income
end

-- After the last round it has to be reeled in.
function CatchRules.last(fish)
	return fish.round > #CatchData.loss
end

-- What can happen next, in %, exactly as it will be rolled.
function CatchRules.chances(fish)
	local change = CatchData.omen[fish.omen].change
	local loss = math.min(95, CatchData.loss[fish.round] + (change.loss or 0))
	local stays = (100 - loss) / 100
	local odds = { loss = loss }
	for _, key in { "grow", "mutate", "eaten" } do
		odds[key] = stays * (change[key] or CatchData.swim[key])
	end
	if fish.size >= #CatchData.size then
		odds.grow = 0
	end
	if fish.mutation > 1 then
		odds.mutate = 0
	end
	if fish.rarity >= #CatchData.rarity then
		odds.eaten = 0
	end
	return odds
end

-- A sign that cannot help or hurt this fish is shown as calm water, so signs never mislead.
function CatchRules.sign(fish)
	local odds = CatchRules.chances(fish)
	local any, works = false, false
	for key in CatchData.omen[fish.omen].change do
		any = true
		works = works or odds[key] > 0
	end
	return any and not works and 1 or fish.omen
end

-- One round of letting it swim. Changes the fish and returns "lost", "grow", "mutate", "eaten" or "nothing".
function CatchRules.swim(fish, rng)
	local odds = CatchRules.chances(fish)
	local q = rng() * 100 - odds.loss
	if q < 0 then
		return "lost"
	end
	fish.round = fish.round + 1
	fish.omen = CatchRules.pick(CatchData.omen, "chance", rng)
	q = q - odds.grow
	if q < 0 then
		fish.size = fish.size + 1
		return "grow"
	end
	q = q - odds.mutate
	if q < 0 then
		fish.mutation = CatchRules.pick(CatchData.mutation, "chance", rng)
		return "mutate"
	end
	q = q - odds.eaten
	if q < 0 then
		fish.rarity = fish.rarity + 1
		fish.size = 1
		fish.creature = some(roster[fish.zone][fish.rarity], rng)
		return "eaten"
	end
	return "nothing"
end

function CatchRules.title(fish)
	local words = {}
	if fish.size > 1 then
		table.insert(words, CatchData.size[fish.size].name)
	end
	if fish.mutation > 1 then
		table.insert(words, CatchData.mutation[fish.mutation].name)
	end
	table.insert(words, RigData[fish.creature].name)
	return table.concat(words, " ")
end

-- How big it looks at the end of the line: its real size, kept between 9 and 70 studs.
function CatchRules.scale(fish)
	local box = RigData[fish.creature].box
	local longest = math.max(box[4], box[5], box[6])
	return math.clamp(longest * CatchData.size[fish.size].scale, 9, 70) / longest
end

return CatchRules
