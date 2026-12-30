-- Script, ServerScriptService. A working demo: gives each player a base, starter fish and upgrade prompts.
-- Cash is a plain leaderstat and nothing is saved yet. Swap charge() for your own money system.
local Players = game:GetService("Players")
local MarketplaceService = game:GetService("MarketplaceService")
local ServerScriptService = game:GetService("ServerScriptService")
local Tanks = require(ServerScriptService:WaitForChild("Tanks"))
local START_CASH = 1000000
local SPACING = 260
local OFFER_PRODUCT_ID = 0 -- your developer product id; 0 leaves the Robux spot empty
local OFFER_CREATURE, OFFER_MUTATION = "KelpDragon", "Golden" -- what stands on the pedestal
local taken = {}
local bases = {}

local function charge(player, cost)
	local cash = player.leaderstats.Cash
	if cash.Value < cost then
		return false
	end
	cash.Value = cash.Value - cost
	return true
end

local function short(n)
	local units = { "", "K", "M", "B", "T" }
	local i = 1
	while n >= 1000 and i < #units do
		n = n / 1000
		i = i + 1
	end
	return "$" .. string.format("%g", n) .. units[i]
end

local function addPrompt(player, base, slot)
	local tank = base.tanks[slot]
	local pad = Instance.new("Part") -- sits on the green upgrade pad in front of the tank
	pad.Name = "UpgradePad"
	pad.Size = Vector3.new(7, 1, 7)
	pad.CFrame = tank.cframe * CFrame.new(8.5, 1, -8.5)
	pad.Transparency = 1
	pad.Anchored = true
	pad.CanCollide = false
	pad.Parent = base.folder
	local prompt = Instance.new("ProximityPrompt")
	prompt.HoldDuration = 0.4
	prompt.MaxActivationDistance = 12
	prompt.RequiresLineOfSight = false
	prompt.Parent = pad
	local function refresh()
		local info = Tanks.Levels[tank.level]
		local nextInfo = Tanks.Levels[tank.level + 1]
		prompt.ObjectText = info.name .. " (level " .. tank.level .. ", holds " .. info.capacity .. ")"
		prompt.ActionText = nextInfo and ("Upgrade " .. short(nextInfo.cost)) or "Max level"
	end
	prompt.Triggered:Connect(function(who)
		local nextInfo = Tanks.Levels[tank.level + 1]
		if who == player and nextInfo and charge(player, nextInfo.cost) then
			Tanks.setLevel(base, slot, tank.level + 1)
			refresh()
		end
	end)
	refresh()
end

-- Shows the offer on the front-left pedestal. Granting it belongs in your MarketplaceService.ProcessReceipt handler.
local function addOffer(base)
	if OFFER_PRODUCT_ID == 0 then
		return
	end
	local spot = base.spots.robux
	local item = Tanks.display(OFFER_CREATURE, OFFER_MUTATION, 12)
	item:PivotTo(spot.cframe * CFrame.new(spot.item[1], spot.item[2] + 5, spot.item[3]))
	item.Parent = base.folder
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = "Buy"
	prompt.ObjectText = OFFER_MUTATION .. " " .. OFFER_CREATURE
	prompt.MaxActivationDistance = 16
	prompt.RequiresLineOfSight = false
	prompt.Parent = item:FindFirstChildWhichIsA("BasePart", true)
	prompt.Triggered:Connect(function(who)
		MarketplaceService:PromptProductPurchase(who, OFFER_PRODUCT_ID)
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
	local plot = 1
	while taken[plot] do
		plot = plot + 1
	end
	taken[plot] = player
	local base = Tanks.newBase(CFrame.new((plot - 1) * SPACING, 0, 20))
	bases[player] = base
	addOffer(base)
	for slot = 1, #base.tanks do
		addPrompt(player, base, slot)
	end
	for _, creature in { "Shrimp", "Clownfish", "Tuna" } do
		Tanks.addFish(base, 1, creature)
	end
end

Players.PlayerAdded:Connect(join)
for _, player in Players:GetPlayers() do
	task.spawn(join, player)
end
Players.PlayerRemoving:Connect(function(player)
	for plot, owner in taken do
		if owner == player then
			taken[plot] = nil
		end
	end
	if bases[player] then
		bases[player].folder:Destroy()
		bases[player] = nil
	end
end)
