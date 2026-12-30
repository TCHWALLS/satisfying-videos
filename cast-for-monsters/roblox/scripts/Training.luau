-- Training (ModuleScript, ServerScriptService). Every way to cast further, checked on the server:
--   train in your circle (tapping doubles it), level up the training zone, buy rods, rebirth, time the cast.
--
--   Training.charge = function(player, cost) return true end -- your money system
--   Training.multiplier = function(player) return 1 end      -- passes and boosts
--   Training.anywhere = function(player) return false end    -- trains outside the circle too
--   Training.busy = function(player) return false end        -- has a fish on the line
--   Training.add(player, stationCFrame, function(level) end, saved) -- called when the zone levels up; saved is the profile, or nil
--   Training.Landed.Event:Connect(function(player, distance, zone, timing) end) -- start the catch here
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CastData = require(ReplicatedStorage:WaitForChild("CastData"))
local Casting = require(ReplicatedStorage:WaitForChild("Casting"))

local CIRCLE = 7 -- radius of the training circle
local LANE_RANGE = 30 -- how close to the lane start you must stand to cast
local COOLDOWN = 3

local Training = {}
Training.Landed = Instance.new("BindableEvent")
Training.lane = CFrame.new(0, 3, 1)
Training.charge = function()
	return false
end

Training.multiplier = function()
	return 1
end
Training.anywhere = function()
	return false
end
Training.busy = Training.anywhere

local remotes = Instance.new("Folder")
remotes.Name = "CastRemotes"
for _, name in { "Tap", "Cast", "State", "Landed" } do
	local remote = Instance.new("RemoteEvent")
	remote.Name = name
	remote.Parent = remotes
end
remotes.Parent = ReplicatedStorage

local profiles = {}

local function position(player)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	return root and root.Position
end

-- Power a second right now, before tapping
function Training.gain(player)
	local p = profiles[player]
	return Casting.gain(p.gym, p.rebirths) * Training.multiplier(player)
end

local function push(player)
	local p = profiles[player]
	remotes.State:FireClient(player, { power = p.power, gym = p.gym, rod = p.rod, rebirths = p.rebirths, best = p.best, training = p.training, gain = Training.gain(player) })
end

local function equip(player)
	local p = profiles[player]
	local hand = player.Character and player.Character:WaitForChild("RightHand", 5)
	if not p or not hand then
		return
	end
	local old = player.Character:FindFirstChild("FishingRod")
	if old then
		old:Destroy()
	end
	local rod = ReplicatedStorage.Models[CastData.rods[p.rod].model]:Clone()
	rod.Name = "FishingRod"
	rod:PivotTo(hand.CFrame * CFrame.new(0, -0.2, 0) * CFrame.Angles(math.rad(-60), 0, 0))
	for _, part in rod:GetDescendants() do
		if part:IsA("BasePart") then
			part.CanCollide = false
			part.Massless = true
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = hand
			weld.Part1 = part
			weld.Parent = part
			part.Anchored = false
		end
	end
	rod.Parent = player.Character
end

function Training.add(player, station, onGym, saved)
	local p = saved or { power = 1, gym = 1, rod = 1, rebirths = 0, best = 1 }
	profiles[player] = setmetatable({ taps = 0, castAt = 0, training = false, station = station.Position, onGym = onGym }, {
		__index = p, -- progress lives in the saved table, the rest only in this session
		__newindex = p,
	})
	player.CharacterAdded:Connect(function()
		equip(player)
	end)
	task.spawn(equip, player)
	push(player)
end

function Training.remove(player)
	profiles[player] = nil
end

function Training.get(player)
	return profiles[player]
end

local function buy(player, list, key)
	local p = profiles[player]
	local nextItem = p and list[p[key] + 1]
	if not nextItem or not Training.charge(player, nextItem.cost) then
		return false
	end
	p[key] = p[key] + 1
	return true
end

function Training.upgradeGym(player)
	if buy(player, CastData.gyms, "gym") then
		profiles[player].onGym(profiles[player].gym)
		push(player)
		return true
	end
	return false
end

function Training.upgradeRod(player)
	if buy(player, CastData.rods, "rod") then
		equip(player)
		push(player)
		return true
	end
	return false
end

-- Resets Power only. Rods, training zone, tank and fish all stay.
function Training.rebirth(player)
	local p = profiles[player]
	local zone = p and Casting.rebirthZone(p.rebirths)
	if not zone or p.best < zone then
		return false
	end
	p.rebirths = p.rebirths + 1
	p.power = 1
	push(player)
	return true
end

-- One second of training. Split out so it can be tested without waiting.
function Training.tick(player)
	local p = profiles[player]
	local at = position(player)
	local taps = math.min(p.taps, 4)
	p.taps = 0
	p.training = at ~= nil and (Vector3.new(at.X, 0, at.Z) - Vector3.new(p.station.X, 0, p.station.Z)).Magnitude <= CIRCLE
	player:SetAttribute("Training", p.training and p.gym or nil) -- TrainingAnimator plays the exercise
	if p.training or Training.anywhere(player) then
		p.power = p.power + Training.gain(player) * (1 + (p.training and taps or 0) * CastData.tap)
	end
	p.best = math.max(p.best, Casting.zoneAt(Casting.distance(Casting.strength(p.power, p.rod))))
	push(player)
end

function Training.cast(player, offset)
	local p = profiles[player]
	local at = position(player)
	if not p or not at or type(offset) ~= "number" or offset ~= offset then
		return nil
	end
	if (at - Training.lane.Position).Magnitude > LANE_RANGE or os.clock() - p.castAt < COOLDOWN or Training.busy(player) then
		return nil
	end
	p.castAt = os.clock()
	local distance, timing = Casting.land(p.power, p.rod, math.clamp(math.abs(offset), 0, 1))
	local zone = Casting.zoneAt(distance)
	remotes.Landed:FireAllClients(player, distance, zone, timing.name)
	Training.Landed:Fire(player, distance, zone, timing.name)
	return distance
end

remotes.Tap.OnServerEvent:Connect(function(player)
	local p = profiles[player]
	if p then
		p.taps = p.taps + 1
	end
end)
remotes.Cast.OnServerEvent:Connect(Training.cast)
Players.PlayerRemoving:Connect(Training.remove)

task.spawn(function()
	while task.wait(1) do
		for player in profiles do
			Training.tick(player)
		end
	end
end)

return Training
