-- Shop (ModuleScript, ServerScriptService). Game passes and developer products. What they do is in ShopData, their ids in ShopIds.
-- Nothing is random, nothing changes the odds of a catch, and Roblox always asks the player to confirm.
--
--   Shop.setup({ profile = f(player), ready = f(player), income = f(player), gain = f(player), fish = f(player, fish), changed = f(player) })
--   Shop.join(player)           -- works out which passes they own
--   Shop.has(player, "VIP")  Shop.multiplier(player, "income")
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local ShopData = require(ReplicatedStorage:WaitForChild("ShopData"))
local ShopIds = require(ReplicatedStorage:WaitForChild("ShopIds"))
local RigData = require(ReplicatedStorage:WaitForChild("RigData"))
local Profiles = require(ServerScriptService:WaitForChild("Profiles"))

local Shop = {}
local hooks = nil
local owned = {}
local passes, products = {}, {}
for _, info in ShopData.passes do
	passes[info.key] = info
end
for _, info in ShopData.products do
	products[info.key] = info
end
Shop.partyEnds = 0

function Shop.has(player, key)
	return owned[player] ~= nil and owned[player][key] == true
end

function Shop.owned(player)
	return owned[player] or {}
end

function Shop.party()
	return math.max(0, Shop.partyEnds - os.clock())
end

-- kind: "income" or "power"
function Shop.multiplier(player, kind)
	local total = 1
	for key, info in passes do
		if info[kind] and Shop.has(player, key) then
			total = total * info[kind]
		end
	end
	if kind == "power" and Shop.party() > 0 then
		total = total * 2
	end
	return total
end

function Shop.space(player)
	return Shop.has(player, "TankSpace") and passes.TankSpace.space or 0
end

-- Special fish: { { creature, mutation }, ... }
function Shop.pets(player)
	local pets = {}
	for _, info in ShopData.passes do
		if info.pet and Shop.has(player, info.key) then
			table.insert(pets, info.pet)
		end
	end
	return pets
end

function Shop.givePass(player, key)
	local profile = hooks.profile(player)
	if not owned[player] or owned[player][key] or not profile then
		return
	end
	owned[player][key] = true
	local info = passes[key]
	if (info.cash or info.fish) and not profile.given[key] then -- one-time gifts, remembered in the save
		profile.given[key] = true
		profile.cash = profile.cash + (info.cash or 0)
		if info.fish then
			local rig = RigData[info.fish[1]]
			hooks.fish(player, { creature = info.fish[1], size = info.fish[2], mutation = info.fish[3], zone = rig.zone, rarity = rig.rarity })
		end
	end
	hooks.changed(player)
end

-- What a cash or Power product is worth to this player right now
function Shop.amount(player, info)
	if info.cash then
		return math.max(info.least, info.cash * 3600 * hooks.income(player))
	end
	return math.max(info.least, info.power * 3600 * hooks.gain(player))
end

function Shop.giveProduct(player, key)
	local info = products[key]
	local profile = hooks.profile(player)
	if info.party then
		Shop.partyEnds = math.max(Shop.partyEnds, os.clock()) + info.party * 60
		for _, other in Players:GetPlayers() do
			hooks.changed(other)
		end
	elseif info.cash then
		profile.cash = profile.cash + Shop.amount(player, info)
	else
		profile.power = profile.power + Shop.amount(player, info)
	end
	hooks.changed(player)
end

-- Roblox calls this until it gets PurchaseGranted. Each receipt is given once and only confirmed once it is saved.
function Shop.receipt(receipt)
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	local profile = player and hooks.profile(player)
	if not profile or not hooks.ready(player) then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	if not table.find(profile.receipts, receipt.PurchaseId) then
		local key = nil
		for name, id in ShopIds.products do
			if id == receipt.ProductId and id ~= 0 then
				key = name
			end
		end
		if not key then
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end
		Shop.giveProduct(player, key)
		table.insert(profile.receipts, receipt.PurchaseId)
		if #profile.receipts > 100 then
			table.remove(profile.receipts, 1)
		end
	end
	if Profiles.save(player) then
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
	return Enum.ProductPurchaseDecision.NotProcessedYet
end

function Shop.buy(player, key)
	if type(key) ~= "string" or not owned[player] then
		return
	end
	local isPass = passes[key] ~= nil
	if not isPass and not products[key] or Shop.has(player, key) then
		return
	end
	local id = isPass and ShopIds.passes[key] or ShopIds.products[key]
	if not id or id == 0 then
		if RunService:IsStudio() then
			if isPass then
				Shop.givePass(player, key)
			else
				Shop.giveProduct(player, key)
			end
		end
	elseif isPass then
		MarketplaceService:PromptGamePassPurchase(player, id)
	else
		MarketplaceService:PromptProductPurchase(player, id)
	end
end

function Shop.join(player)
	owned[player] = {}
	for key, id in ShopIds.passes do
		for try = 1, id ~= 0 and 3 or 0 do
			local worked, has = pcall(MarketplaceService.UserOwnsGamePassAsync, MarketplaceService, player.UserId, id)
			if worked then
				if has then
					Shop.givePass(player, key)
				end
				break
			end
			task.wait(try)
		end
	end
end

function Shop.leave(player)
	owned[player] = nil
end

function Shop.setup(callbacks)
	hooks = callbacks
	MarketplaceService.ProcessReceipt = Shop.receipt
	MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player, id, bought)
		for key, passId in ShopIds.passes do
			if bought and passId == id and id ~= 0 then
				Shop.givePass(player, key)
			end
		end
	end)
end

return Shop
