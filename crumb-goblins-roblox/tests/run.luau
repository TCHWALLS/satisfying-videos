-- Runs the real server code against a small stand-in for Roblox. Usage: lune run tests/run
local fs, luau, roblox, serde, process = require("@lune/fs"), require("@lune/luau"), require("@lune/roblox"), require("@lune/serde"), require("@lune/process")
local passed, failed = 0, 0
local function check(name, ok) if ok then passed += 1 else failed += 1; print("FAIL", name) end end
-- virtual clock
local now, queue = 1.8e9, {}
local function run(co, ...) local ok, e = coroutine.resume(co, ...); if not ok then failed += 1; print("ERROR", e, debug.traceback(co)) end end
local function spawn(f, ...) local co = coroutine.create(f); run(co, ...); return co end
local task = { spawn = spawn, wait = function(t) table.insert(queue, { t = now + (t or 0.03), co = coroutine.running() }); coroutine.yield() end, delay = function(t, f) table.insert(queue, { t = now + t, co = coroutine.create(f) }) end }
local function advance(sec)
	local stop = now + sec
	while true do
		local best; for i, q in queue do if q.t <= stop and (not best or q.t < queue[best].t) then best = i end end
		if not best then break end
		local q = table.remove(queue, best); now = math.max(now, q.t); run(q.co)
	end
	now = stop
end
-- instances
local function signal() local l = {}; return { Connect = function(_, f) table.insert(l, f) end, fire = function(...) for _, f in l do spawn(f, ...) end end } end
local M = {}
local function new(class) local o = setmetatable({ __c = {}, __a = {}, __p = {}, ClassName = class }, M)
	if class == "RemoteEvent" then rawset(o, "OnServerEvent", signal()); rawset(o, "sent", {}) end; return o end
