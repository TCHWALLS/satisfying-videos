-- Catch (ModuleScript, ServerScriptService). Runs every catch on the server: what bites, each choice, what gets kept.
-- Clients only ever send "reel" or "swim".
--
--   Catch.caught = function(player, fish) end -- fish = { creature, zone, rarity, size, mutation }
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CatchData = require(ReplicatedStorage:WaitForChild("CatchData"))
local CatchMoves = require(ReplicatedStorage:WaitForChild("CatchMoves"))
local CatchRules = require(ReplicatedStorage:WaitForChild("CatchRules"))

local Catch = {}
Catch.caught = function() end -- a plain function, so a fish kept while leaving is stored before the save
local random = Random.new()
Catch.rng = function()
	return random:NextNumber()
end

local remotes = Instance.new("Folder")
remotes.Name = "CatchRemotes"
for _, name in { "Update", "Choice" } do
	local remote = Instance.new("RemoteEvent")
	remote.Name = name
	remote.Parent = remotes
end
remotes.Parent = ReplicatedStorage

local lines = {} -- player -> { fish, ready, deadline }

local function runTime(creature, action)
	local total = 0
	for _, beat in CatchMoves.moves[creature][action] do
		total = total + beat[2]
	end
	return total
end

-- The seconds the bobber is in the air. The client flies it for the same time.
function Catch.flight(distance)
	return 1 + distance / 480 + 0.7
end

local REVEAL = { nothing = 0.8, grow = 1.4, mutate = 1.4 } -- seconds the client shows each result, after 1.7 under water

-- With streaming on, clients only have the map near their focus. During a catch that is the hook, up to 1500 studs away.
local function follow(player, distance)
	local spot = Instance.new("Part")
	spot.Name = "CatchFocus"
	spot.Anchored = true
	spot.CanCollide = false
	spot.CanQuery = false
	spot.Transparency = 1
	spot.Position = Vector3.new(0, 5, -distance)
	spot.Parent = workspace
	player.ReplicationFocus = spot
	return spot
end

local function unfollow(line, player)
	task.delay(8, function() -- the escape or reel-in is still playing on the client
		if player.Parent and player.ReplicationFocus == line.spot then
			player.ReplicationFocus = nil
		end
		line.spot:Destroy()
	end)
end

local function openChoice(player, seconds)
	local line = lines[player]
	line.ready = os.clock() + seconds
	line.deadline = line.ready + CatchData.seconds + 2 -- two spare seconds for slow connections
end

function Catch.busy(player)
	return lines[player] ~= nil
end

function Catch.begin(player, distance, zone)
	if lines[player] then
		return
	end
	local fish = CatchRules.hook(zone, Catch.rng)
	lines[player] = { fish = fish, distance = distance, spot = follow(player, distance) }
	openChoice(player, Catch.flight(distance) + runTime(fish.creature, "bite"))
	remotes.Update:FireAllClients(player, "bite", fish, distance)
end

local function reel(player)
	local line = lines[player]
	lines[player] = nil
	unfollow(line, player)
	remotes.Update:FireAllClients(player, "land", line.fish, line.distance)
	Catch.caught(player, line.fish)
end

function Catch.choose(player, choice)
	local line = lines[player]
	if not line or os.clock() < line.ready - 0.5 then
		return nil
	end
	if choice == "reel" then
		reel(player)
		return "land"
	elseif choice == "swim" and not CatchRules.last(line.fish) then
		local result = CatchRules.swim(line.fish, Catch.rng)
		remotes.Update:FireAllClients(player, result, line.fish, line.distance)
		if result == "lost" then
			lines[player] = nil
			unfollow(line, player)
		else
			openChoice(player, 1.7 + (REVEAL[result] or runTime(line.fish.creature, "bite")))
		end
		return result
	end
	return nil
end

-- No choice in time means reel in, so a player who looks away never loses a fish.
function Catch.tick()
	for player, line in lines do
		if os.clock() > line.deadline then
			reel(player)
		end
	end
end

-- Leaving with a fish on the line keeps it too. Game calls this before it saves.
function Catch.leave(player)
	local line = lines[player]
	lines[player] = nil
	if line then
		unfollow(line, player)
		Catch.caught(player, line.fish)
	end
end

remotes.Choice.OnServerEvent:Connect(Catch.choose)
task.spawn(function()
	while task.wait(0.5) do
		Catch.tick()
	end
end)

return Catch
