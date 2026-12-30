-- Script, ServerScriptService. The game: plots, saving, income, upgrades, catches and the shop, all decided on the server.
-- Set the server size to 6.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local CastData = require(ReplicatedStorage:WaitForChild("CastData"))
local CatchData = require(ReplicatedStorage:WaitForChild("CatchData"))
local CatchRules = require(ReplicatedStorage:WaitForChild("CatchRules"))
local Casting = require(ReplicatedStorage:WaitForChild("Casting"))
local Tanks = require(ServerScriptService:WaitForChild("Tanks"))
local Training = require(ServerScriptService:WaitForChild("Training"))
local Catch = require(ServerScriptService:WaitForChild("Catch"))
local Profiles = require(ServerScriptService:WaitForChild("Profiles"))
local Shop = require(ServerScriptService:WaitForChild("Shop"))
local SAVE_EVERY = 90

local hub = Tanks.newHub(CFrame.new())
local plots = {} -- player -> { slot, extras, refresh }
local remotes = Instance.new("Folder")
remotes.Name = "GameRemotes"
local stateRemote = Instance.new("RemoteEvent")
stateRemote.Name = "State"
stateRemote.Parent = remotes
local actionRemote = Instance.new("RemoteEvent")
actionRemote.Name = "Action"
actionRemote.Parent = remotes
remotes.Parent = ReplicatedStorage

