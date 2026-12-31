--!nocheck
-- lune run tests/film/fire.luau <outdir> [first shot] [last shot]
-- One continuous playthrough of the real game, from two stones on the beach to a fire at dusk.
-- Everything goes through the player's own controls: look, walk, mouse buttons, mouse swings, keys.
local W = require("./world")
local E, R = W.E, require("@lune/roblox")
local V3, CF = R.Vector3, R.CFrame
local args = require("@lune/process").args
local FIRST, LAST = tonumber(args[2] or 1), tonumber(args[3] or 99)
W.boot(args[1])
W.fov = 88 -- upright frame: open the lens so both hands stay in shot
local Player, Hands, Bodies, Fire, Flora, Sky, Ground = W.client("Player"), W.client("Hands"), W.client("Bodies"), W.client("Fire"), W.client("Flora"), W.client("Sky"), W.client("Ground")
local Island, Effects = W.shared("Island"), W.client("Effects")
local UIS = E.service("UserInputService")
local Key, Type = R.Enum.KeyCode, R.Enum.UserInputType
local up = V3.yAxis

-- controls ----------------------------------------------------------------------------------------
local function input(t, k, z, d) return { UserInputType = t or Type.Keyboard, KeyCode = k or Key.Menu, Position = z or V3.zero, Delta = d or V3.zero } end
local BUTTON = { [1] = Type.MouseButton1, [-1] = Type.MouseButton2 }
local function down(side) UIS.InputBegan:Fire(input(BUTTON[side]), false) end
local function lift(side) UIS.InputEnded:Fire(input(BUTTON[side]), false) end
local function key(k) UIS.InputBegan:Fire(input(nil, k), false) end
local function scroll(n) UIS.InputChanged:Fire(input(Type.MouseWheel, nil, V3.new(0, 0, n)), false) end

-- camera: a person's head, not a tripod ----------------------------------------------------------------
local gaze, speed = nil, 5 -- point (or function) being looked at
local yawV, pitchV = 0, 0
local function wrap(a) return (a + math.pi) % (2 * math.pi) - math.pi end
local function steer(dt)
	if not gaze then return end
	local p = if type(gaze) == "function" then gaze() else gaze
	local d = p - Player.eye.Position
	if d.Magnitude < 0.05 then return end
	d = d.Unit
	local n = W.now
	local wy = math.atan2(-d.X, -d.Z) + 0.007 * math.noise(n * 0.7, 1.5) + 0.003 * math.noise(n * 2.1, 7.5)
	local wp = math.asin(d.Y) + 0.006 * math.noise(n * 0.8, 3.5) + 0.003 * math.noise(n * 2.3, 9.5)
	local k = speed
	yawV += (wrap(wy - Player.yaw) * k * k - 2 * k * yawV) * dt
	pitchV += ((wp - Player.pitch) * k * k - 2 * k * pitchV) * dt
	Player.yaw += yawV * dt
	Player.pitch = math.clamp(Player.pitch + pitchV * dt, -1.45, 1.4)
end
local function snap() -- after a cut, be looking there already
	yawV, pitchV = 0, 0
	for _ = 1, 30 do
		local p = if type(gaze) == "function" then gaze() else gaze
		local d = (p - Player.eye.Position).Unit
		Player.yaw, Player.pitch = math.atan2(-d.X, -d.Z), math.asin(d.Y)
		W.tick(1 / 60)
	end
end

local rolling, cutNext = false, false
local hour0, hourRate = 7.6, 0
local function go(seconds, each)
	local n = math.max(1, math.floor(seconds * 30 + 0.5))
	for i = 1, n do
		if each then each(i / n, i / 30) end
		for _ = 1, 2 do
			Sky.hour = hour0
			hour0 += hourRate / 60
			steer(1 / 60)
			W.tick(1 / 60)
		end
		if rolling then W.write(cutNext) cutNext = false end
	end
end
local shot = 0
local function action(name)
	shot += 1
	rolling = shot >= FIRST and shot <= LAST
	W.recording = rolling
	cutNext = true
	print(string.format("shot %d  %s  frame %d", shot, name, W.frame + 1))
end
local function cut() rolling = false W.recording = false end
local function done() if shot >= LAST then W.finish() print("frames", W.frame) for m in E.problems do print("PROBLEM", m) end require("@lune/process").exit(0) end end

local function ground(p, h) return V3.new(p.X, E.groundHeight(p.X, p.Z) + (h or 0), p.Z) end
local function stand(p)
	local move = ground(p, 2.95) - E.root.Position
	E.root.CFrame = CF.new(ground(p, 2.95))
	for _, s in { 1, -1 } do -- a cut keeps what is in your hands
		local b = Hands.held(s)
		if b then b.part.CFrame += move end
	end
	E.root.AssemblyLinearVelocity = V3.zero
	E.humanoid.__p.MoveDirection = V3.zero
	Ground.update(Player.position(), true)
