--!nocheck
-- lune run tests/play.luau     Boots the real client in the mock engine and plays it.
local E = require("./engine")
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local R = require("@lune/roblox")
local V3 = R.Vector3
local task = E.task

-- module tree + require
local loaded = {}
local function mount(path, parent)
	local n = E.new("ModuleScript", parent)
	n.Name = path:match("([^/]+)$"):gsub("%.luau$", "")
	rawset(n, "__path", path)
	return n
end
local shared = E.new("Folder", E.service("ReplicatedStorage")) shared.Name = "Castaway"
for _, f in fs.readDir("src/shared") do mount("src/shared/" .. f, shared) end
local client = E.new("LocalScript", E.service("StarterPlayer")) client.Name = "CastawayClient"
for _, f in fs.readDir("src/client") do if f ~= "init.client.luau" then mount("src/client/" .. f, client) end end
local function run(path, node)
	local env = table.clone(E.globals)
	env.script = node
	env.require = function(m)
		if loaded[m] == nil then loaded[m] = run(m.__path, m) end
		return loaded[m]
	end
	return luau.load(fs.readFile(path), { debugName = path, environment = env, injectGlobals = true, codegenEnabled = true })()
end
E.run = run
local function get(root, name) for _, c in root.__kids do if c.__p.Name == name then if loaded[c] == nil then loaded[c] = run(c.__path, c) end return loaded[c] end end end

-- shrink the expensive parts; everything else runs as shipped
local Config = get(shared, "Config")
for k, v in { WaterCells = 32, DetailRadius = 0, RippleFrames = 2, RippleSize = 16, TextureSize = 32, SandTextureSize = 32, FineCells = 12, CoarseCells = 10, FarCell = 8, HandVoxel = 0.04, SandCell = 0.5 } do Config[k] = v end
for k in Config.Counts do Config.Counts[k] = math.ceil(Config.Counts[k] * 0.22) end

local t0 = os.clock()
-- server first
local svc = run("src/server/init.server.luau", E.new("Script", E.service("ServerScriptService")))
local remote = E.service("ReplicatedStorage"):FindFirstChild("CastawayReady")
rawset(remote, "__server", remote.OnServerEvent)

local Ground = get(client, "Ground")
local ISLAND = get(shared, "Island")
E.groundHeight = function(x, z) if math.abs(x) < 319 and math.abs(z) < 319 then return Ground.field:height(x, z) end return ISLAND.height(x, z) end
run("src/client/init.client.luau", client)
for _ = 1, 4000 do if E.root and not E.root.Anchored then break end task.wait() end
print(string.format("booted in %.1fs: %d meshes, %.0fk source tris", os.clock() - t0, E.stats.meshes, E.stats.tris / 1000))
assert(E.root and not E.root.Anchored, "player never spawned")

local Bodies, Hands, Player, Flora, Fire, Water, Survival = get(client, "Bodies"), get(client, "Hands"), get(client, "Player"), get(client, "Flora"), get(client, "Fire"), get(client, "Water"), get(client, "Survival")
local RS = E.service("RunService")
local UIS = E.service("UserInputService")
local dt = 1 / 30
local function frames(n, each)
	for i = 1, n do
		E.render(dt)
		RS.PreSimulation:Fire(dt)
		E.physics(dt)
		if each then each(i) end
		task.wait()
	end
end
local fails = 0
local function check(name, ok, detail) print((if ok then "  ok   " else "  FAIL ") .. name .. "  " .. tostring(detail or "")) if not ok then fails += 1 end end
local function input(t, k, z, d) return { UserInputType = t or R.Enum.UserInputType.Keyboard, KeyCode = k or R.Enum.KeyCode.Menu, Position = z or V3.zero, Delta = d or V3.zero } end
local M1, M2 = R.Enum.UserInputType.MouseButton1, R.Enum.UserInputType.MouseButton2
local function lookAt(p)
	local d = (p - Player.eye.Position).Unit
	Player.yaw, Player.pitch = math.atan2(-d.X, -d.Z), math.asin(d.Y)
