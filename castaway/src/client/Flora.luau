--!strict
--!native
-- Palms you can fell anywhere along the trunk, undergrowth, and everything scattered on the sand.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Castaway")
local Config = require(Shared.Config)
local Shapes = require(Shared.Shapes)
local MeshData = require(Shared.MeshData)
local Fracture = require(Shared.Fracture)
local Island = require(Shared.Island)
local Factory = require(script.Parent.Factory)
local Ground = require(script.Parent.Ground)
local Bodies = require(script.Parent.Bodies)
local Fire = require(script.Parent.Fire)
local Effects = require(script.Parent.Effects)
local Sound = require(script.Parent.Sound)

local Flora = {}
local V3 = Vector3.new
local rng = Random.new(Config.Seed)

type Notch = { y: number, dir: Vector3, depth: number }
type Seg = {
	part: BasePart,
	radius: number,
	length: number,
	chain: Chain,
	notches: { Notch },
	live: Factory.Live?,
	base: MeshData.MeshData?,
	work: MeshData.MeshData?,
	busy: boolean,
	seed: number,
}
type Frond = { part: BasePart, rest: CFrame, phase: number, loose: number }
type Chain = {
	segs: { Seg }, -- bottom to top
	standing: boolean,
	fronds: { Frond },
	nuts: { any },
	crown: Vector3,
	fellAt: number,
}
local segOf: { [Instance]: Seg } = {}
local palms: { Chain } = {}

local folder = Instance.new("Folder")
folder.Name = "Flora"
local seated: { { any } } = {} -- decorative parts that must follow the sand: {part, x, z, sink, rotation}
local boulders: { { number } } = {}
Flora.boulders = boulders

function Flora.templates(progress: (string) -> ())
	progress("shaping stone")
	for i = 1, 9 do
		local stretch = V3(0.8 + rng:NextNumber() * 0.5, 0.5 + rng:NextNumber() * 0.6, 0.8 + rng:NextNumber() * 0.4)
		Bodies.template("rock", Shapes.rock(Config.Seed + i * 13, 3, stretch, rng:NextInteger(5, 14)), "rock")
	end
	for i = 1, 5 do
		local m = Shapes.rock(Config.Seed + 500 + i * 29, 4, V3(1, 0.65 + rng:NextNumber() * 0.3, 0.8 + rng:NextNumber() * 0.4), rng:NextInteger(8, 16))
		-- boulders are drawn several times larger, so tile their texture to match
		for k, uv in m.uv do
			m.uv[k] = uv * 2.4
		end
		Bodies.template("boulder", m, "rock")
	end
	progress("growing palms")
	for i = 1, 3 do
		Bodies.template("trunk", Shapes.trunk(i * 7, 20, 20, 3), "fiber")
		Bodies.template("half", Shapes.halfLog(i * 5), "fiber")
	end
	for i = 1, 4 do
		local m = Shapes.frond(i * 3, 11 + i * 0.5, 4.2 + i * 0.7, false)
		local mid = m:recenter()
		local part = Factory.part(m, { double = true, material = "leaf" })
		if part then
			part.Name = "Frond"
			part:SetAttribute("Root", mid)
			table.insert(Flora.fronds, part)
		end
	end
	for i = 1, 2 do
		local m = Shapes.frond(20 + i * 3, 9, 3.2, true)
		-- loose fronds lie along local Y so they are handled like sticks
		for k, p in m.p do
			m.p[k] = V3(p.X, -p.Z, p.Y)
			local n = m.n[k]
			m.n[k] = V3(n.X, -n.Z, n.Y)
		end
		m:recenter()
		Bodies.template("frond", m, "leaf", true)
	end
	progress("scattering driftwood")
	for i = 1, 4 do
		Bodies.template("stick", Shapes.stick(i * 11), "fiber")
	end
	Bodies.template("nut", Shapes.coconut(3, false), "fiber")
	Bodies.template("nutopen", Shapes.coconut(3, true), "fiber")
	for i = 1, 3 do
		for name, m in { Bush = Shapes.bush(i * 17), Grass = Shapes.grass(i * 19) } do
			local mid = m:recenter()
			local part = Factory.part(m, { double = true, material = "leaf" })
			if part then
				part.Name = name
				part:SetAttribute("Root", mid)
				table.insert(Flora[name], part)
			end
		end
	end
