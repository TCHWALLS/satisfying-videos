--!strict
-- Saving with a session lock, so one player's save can't be open on two servers (stops item duping).
local DataStoreService = game:GetService("DataStoreService")
local RunService = game:GetService("RunService")
local Logic = require(game:GetService("ReplicatedStorage").Shared.Logic)
local Data = {}
local LOCK_LIFE = 180
local store: any, memory = nil, {}
do
	local ok, result = pcall(function() return DataStoreService:GetDataStore("CrumbGoblins_v1") end)
	if ok then store = result end
end
local function update(key: string, fn: (any) -> any): (boolean, any)
	if store then
		local ok, result = pcall(function() return store:UpdateAsync(key, fn) end)
		if ok or not RunService:IsStudio() then return ok, result end
		warn("Saving is off in Studio. Turn on Game Settings > Security > Enable Studio Access to API Services to test it.")
		store = nil
	end
	if not RunService:IsStudio() then return false, "no store" end
	local new = fn(memory[key]); if new ~= nil then memory[key] = new end
	return true, new
end
-- returns nil if the save could not be opened safely; never hands out a blank save over a real one
function Data.load(userId: number): Logic.Profile?
	for attempt = 1, 6 do
		local ok, result = update("u" .. userId, function(old)
			old = old or {}
			local lock = old.lock
			if lock and lock.job ~= game.JobId and os.time() - lock.t < LOCK_LIFE then return nil end
			old.lock = { job = game.JobId, t = os.time() }
			return old
		end)
		if ok and result then return Logic.repair(result.data) end
		if attempt < 6 then task.wait(4) end
	end
	return nil
end
function Data.save(userId: number, profile: Logic.Profile, release: boolean): boolean
	for attempt = 1, if release then 3 else 1 do
		local ok, result = update("u" .. userId, function(old)
			if not old or not old.lock or old.lock.job ~= game.JobId then return nil end
			old.data = profile
			old.lock = if release then nil else { job = game.JobId, t = os.time() }
			return old
		end)
		if ok then return result ~= nil end
		task.wait(attempt)
	end
	return false
end
return Data