end
local function standBy(p, back)
	local at = p + V3.new(back or 2.6, 0, 0)
	E.root.CFrame = R.CFrame.new(at.X, E.groundHeight(at.X, at.Z) + 2.95, at.Z)
	E.root.AssemblyLinearVelocity = V3.zero
end
local ONLY = require("@lune/process").args
local function scene(name, fn) if #ONLY == 0 or table.find(ONLY, name) then print(name) fn() end end

frames(10)
check("standing on sand", math.abs(E.root.Position.Y - E.groundHeight(E.root.Position.X, E.root.Position.Z) - 2.95) < 0.2)
local function small(kind, max) for _, b in Bodies.list do if b.kind == kind and not b.busy and b.radius < (max or 9) and (kind ~= "rock" or b.part.Position.Y > 0.6) then return b end end end

local function pick(b, button, stay)
	if stay then -- bring it to us instead of walking over
		b.part.CFrame = R.CFrame.new(Player.position() + V3.new(-2.4, -2.6, 0.6)) * b.part.CFrame.Rotation
	else
		standBy(b.part.Position)
	end
	frames(6)
	for _ = 1, 4 do lookAt(b.part.Position) frames(1) end
	UIS.InputBegan:Fire(input(button or M1), false)
	UIS.InputEnded:Fire(input(button or M1), false)
	frames(45)
end

scene("pickup", function()
	local b = small("rock", 0.55)
	local y0 = b.part.Position.Y
	pick(b)
	check("rock is in the right hand", Hands.held(1) == b)
	local h = Hands.hands[1]
	local gap = (h.cf * V3.new(-0.012, -0.066, -0.215) - b.part.Position).Magnitude
	check("palm rests on the rock surface", gap < b.radius * 1.9, `palm-centre distance {gap}, radius {b.radius}`)
	check("lifted off the ground", b.part.Position.Y > y0 + 0.6, `{y0} -> {b.part.Position.Y}`)
	local curls = {} for f = 1, 5 do curls[f] = string.format("%.2f", h.pose[f][1] + h.pose[f][2] + h.pose[f][3]) end
	print("       finger curls " .. table.concat(curls, " "))
	local s = small("stick")
	pick(s, M2, true)
	check("stick is in the left hand", Hands.held(-1) == s)
	UIS.InputBegan:Fire(input(nil, R.Enum.KeyCode.G), false) frames(3)
	check("thrown", Hands.held(1) == nil and b.part.AssemblyLinearVelocity.Magnitude > 5, b.part.AssemblyLinearVelocity)
	UIS.InputBegan:Fire(input(nil, R.Enum.KeyCode.Q), false) frames(3)
	check("dropped", Hands.held(-1) == nil)
	local big for _, r in Bodies.list do if r.kind == "rock" and r.radius > 0.65 and r.part.Position.Y > 0.5 and Hands.canLift(r) then big = r end end
	if big then pick(big) check("big rock takes both hands", Hands.held(1) == big and Hands.held(-1) == big, `mass {big.part.Mass}`) Hands.releaseAll() frames(2) else print("       (no big rock in this shrunken world)") end
end)

