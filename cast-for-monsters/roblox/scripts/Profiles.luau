-- Profiles (ModuleScript, ServerScriptService). Loads and saves each player. Needs Studio's "Enable Studio Access to API Services" to save in Studio.
-- A profile is locked to one server at a time, so joining a new server quickly can never undo progress or a purchase.
local DataStoreService = game:GetService("DataStoreService")
local RunService = game:GetService("RunService")
local LOCK_SECONDS = 180 -- a server that crashed gives its players back after this long
local TRIES = 6

local Profiles = {}
local loaded = {}
Profiles.saving = 0 -- saves on their way, so a closing server can wait for them
local ok, store = pcall(function()
	return DataStoreService:GetDataStore("CastForMonsters_v1")
end)
local memoryOnly = not ok

function Profiles.fresh()
	return { cash = 0, power = 1, gym = 1, rod = 1, tank = 1, rebirths = 0, best = 1, fish = {}, seen = {}, receipts = {}, given = {} }
end

local function complete(data)
	for key, value in Profiles.fresh() do
		if data[key] == nil then
			data[key] = value
		end
	end
	return data
end

local function key(player)
	return "player_" .. player.UserId
end

-- Returns the profile, or nil if it could not be loaded safely (kick the player rather than risk their save).
function Profiles.load(player)
	if memoryOnly then
		loaded[player] = Profiles.fresh()
		return loaded[player]
	end
	for try = 1, TRIES do
		local data, busy
		local worked, problem = pcall(function()
			store:UpdateAsync(key(player), function(old)
				old = complete(old or {})
				local lock = old.lock
				busy = lock ~= nil and lock.server ~= game.JobId and os.time() - lock.time < LOCK_SECONDS
				if busy then
					return nil
				end
				old.lock = { server = game.JobId, time = os.time() }
				data = old
				return old
			end)
		end)
		if worked and data and not busy then
			loaded[player] = data
			return data
		end
		if not worked and RunService:IsStudio() then
			warn("Profiles: saving is off in this Studio session. " .. tostring(problem))
			memoryOnly = true
			return Profiles.load(player)
		end
		task.wait(try < TRIES and 8 or 0)
	end
	return nil
end

function Profiles.get(player)
	return loaded[player]
end

-- Returns true once the profile is safely stored.
function Profiles.save(player, leaving)
	local data = loaded[player]
	if not data then
		return false
	end
	if leaving then
		loaded[player] = nil
	end
	if memoryOnly then
		return true
	end
	local mine = false
	Profiles.saving = Profiles.saving + 1
	for try = 1, 3 do
		local worked = pcall(function()
			store:UpdateAsync(key(player), function(old)
				mine = not (old and old.lock) or old.lock.server == game.JobId
				if not mine then
					return nil
				end
				data.lock = loaded[player] == data and { server = game.JobId, time = os.time() } or nil
				return data
			end)
		end)
		if worked then
			Profiles.saving = Profiles.saving - 1
			return mine
		end
		task.wait(try)
	end
	Profiles.saving = Profiles.saving - 1
	return false
end

return Profiles