end
local function walk(dir) E.humanoid.__p.MoveDirection = if dir then V3.new(dir.X, 0, dir.Z).Unit else V3.zero end

-- swinging: mouse movement while the button is down. est mirrors the game's own swing state.
local est = { [1] = V3.zero, [-1] = V3.zero }
local hits = 0
local onHit = Bodies.onHit
Bodies.onHit = function(b, heft)
	hits += 1
	for s, v in est do if Hands.held(s) == b then est[s] = v * 0.55 end end
	onHit(b, heft)
end
local function swingTo(side, x, y)
	local d = (V3.new(x, y, 0) - est[side]) / 0.0085
	est[side] = V3.new(x, y, 0)
	UIS.InputChanged:Fire(input(Type.MouseMovement, nil, nil, V3.new(d.X, -d.Y, 0)), false)
end
-- keys: {seconds, x, y}, eased between
local function swing(side, keys)
	down(side)
	local px, py = est[side].X, est[side].Y
	for _, k in keys do
		local n = math.max(1, math.floor(k[1] * 30 + 0.5))
		local h = hits
		go(k[1], function(f)
			if hits ~= h then return end -- the blow landed: the arm stops driving
			local e = if k[4] then f ^ 1.6 else f * f * (3 - 2 * f)
			swingTo(side, px + (k[2] - px) * e, py + (k[3] - py) * e)
		end)
		px, py = est[side].X, est[side].Y
	end
	lift(side)
	est[side] = V3.zero -- the game relaxes the arm once the button is up
end

local function hold(side, b, quiet)
	-- walk-up pickup through the real controls
	gaze = function() return b.part.Position end
	for _ = 1, 90 do
		local a = Hands.aim()
		if a and a.body == b then break end
		go(1 / 30)
	end
	down(side) lift(side)
	for _ = 1, 60 do go(1 / 30) if Hands.held(side) == b then break end end
	if Hands.held(side) ~= b then local a = Hands.aim() error(`missed the pickup of {b.kind}: aim {a and a.kind} {a and a.position} at {b.part.Position} eye {Player.eye.Position} phase {Hands.hands[side].phase}`) end
	if not quiet then go(0.3) end
end
local function place(b, cf)
	b.part.CFrame = cf
	b.part.AssemblyLinearVelocity, b.part.AssemblyAngularVelocity = V3.zero, V3.zero
	b.awake = true
	b.part.Anchored = false
end
local function spawn(name, kind, at, scale, variant)
	local b = Bodies.spawn(name, kind, at, scale, variant)
	b.awake = true
	b.part.Anchored = false
	return b
end
-- off camera: conjure an object straight into a hand using the normal grab
local function equip(side, b)
	place(b, CF.new(ground(Player.position() + Player.eye.LookVector * V3.new(1, 0, 1) * 1.8 + Player.eye.RightVector * side * 0.4, b.radius * 0.8)) * b.part.CFrame.Rotation)
	go(0.1)
	assert(Hands.grab(side, { kind = "body", body = b, position = b.part.Position }), "could not grab " .. b.kind)
	go(1.2)
	assert(Hands.held(side) == b, "lost hold of " .. b.kind)
end

-- the place ------------------------------------------------------------------------------------------------
local home = Player.position()
local sea = V3.new(home.X, 0, home.Z).Unit
local right = (-sea):Cross(up) -- facing inland
for _, b in table.clone(Bodies.list) do -- clear the stage, but only of loose stones and sticks
	if not b.busy and (b.part.Position - home).Magnitude < 16 then Bodies.remove(b) end
end

local A, B, shard, f
local function skipping(upto, count) if FIRST > upto then shot += count return true end return false end
if not skipping(2, 2) then
-- 1  morning: two stones ------------------------------------------------------------------------------------
stand(home + sea * 10)
f = -sea
A = spawn("rock", "rock", CF.new(ground(home + f * 1.3 + right * 0.55, 0.2)) * CF.Angles(0.3, 1.1, 0), V3.one * 0.36, 3)
B = spawn("rock", "rock", CF.new(ground(home + f * 1.5 - right * 0.75, 0.2)) * CF.Angles(0, 2.4, 0.2), V3.one * 0.35, 5)
hour0 = 7.75
A.damage, B.damage = -99, -99 -- no accidents while picking them up
gaze = home + f * 30 + up * 11
snap() go(0.3)
table.clear(W.particles)
action("stones")
walk(f)
local function left() return ((A.part.Position + B.part.Position) / 2 - Player.position()):Dot(f) end
go(0.5)
speed = 3.2
gaze = function() return (A.part.Position + B.part.Position) / 2 end
while left() > 3.1 do go(1 / 30) end
walk(nil)
go(0.3)
speed = 6
hold(1, A)
hold(-1, B)
speed = 5
gaze = function() return Player.position() + f * 6 - up * 0.6 end
go(0.55)