-- Cash per second. Special fish each earn as much as the best fish in the tank.
local function income(player)
	local profile = Profiles.get(player)
	local total, best = 0, 1
	for _, fish in profile.fish do
		local worth = CatchRules.worth(fish)
		total = total + worth
		best = math.max(best, worth)
	end
	return (total + #Shop.pets(player) * best) * Shop.multiplier(player, "income")
end

local function capacity(player)
	return Tanks.Levels[Profiles.get(player).tank].capacity + Shop.space(player)
end

local function charge(player, cost)
	local profile = Profiles.get(player)
	if not profile or profile.cash < cost then
		return false
	end
	profile.cash = profile.cash - cost
	return true
end

local function showTank(player)
	local plot, profile = plots[player], Profiles.get(player)
	if not plot or not profile then
		return
	end
	local list = {}
	for _, fish in profile.fish do
		table.insert(list, { fish.creature, CatchData.mutation[fish.mutation].name })
	end
	for _, pet in Shop.pets(player) do
		table.insert(list, { pet[1], CatchData.mutation[pet[2]].name })
	end
	Tanks.show(hub, plot.slot, list)
end

local function push(player)
	local profile = Profiles.get(player)
	if not profile or not plots[player] then
		return
	end
	local seen = {}
	for name in profile.seen do
		table.insert(seen, name)
	end
	player.leaderstats.Cash.Value = "$" .. Casting.short(profile.cash)
	stateRemote:FireClient(player, {
		cash = profile.cash,
		income = income(player),
		tank = profile.tank,
		capacity = capacity(player),
		owned = Shop.owned(player),
		party = Shop.party(),
		seen = seen,
	})
end

-- Adds a fish. When the tank is full the weakest one makes room, if the new one is better.
local function keep(player, fish)
	local profile = Profiles.get(player)
	if not profile then
		return
	end
	profile.seen[fish.creature] = true
	profile.best = math.max(profile.best, fish.zone)
	table.insert(profile.fish, { creature = fish.creature, zone = fish.zone, rarity = fish.rarity, size = fish.size, mutation = fish.mutation })
	table.sort(profile.fish, function(a, b)
		return CatchRules.worth(a) > CatchRules.worth(b)
	end)
	-- One in, at most one out: if Roblox could not confirm Bigger Tank today, the extra fish still stay.
	if #profile.fish > capacity(player) then
		table.remove(profile.fish)
	end
	showTank(player)
	push(player)
end

local function upgradeTank(player)
	local profile, plot = Profiles.get(player), plots[player]
	local nextInfo = profile and Tanks.Levels[profile.tank + 1]
	if plot and nextInfo and charge(player, nextInfo.cost) then
		profile.tank = profile.tank + 1
		Tanks.setLevel(hub, plot.slot, profile.tank)
		showTank(player)
		plot.refresh()
		return true
	end
	return false
end

-- An invisible pad with a hold-E prompt
local function promptAt(cf, parent, object, action, triggered)
	local pad = Instance.new("Part")
	pad.Name = "PromptPad"
	pad.Size = Vector3.new(7, 1, 7)
	pad.CFrame = cf
	pad.Transparency = 1
	pad.Anchored = true
	pad.CanCollide = false
	pad.Parent = parent
	local prompt = Instance.new("ProximityPrompt")
	prompt.HoldDuration = 0.4
	prompt.MaxActivationDistance = 12
	prompt.RequiresLineOfSight = false
	prompt.ObjectText = object
	prompt.ActionText = action
	prompt.Parent = pad
	prompt.Triggered:Connect(triggered)
	return prompt
end

local function setPrompts(player, slot, extras, profile)
	local tank, gym
	local function describe(prompt, name, level, nextCost)
		prompt.ObjectText = name .. " (level " .. level .. ")"
		prompt.ActionText = nextCost and ("Upgrade $" .. Casting.short(nextCost)) or "Max level"
	end
	local function refresh()
		local nextTank, nextGym = Tanks.Levels[profile.tank + 1], CastData.gyms[profile.gym + 1]
		describe(tank, Tanks.Levels[profile.tank].name, profile.tank, nextTank and nextTank.cost)
		describe(gym, CastData.gyms[profile.gym].name, profile.gym, nextGym and nextGym.cost)
	end
	tank = promptAt(Tanks.place(hub, slot, "upgrade"), extras, "", "", function(who)
		if who == player then
			upgradeTank(player)
			push(player)
		end
	end)
	gym = promptAt(Tanks.place(hub, slot, "station"), extras, "", "", function(who)
		if who == player then
			Training.upgradeGym(player)
			push(player)
		end
	end)
	-- the special fish on the front-left pedestal
	local item = Tanks.display("KelpDragon", "Golden", 12)
	item:PivotTo(Tanks.place(hub, slot, "item") * CFrame.new(0, 5, 0))
	item.Parent = extras
	promptAt(Tanks.place(hub, slot, "item"), extras, "Golden Kelp Dragon", "Look", function(who)
		if who == player then
			Shop.buy(player, "GoldenDragon")
		end
	end)
	return refresh
end

promptAt(CFrame.new(38, 4, -36), hub.folder, "Rod shop", "Buy the next rod", function(player)
	Training.upgradeRod(player)
	push(player)
end)
promptAt(CFrame.new(0, 5, 102), hub.folder, "Rebirth", "Reset Power, train faster for good", Training.rebirth)

local function goldName(player)
	local head = Shop.has(player, "VIP") and player.Character and player.Character:FindFirstChild("Head")
	if not head or head:FindFirstChild("VIPName") then
		return
	end
	local tag = Instance.new("BillboardGui")
	tag.Name = "VIPName"
	tag.Size = UDim2.fromOffset(200, 36)
	tag.StudsOffset = Vector3.new(0, 2.6, 0)
	tag.MaxDistance = 120
	local text = Instance.new("TextLabel")
	text.Size = UDim2.fromScale(1, 1)
	text.BackgroundTransparency = 1
	text.Font = Enum.Font.FredokaOne
	text.TextSize = 24
	text.Text = "VIP " .. player.DisplayName
	text.TextColor3 = Color3.fromRGB(255, 200, 31)
	text.TextStrokeTransparency = 0
	text.Parent = tag
	tag.Parent = head
	player.Character.Humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
end

-- Everyone starts in the middle of their own plot.
local function goHome(player)
	local plot = plots[player]
	if plot and player.Character then
		player.Character:PivotTo(hub.tanks[plot.slot].cframe * CFrame.new(0, 5, -14))
	end
end

Training.charge = charge
Training.multiplier = function(player)
	return Shop.multiplier(player, "power")
end
Training.anywhere = function(player)
	return Shop.has(player, "AutoTrain")
end
Training.busy = Catch.busy
Training.Landed.Event:Connect(Catch.begin)
Catch.caught = keep
Shop.setup({
	profile = Profiles.get,
	ready = function(player) -- has finished joining
		return plots[player] ~= nil and Training.get(player) ~= nil
	end,
	income = income,
	gain = Training.gain,
	fish = keep,
	changed = function(player)
		player:SetAttribute("VIP", Shop.has(player, "VIP"))
		goldName(player)
		showTank(player)
		push(player)
	end,
})

actionRemote.OnServerEvent:Connect(function(player, action, key)
	if not plots[player] then
		return
	end
	if action == "gym" then
		Training.upgradeGym(player)
	elseif action == "rod" then
		Training.upgradeRod(player)
	elseif action == "tank" then
		upgradeTank(player)
	elseif action == "rebirth" then
		Training.rebirth(player)
	elseif action == "buy" then
		Shop.buy(player, key)
	end
	push(player)
end)

local function join(player)
	local stats = Instance.new("Folder")
	stats.Name = "leaderstats"
	local cash = Instance.new("StringValue")
	cash.Name = "Cash"
	cash.Value = "$0"
	cash.Parent = stats
	stats.Parent = player
	local profile = Profiles.load(player)
	if not profile then
		player:Kick("Your save could not be loaded just now, so nothing was changed. Please join again in a few minutes.")
		return
	end
	Shop.join(player)
	local slot = player.Parent and Tanks.claim(hub, player)
	if not slot then
		Profiles.save(player, true)
		if player.Parent then
			player:Kick("This server is full. Please join another one.")
		end
		return
	end
	local extras = Instance.new("Folder")
	extras.Name = player.Name
	extras.Parent = hub.folder
	plots[player] = { slot = slot, extras = extras, refresh = function() end }
	player:SetAttribute("Plot", slot)
	Tanks.setLevel(hub, slot, profile.tank)
	Tanks.setGym(hub, slot, profile.gym)
	plots[player].refresh = setPrompts(player, slot, extras, profile)
	plots[player].refresh()
	Training.add(player, Tanks.place(hub, slot, "station"), function(level)
		Tanks.setGym(hub, slot, level)
		plots[player].refresh()
	end, profile)
	player.CharacterAdded:Connect(function(character)
		character:WaitForChild("Head", 5)
		character:WaitForChild("HumanoidRootPart", 5)
		task.wait() -- Roblox places the character first
		goHome(player)
		goldName(player)
	end)
	goHome(player)
	showTank(player)
	player:SetAttribute("VIP", Shop.has(player, "VIP"))
	goldName(player)
	push(player)
end

local function leave(player)
	Catch.leave(player)
	Training.remove(player)
	local plot = plots[player]
	plots[player] = nil
	if plot then
		plot.extras:Destroy()
		Tanks.release(hub, plot.slot)
	end
	Profiles.save(player, true)
	Shop.leave(player)
end

Players.PlayerAdded:Connect(join)
for _, player in Players:GetPlayers() do
	task.spawn(join, player)
end
Players.PlayerRemoving:Connect(leave)
game:BindToClose(function()
	local left = 0
	for _, player in Players:GetPlayers() do
		left = left + 1
		task.spawn(function()
			leave(player)
			left = left - 1
		end)
	end
	local start = os.clock()
	while (left > 0 or Profiles.saving > 0) and os.clock() - start < 25 do
		task.wait(0.2)
	end
end)

task.spawn(function()
	local seconds = 0
	while task.wait(1) do
		seconds = seconds + 1
		for player in plots do
			local profile = Profiles.get(player)
			if profile then
				profile.cash = profile.cash + income(player)
				push(player)
				if seconds % SAVE_EVERY == 0 then
					task.spawn(Profiles.save, player)
				end
			end
		end
	end
end)
