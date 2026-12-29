--!strict
-- The server decides every bite, coin, hatch and purchase. Clients only ask.
local Players = game:GetService("Players")
local MarketplaceService = game:GetService("MarketplaceService")
local DataStoreService = game:GetService("DataStoreService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = require(ReplicatedStorage.Shared.Config)
local Logic = require(ReplicatedStorage.Shared.Logic)
local Data = require(script.Parent.Data)
local World = require(script.Parent.World)

local remotes = Instance.new("Folder"); remotes.Name = "Remotes"
local function remote(name: string): RemoteEvent local r = Instance.new("RemoteEvent"); r.Name = name; r.Parent = remotes; return r end
local StateR, CakeR, FxR, ActR = remote("State"), remote("Cake"), remote("Fx"), remote("Act")
remotes.Parent = ReplicatedStorage
local world, board = World.build()
world.Parent = workspace

type Session = { profile: Logic.Profile, passes: Logic.Passes, carry: number, burpAt: number, safeUntil: number, tokens: number, dirty: boolean, zone: number, fat: number, base: { [string]: number }, closing: boolean }
local sessions: { [Player]: Session } = {}
local stormUntil = 0
local rng = Random.new()

-- ===== cakes =====
type Cake = { left: { number }, total: number, remaining: number, changed: { [number]: boolean } }
local cakes: { Cake } = {}
local function refill(i: number)
	local left, total = {}, 0
	for c, col in Config.CAKES[i] do left[c] = col.h; total += col.h end
	cakes[i] = { left = left, total = total, remaining = total, changed = {} }
end
for i = 1, #Config.ZONES do refill(i) end

-- ===== helpers =====
local function root(player: Player): BasePart?
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local r = char and char:FindFirstChild("HumanoidRootPart")
	return if hum and hum.Health > 0 and r and r:IsA("BasePart") then r else nil
end
local function multOf(s: Session): number return Logic.mult(s.profile, s.passes, os.time(), stormUntil > os.time()) end
local function fx(player: Player, kind: string, ...: any) FxR:FireClient(player, kind, ...) end
local function place(player: Player, zone: number)
	local s, char = sessions[player], player.Character
	if s and char then s.zone = zone; s.safeUntil = os.clock() + 4; char:PivotTo(CFrame.new(0, 5, Config.zoneZ(zone) + 66)) end
end
local function fatten(player: Player, s: Session)
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not hum then return end
	local fat = math.floor(s.profile.full / Logic.capacity(s.profile, s.passes) * 8) / 8
	if fat == s.fat then return end
	s.fat = fat
	for name, base in s.base do local v = hum:FindFirstChild(name); if v and v:IsA("NumberValue") then v.Value = base * (1 + fat * (if name == "BodyDepthScale" then 1.1 else 0.7)) end end
end
local function refresh(player: Player, s: Session)
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if hum then hum.WalkSpeed = Logic.speed(s.profile) end
	player:SetAttribute("Team", table.concat(Logic.team(s.profile, s.passes), ","))
	local stats: any = player:FindFirstChild("leaderstats")
	if stats then stats.Eaten.Value = s.profile.eaten; stats.Rebirths.Value = s.profile.rebirths end
	s.dirty = true
end
local function sell(player: Player, s: Session)
	if s.profile.full < 1 then return end
	fx(player, "sold", Logic.sell(s.profile, multOf(s)))
	refresh(player, s)
end

-- ===== characters =====
local function onCharacter(player: Player, char: Model)
	local s = sessions[player]
	if not s then return end
	local hum = char:WaitForChild("Humanoid", 10); local head = char:WaitForChild("Head", 10)
	if not hum or not hum:IsA("Humanoid") or not head or not head:IsA("BasePart") then return end
	task.wait(0.2)
	s.base = {}; s.fat = 0
	for _, n in { "BodyWidthScale", "BodyDepthScale" } do local v = hum:FindFirstChild(n); if v and v:IsA("NumberValue") then s.base[n] = v.Value end end
	for _, side in { -1, 1 } do -- everyone is a goblin here
		for k, size in { Vector3.new(0.35, 0.7, 0.35), Vector3.new(0.28, 0.4, 0.28) } do
			local h = Instance.new("Part"); h.Name = "Horn"; h.Size = size; h.Color = Color3.fromHex("fff3d6"); h.Material = Enum.Material.SmoothPlastic; h.CanCollide = false; h.CanQuery = false; h.Massless = true
			h.CFrame = head.CFrame * CFrame.new(side * (0.38 + k * 0.08), head.Size.Y / 2 + k * 0.42 - 0.2, 0)
			local w = Instance.new("WeldConstraint"); w.Part0 = head; w.Part1 = h; w.Parent = h; h.Parent = char
		end
	end
	refresh(player, s); place(player, math.min(s.zone, s.profile.open))
end

-- ===== joining and leaving =====
local function onJoin(player: Player)
	local profile = Data.load(player.UserId)
	if not profile then player:Kick("Your save is still closing on another server. Please rejoin in a couple of minutes."); return end
	if not player:IsDescendantOf(Players) then Data.save(player.UserId, profile, true); return end
	local s: Session = { profile = profile, passes = {}, carry = 0, burpAt = 0, safeUntil = 0, tokens = 20, dirty = true, zone = 1, fat = 0, base = {}, closing = false }
	sessions[player] = s
	local stats = Instance.new("Folder"); stats.Name = "leaderstats"
	for _, n in { "Eaten", "Rebirths" } do local v = Instance.new("NumberValue"); v.Name = n; v.Parent = stats end
	stats.Parent = player
	player.CharacterAdded:Connect(function(c) onCharacter(player, c) end)
	if player.Character then task.spawn(onCharacter, player, player.Character) end
	refresh(player, s)
	for _, pass in Config.PASSES do if pass.id > 0 then
		local ok, owns = pcall(function() return MarketplaceService:UserOwnsGamePassAsync(player.UserId, pass.id) end)
		if ok and owns then s.passes[pass.key] = true end
	end end
	refresh(player, s)
end
local function onLeave(player: Player)
	local s = sessions[player]
	if not s or s.closing then return end
	s.closing = true
	Data.save(player.UserId, s.profile, true)
	sessions[player] = nil
end
Players.PlayerAdded:Connect(onJoin)
Players.PlayerRemoving:Connect(onLeave)
for _, p in Players:GetPlayers() do task.spawn(onJoin, p) end
game:BindToClose(function()
	for _, p in Players:GetPlayers() do task.spawn(onLeave, p) end
	local stop = os.clock() + 25
	while next(sessions) and os.clock() < stop do task.wait(0.1) end
end)

-- ===== requests from players =====
local function burp(player: Player, s: Session)
	local r = root(player)
	if not r or os.clock() - s.burpAt < Config.BURP_COOLDOWN then return end
	s.burpAt = os.clock()
	local stolen, hits = 0, 0
	for other, o in sessions do
		local q = other ~= player and root(other)
		if q and o.safeUntil < os.clock() and (q.Position - r.Position).Magnitude < Config.BURP_RANGE then
			local d = (q.Position - r.Position) * Vector3.new(1, 0, 1)
			hits += 1; stolen += Logic.spill(o.profile); o.dirty = true; o.safeUntil = os.clock() + 5
			fx(other, "knock", (if d.Magnitude > 0.1 then d.Unit else Vector3.new(1, 0, 0)) * 70 + Vector3.new(0, 45, 0), player.DisplayName .. " burped on you")
			fatten(other, o)
		end
	end
	local coins = math.floor(stolen * multOf(s)); s.profile.coins += coins; s.dirty = true
	FxR:FireAllClients("ring", r.Position)
	fx(player, "say", if hits == 0 then "Nobody smelled it" elseif coins > 0 then "Stole " .. Config.format(coins) .. " coins" else "Direct hit")
end
local acts: { [string]: (Player, Session, any) -> () } = {
	ready = function(player)
		for i, c in cakes do CakeR:FireClient(player, i, "full", c.left) end
	end,
	burp = function(player, s) burp(player, s) end,
	upgrade = function(player, s, i) if type(i) == "number" and Logic.upgrade(s.profile, i) then fx(player, "ding") end end,
	unlock = function(player, s) if Logic.unlock(s.profile) then fx(player, "win", Config.ZONES[s.profile.open].name .. " is open") else fx(player, "say", "Not enough coins yet") end end,
	travel = function(player, s, i) if type(i) == "number" and i % 1 == 0 and i >= 1 and i <= s.profile.open then place(player, i) end end,
	hatch = function(player, s, i)
		local r = root(player)
		if not r or type(i) ~= "number" or i % 1 ~= 0 or Config.zoneAt(r.Position.Z) ~= i then return end
		local id = Logic.hatch(s.profile, i, rng:NextNumber(0, 100))
		if id then fx(player, "hatched", id) end
	end,
	rebirth = function(player, s) if Logic.rebirth(s.profile) then place(player, 1); fx(player, "win", "Reborn hungrier"); fatten(player, s) end end,
	daily = function(player, s) local got = Logic.daily(s.profile, os.time()); if got then fx(player, "win", "+" .. Config.format(got) .. " coins") end end,
	code = function(player, s, c) if type(c) == "string" and #c <= 30 then fx(player, "say", Logic.redeem(s.profile, c, os.time())) end end,
}
ActR.OnServerEvent:Connect(function(player, name, arg)
	local s = sessions[player]
	local act = type(name) == "string" and acts[name]
	if not s or s.closing or not act or s.tokens < 1 then return end
	s.tokens -= 1
	act(player, s, arg)
	refresh(player, s)
end)

-- ===== Robux =====
local grants: { [string]: (Player, Session) -> () } = {
	Boost = function(_, s) Logic.boost(s.profile, os.time(), 900) end,
	Storm = function(player) stormUntil = math.max(stormUntil, os.time()) + Config.STORM_TIME; FxR:FireAllClients("win", player.DisplayName .. " started a Cake Storm") end,
	MegaBurp = function(player)
		for other, o in sessions do if other ~= player then
			o.safeUntil = os.clock() + 5
			fx(other, "knock", Vector3.new(rng:NextNumber(-40, 40), 110, rng:NextNumber(-40, 40)), player.DisplayName .. " burped on the whole server")
		end end
		fx(player, "win", "The whole server smelled that")
	end,
}
MarketplaceService.ProcessReceipt = function(info)
	local player = Players:GetPlayerByUserId(info.PlayerId)
	local s = player and sessions[player]
	if not player or not s or s.closing then return Enum.ProductPurchaseDecision.NotProcessedYet end
	for _, product in Config.PRODUCTS do if product.id > 0 and product.id == info.ProductId then
		if Logic.receipt(s.profile, info.PurchaseId) then grants[product.key](player, s); refresh(player, s) end
		-- only tell Roblox it is done once the purchase is safely saved
		return if Data.save(player.UserId, s.profile, false) then Enum.ProductPurchaseDecision.PurchaseGranted else Enum.ProductPurchaseDecision.NotProcessedYet
	end end
	warn("Unknown product id", info.ProductId)
	return Enum.ProductPurchaseDecision.NotProcessedYet
end
MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player: Player, id: number, bought: boolean)
	local s = sessions[player]
	if not s or not bought then return end
	for _, pass in Config.PASSES do if pass.id == id then s.passes[pass.key] = true; refresh(player, s); fx(player, "win", pass.name .. " unlocked") end end