-- 2  knapping: hit them together until one breaks --------------------------------------------------------------
action("knapping") cutNext = false
gaze = function() return Player.position() + f * 3.2 + up * 0.35 end
A.damage = -0.8 -- stubborn: three good blows
math.randomseed(tonumber(args[4] or 1))
for i = 1, 6 do
	swing(1, { { 0.22, 0.5, 0.32 }, { 0.1, -0.75, -0.1, true }, { 0.1, 0.05, 0 } })
	if A.busy or B.busy then break end
	go(0.07)
end
go(0.25)
for _, b in Bodies.list do
	if b.kind == "rock" and b ~= A and b ~= B and (b.part.Position - Player.position()).Magnitude < 6 then
		print("  piece", b.radius, b.sharp, b.part.Position - Player.position())
		if not shard or b.sharp > shard.sharp then shard = b end
	end
end
if Hands.held(-1) then key(Key.Q) end
if Hands.held(1) then key(Key.E) end
speed = 6
gaze = function() return shard.part.Position end
go(0.45)
hold(1, shard, true)
-- turn it over in the light
speed = 5
gaze = function() return Player.position() + f * 3 + up * 0.7 end
go(0.35)
key(Key.R)
local face, area = W.flat(shard.part)
print("  broken face", face, area)
go(0.95, function(k)
	-- turn it with the mouse, as a player would, until the broken face looks back at us
	local space = Player.camera.Rotation * CF.Angles(0.2, 0.12, 0) * CF.Angles(0, 0, -1.75)
	local n = space:VectorToObjectSpace(shard.part.CFrame:VectorToWorldSpace(face))
	local want = space:VectorToObjectSpace(Player.camera:VectorToWorldSpace(V3.new(-0.45, 0.35, 1).Unit))
	local ax = n:Cross(want)
	if n:Dot(want) < 0 then ax = if ax.Magnitude > 0.05 then ax.Unit else V3.xAxis end
	local rate = 0.16 * math.min(1, k * 4)
	UIS.InputChanged:Fire(input(Type.MouseMovement, nil, nil, V3.new(-ax.Y * rate / 0.008, -ax.X * rate / 0.008, 0)), false)
end)
print("  facing", (Player.camera:VectorToObjectSpace(shard.part.CFrame:VectorToWorldSpace(face))))
UIS.InputEnded:Fire(input(nil, Key.R), false)
go(0.3)
cut() done()
else
	shard, B = spawn("rock", "rock", CF.new(ground(home, 1)), V3.one * 0.3, 3), spawn("rock", "rock", CF.new(ground(home + right * 2, 1)), V3.one * 0.35, 5)
	stand(home) f = -sea go(0.2)
	Hands.grab(1, { kind = "body", body = shard, position = shard.part.Position }) go(1)
end

if not skipping(5, 3) then
-- 3  felling a palm ----------------------------------------------------------------------------------------------
local tree, best = nil, 1e9
for p in E.parts do
	if p.Name == "Trunk" and p.Anchored then
		local low = E.groundHeight(p.Position.X, p.Position.Z)
		local y = p.Position.Y - low
		local d = (p.Position - home).Magnitude
		local score = d + 60 * p.Size.X
		if y > 2.6 and y < 5.4 and score < best then tree, best = p, score end
	end
end
local base = tree.Position
local lean = tree.CFrame.YVector * V3.new(1, 0, 1)
print("  tree", base, "diameter", tree.Size.X, "lean", lean)
local view = sea -- stand inland of it, looking out to sea
local r2 = view:Cross(up)
hour0 = 10.2
stand(base - view * 2.75 - r2 * 0.2)
local mark = V3.new(base.X, 0, base.Z)
local function trunkAt() -- the live trunk part nearest the cut
	local t, bd = nil, 1.2
	for p in E.parts do if p.Name == "Trunk" and p.Anchored then local d = (p.Position - base).Magnitude if d < bd then t, bd = p, d end end end
	return t
