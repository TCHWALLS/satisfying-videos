--!strict
if not game:IsLoaded() then game.Loaded:Wait() end
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local MarketplaceService = game:GetService("MarketplaceService")
local ProximityPromptService = game:GetService("ProximityPromptService")
local TweenService = game:GetService("TweenService")
local SoundService = game:GetService("SoundService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = require(ReplicatedStorage.Shared.Config)
local Logic = require(ReplicatedStorage.Shared.Logic)
local Cakes = require(script.Parent.Cakes)
local Pets = require(script.Parent.Pets)
local Ui = require(script.Parent.Ui)
local player = Players.LocalPlayer
local remotes: any = ReplicatedStorage:WaitForChild("Remotes")
local Act: RemoteEvent = remotes:WaitForChild("Act")
local world = workspace:WaitForChild("World")
local fmt = Config.format
local state: Logic.Profile, passes: Logic.Passes, stormUntil = Logic.fresh(), {}, 0
local zone, burpAt, hatched = 1, -99, ""
local function act(name: string, arg: any?) Act:FireServer(name, arg) end

-- ===== sound =====
local sounds: { [string]: Sound } = {}
for k, id in Config.SOUNDS :: { [string]: string } do sounds[k] = Ui.make("Sound", { SoundId = id, Volume = if k == "bite" then 0.15 else 0.5 }, SoundService) end
local function play(k: string, speed: number?) sounds[k].PlaybackSpeed = speed or 1; sounds[k]:Play() end

-- ===== HUD =====
local gui = Ui.make("ScreenGui", { Name = "Goblin", ResetOnSpawn = false, IgnoreGuiInset = false, ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, player:WaitForChild("PlayerGui"))
-- each corner scales around its own anchor, so nothing drifts on small phones
local scales: { UIScale } = {}
local function scaled(o: any) table.insert(scales, Ui.make("UIScale", {}, o)) end
local hud = Ui.make("Frame", { Size = UDim2.fromOffset(330, 240), BackgroundTransparency = 1 }, gui); scaled(hud)
local function rescale() local cam = workspace.CurrentCamera; if cam then for _, s in scales do s.Scale = math.clamp(math.min(cam.ViewportSize.X / 390, cam.ViewportSize.Y / 520), 0.62, 1.25) end end end
if workspace.CurrentCamera then workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(rescale) end
local coins = Ui.text(hud, { Position = UDim2.fromOffset(10, 8), Size = UDim2.fromOffset(108, 40), BackgroundTransparency = 0, BackgroundColor3 = Ui.INK, TextColor3 = Ui.GOLD, Font = Enum.Font.Arcade, TextSize = 24, Text = "0" })
local bar = Ui.make("Frame", { Position = UDim2.fromOffset(126, 8), Size = UDim2.fromOffset(190, 40), BackgroundColor3 = Ui.CREAM }, hud); Ui.edge(bar)
local fill = Ui.make("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = Color3.fromHex("ff9fb8") }, bar)
local belly = Ui.text(bar, { Size = UDim2.fromScale(1, 1), Text = "", ZIndex = 2 })
local info = Ui.text(hud, { Position = UDim2.fromOffset(10, 54), Size = UDim2.fromOffset(108, 22), BackgroundTransparency = 0, BackgroundColor3 = Ui.CREAM, TextSize = 13, Text = "" })
local toast = Ui.text(gui, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 92), Size = UDim2.new(0.62, 0, 0, 64), Font = Enum.Font.Arcade, TextSize = 26, TextColor3 = Ui.CREAM, TextStrokeColor3 = Ui.INK, TextStrokeTransparency = 0, Text = "" })
local toastId = 0
local function say(text: string, time: number?) toastId += 1; local id = toastId; toast.Text = text; task.delay(time or 2.2, function() if toastId == id then toast.Text = "" end end) end

-- ===== panels =====
type Row = { a: string, b: string, t: string?, on: boolean?, color: string?, go: (() -> ())? }
local panel = Ui.make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.new(0, 350, 0, 380), BackgroundColor3 = Ui.CREAM, Visible = false, ZIndex = 10 }, gui); Ui.edge(panel, 4); scaled(panel)
local title = Ui.text(panel, { Position = UDim2.fromOffset(14, 8), Size = UDim2.new(1, -110, 0, 38), Font = Enum.Font.Arcade, TextSize = 26, TextColor3 = Ui.PINK, TextXAlignment = Enum.TextXAlignment.Left })
local scroll = Ui.make("ScrollingFrame", { Position = UDim2.fromOffset(12, 54), Size = UDim2.new(1, -20, 1, -64), BackgroundTransparency = 1, ScrollBarThickness = 6, ScrollBarImageColor3 = Ui.INK, AutomaticCanvasSize = Enum.AutomaticSize.Y, CanvasSize = UDim2.new() }, panel)
Ui.make("UIListLayout", { Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, scroll)
local codeBox = Ui.make("TextBox", { LayoutOrder = 999, Size = UDim2.new(1, -14, 0, 44), BackgroundColor3 = Color3.new(1, 1, 1), Font = Enum.Font.GothamBold, TextSize = 16, TextColor3 = Ui.INK, PlaceholderText = "Type a code and press enter", Text = "", ClearTextOnFocus = false, Visible = false }, scroll); Ui.edge(codeBox, 2)
codeBox.FocusLost:Connect(function(enter: boolean) if enter and codeBox.Text ~= "" then act("code", codeBox.Text); codeBox.Text = "" end end)
local open: string? = nil
local rows: { Row }, frames: { any } = {}, {}
local prices: { [string]: string } = {}
local function price(item: Config.Pass, kind: Enum.InfoType): string
	if item.id == 0 then return "Set id" end
	if not prices[item.key] then
		prices[item.key] = "..."
		task.spawn(function() local ok, r = pcall(function() return MarketplaceService:GetProductInfoAsync(item.id, kind) end); prices[item.key] = if ok and r.PriceInRobux then tostring(r.PriceInRobux) .. " Robux" else "Buy" end)
	end
	return prices[item.key]
end
local PANELS: { [string]: { title: string, rows: () -> { Row } } } = {
	up = { title = "Upgrades", rows = function()
		local out = {}
		for i, u in Config.UPGRADES do
			local l = (state :: any)[u.key]; local max, cost = l >= u.max, Logic.upgradeCost(state, i)
			local sub = if u.key == "bite" then string.format("Power %.1f. %s needs %d", Logic.power(state), Config.ZONES[zone].cake, Config.ZONES[zone].hp) elseif u.key == "belly" then "Holds " .. Logic.capacity(state, passes) .. " blocks" else "Speed " .. Logic.speed(state)
			table.insert(out, { a = u.name .. ", level " .. l, b = sub, t = if max then "Max" else fmt(cost), on = not max and state.coins >= cost, go = function() act("upgrade", i) end })
		end
		return out
	end },
	jar = { title = "Cookie jar", rows = function()
		local z, out = Config.ZONES[zone], {}
		table.insert(out, { a = if hatched == "" then "Hatch a pet" else hatched, b = "Your best pets follow you", t = fmt(z.jar), on = state.coins >= z.jar and zone <= state.open, go = function() act("hatch", zone) end })
		for k = 1, 3 do local p = Config.PETS[(zone - 1) * 3 + k]; table.insert(out, { a = p.name, b = string.format("%s, %d%% chance, +%.1fx coins", Config.RARITY[k], Config.ODDS[k], p.bonus), color = p.color }) end
		return out
	end },
	pets = { title = "Pets", rows = function()
		local out, team = {}, Logic.team(state, passes)
		for id = #Config.PETS, 1, -1 do local n, p = state.pets[tostring(id)], Config.PETS[id]
			if n then table.insert(out, { a = p.name .. " x" .. n, b = string.format("%s, +%.1fx%s", Config.RARITY[p.rarity], p.bonus, if table.find(team, id) then ", following you" else ""), color = p.color }) end
		end
		if #out == 0 then table.insert(out, { a = "No pets yet", b = "Hatch one at a cookie jar" }) end
		return out
	end },
	zones = { title = "Zones", rows = function()
		local out = {}
		for i, z in Config.ZONES do local mine = i <= state.open
			table.insert(out, { a = z.name, b = z.cake .. ", " .. fmt(z.value) .. " per block", t = if i == zone then "Here" elseif mine then "Travel" else fmt(z.cost), on = i ~= zone and (mine or (i == state.open + 1 and state.coins >= z.cost)), go = function() if mine then act("travel", i) else act("unlock") end end })
		end
		return out
	end },
	reb = { title = "Rebirth", rows = function()
		local cost = Logic.rebirthCost(state)
		return { { a = "Rebirths: " .. state.rebirths, b = "Coins go from x" .. state.rebirths + 1 .. " to x" .. state.rebirths + 2 .. " for good", t = fmt(cost), on = state.coins >= cost, go = function() act("rebirth") end }, { a = "You lose", b = "Coins, upgrades and zones" }, { a = "You keep", b = "Pets, passes and boosts" } }
	end },
	gifts = { title = "Gifts", rows = function()
		local now = workspace:GetServerTimeNow(); local coinsToday, streak = Logic.dailyReward(state, now // 1); local ready = state.day < now // 86400
		return { { a = if ready then "Daily gift, day " .. streak else "Daily gift claimed", b = if ready then fmt(coinsToday) .. " coins" else "Come back tomorrow for a bigger one", t = "Claim", on = ready, go = function() act("daily") end }, { a = "Codes", b = "Type a code below" } }
	end },
	shop = { title = "Shop", rows = function()
		local out = {}
		for _, p in Config.PASSES do if p.id > 0 or RunService:IsStudio() then
			table.insert(out, { a = p.name, b = p.info, t = if passes[p.key] then "Owned" else price(p, Enum.InfoType.GamePass), on = p.id > 0 and not passes[p.key], go = function() MarketplaceService:PromptGamePassPurchase(player, p.id) end }) end end
		for _, p in Config.PRODUCTS do if p.id > 0 or RunService:IsStudio() then
			table.insert(out, { a = p.name, b = p.info, t = price(p, Enum.InfoType.Product), on = p.id > 0, go = function() MarketplaceService:PromptProductPurchase(player, p.id) end }) end end
		if #out == 0 then table.insert(out, { a = "Shop opening soon", b = "Nothing for sale yet" }) end
		return out
	end },
}
-- rows are updated in place, so a tap is never lost when coins change
local function render()
	if not open then return end
	rows = PANELS[open].rows(); title.Text = PANELS[open].title; codeBox.Visible = open == "gifts"
	for i, r in rows do
		local f = frames[i]
		if not f then
			local box = Ui.make("Frame", { LayoutOrder = i, Size = UDim2.new(1, -14, 0, 60), BackgroundColor3 = Color3.fromHex("ffe7bd") }, scroll)
			f = { box = box, chip = Ui.make("Frame", { Size = UDim2.new(0, 10, 1, 0) }, box),
				a = Ui.text(box, { Position = UDim2.fromOffset(16, 5), Size = UDim2.new(1, -120, 0, 24), TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd, TextWrapped = false }),
				b = Ui.text(box, { Position = UDim2.fromOffset(16, 28), Size = UDim2.new(1, -120, 0, 28), Font = Enum.Font.GothamMedium, TextSize = 12, TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top }),
				btn = Ui.button(box, "", { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -8, 0.5, 0), Size = UDim2.fromOffset(88, 42), TextSize = 14 }, function() local now = rows[i]; if now and now.on and now.go then now.go() end end) }
			frames[i] = f
		end
		f.box.Visible = true; f.a.Text = r.a; f.b.Text = r.b; f.btn.Visible = r.t ~= nil; f.btn.Text = r.t or ""; f.btn.BackgroundColor3 = if r.on then Ui.GOLD else Ui.GREY; f.btn.AutoButtonColor = r.on == true
		local w = if r.t then -120 else -24; f.a.Size = UDim2.new(1, w, 0, 24); f.b.Size = UDim2.new(1, w, 0, 28)
		f.chip.Visible = r.color ~= nil; if r.color then f.chip.BackgroundColor3 = Color3.fromHex(r.color) end
	end
	for i = #rows + 1, #frames do frames[i].box.Visible = false end
end
local function show(name: string?) open = if open == name then nil else name; hatched = ""; panel.Visible = open ~= nil; scroll.CanvasPosition = Vector2.zero; render() end
Ui.button(panel, "Close", { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -10, 0, 8), Size = UDim2.fromOffset(76, 38), TextSize = 15 }, function() show(nil) end)
for i, b in { { "up", "Upgrades" }, { "pets", "Pets" }, { "zones", "Zones" }, { "reb", "Rebirth" }, { "gifts", "Gifts" }, { "shop", "Shop" } } do
	Ui.button(hud, b[2], { Position = UDim2.fromOffset(10 + (i - 1) % 2 * 84, 84 + (i - 1) // 2 * 48), Size = UDim2.fromOffset(78, 40), TextSize = 13, BackgroundColor3 = if b[1] == "shop" then Ui.PINK else Ui.GOLD, TextColor3 = if b[1] == "shop" then Color3.new(1, 1, 1) else Ui.INK }, function() show(b[1]) end)
end
local function burp() if os.clock() - burpAt >= Config.BURP_COOLDOWN then burpAt = os.clock(); act("burp"); play("burp", 0.8) end end
local burpButton = Ui.button(gui, "Burp", { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -14, 0.5, 0), Size = UDim2.fromOffset(76, 76), TextSize = 18 }, burp); scaled(burpButton); rescale()
UserInputService.InputBegan:Connect(function(input, typing) if not typing and (input.KeyCode == Enum.KeyCode.B or input.KeyCode == Enum.KeyCode.ButtonX) then burp() end end)
ProximityPromptService.PromptTriggered:Connect(function(prompt)
	local p = prompt.Parent; if not p then return end
	if p.Name == "Jar" then if open ~= "jar" then show("jar") end elseif p.Name == "Gate" then act("unlock") end
end)

-- ===== effects =====
local crumbs: { { part: Part, v: Vector3, t: number } } = {}
local function crumb(pos: Vector3, color: Color3)
	if #crumbs > 60 then return end
	local p = Ui.make("Part", { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Material = Enum.Material.SmoothPlastic, Size = Vector3.one * 1.2, Color = color, Position = pos }, workspace)
	table.insert(crumbs, { part = p, v = Vector3.new(math.random(-14, 14), math.random(16, 34), math.random(-14, 14)), t = 0.8 })
end
Cakes.onEaten = crumb
local function burst(n: number, color: Color3) local c = player.Character; if c then local at = c:GetPivot().Position; for _ = 1, n do crumb(at, color) end end end
local function ring(pos: Vector3)
	local p = Ui.make("Part", { Shape = Enum.PartType.Cylinder, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Material = Enum.Material.Neon, Color = Color3.fromHex("b6f04a"), Transparency = 0.35, Size = Vector3.new(1, 4, 4), CFrame = CFrame.new(pos) * CFrame.Angles(0, 0, math.pi / 2) }, workspace)
	local t = TweenService:Create(p, TweenInfo.new(0.5), { Size = Vector3.new(1, Config.BURP_RANGE * 2, Config.BURP_RANGE * 2), Transparency = 1 }); t.Completed:Connect(function() p:Destroy() end); t:Play()
end
remotes:WaitForChild("Fx").OnClientEvent:Connect(function(kind: string, a: any, b: any)
	if kind == "chomp" then play("bite", 1.2 + math.random() * 0.5)
	elseif kind == "say" then say(a)
	elseif kind == "ding" then play("cash", 1.4)
	elseif kind == "win" then say(a, 3.5); play("win"); burst(24, Ui.GOLD)
	elseif kind == "sold" then say("+" .. fmt(a) .. " coins"); play("burp", 1.3); play("cash"); burst(16, Ui.GOLD)
	elseif kind == "hatched" then local p = Config.PETS[a]; hatched = Config.RARITY[p.rarity] .. ": " .. p.name; play(if p.rarity == 3 then "win" else "cash"); render(); if open ~= "jar" then say(hatched) end
	elseif kind == "ring" then ring(a)
	elseif kind == "knock" then
		say(b, 3); play("burp")
		local char = player.Character; local r = char and char:FindFirstChild("HumanoidRootPart"); local hum = char and char:FindFirstChildOfClass("Humanoid")
		if r and r:IsA("BasePart") and hum then
			hum.PlatformStand = true; r.AssemblyLinearVelocity = a; r.AssemblyAngularVelocity = Vector3.new(9, 4, 9)
			task.delay(1.3, function() if hum.Parent then hum.PlatformStand = false; hum:ChangeState(Enum.HumanoidStateType.GettingUp) end end)
		end
	end
end)

-- ===== guide trail to the burp pad when you are full =====
local pad0: Attachment, pad1 = Instance.new("Attachment"), Instance.new("Attachment")
pad1.Parent = workspace.Terrain
local beam: Beam = Ui.make("Beam", { Attachment0 = pad0, Attachment1 = pad1, Width0 = 2, Width1 = 2, FaceCamera = true, Color = ColorSequence.new(Color3.fromHex("ffd166")), LightEmission = 0.6, Enabled = false, Transparency = NumberSequence.new(0.2) }, workspace)

-- ===== state =====
remotes:WaitForChild("State").OnClientEvent:Connect(function(s: any, p: any, storm: number)
	state = Logic.repair(s); passes = p; stormUntil = storm
	local cap = Logic.capacity(state, passes); local now = workspace:GetServerTimeNow()
	coins.Text = fmt(state.coins); belly.Text = state.full .. " / " .. cap; fill.Size = UDim2.fromScale(math.clamp(state.full / cap, 0, 1), 1)
	info.Text = string.format("Coins x%.1f", Logic.mult(state, passes, now, stormUntil > now))
	local full = state.full >= cap
	if full and not beam.Enabled then say("Belly full. Follow the trail to the burp pad", 3) end
	beam.Enabled = full
	for _, z in world:GetChildren() do local g = z:FindFirstChild("Gate")
		if g and g:IsA("BasePart") then local shut = g:GetAttribute("Zone") :: number > state.open; g.CanCollide = shut; g.Transparency = if shut then 0.25 else 1
			local sign, prompt = g:FindFirstChild("Sign"), g:FindFirstChildOfClass("ProximityPrompt"); if sign and sign:IsA("BillboardGui") then sign.Enabled = shut end; if prompt then prompt.Enabled = g:GetAttribute("Zone") == state.open + 1 end end end
	render()
end)
remotes:WaitForChild("Cake").OnClientEvent:Connect(function(i: number, kind: string, list: { number }) 
	if kind == "refill" and i == zone and player.Character then -- lift anyone standing where the new cake lands
		local at = player.Character:GetPivot(); local p = at.Position - Vector3.new(0, 0, Config.zoneZ(i))
		if math.max(math.abs(p.X), math.abs(p.Z)) < 38 then player.Character:PivotTo(at + Vector3.new(0, 150 - p.Y, 0)) end
	end
	Cakes.receive(i, kind, list); if kind == "full" then Cakes.near(zone) end
end)

local last = 0
RunService.Heartbeat:Connect(function(dt)
	Cakes.step(dt)
	local char = player.Character; local r = char and char:FindFirstChild("HumanoidRootPart")
	if r and r:IsA("BasePart") then
		Pets.step(dt, r.Position)
		if pad0.Parent ~= r then pad0 = Instance.new("Attachment"); pad0.Parent = r; beam.Attachment0 = pad0 end
		local z = Config.zoneAt(r.Position.Z)
		if z ~= zone or last == 0 then
			zone = z; last = 1; Cakes.near(zone); say(Config.ZONES[zone].name); pad1.WorldPosition = Config.PAD + Vector3.new(0, 1, Config.zoneZ(zone)); render()
			local air = Lighting:FindFirstChildOfClass("Atmosphere"); if air then TweenService:Create(air, TweenInfo.new(1.5), { Color = Color3.fromHex(Config.ZONES[zone].sky) }):Play() end
		end
	end
	for i = #crumbs, 1, -1 do local c = crumbs[i]; c.t -= dt; c.v -= Vector3.new(0, 90 * dt, 0); if c.t <= 0 then c.part:Destroy(); table.remove(crumbs, i) else c.part.Position += c.v * dt end end
	local wait = Config.BURP_COOLDOWN - (os.clock() - burpAt)
	burpButton.Text = if wait > 0 then tostring(math.ceil(wait)) else "Burp"; burpButton.BackgroundColor3 = if wait > 0 then Ui.GREY else Ui.GOLD
end)
-- the server ignores requests until your save has loaded, so keep asking for the cakes until they arrive
task.spawn(function() while not workspace:FindFirstChild("Cake1") and not workspace:FindFirstChild("Cake2") do act("ready"); task.wait(2) end end)
say("Eat the cake", 4)