local methods = {
	FindFirstChild = function(s, n) for _, c in s.__c do if c.Name == n then return c end end return nil end,
	FindFirstChildOfClass = function(s, n) for _, c in s.__c do if c.ClassName == n then return c end end return nil end,
	WaitForChild = function(s, n) return s:FindFirstChild(n) end, GetChildren = function(s) return s.__c end,
	IsA = function(s, n) return s.ClassName == n or (n == "BasePart" and s.ClassName == "Part") end,
	SetAttribute = function(s, k, v) s.__a[k] = v end, GetAttribute = function(s, k) return s.__a[k] end,
	PivotTo = function(s, cf) s:FindFirstChild("HumanoidRootPart").Position = cf.Position end,
	FireClient = function(s, p, ...) table.insert(s.sent, { p = p, ... }) end, FireAllClients = function(s, ...) table.insert(s.sent, { p = "all", ... }) end,
}
M.__index = function(s, k) if methods[k] then return methods[k] end; local v = rawget(s, "__p")[k]; if v ~= nil then return v end; return methods.FindFirstChild(s, k) end
M.__newindex = function(s, k, v) if k == "Parent" and v then table.insert(rawget(v, "__c"), s) end; s.__p[k] = v end
-- services
local disk, offline = {}, false
local copy = function(v) return if v == nil then nil else serde.decode("json", serde.encode("json", v)) end
local function server(job)
	local env, remotes = {}, nil
	local Players = { PlayerAdded = signal(), PlayerRemoving = signal(), list = {}, GetPlayers = function(s) return s.list end, GetPlayerByUserId = function(s, id) for _, p in s.list do if p.UserId == id then return p end end return nil end, GetNameFromUserIdAsync = function() return "x" end }
	local Market = { PromptGamePassPurchaseFinished = signal(), UserOwnsGamePassAsync = function() return false end }
	local store = { UpdateAsync = function(_, k, f) if offline then error("offline") end; local v = f(copy(disk[k])); if v ~= nil then disk[k] = copy(v) end; return copy(v) end }
	local ordered = { SetAsync = function() end, GetSortedAsync = function() return { GetCurrentPage = function() return { { key = "1", value = 5 } } end } end }
	local RS = new("Folder")
	local cache = {}
	local mods = { Config = "src/shared/Config.luau", Logic = "src/shared/Logic.luau", Data = "src/server/Data.luau", World = "src/server/World.luau" }
	local ws = new("Workspace")
	local closers = {}
	local services = { Players = Players, MarketplaceService = Market, DataStoreService = { GetDataStore = function() return store end, GetOrderedDataStore = function() return ordered end }, ReplicatedStorage = RS, RunService = { IsStudio = function() return false end } }
	local game = { JobId = job, GetService = function(_, n) return services[n] end, BindToClose = function(_, f) table.insert(closers, f) end }
	local shared = new("Folder"); shared.Name = "Shared"; shared.Parent = RS
	shared.Config = "Config"; shared.Logic = "Logic"
	local scriptMock = { Parent = { Data = "Data", World = "World" } }
	env = { game = game, workspace = ws, task = task, script = scriptMock, Instance = { new = new }, Vector3 = roblox.Vector3, CFrame = roblox.CFrame, Color3 = roblox.Color3, UDim2 = roblox.UDim2, Enum = setmetatable({}, { __index = function() return setmetatable({}, { __index = function(_, k) return k end }) end }), warn = function() end,
		Random = { new = function() return { NextNumber = function(_, a, b) return if a then a + math.random() * (b - a) else math.random() end } end },
		os = { time = function() return math.floor(now) end, clock = function() return now end } }
	env.require = function(n) n = string.gsub(n, "^%./", ""); if cache[n] == nil then cache[n] = luau.load(fs.readFile(mods[n]), { debugName = n, environment = env })() end; return cache[n] end
	local Config = env.require("Config"); for i, p in Config.PRODUCTS do p.id = 100 + i end; for i, p in Config.PASSES do p.id = 200 + i end
	luau.load(fs.readFile("src/server/Main.server.luau"), { debugName = "Main", environment = env })()
	remotes = RS:FindFirstChild("Remotes")
	return { Config = Config, Logic = env.require("Logic"), Players = Players, Market = Market, remotes = remotes, world = ws:FindFirstChild("World"),
		join = function(id)
			local p = new("Player"); p.UserId = id; p.DisplayName = "P" .. id; p.CharacterAdded = signal(); rawset(p, "__p", rawget(p, "__p"))
			p.IsDescendantOf = function() return table.find(Players.list, p) ~= nil end; p.Kick = function() p.kicked = true end
			local c = new("Model"); local h = new("Humanoid"); h.Name = "Humanoid"; h.Health = 100; h.Parent = c
			for _, n in { "HumanoidRootPart", "Head" } do local b = new("Part"); b.Name = n; b.Position = roblox.Vector3.new(0, 3, 70); b.Size = roblox.Vector3.new(1, 1, 1); b.CFrame = roblox.CFrame.new(); b.Parent = c end
			for _, n in { "BodyWidthScale", "BodyDepthScale" } do local v = new("NumberValue"); v.Name = n; v.Value = 1; v.Parent = h end
			p.Character = c; table.insert(Players.list, p); Players.PlayerAdded.fire(p); advance(1); return p
		end,
		leave = function(p) table.remove(Players.list, table.find(Players.list, p)); Players.PlayerRemoving.fire(p); advance(1) end,
		close = function() for _, f in closers do spawn(f) end; advance(30) end,
		act = function(p, ...) remotes.Act.OnServerEvent.fire(p, ...) end,
		at = function(p, x, z) p.Character.HumanoidRootPart.Position = roblox.Vector3.new(x, 3, z) end,
		view = function(p) advance(6); local s = remotes.State.sent; for i = #s, 1, -1 do if s[i].p == p then return s[i][1], s[i][2] end end return nil end }
end
local S = server("A")
local a, b = S.join(1), S.join(2)
S.at(a, 0, 24); local v = S.view(a); check("eats up to capacity", v.full == 20 and v.worth == 20)
check("fatter when full", a.Character.Humanoid.BodyDepthScale.Value > 1.9)
S.at(a, 0, 40); S.at(b, 0, 60); advance(6); S.act(b, "burp"); v = S.view(b)
check("burp steals coins", v.coins > 0); local coins = v.coins; S.act(b, "burp"); S.act(b, "burp"); check("burp cooldown", S.view(b).coins == coins)
S.at(a, -50, 56); v = S.view(a); check("sells on pad", v.coins >= 14 and v.full == 0); check("thin again", a.Character.Humanoid.BodyDepthScale.Value == 1)
-- hostile requests
for _, bad in { { "upgrade", 99 }, { "upgrade", 0 / 0 }, { "upgrade", "x" }, { "travel", 6 }, { "travel", 1.5 }, { "travel", {} }, { "hatch", 6 }, { "hatch", -1 }, { "hatch", 0 / 0 }, { "unlock" }, { "rebirth" }, { "code", {} }, { "nope" }, { {} } } do S.act(a, table.unpack(bad)); advance(0.5) end
v = S.view(a); check("bad requests change nothing", v.open == 1 and v.rebirths == 0 and v.coins >= 14 and next(v.pets) == nil)
S.at(a, 0, 32 - 216); v = S.view(a); check("locked zone gives nothing", v.full == 0)
S.act(a, "code", "crumbs"); S.act(a, "code", "CRUMBS"); local c1 = S.view(a).coins; check("code works once", c1 >= 114 and c1 < 200)
S.act(a, "daily"); local c2 = S.view(a).coins; S.act(a, "daily"); check("daily gift once a day", c2 == c1 + 30 and S.view(a).coins == c2)
S.at(a, 40, 60); S.act(a, "hatch", 1); v = S.view(a); local n = 0; for _, q in v.pets do n += q end; check("hatch", n == 1 and v.coins == c2 - 60 and a:GetAttribute("Team") ~= "")
-- purchases
local buy = function(id, receipt) local answer; spawn(function() answer = S.Market.ProcessReceipt({ PlayerId = 1, ProductId = id, PurchaseId = receipt }) end); advance(3); return answer end
offline = true; check("not granted while saving is down", buy(101, "r1") == "NotProcessedYet"); offline = false
check("granted on retry", buy(101, "r1") == "PurchaseGranted"); check("repeat is harmless", buy(101, "r1") == "PurchaseGranted")
local left = S.view(a).boostUntil - now; check("boost given exactly once", left > 800 and left <= 900)
check("storm and mega burp", buy(102, "r2") == "PurchaseGranted" and buy(103, "r3") == "PurchaseGranted"); check("unknown product refused", buy(999, "r4") == "NotProcessedYet")
S.Market.PromptGamePassPurchaseFinished.fire(a, 202, true); local _, passes = S.view(a); check("game pass applies", passes.BigBelly)
-- saves
local before = S.view(a); local S2 = server("B"); local a2 = S2.join(1); advance(40)
check("same save can't open on two servers", a2.kicked == true)
S.leave(a); local S3 = server("C"); local a3 = S3.join(1); local after = S3.view(a3); check("progress survives a server change", after.coins == before.coins and #disk.u1.data.receipts == 3)
S.close(); check("shutdown saves everyone", disk.u2.lock == nil and disk.u2.data.coins == coins)
-- cakes grow back
local L, C = S.Logic, S.Config
S3.at(a3, 0, 0); local refilled = false
for _ = 1, 250 do
	for _ = 1, 4 do S3.at(a3, math.random(-28, 28), math.random(-28, 28)); advance(1) end; S3.at(a3, -50, 56); advance(0.5)
	for _, e in S3.remotes.Cake.sent do if e[2] == "refill" then refilled = true end end
	table.clear(S3.remotes.Cake.sent); table.clear(S3.remotes.State.sent); table.clear(S3.remotes.Fx.sent); if refilled then break end
end
check("cake refills", refilled)
-- how long does a free player take? buys sensibly, 25% of time walking
local q, t, got, carry = L.fresh(), 0, {}, 0
while q.rebirths < 2 and t < 10 * 3600 do
	local z = 1; for i = 1, q.open do if L.power(q) / C.ZONES[i].hp >= 0.35 then z = i end end
	local eaten; eaten, carry = L.bite(q, {}, z, 7, carry); t += 0.25 / 0.75
	if q.full >= L.capacity(q, {}) then t += 6; L.sell(q, L.mult(q, {}, 0, false))
		if q.coins >= L.rebirthCost(q) and q.open >= 4 then L.rebirth(q); table.insert(got, string.format("rebirth %d at %.0f min", q.rebirths, t / 60)) end
		if L.unlock(q) and q.rebirths == 0 then table.insert(got, string.format("zone %d at %.0f min", q.open, t / 60)) end
		for i = 1, 3 do if L.upgradeCost(q, i) < q.coins * (if i == 1 then 0.8 elseif i == 2 then 0.4 else 0.1) then L.upgrade(q, i) end end
		if C.ZONES[z].jar < q.coins * 0.25 then L.hatch(q, z, math.random() * 100) end
	end
end
table.insert(got, string.format("after %.0f min: zone %d, bite %d, coins %s", t / 60, q.open, q.bite, C.format(q.coins)))
print("Free player pace: " .. table.concat(got, ", "))
if process.args[1] then -- dump the world so it can be drawn
	local out = {}; local function walk(o) for _, k in o.__c do if k.ClassName == "Part" or k.ClassName == "SpawnLocation" then local h, s, col = k.CFrame.Position, k.Size, k.Color; table.insert(out, { h.X, h.Y, h.Z, s.X, s.Y, s.Z, col:ToHex(), k.Name }) end; walk(k) end end; walk(S.world)
	fs.writeFile(process.args[1], serde.encode("json", { parts = out, cakes = C.CAKES, zones = C.ZONES }))
end
print(passed .. " passed, " .. failed .. " failed"); if failed > 0 then process.exit(1) end