end
Flora.fronds = {} :: { MeshPart }
Flora.Bush = {} :: { MeshPart }
Flora.Grass = {} :: { MeshPart }

-- placement --------------------------------------------------------------------------
local function scatter(count: number, lo: number, hi: number, gap: number, taken: { Vector2 }, accept: ((number, number) -> boolean)?): { Vector3 }
	local out = {}
	local tries = 0
	local reach = Config.WorldSize / 2 - 20
	while #out < count and tries < count * 60 do
		tries += 1
		local x, z = rng:NextNumber(-reach, reach), rng:NextNumber(-reach, reach)
		local d = Island.coast(x, z)
		if d > lo and d < hi and (not accept or accept(x, z)) then
			local ok = true
			for _, t in taken do
				if (t.X - x) ^ 2 + (t.Y - z) ^ 2 < gap * gap then
					ok = false
					break
				end
			end
			if ok then
				table.insert(taken, Vector2.new(x, z))
				table.insert(out, V3(x, Ground.field:height(x, z), z))
			end
		end
	end
	return out
end

local function seat(template: MeshPart, x: number, z: number, scale: number, sink: number)
	local p = template:Clone()
	p.Size = template.Size * scale
	local root = template:GetAttribute("Root") :: Vector3
	local n = Ground.field:normal(x, z)
	local up = Vector3.yAxis:Lerp(n, 0.6).Unit
	local right = up:Cross(Vector3.zAxis).Unit
	local rot = CFrame.fromMatrix(Vector3.zero, right, up) * CFrame.Angles(0, rng:NextNumber() * 6.28, 0)
	local offset = rot * (root * scale)
	p.CFrame = CFrame.new(x, Ground.field:height(x, z) - sink, z) * CFrame.new(offset) * rot
	p.Parent = folder
	table.insert(seated, { p, x, z, sink, CFrame.new(offset) * rot })
	return p
end

