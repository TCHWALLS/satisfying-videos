-- Script, ServerScriptService. A working demo: gives each player a plot, starter fish, training and upgrade prompts.
-- Set the server size to 6. Cash is a plain leaderstat and nothing is saved yet. Swap charge() for your own money system.
local Players = game:GetService("Players")
local MarketplaceService = game:GetService("MarketplaceService")
local ServerScriptService = game:GetService("ServerScriptService")
local Tanks = require(ServerScriptService:WaitForChild("Tanks"))
local Training = require(ServerScriptService:WaitForChild("Training"))
local CastData = require(game:GetService("ReplicatedStorage"):WaitForChild("CastData"))
local Casting = require(game:GetService("ReplicatedStorage"):WaitForChild("Casting"))
local START_CASH = 1000000
local OFFER_PRODUCT_ID = 0 -- your developer product id; 0 leaves the Robux spot empty
local OFFER_CREATURE, OFFER_MUTATION = "KelpDragon", "Golden" -- what stands on the pedestal
local hub = Tanks.newHub(CFrame.new())
local plots = {} -- player -> { slot, extras }

local function charge(player, cost)
	local cash = player.leaderstats.Cash
	if cash.Value < cost then
		return false
	end
	cash.Value = cash.Value - cost
	return true
end

Training.charge = charge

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

local function tankPrompt(player, slot, extras)
	local tank = hub.tanks[slot]
	local prompt
	local function refresh()
		local info = Tanks.Levels[tank.level]
		local nextInfo = Tanks.Levels[tank.level + 1]
		prompt.ObjectText = info.name .. " (level " .. tank.level .. ", holds " .. info.capacity .. ")"
		prompt.ActionText = nextInfo and ("Upgrade $" .. Casting.short(nextInfo.cost)) or "Max level"
	end
	prompt = promptAt(Tanks.place(hub, slot, "upgrade"), extras, "", "", function(who)
		local nextInfo = Tanks.Levels[tank.level + 1]
		if who == player and nextInfo and charge(player, nextInfo.cost) then
			Tanks.setLevel(hub, slot, tank.level + 1)
			refresh()
		end
	end)
	refresh()
end

local function gymPrompt(player, slot, extras)
	local prompt
	local function refresh(level)
		local nextGym = CastData.gyms[level + 1]
		prompt.ObjectText = CastData.gyms[level].name .. " (level " .. level .. ")"
		prompt.ActionText = nextGym and ("Upgrade $" .. Casting.short(nextGym.cost)) or "Max level"
	end
	prompt = promptAt(Tanks.place(hub, slot, "station"), extras, "", "", function(who)
		if who == player then
			Training.upgradeGym(player)
		end
	end)
	refresh(1)
	Training.add(player, Tanks.place(hub, slot, "station"), function(level)
		Tanks.setGym(hub, slot, level)
		refresh(level)
	end)
end

-- Shared places: the rod shop on the beach and the rebirth plate in the middle of the hub
promptAt(CFrame.new(38, 4, -36), hub.folder, "Rod shop", "Buy the next rod", Training.upgradeRod)
promptAt(CFrame.new(0, 5, 102), hub.folder, "Rebirth", "Reset Power, train faster for good", Training.rebirth)

-- Shows the offer on this plot's front-left pedestal. Only its owner can buy there. Granting it belongs in your MarketplaceService.ProcessReceipt handler.
local function addOffer(player, slot, extras)
	if OFFER_PRODUCT_ID == 0 then
		return
	end
	local item = Tanks.display(OFFER_CREATURE, OFFER_MUTATION, 12)
	item:PivotTo(Tanks.place(hub, slot, "item") * CFrame.new(0, 5, 0))
	item.Parent = extras
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = "Buy"
	prompt.ObjectText = OFFER_MUTATION .. " " .. OFFER_CREATURE
	prompt.MaxActivationDistance = 16
	prompt.RequiresLineOfSight = false
	prompt.Parent = item:FindFirstChildWhichIsA("BasePart", true)
	prompt.Triggered:Connect(function(who)
		if who == player then
			MarketplaceService:PromptProductPurchase(who, OFFER_PRODUCT_ID)
		end
	end)
end

local function join(player)
	local stats = Instance.new("Folder")
	stats.Name = "leaderstats"
	local cash = Instance.new("NumberValue")
	cash.Name = "Cash"
	cash.Value = START_CASH
	cash.Parent = stats
	stats.Parent = player
	local slot = Tanks.claim(hub, player)
	if not slot then
		warn("All six plots are taken. Set the server size to 6 players.")
		return
	end
	local extras = Instance.new("Folder")
	extras.Name = player.Name
	extras.Parent = hub.folder
	plots[player] = { slot = slot, extras = extras }
	player:SetAttribute("Plot", slot)
	tankPrompt(player, slot, extras)
	gymPrompt(player, slot, extras)
	addOffer(player, slot, extras)
	for _, creature in { "Shrimp", "Clownfish", "Tuna" } do
		Tanks.addFish(hub, slot, creature)
	end
end

Players.PlayerAdded:Connect(join)
for _, player in Players:GetPlayers() do
	task.spawn(join, player)
end
Players.PlayerRemoving:Connect(function(player)
	local plot = plots[player]
	if plot then
		plots[player] = nil
		plot.extras:Destroy()
		Tanks.release(hub, plot.slot)
	end
end)