scene("knapping", function()
	local n0 = #Bodies.list
	local a, b = small("rock", 0.6), nil
	for _, r in Bodies.list do if r ~= a and r.kind == "rock" and r.volume > 0.12 then b = r break end end
	a.vel = V3.new(0, -16, 0)
	local hits = 0
	for _ = 1, 40 do
		if b.busy then break end
		a.lastHit = 0
		hits += 1
		Bodies.contact(a, b.part)
		task.wait()
	end
	for _ = 1, 30 do task.wait() end
	local sharp = 0
	for _, r in Bodies.list do if r.kind == "rock" then sharp = math.max(sharp, r.sharp) end end
	check("stones break into shards", #Bodies.list > n0, `{n0} -> {#Bodies.list} objects after {hits} blows, best edge {sharp}`)
	check("a shard has a usable edge", sharp > 0.35)
	-- a thin flake must beat a chunky lump, whichever way it is turned
	local function slab(t, turn)
		local pts = {}
		for x = -1, 1, 2 do for y = -1, 1, 2 do for z = -1, 1, 2 do table.insert(pts, turn * V3.new(x, y * t, z)) end end end
		return Bodies.sharpness({ p = pts })
	end
	local tilt = R.CFrame.Angles(0.7, 0.4, 0.9)
	check("thin flakes are sharper than lumps", slab(0.2, tilt) > slab(0.8, tilt) + 0.2 and math.abs(slab(0.2, tilt) - slab(0.2, R.CFrame.new())) < 0.12, `flake {slab(0.2, tilt)} lump {slab(0.8, tilt)}`)
	frames(10)
end)

scene("felling", function()
	local tree for part in E.parts do if part.Name == "Trunk" and part.Anchored then
		local low = E.groundHeight(part.Position.X, part.Position.Z)
		if part.Position.Y - low > 3 and part.Position.Y - low < 6 then tree = part break end end end
	standBy(tree.Position, 4) frames(4)
	local tool = small("rock", 0.6) tool.sharp = 0.7
	local start = tree.Position
	local hits, trunks = 0, 0
	for i = 1, 60 do
		local target for part in E.parts do if part.Name == "Trunk" and (part.Position - start).Magnitude < 0.3 then target = part end end
		if not target then break end
		hits += 1
		Bodies.treeHit(target, tool, target.CFrame * V3.new(target.Size.X / 2, 0.1, 0), V3.new(-14, -3, 0))
		for _ = 1, 4 do task.wait() end
	end
	local loose = 0
	for part in E.parts do if part.Name == "Trunk" and not part.Anchored then loose += 1 end end
	check("palm falls", loose > 3, `{hits} blows, {loose} trunk joints now falling`)
	check("takes honest work", hits >= 6 and hits < 40, hits)
	frames(60)
	-- a lone joint becomes a log, which splits
	local at = V3.new(tree.Position.X + 6, 5, tree.Position.Z)
	local log = Bodies.spawn("trunk", "log", R.CFrame.new(at), V3.new(1.2, 3, 1.2))
	local w0 = #Bodies.list
	Bodies.splitLog(log)
	check("log splits in two", #Bodies.list == w0 + 1)
	frames(5)
end)

scene("coconut", function()
	local nut = Bodies.spawn("nut", "nut", R.CFrame.new(Player.position()), V3.new(0.48, 0.48, 0.48))
	Bodies.openNut(nut)
	local half = small("nuthalf")
	check("opens", half ~= nil)
	half.part.CFrame = R.CFrame.new(Player.position() + V3.new(-2.6, -2.5, 0)) half.awake = true
	pick(half, M1, true)
	local w, f = Survival.water, Survival.food
	UIS.InputBegan:Fire(input(nil, R.Enum.KeyCode.F), false) frames(1)
	UIS.InputBegan:Fire(input(nil, R.Enum.KeyCode.F), false) frames(1)
	check("drink then eat", Survival.water > w + 20 and Survival.food > f + 10, `water {w}->{Survival.water} food {f}->{Survival.food}`)
	Hands.releaseAll()
end)

scene("fire", function()
	local base = V3.new(Player.position().X, 0, Player.position().Z)
	base = V3.new(base.X, E.groundHeight(base.X, base.Z) + 0.5, base.Z)
	local tinder = Bodies.spawn("frond", "frond", R.CFrame.new(base), V3.new(0.6, 0.6, 0.6))
	local stick = Bodies.spawn("stick", "stick", R.CFrame.new(base + V3.new(0, 0.6, 0)), V3.new(0.4, 3, 0.4))
	local sparks = 0
	-- a decent blow with the stones held two studs above it, twice a second (measured from the scripted player in tests/film)
	local from = tinder.part.Position + V3.yAxis * (2 + tinder.part.Size.Magnitude * 0.25)
	while not Fire.get(tinder.part).burning and sparks < 40 do sparks += 1 Fire.spark(from, 0.4) frames(14) end
	check("striking lights tinder, but not at once", Fire.get(tinder.part).burning and sparks >= 3 and sparks <= 10, `{sparks} strikes`)
	local caught
	local warm = 0
	for i = 1, 300 do
		frames(1)
		warm = math.max(warm, Fire.warmth(base))
		if Fire.get(stick.part).burning then caught = i break end
	end
	check("fire spreads to kindling", caught ~= nil, `after {(caught or 0) / 30}s`)
	check("fire warms you", warm > 0.5, warm)
	Fire.soak(stick.part)
	check("water puts it out", not Fire.get(stick.part).burning)
end)

scene("digging", function()
	local p = Player.position()
	local at = V3.new(p.X - 2, 0, p.Z)
	at = V3.new(at.X, E.groundHeight(at.X, at.Z), at.Z)
	local y0 = at.Y
	for _ = 1, 4 do lookAt(at) frames(1) end
	for _ = 1, 5 do
		local aim = Hands.aim()
		UIS.InputBegan:Fire(input(M1), false)
		UIS.InputEnded:Fire(input(M1), false)
		frames(28)
	end
	local low = y0
	for x = -4, 0, 0.5 do for z = -2, 2, 0.5 do low = math.min(low, E.groundHeight(p.X + x, p.Z + z) - (E.groundHeight(p.X + x + 9, p.Z + z) - E.groundHeight(p.X + x + 9, p.Z + z))) end end
	check("five scoops make a hole", low < y0 - 0.4, `{y0 - low} studs deep`)
end)

scene("swimming", function()
	local x = 40
	while ISLAND.height(x, 0) > -8 do x += 1 end
	E.root.CFrame = R.CFrame.new(x, 2, 0)
	frames(110)
	check("floats in deep water", Player.swimming and math.abs(E.root.Position.Y) < 3, `y {E.root.Position.Y} depth {Player.depth}`)
	local log = Bodies.spawn("stick", "stick", R.CFrame.new(x + 3, 2, 0), V3.new(0.6, 4, 0.6))
	local rock = Bodies.spawn("rock", "rock", R.CFrame.new(x - 3, 2, 0), V3.new(0.5, 0.5, 0.5))
	for _, b in { log, rock } do b.awake = true b.part.Anchored = false end
	frames(110)
	check("wood floats", math.abs(log.part.Position.Y) < 1.5, log.part.Position.Y)
	check("rock sinks", rock.part.Position.Y < -5, rock.part.Position.Y)
	E.humanoid.__p.MoveDirection = V3.new(-1, 0, 0)
	Player.yaw, Player.pitch = math.pi / 2, 0
	frames(260)
	check("swims ashore", E.root.Position.X < x - 20, `{x} -> {E.root.Position.X}`)
	E.humanoid.__p.MoveDirection = V3.zero
end)

scene("death", function()
	local old = E.root
	Survival.water = 0
	E.humanoid:TakeDamage(1000)
	local t = os.clock()
	while os.clock() - t < 40 do task.wait() if E.root ~= old and not E.root.Anchored then break end end
	check("respawns", E.root ~= old and not E.root.Anchored and Survival.water > 50)
	frames(5)
end)

local n = 0 for _ in E.problems do n += 1 end
print(if fails == 0 and n == 0 then "ALL PASS" else `{fails} failed checks, {n} API problems`)
require("@lune/process").exit(if fails == 0 and n == 0 then 0 else 1)