local function plantPalm(at: Vector3)
	local set = Bodies.templates("trunk")
	if #set == 0 then
		return
	end
	local height = rng:NextNumber(26, 44)
	local count = math.round(height / 3.2)
	local lean = rng:NextNumber(0.05, 0.42)
	local face = rng:NextNumber() * math.pi * 2
	-- palms near the water lean out toward the light
	local out = V3(at.X, 0, at.Z).Unit
	local dirXZ = (V3(math.cos(face), 0, math.sin(face)) + out * 1.2).Unit
	local girth = rng:NextNumber(1.25, 1.7)
	local chain: Chain = { segs = {}, standing = true, fronds = {}, nuts = {}, crown = at, fellAt = 0 }
	local p = at - V3(0, 0.9, 0)
	for i = 0, count - 1 do
		local t = i / count
		local d = (Vector3.yAxis + dirXZ * lean * (1.7 - 1.5 * t) * math.min(1, 0.35 + t * 2)).Unit
		local len = height / count
		local dia = girth * (1 - 0.42 * t) * (if i == 0 then 1.42 elseif i == 1 then 1.12 else 1)
		local tp = set[rng:NextInteger(1, #set)]
		local part = tp.part:Clone()
		part.Size = V3(tp.part.Size.X * dia, tp.part.Size.Y * len * 1.03, tp.part.Size.Z * dia)
		local right = d:Cross(Vector3.zAxis).Unit
		part.CFrame = CFrame.fromMatrix(p + d * (len / 2), right, d) * CFrame.Angles(0, rng:NextNumber() * 6.28, 0)
		part.Name = "Trunk"
		part.CustomPhysicalProperties = Bodies.physical("log")
		part.Parent = folder
		local seg: Seg = {
			part = part, radius = dia / 2, length = len, chain = chain, notches = {}, live = nil,
			base = nil, work = nil, busy = false, seed = rng:NextInteger(1, 9999),
		}
		segOf[part] = seg
		table.insert(chain.segs, seg)
		p += d * len
		if i == 0 then
			-- roots soak up the surf like any other solid
			table.insert(boulders, { at.X, at.Z, dia * 0.6, at.Y + 6, at.Y + 5 })
		end
	end
	chain.crown = p
	local n = rng:NextInteger(17, 23)
	for i = 0, n - 1 do
		if #Flora.fronds == 0 then
			break
		end
		local t = i / n
		local tp = Flora.fronds[rng:NextInteger(1, #Flora.fronds)]
		local part = tp:Clone()
		local s = rng:NextNumber(0.82, 1.08)
		part.Size = tp.Size * s
		local pitch = 1.05 - 1.6 * t + rng:NextNumber(-0.08, 0.08)
		local rest = CFrame.new(p - V3(0, 0.15, 0)) * CFrame.Angles(0, i * 2.39996 + rng:NextNumber(-0.15, 0.15), 0) * CFrame.Angles(pitch, 0, rng:NextNumber(-0.2, 0.2))
		local root = CFrame.new((tp:GetAttribute("Root") :: Vector3) * s)
		part.CFrame = rest * root
		part.Parent = folder
		table.insert(chain.fronds, { part = part, rest = rest, phase = rng:NextNumber() * 6.28, loose = 0.5 + t, root = root } :: any)
	end
	for i = 1, rng:NextInteger(3, 6) do
		local a = i * 1.7 + rng:NextNumber()
		local nut = Bodies.spawn("nut", "nut", CFrame.new(p + V3(math.cos(a) * 0.75, -0.75 - 0.3 * (i % 2), math.sin(a) * 0.75)) * CFrame.Angles(0.3, a, 0), V3(1, 1, 1) * rng:NextNumber(0.44, 0.52), i)
		if nut then
			nut.busy = true -- hangs until shaken loose
			table.insert(chain.nuts, nut)
		end
	end
	table.insert(palms, chain)
end

function Flora.plant(progress: (number) -> ())
	folder.Parent = Workspace
	Bodies.folder.Parent = Workspace
	local taken: { Vector2 } = {}
	local C = Config.Counts
	-- boulders first: a rocky point on one side, singles elsewhere
	local point = rng:NextNumber() * math.pi * 2
	local big = Bodies.templates("boulder")
	for _, at in scatter(C.Boulders, -16, 13, 6, taken, function(x, z)
		local a = math.atan2(z, x) - point
		a = math.abs((a + math.pi) % (2 * math.pi) - math.pi)
		return a < 0.33 or rng:NextNumber() < 0.05
	end) do
		if #big > 0 then
			local tp = big[rng:NextInteger(1, #big)]
			local s = rng:NextNumber(1.6, 5.2)
			local part = tp.part:Clone()
			part.Size = tp.part.Size * s
			part.CFrame = CFrame.new(at + V3(0, tp.part.Size.Y * s * 0.16, 0)) * CFrame.Angles(rng:NextNumber(-0.3, 0.3), rng:NextNumber() * 6.28, rng:NextNumber(-0.3, 0.3))
			part.Name = "Boulder"
			part.CustomPhysicalProperties = Bodies.physical("rock")
			part.Parent = folder
			table.insert(boulders, { at.X, at.Z, tp.part.Size.X * s * 0.48, part.Position.Y + part.Size.Y * 0.42, part.Position.Y })
		end
	end
	progress(0.2)
	for i, at in scatter(C.Palms, 34, 150, 9, taken, function(x, z)
		return rng:NextNumber() < 0.25 + Ground.soilAt(x, z)
	end) do
		plantPalm(at)
		if i % 6 == 0 then
			progress(0.2 + 0.5 * i / C.Palms)
		end
	end
	for _, at in scatter(C.Bushes, 32, 160, 3.4, taken, function(x, z)
		return rng:NextNumber() < 0.2 + Ground.soilAt(x, z)
	end) do
		if #Flora.Bush > 0 then
			seat(Flora.Bush[rng:NextInteger(1, #Flora.Bush)], at.X, at.Z, rng:NextNumber(0.7, 1.7), 0.05)
		end
	end
	progress(0.8)
	local clumps = scatter(math.ceil(C.Grass / 6), 27, 160, 2, {}, nil)
	for _, at in clumps do
		for _ = 1, 6 do
			if #Flora.Grass > 0 then
				seat(Flora.Grass[rng:NextInteger(1, #Flora.Grass)], at.X + rng:NextNumber(-3, 3), at.Z + rng:NextNumber(-3, 3), rng:NextNumber(0.7, 1.5), 0.02)
			end
		end
	end
	-- loose things
	for i, at in scatter(C.Rocks, -7, 40, 2.2, taken, nil) do
		local s = rng:NextNumber(0.3, 0.62)
		if i % 6 == 0 then
			s = rng:NextNumber(0.75, 1.1)
		end
		Bodies.spawn("rock", "rock", CFrame.new(at + V3(0, s * 0.35, 0)) * CFrame.Angles(0, rng:NextNumber() * 6.28, 0), V3(s, s, s), i)
	end
	for i, at in scatter(C.Sticks, 4, 90, 2, taken, nil) do
		local r = rng:NextNumber(0.3, 0.55)
		Bodies.spawn("stick", "stick", CFrame.new(at + V3(0, 0.25, 0)) * CFrame.Angles(0, rng:NextNumber() * 6.28, math.pi / 2), V3(r, rng:NextNumber(2.4, 5), r), i)
	end
	for i, at in scatter(C.Fronds, 24, 110, 3, taken, nil) do
		local n = Ground.field:normal(at.X, at.Z)
		local flat = CFrame.fromMatrix(at + V3(0, 0.45, 0), V3(1, 0, 0), V3(1, 0, 0):Cross(n).Unit * -1)
		Bodies.spawn("frond", "frond", flat * CFrame.Angles(0, 0, rng:NextNumber() * 6.28), V3(0.8, 0.8, 0.8), i)
	end
	local rocks = Bodies.templates("rock")
	for i, at in scatter(C.Pebbles, -5, 26, 0.6, {}, nil) do
		if #rocks > 0 then
			local tp = rocks[i % #rocks + 1]
			tp.part:SetAttribute("Root", Vector3.zero)
			local p = seat(tp.part, at.X, at.Z, rng:NextNumber(0.05, 0.15), -0.02)
			p.CanCollide, p.CanTouch, p.CanQuery = false, false, false
		end
	end
	progress(1)
end

-- felling ----------------------------------------------------------------------------------
local function weld(a: BasePart, b: BasePart)
	local w = Instance.new("WeldConstraint")
	w.Part0, w.Part1 = a, b
	w.Parent = a
end

local function dropNuts(chain: Chain, all: boolean, push: Vector3?)
	for i = #chain.nuts, 1, -1 do
		local nut = chain.nuts[i]
		if all or math.random() < 0.3 then
			table.remove(chain.nuts, i)
			nut.busy = false
			nut.awake = true
			nut.part.Anchored = false
			nut.part.AssemblyLinearVelocity = push or Vector3.zero
		end
	end
end

local function release(chain: Chain, push: Vector3, pivot: Vector3)
	chain.standing = false
	chain.fellAt = os.clock()
	for i, s in chain.segs do
		if i > 1 then
			weld(chain.segs[i - 1].part, s.part)
		end
	end
	local top = chain.segs[#chain.segs].part
	for _, f in chain.fronds do
		f.part.Massless = true
		weld(top, f.part)
		f.part.Anchored = false
	end
	for _, s in chain.segs do
		s.part.Anchored = false
	end
	dropNuts(chain, true, push * 0.4)
	-- topple about the cut
	local root = chain.segs[1].part
	local axis = Vector3.yAxis:Cross(push)
	if #chain.segs > 1 and axis.Magnitude > 0.01 then
		local w = axis.Unit * 0.32
		root.AssemblyAngularVelocity = w
		root.AssemblyLinearVelocity = w:Cross(root.AssemblyCenterOfMass - pivot)
	end
end

-- A lone joint of trunk becomes an ordinary object you can lift, split and burn.
local function settle(chain: Chain)
	if #chain.segs == 1 and not chain.standing then
		local s = chain.segs[1]
		segOf[s.part] = nil
		Fire.remove(s.part)
		for _, c in s.part:GetChildren() do
			if c:IsA("WeldConstraint") then
				c:Destroy()
			end
		end
		for _, f in chain.fronds do
			f.part:Destroy()
		end
		chain.fronds = {}
		local r, len = s.radius, s.part.Size.Y
		local b = Bodies.add(s.part, "log", nil, Vector3.one, math.pi * r * r * len * 0.85)
		b.awake = true
		s.part.Anchored = false
	end
end

local function trunkFuel(s: Seg)
	if not Fire.get(s.part) then
		Fire.add(s.part, 26, 200, false, function()
			Flora.sever(s, 0, V3(math.random() - 0.5, 0, math.random() - 0.5).Unit, true)
		end)
	end
end

-- Cut the trunk at height y (local) on segment s. `consume` drops the segment entirely (burnt through).
function Flora.sever(s: Seg, y: number, dir: Vector3, consume: boolean?)
	if s.busy then
		return
	end
	s.busy = true
	local chain = s.chain
	local index = table.find(chain.segs, s)
	if not index then
		return
	end
	task.spawn(function()
		local cf = s.part.CFrame
		local topPart, bottomPart
		local topMesh, bottomMesh
		if not consume and s.work then
			topMesh, bottomMesh = Fracture.split(s.work, V3(0, y, 0), V3(0.12, 1, 0.05), 0.13, 1.4, Shapes.FRESH_WOOD, s.seed)
			if topMesh and bottomMesh then
				for i, m in { topMesh, bottomMesh } do
					local mid = m:recenter()
					local part = Factory.part(m, { hull = true, material = "fiber" })
					if part then
						part.Name = "Trunk"
						part.CustomPhysicalProperties = Bodies.physical("log")
						part.CFrame = s.part.CFrame * CFrame.new(mid)
						if i == 1 then topPart = part else bottomPart = part end
					end
				end
			end
		end
		cf = s.part.CFrame
		local pivot = cf * V3(0, y, 0)
		local wasStanding = chain.standing
		local upper: Chain = { segs = {}, standing = false, fronds = chain.fronds, nuts = chain.nuts, crown = chain.crown, fellAt = 0 }
		local lower: Chain = { segs = {}, standing = wasStanding, fronds = {}, nuts = {}, crown = pivot, fellAt = chain.fellAt }
		local function adopt(c: Chain, seg: Seg)
			seg.chain = c
			table.insert(c.segs, seg)
		end
		local function piece(part: BasePart, c: Chain)
			part.Parent = folder
			local n: Seg = {
				part = part, radius = s.radius, length = part.Size.Y, chain = c, notches = {}, live = nil,
				base = nil, work = nil, busy = false, seed = s.seed + 1,
			}
			segOf[part] = n
			trunkFuel(n)
			table.insert(c.segs, n)
		end
		for i = 1, index - 1 do
			adopt(lower, chain.segs[i])
		end
		if bottomPart then piece(bottomPart, lower) end
		if topPart then piece(topPart, upper) end
		for i = index + 1, #chain.segs do
			adopt(upper, chain.segs[i])
		end
		local v, w = s.part.AssemblyLinearVelocity, s.part.AssemblyAngularVelocity
		segOf[s.part] = nil
		Fire.remove(s.part)
		s.part:Destroy()
		if s.live then
			s.live.mesh:Destroy()
		end
		local at = table.find(palms, chain)
		if at then
			table.remove(palms, at)
		end
		for _, c in { lower, upper } do
			if #c.segs > 0 then
				table.insert(palms, c)
				if c == upper and wasStanding then
					release(c, dir * 3, pivot)
				elseif not c.standing then
					release(c, Vector3.zero, pivot)
					c.segs[1].part.AssemblyLinearVelocity = v
					c.segs[1].part.AssemblyAngularVelocity = w
				end
				settle(c)
			end
		end
		Effects.burst("wood", pivot, 40)
		Sound.at(if wasStanding then "TreeFall" else "Chop", pivot, 1.6)
	end)
end

local function openUp(s: Seg)
	-- swap in a dense mesh in real studs that we can carve
	local m = Shapes.trunk(s.seed, 34, 44, 3)
	m:scale(V3(s.radius * 2, s.length * 1.03, s.radius * 2))
	s.base = m
	s.work = m:clone()
	local live = Factory.live(m, { hull = true, material = "fiber" }) -- yields
	if not live or not s.part.Parent then
		return
	end
	local old = s.part
	live.part.Name = "Trunk"
	live.part.CFrame = old.CFrame
	live.part.Anchored = old.Anchored
	live.part.CustomPhysicalProperties = Bodies.physical("log")
	live.part.Parent = folder
	-- rebuild welds onto the new part
	for _, other in s.chain.segs do
		for _, c in other.part:GetChildren() do
			if c:IsA("WeldConstraint") then
				if c.Part0 == old then c.Part0 = live.part end
				if c.Part1 == old then c.Part1 = live.part end
			end
		end
	end
	for _, c in old:GetChildren() do
		if c:IsA("WeldConstraint") then
			c.Parent = live.part
		end
	end
	segOf[old] = nil
	Fire.remove(old)
	old:Destroy()
	s.part = live.part
	s.live = live
	segOf[live.part] = s
	trunkFuel(s)
end

local function carve(s: Seg)
	if not s.base then
		return
	end
	local m = s.base:clone()
	for i, n in s.notches do
		Shapes.notch(m, n.y, n.dir, s.radius, n.depth, s.seed + i)
	end
	s.work = m
	local live = s.live
	if live then
		local count = #m.p
		local function head(t: { number })
			return table.move(t, 1, count, 1, table.create(count))
		end
		live.mesh:BatchSetValues(head(live.v), m.p)
		live.mesh:BatchSetValues(head(live.n), m.n)
		live.mesh:BatchSetValues(head(live.c), m.c)
	end
end

function Flora.strike(s: Seg, sharp: number, heft: number, contact: Vector3, rel: Vector3)
	if s.busy then
		return
	end
	local l = s.part.CFrame:PointToObjectSpace(contact)
	local flat = V3(l.X, 0, l.Z)
	if flat.Magnitude < 0.05 then
		return
	end
	local dir = flat.Unit
	local y = math.clamp(l.Y, -s.length * 0.4, s.length * 0.4)
	local bite = (0.07 + sharp ^ 1.3) * heft * 0.0085 * math.min(1.3, 0.75 / s.radius)
	Effects.burst("wood", contact, 3 + bite * 90, s.part.CFrame:VectorToWorldSpace(dir))
	Sound.at("Chop", contact, math.min(1.5, heft / 13), 0.85 + 0.3 * sharp)
	-- shake the crown: fronds shiver, ripe nuts let go
	for _, f in s.chain.fronds do
		f.loose = math.min(4, f.loose + heft * 0.04)
	end
	if s.chain.standing and heft > 14 and math.random() < 0.12 then
		dropNuts(s.chain, false)
	end
	local best: Notch? = nil
	for _, n in s.notches do
		if math.abs(n.y - y) < 0.65 and n.dir:Dot(dir) > 0.4 then
			best = n
			break
		end
	end
	if best then
		best.depth += bite
		best.y += (y - best.y) * 0.15
	else
		best = { y = y, dir = dir, depth = bite }
		table.insert(s.notches, best :: Notch)
	end
	local cut = best :: Notch
	task.spawn(function()
		if not s.base then
			openUp(s) -- yields once
		end
		if s.busy then
			return
		end
		carve(s)
		-- how much of the cross-section is gone at this height, from all sides
		local through = 0
		for _, n in s.notches do
			if math.abs(n.y - cut.y) < 0.5 then
				through += n.depth
			end
		end
		if through > s.radius * 1.35 then
			Flora.sever(s, cut.y, s.part.CFrame:VectorToWorldSpace(cut.dir))
		end
	end)
end

Bodies.treeHit = function(part, tool, contact, rel)
	local s = segOf[part]
	if not s then
		return false
	end
	if tool.kind == "rock" or tool.kind == "log" then
		Flora.strike(s, if tool.kind == "rock" then tool.sharp else 0, rel.Magnitude * math.sqrt(math.min(tool.part.Mass, 8)), contact, rel)
	end
	return true
end

-- per frame ----------------------------------------------------------------------------------
Flora.wind = V3(6, 0, 2.5)
local seatTurn, clock = 0, 0
local fueled = 0
function Flora.update(dt: number, camera: Vector3)
	clock += dt
	local parts, frames = {}, {}
	local wind = Flora.wind
	local strength = wind.Magnitude / 10
	local wdir = if strength > 0.01 then wind.Unit else Vector3.xAxis
	local right = Vector3.yAxis:Cross(wdir)
	for i, chain in palms do
		if chain.standing and #chain.fronds > 0 then
			local d = (chain.crown - camera).Magnitude
			-- distant crowns update less often
			if d < 60 or (d < 170 and (i + math.floor(clock * 60)) % 3 == 0) then
				local gust = strength * (0.75 + 0.6 * math.noise(clock * 0.35 - chain.crown:Dot(wdir) * 0.02, i * 0.1))
				for _, f in chain.fronds do
					f.loose += (1 - f.loose) * math.min(1, dt * 0.9)
					local a = gust * (0.05 + 0.05 * math.sin(clock * 1.9 + f.phase)) + 0.022 * f.loose * math.sin(clock * 5.3 + f.phase * 2)
					local twist = 0.05 * gust * math.sin(clock * 2.7 + f.phase * 3)
					local pivot = f.rest.Position
					table.insert(parts, f.part)
					table.insert(frames, CFrame.new(pivot) * CFrame.fromAxisAngle(right, a) * f.rest.Rotation * CFrame.Angles(0, 0, twist) * (f :: any).root)
				end
			end
		end
	end
	if #parts > 0 then
		Workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
	-- keep plants and pebbles seated as the sand moves under them
	for _ = 1, math.min(12, #seated) do
		seatTurn = seatTurn % #seated + 1
		local s = seated[seatTurn]
		local y = Ground.field:height(s[2], s[3]) - s[4]
		local p: BasePart = s[1]
		local want = CFrame.new(s[2], y, s[3]) * s[5]
		if math.abs(want.Position.Y - p.Position.Y) > 0.03 then
			p.CFrame = want
		end
	end
	-- trunks near the player can catch fire
	fueled += 1
	if fueled % 20 == 0 and #Fire.burning > 0 then
		for _, chain in palms do
			local s = chain.segs[1]
			if s and (s.part.Position - camera).Magnitude < 60 then
				for _, seg in chain.segs do
					trunkFuel(seg)
				end
			end
		end
	end
	-- a felled crown sheds usable dry fronds once it lands
	for _, chain in palms do
		if not chain.standing and #chain.fronds > 0 and chain.fellAt > 0 and os.clock() - chain.fellAt > 4 then
			chain.fellAt = 0
			for i = 1, 4 do
				local b = Bodies.spawn("frond", "frond", CFrame.new(chain.segs[#chain.segs].part.Position + V3(i - 2.5, 2.2, i % 2)) * CFrame.Angles(math.pi / 2, 0, i), V3(0.8, 0.8, 0.8), i)
				if b then
					b.part.Anchored = false
					b.awake = true
				end
			end
		end
	end
end

function Flora.isTrunk(part: Instance): boolean
	return segOf[part] ~= nil
end

return Flora