end)

-- ===== main loop =====
type Near = { c: number, d: number }
local function eat(player: Player, s: Session)
	local r = root(player)
	if not r then return end
	local p = r.Position
	local zone = Config.zoneAt(p.Z); local x, z = p.X, p.Z - Config.zoneZ(zone)
	if zone > s.profile.open then return end
	s.zone = zone
	if math.abs(x - Config.PAD.X) < 17 and math.abs(z - Config.PAD.Z) < 15 and p.Y < 20 then sell(player, s); fatten(player, s); return end
	if p.Y > 60 or p.Y < -5 or math.max(math.abs(x), math.abs(z)) > 46 then return end
	if s.profile.full >= Logic.capacity(s.profile, s.passes) then
		if s.passes.AutoBurp then sell(player, s) else return end
	end
	local cake, near: { Near } = cakes[zone], {}
	for c, col in Config.CAKES[zone] do if cake.left[c] > 0 then
		local d = math.max(math.abs(col.x - x), math.abs(col.z - z))
		if d < 7.5 then table.insert(near, { c = c, d = d + rng:NextNumber() * 2 }) end
	end end
	if #near == 0 then return end
	table.sort(near, function(a: Near, b: Near): boolean return a.d < b.d end)
	local n, carry = Logic.bite(s.profile, s.passes, zone, #near, s.carry)
	s.carry = carry
	for k = 1, n do local c = near[k].c; cake.left[c] -= 1; cake.remaining -= 1; cake.changed[c] = true end
	fx(player, "chomp")
	if n > 0 then s.dirty = true; fatten(player, s) end
end
task.spawn(function()
	local tick = 0
	while true do
		task.wait(Config.BITE_TIME); tick += 1
		for player, s in sessions do
			s.tokens = math.min(20, s.tokens + 3)
			local ok, err = pcall(eat, player, s); if not ok then warn(err) end
			if s.dirty or tick % 20 == 0 then
				s.dirty = false
				local stats: any = player:FindFirstChild("leaderstats"); if stats then stats.Eaten.Value = s.profile.eaten end
				local view: any = table.clone(s.profile); view.receipts = nil
				StateR:FireClient(player, view, s.passes, stormUntil)
			end
		end
		for i, c in cakes do
			if c.remaining < c.total * 0.1 then refill(i); CakeR:FireAllClients(i, "refill", cakes[i].left)
			elseif next(c.changed) then
				local list = {}; for col in c.changed do table.insert(list, col); table.insert(list, c.left[col]) end
				c.changed = {}; CakeR:FireAllClients(i, "eat", list)
			end
		end
	end
end)
task.spawn(function()
	while true do task.wait(60); for p, s in sessions do if not s.closing then task.spawn(Data.save, p.UserId, s.profile, false) end end end
end)

-- ===== all-time leaderboard =====
task.spawn(function()
	local ok, ordered = pcall(function() return DataStoreService:GetOrderedDataStore("CrumbGoblins_Eaten") end)
	if not ok then return end
	local names: { [string]: string } = {}
	while true do
		for p, s in sessions do pcall(function() ordered:SetAsync(tostring(p.UserId), math.floor(s.profile.eaten)) end) end
		local good, page = pcall(function() return ordered:GetSortedAsync(false, 10):GetCurrentPage() end)
		if good then
			local lines = { "Biggest eaters" }
			for i, e in page do
				if not names[e.key] then local k, n = pcall(function() return Players:GetNameFromUserIdAsync(tonumber(e.key) :: number) end); names[e.key] = if k then n else "Goblin" end
				table.insert(lines, `{i}. {names[e.key]}  {Config.format(e.value)}`)
			end
			board.Text = table.concat(lines, "\n")
		end
		task.wait(120)
	end
end)