end
gaze = function() return base + V3.new(0, 0.15, 0) end
snap()
shard.sharp = math.max(shard.sharp, 0.85)
local fell = false
local strike0 = Flora.strike
function Flora.strike(s, ...) W.struck = s return strike0(s, ...) end
local function chop(n, deep)
	for i = 1, n do
		if fell or not trunkAt() then break end
		local h = hits
		swing(1, { { 0.2, 0.7, 0.4 }, { 0.1, -0.65, -0.45, true }, { 0.12, 0.25, 0.15 } })
		if hits == h then print("  swing missed", W.closest) end
		W.closest = nil
	end
end
scroll(3.1)
go(0.5)
action("chopping")
chop(3)
cut()
local function strikes(n)
	for _ = 1, n do
		local t = trunkAt()
		if not t then return end
		Bodies.treeHit(t, shard, t.CFrame * CF.new() * V3.zero + (r2 * 0.8 - view * 0.6).Unit * t.Size.X * 0.5, V3.new(-9, 0, 0))
		go(1 / 30)
	end
end
strikes(4)
go(0.4)
action("deeper")
chop(2)
cut()
-- skip ahead: one more good blow will finish it
do
	local g = W.struck
	print("  notch", g.notches[1].depth, "radius", g.radius)
	g.notches[1].depth = g.radius * 1.35 - 0.01
	strikes(0)
end
local crown
for p in E.parts do if p.Name == "Frond" and (p.Position * V3.new(1, 0, 1) - mark).Magnitude < 16 then crown = p break end end
W.hinge = base
action("timber")
for _ = 1, 4 do
	if not trunkAt() or fell then break end
	chop(1)
	local t = trunkAt()
	go(0.1)
	local top
	for p in E.parts do if p.Name == "Trunk" and not p.Anchored then top = p end end
	if top then fell = true end
end
print("  fell", fell)
local topSeg
for p in E.parts do if p.Name == "Trunk" and not p.Anchored and (not topSeg or p.Position.Y > topSeg.Position.Y) then topSeg = p end end
speed = 4.5
walk(-view - r2 * 0.6)
local mid
gaze = function() return if topSeg then base:Lerp(topSeg.Position, 0.62) else base end
go(0.8)
walk(nil)
go(2.9)
cut() done()
end

-- 4  splitting a log -----------------------------------------------------------------------------------------------
hour0 = 13.6
for _, b in table.clone(Bodies.list) do if not b.busy and b ~= shard and b ~= B and (b.part.Position - home).Magnitude < 14 then Bodies.remove(b) end end
local site = ground(home + sea * 1.5 - right * 3)
f = sea
right = f:Cross(up)
stand(site - f * 1.5)
local log = spawn("trunk", "log", CF.new(ground(site, 1.35)) * CF.Angles(0, 0.7, 0), V3.new(1.15, 2.7, 1.15), 2)
W.rest[log.part] = { cf = CF.new(ground(site, 1.3)) * CF.Angles(0, 0.7, 0), time = 0.01 }
gaze = function() return ground(site, 2.6) + f * 0.4 end
snap() go(0.4)
log.damage = 0.8
scroll(3.1)
go(0.3)
W.rest[log.part] = nil
action("splitting")
for i = 1, 5 do
	swing(1, { { 0.28, -0.1, 1.25 }, { 0.12, -0.15, -0.4, true }, { 0.14, -0.05, 0.6 } })
	print("  gap", W.closest, "damage", log.damage) W.closest = nil
	if log.busy then break end
	log.damage = math.max(log.damage, if i == 1 then 0.93 else 0.99)
end
print("  split", log.busy)
speed = 4
gaze = function() return ground(site, 0.6) end
go(1.0)
cut() done()
if Hands.held(1) then key(Key.E) end
go(0.2)
for _, b in table.clone(Bodies.list) do if not b.busy and b.kind == "half" and (b.part.Position - site).Magnitude < 12 then Bodies.remove(b) end end
place(shard, CF.new(ground(site + right * 5, 0.3)))

-- 5  the fire pit --------------------------------------------------------------------------------------------------
hour0 = 15.6
stand(site - f * 1.9)
gaze = function() return ground(site, 0) end
snap() go(0.8)
action("digging")
speed = 6
for i, o in { right * 0.35, right * -0.35 + f * 0.1, f * -0.15 } do
	gaze = function() return ground(site + o, 0) end
	go(0.1)
	down(1) lift(1)
	go(0.56)
end
go(0.15)
cut() done()

-- 6  laying it ---------------------------------------------------------------------------------------------------------
hour0 = 16.5
local pit = ground(site)
local fuel = {}
local function lay(b, cf, show, seconds)
	gaze = function() return pit + up * 0.5 end
	if show then
		local fu = Fire.get(b.part)
		local need = fu and fu.need
		if fu then fu.need = 1e9 end -- not before it is on the pile
		equip(1, b)
		snap()
		action("laying " .. b.kind)
		speed = 5
		go(0.42, function() scroll(0.33) end)
		key(Key.E)
		W.rest[b.part] = { cf = cf, time = 0.3 }
		if fu then fu.need, fu.heat = need, 0 end
		go(0.3)
		W.client("Sound").at("Set", b.part.Position, 0.5)
		go((seconds or 0.55) - 0.3)
		cut()
	else
		place(b, cf)
		W.rest[b.part] = { cf = cf, time = 0.01 }
		go(0.1)
	end
	table.insert(fuel, b)
end
local function lying(at, dir, len) -- local Y along dir
	local d = dir.Unit
	local x = d:Cross(up).Unit
	return CF.fromMatrix(at, x, d)
end
stand(site - f * 2.9)
key(Key.C)
go(0.4)
local H1 = spawn("half", "half", CF.new(ground(site + right * 7, 1)), V3.new(1.1, 2.5, 1.1), 1)
local H2 = spawn("half", "half", CF.new(ground(site + right * 8, 1)), V3.new(1.1, 2.5, 1.1), 2)
lay(H1, lying(pit + f * 0.85 + up * 0.35, right) * CF.Angles(0, math.pi / 2, 0), true)
lay(H2, lying(pit - f * 0.65 + up * 0.35, right + f * 0.12) * CF.Angles(0, math.pi / 2, 0), false)
local tinder = spawn("frond", "frond", CF.new(ground(site + right * 6, 1)), V3.one * 0.34, 1)
lay(tinder, lying(pit + f * 0.1 + up * 0.38, right + f * 0.3), true, 0.6)
done()

-- 7  sparks -----------------------------------------------------------------------------------------------------------------
hour0 = 17.05 hourRate = 0.012
stand(site - f * 2.3)
local C = spawn("rock", "rock", CF.new(ground(site - f * 1)), V3.one * 0.36, 3)
B.damage, C.damage = -99, -99
Fire.get(tinder.part).need = 1e9 -- stones knock together while they are being picked up off camera
equip(1, C)
equip(-1, B)
gaze = function() return pit + up * 0.75 end
snap() go(0.3)
do
	local fu = Fire.get(tinder.part)
	assert(not fu.burning, "tinder lit early")
	fu.need, fu.heat = 0.8, 0 -- the game's own numbers from here on
end
table.clear(W.particles)
action("striking")
speed = 5
for i = 1, 12 do
	swing(1, { { 0.2, 0.42, 0.3 }, { 0.09, -0.8, -0.2, true }, { 0.1, 0.05, 0 } })
	local fu = Fire.get(tinder.part)
	print("  strike", i, "gap", W.closest, "heat", fu.heat, fu.burning)
	W.closest = nil
	if fu.burning then break end
	go(0.06)
end
speed = 3
gaze = function() return pit + up * 0.4 end
go(0.25)
key(Key.E) key(Key.Q) -- drop the stones and watch it
go(2.2)
cut()
go(0.1)
place(B, CF.new(ground(site + right * 4, 0.3))) place(C, CF.new(ground(site + right * 5, 0.3)))

-- feed it: a teepee of driftwood over the flames
hour0 = 17.5
stand(site - f * 3)
for i = 1, 6 do
	local a = i * math.pi / 3 + 0.35
	local out = right * math.cos(a) + f * math.sin(a)
	local foot, tip = pit + out * 1.2 + up * 0.1, pit - out * 0.1 + up * (2.0 + 0.12 * (i % 3))
	local s = spawn("stick", "stick", CF.new(ground(site + right * (8 + i), 1)), V3.new(0.34, 2.6, 0.34), i)
	lay(s, lying((foot + tip) / 2, tip - foot), i == 2 or i == 4 or i == 6, 0.5)
end
done()

-- 8  it takes ------------------------------------------------------------------------------------------------------------------
action("taking")
hourRate = 0.03
gaze = function() return pit + up * 0.9 end
speed = 2
go(3.4)
cut() done()

-- 9  dusk ------------------------------------------------------------------------------------------------------------------------
hourRate = 0
key(Key.C)
stand(site - f * 5.2)
hour0 = 17.75
gaze = function() return pit + f * 9 + up * 2.4 end
snap() go(0.6)
action("dusk")
speed = 1.6
hourRate = 0.235
go(7.4, function(k) W.fade = 1 - math.max(0, (k - 0.93) / 0.07) end)
W.finish()
done()
W.finish()
print("frames", W.frame)
for m in E.problems do print("PROBLEM", m) end
