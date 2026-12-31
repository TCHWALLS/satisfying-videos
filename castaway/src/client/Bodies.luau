--!strict
--!native
-- Every loose object: buoyancy and drag from the real water surface, craters in sand, and
-- impact-driven breaking. Nothing here is scripted per item: damage comes from mass, speed and edge.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Castaway")
local Config = require(Shared.Config)
local MeshData = require(Shared.MeshData)
local Fracture = require(Shared.Fracture)
local Shapes = require(Shared.Shapes)
local Factory = require(script.Parent.Factory)
local Ground = require(script.Parent.Ground)
local Water = require(script.Parent.Water)
local Fire = require(script.Parent.Fire)
local Effects = require(script.Parent.Effects)
local Sound = require(script.Parent.Sound)

local Bodies = {}
type Mesh = MeshData.MeshData
local V3 = Vector3.new

export type Body = {
	part: BasePart,
	kind: string,
	data: Mesh?, -- geometry in template space
	scale: Vector3, -- template space -> studs
	volume: number,
	radius: number, -- mean radius, studs
	long: boolean, -- stick-like along local Y
	sharp: number, -- 0 blunt .. 1 razor
	damage: number,
	stage: number, -- coconuts: 0 whole, 1 open, 2 drunk
	held: boolean,
	awake: boolean,
	vel: Vector3,
	spin: Vector3,
	wet: boolean,
	busy: boolean,
	lastHit: number,
	profile: { number }?,
}

Bodies.list = {} :: { Body }
Bodies.byPart = {} :: { [Instance]: Body }
-- set by Flora: called when something strikes a tree. (part, tool, contact, relative velocity)
Bodies.treeHit = nil :: ((BasePart, Body, Vector3, Vector3) -> boolean)?
Bodies.onHit = nil :: ((Body, number) -> ())? -- lets the hands feel a blow

local folder = Instance.new("Folder")
folder.Name = "Loose"
Bodies.folder = folder

local DENSITY = { rock = 2.6, stick = 0.6, log = 0.55, half = 0.52, nut = 0.72, nuthalf = 0.62, frond = 0.22 }
local FRICTION = { rock = 0.75, nut = 0.5 }

function Bodies.physical(kind: string): PhysicalProperties
	return PhysicalProperties.new(DENSITY[kind] or 0.6, FRICTION[kind] or 0.65, if kind == "rock" then 0.12 else 0.18, 1, 1)
end

-- templates ------------------------------------------------------------------------
type Template = { part: MeshPart, data: Mesh, volume: number }
local templates: { [string]: { Template } } = {}

function Bodies.template(name: string, m: Mesh, material: string, double: boolean?)
	local part = Factory.part(m, { hull = true, material = material, double = double })
	if part then
		templates[name] = templates[name] or {}
		table.insert(templates[name], { part = part, data = m, volume = math.abs((m:volume())) })
	end
end

function Bodies.templates(name: string): { Template }
	return templates[name] or {}
end

-- registration -------------------------------------------------------------------------
function Bodies.add(part: BasePart, kind: string, data: Mesh?, scale: Vector3, volume: number, sharp: number?): Body
	local b: Body = {
		part = part, kind = kind, data = data, scale = scale, volume = volume,
		radius = (volume * 0.75 / math.pi) ^ (1 / 3),
		long = kind == "stick" or kind == "log" or kind == "half" or kind == "frond",
		sharp = sharp or 0, damage = 0, stage = 0, held = false, awake = false,
		vel = Vector3.zero, spin = Vector3.zero, wet = false, busy = false, lastHit = 0, profile = nil,
	}
	part.Name = kind
	part.CanTouch = true
	part.CanQuery = true
	part.CanCollide = true
	part.Anchored = true
	-- Collision hulls are fatter than the visible shape. Correct the density so the object weighs what
	-- its true volume should, otherwise bent driftwood would sink.
	local props = Bodies.physical(kind)
	part.CustomPhysicalProperties = props
	local hull = part.Mass / props.Density
	part.CustomPhysicalProperties = PhysicalProperties.new(math.clamp(props.Density * volume / math.max(hull, 1e-4), 0.02, 20), props.Friction, props.Elasticity, 1, 1)
	part.Parent = folder
	table.insert(Bodies.list, b)
	Bodies.byPart[part] = b
	part.Touched:Connect(function(other)
		Bodies.contact(b, other)
	end)
	local function burnt()
		Bodies.remove(b)
	end
	if kind == "frond" then
		Fire.add(part, 0.8, 50, true, burnt)
	elseif kind == "stick" then
		Fire.add(part, 3, 90 + 60 * volume, false, burnt)
	elseif kind == "half" then
		Fire.add(part, 7, 260, false, burnt)
	elseif kind == "log" then
		Fire.add(part, 16, 420, false, burnt)
	elseif kind == "nuthalf" then
		Fire.add(part, 1.2, 60, true, burnt)
	end
	return b
end

function Bodies.remove(b: Body)
	b.busy = true
	local i = table.find(Bodies.list, b)
	if i then
		table.remove(Bodies.list, i)
	end
	Bodies.byPart[b.part] = nil
	Fire.remove(b.part)
	b.part:Destroy()
end

function Bodies.spawn(name: string, kind: string, cf: CFrame, scale: Vector3, variant: number?): Body?
	local set = templates[name]
	if not set or #set == 0 then
		return nil
	end
	local t = set[((variant or 1) - 1) % #set + 1]
	local part = t.part:Clone()
	part.Size = t.part.Size * scale
	part.CFrame = cf
	return Bodies.add(part, kind, t.data, scale, t.volume * scale.X * scale.Y * scale.Z)
end

-- How far a local direction reaches before leaving the object: a coarse star-shaped profile
-- built once from the mesh, so fingers can feel the true outline.
local AZ, EL = 24, 12
local function profile(b: Body): { number }
	if b.profile then
		return b.profile
	end
	local t = table.create(AZ * EL, 0)
	local data = b.data
	if data then
		for _, p in data.p do
			local q = p * b.scale
			local r = q.Magnitude
			if r > 1e-4 then
				local a = math.floor((math.atan2(q.Z, q.X) / (2 * math.pi) + 0.5) * AZ) % AZ
				local e = math.clamp(math.floor((q.Y / r * 0.5 + 0.5) * EL), 0, EL - 1)
				local k = e * AZ + a + 1
				t[k] = math.max(t[k], r)
			end
		end
	end
	for k, r in t do
		if r == 0 then
			t[k] = b.radius
		end
	end
	b.profile = t
	return t
end

-- >0 inside. p is in the part's local space.
function Bodies.inside(b: Body, p: Vector3): number
	if b.long then
		local s = b.part.Size
		if math.abs(p.Y) > s.Y / 2 then
			return -1
		end
		local r = math.min(s.X, s.Z) * 0.46
		return r - math.sqrt(p.X * p.X + p.Z * p.Z)
	end
	local r = p.Magnitude
	if r < 1e-4 then
		return b.radius
	end
	local t = profile(b)
	local a = math.floor((math.atan2(p.Z, p.X) / (2 * math.pi) + 0.5) * AZ) % AZ
	local e = math.clamp(math.floor((p.Y / r * 0.5 + 0.5) * EL), 0, EL - 1)
	return t[e * AZ + a + 1] * 0.97 - r
end

-- breaking -------------------------------------------------------------------------------
local WAYS: { Vector3 } = {}
for i = 0, 39 do -- directions spread evenly over half a sphere
	local y = (i + 0.5) / 40
	local r, a = math.sqrt(1 - y * y), i * 2.39996
	table.insert(WAYS, V3(r * math.cos(a), y, r * math.sin(a)))
end
local function sharpness(m: Mesh): number
	-- any fresh break leaves an edge you can work with; the thinner the flake, the keener it is
	local thin, wide = math.huge, 0
	for _, d in WAYS do
		local lo, hi = math.huge, -math.huge
		for _, p in m.p do
			local k = p:Dot(d)
			lo, hi = math.min(lo, k), math.max(hi, k)
		end
		thin, wide = math.min(thin, hi - lo), math.max(wide, hi - lo)
	end
	return math.clamp(1.2 - 1.1 * thin / math.max(wide, 0.01), 0.4, 1)
end
Bodies.sharpness = sharpness

function Bodies.shatter(b: Body, contact: Vector3, dir: Vector3)
	if b.busy or not b.data then
		return
	end
	b.busy = true
	local part = b.part
	local mesh = b.data:clone()
	mesh:scale(b.scale)
	local cf = part.CFrame
	local at = cf:PointToObjectSpace(contact)
	if at.Magnitude > b.radius * 0.9 then
		at = at.Unit * b.radius * 0.9 -- keep the crack inside the stone on glancing hits
	end
	local d = cf:VectorToObjectSpace(if dir.Magnitude > 0.01 then dir.Unit else Vector3.yAxis)
	local seed = math.random(1, 9999)
	local pieces: { Mesh } = { mesh }
	-- cracks run along the blow, starting near where it landed
	local cuts = if b.volume > 0.25 then 2 else 1
	for i = 1, cuts do
		local wobble = V3(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5)
		local side = d:Cross(wobble)
		if side.Magnitude > 0.01 then
			local n = (side.Unit + wobble * 0.5).Unit
			local through = at * (0.3 + 0.35 * math.random())
			local out = {}
			for _, m in pieces do
				local f, k = Fracture.split(m, through, n, 0.11, 1.7, Shapes.FRESH_ROCK, seed + i)
				if f and k then
					table.insert(out, f)
					table.insert(out, k)
				else
					table.insert(out, m)
				end
			end
			pieces = out
		end
	end
	if #pieces < 2 then
		b.busy = false
		return
	end
	task.spawn(function()
		local made = {}
		for _, m in pieces do
			local volume = m:volume()
			if volume > 0.004 then
				local offset = m:recenter()
				local p = Factory.part(m, { hull = true, material = "rock" }) -- yields
				if p then
					table.insert(made, { p, m, offset, volume })
				end
			end
		end
		if #made < 2 then
			b.busy = false
			return
		end
		-- the original kept moving while we worked: take its latest state
		local now, v, w = part.CFrame, part.AssemblyLinearVelocity, part.AssemblyAngularVelocity
		Bodies.remove(b)
		for _, e in made do
			local p: MeshPart, m: Mesh, offset: Vector3 = e[1], e[2], e[3]
			p.CFrame = now * CFrame.new(offset)
			local nb = Bodies.add(p, "rock", m, Vector3.one, e[4], sharpness(m))
			p.Anchored = false
			nb.awake = true
			p.AssemblyLinearVelocity = v + now:VectorToWorldSpace(offset).Unit * 2.5
			p.AssemblyAngularVelocity = w + V3(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 5
		end
		Effects.burst("stone", contact, 26, -dir)
		Sound.at("RockBreak", contact, 1)
	end)
end

function Bodies.openNut(b: Body)
	if b.busy then
		return
	end
	b.busy = true
	local cf, scale = b.part.CFrame, b.scale
	local a = Bodies.spawn("nutopen", "nuthalf", cf * CFrame.new(0, -0.12, 0), scale)
	local c = Bodies.spawn("nutopen", "nuthalf", cf * CFrame.Angles(math.pi, 0, 0) * CFrame.new(0, -0.12, 0), scale)
	for _, h in { a, c } do
		if h then
			h.stage = 1
			h.part.Anchored = false
			h.awake = true
		end
	end
	Effects.burst("wood", cf.Position, 14)
	Effects.burst("splash", cf.Position, 8)
	Bodies.remove(b)
end

function Bodies.splitLog(b: Body)
	if b.busy then
		return
	end
	b.busy = true
	local cf, s = b.part.CFrame, b.part.Size
	for i = 0, 1 do
		local set = templates.half
		if set and #set > 0 then
			local size = set[1].part.Size
			local scale = V3(s.X, s.Y / size.Y, s.Z)
			local h = Bodies.spawn("half", "half", cf * CFrame.Angles(0, i * math.pi, 0) * CFrame.new(0, 0, s.Z * 0.24), scale, i + 1)
			if h then
				h.part.Anchored = false
				h.awake = true
				h.part.AssemblyLinearVelocity = h.part.CFrame.ZVector * 3
			end
		end
	end
	Effects.burst("wood", cf.Position, 30)
	Sound.at("Chop", cf.Position, 1.2, 0.8)
	Bodies.remove(b)
end

function Bodies.contact(b: Body, other: BasePart)
	if b.busy or not other.CanCollide then
		return
	end
	local o = Bodies.byPart[other]
	local vb = b.vel
	local vo = if o then o.vel else Vector3.zero
	local rel = vb - vo
	local speed = rel.Magnitude
	if speed < 2.5 then
		return
	end
	local now = os.clock()
	if now - b.lastHit < 0.09 then
		return
	end
	b.lastHit = now
	-- judge the pair once, from the faster partner
	if o and not b.held and (o.held or vo.Magnitude > vb.Magnitude) then
		return
	end
	local mass = math.min(b.part.Mass, 12)
	local contact = other:GetClosestPointOnSurface(b.part.Position)
	local heft = speed * math.sqrt(mass)
	if Bodies.onHit and b.held then
		Bodies.onHit(b, heft)
	end

	if Bodies.treeHit and Bodies.treeHit(other, b, contact, rel) then
		return
	end
	if other.Name == "Ground" then
		return -- sand impacts are handled against the heightfield in step()
	end
	local otherRock = if o then o.kind == "rock" else other.Name == "Boulder"
	if b.kind == "rock" and otherRock then
		Sound.at("RockHit", contact, heft / 14, 1.2 - math.min(0.5, mass * 0.1))
		if speed > 7 then
			Effects.burst("spark", contact, 3 + speed * 0.8, -rel)
			Fire.spark(contact, math.min(0.4, (speed - 5) * 0.11)) -- it takes several good blows, however hard
		end
		Effects.burst("stone", contact, heft * 0.4, -rel)
		-- energy above a threshold cracks stone; small stones are tougher for their size
		local energy = 0.5 * mass * speed * speed
		if speed > 8 then
			for _, r in { b, o } do
				if r and r.kind == "rock" and r.volume > 0.03 and r.part.Mass < 14 then
					r.damage += energy / (55 + 120 * r.volume)
					if r.damage > 1 then
						Bodies.shatter(r, contact, rel)
						break
					end
				end
			end
		end
		return
	end
	-- anything hard onto a coconut
	for _, pair in { { b, o }, { o, b } } do
		local tool, nut = pair[1], pair[2]
		if nut and nut.kind == "nut" and ((tool and tool.kind == "rock") or (not tool and other.Name == "Boulder")) then
			nut.damage += math.max(0, speed - 5) * (0.05 + (if tool then tool.sharp * 0.09 else 0)) * math.sqrt(mass)
			Effects.burst("wood", contact, 5, -rel)
			Sound.at("Chop", contact, 0.6, 1.4)
			if nut.damage > 1 then
				Bodies.openNut(nut)
			end
			return
		end
	end
	if b.kind == "nut" and other.Name == "Boulder" then
		b.damage += math.max(0, speed - 5) * 0.07
		if b.damage > 1 then
			Bodies.openNut(b)
		end
		return
	end
	-- edge into a log, along the grain
	if o and o.kind == "log" and b.kind == "rock" then
		local along = math.abs(o.part.CFrame.YVector:Dot(rel.Unit))
		o.damage += (0.1 + b.sharp) * heft * (0.25 + along) * 0.012
		Effects.burst("wood", contact, 4 + heft * 0.4, -rel)
		Sound.at("Chop", contact, heft / 12)
		if o.damage > 1 then
			Bodies.splitLog(o)
		end
		return
	end
	Sound.at("Chop", contact, heft / 30, 0.7)
end

-- simulation ---------------------------------------------------------------------------
local function wetten(b: Body, wet: boolean)
	if b.wet == wet then
		return
	end
	b.wet = wet
	local sa = b.part:FindFirstChildOfClass("SurfaceAppearance")
	local f = Fire.get(b.part)
	if sa and not (f and f.fuel < f.full) then
		-- wet stone and wood go darker
		sa.Color = if wet then Color3.new(0.62, 0.62, 0.64) else Color3.new(1, 1, 1)
	end
	if wet then
		Fire.soak(b.part)
	end
end

local function float(b: Body, dt: number)
	local part = b.part
	local cf, s = part.CFrame, part.Size
	local pts = if b.long and s.Y > 1.4 then 3 else 1
	local vol = b.volume / pts
	local r = if pts == 1 then math.min(b.radius, s.Y) else math.min(s.X, s.Z) * 0.5
	local mass = part.AssemblyMass
	local any = false
	for i = 1, pts do
		local p = if pts == 1 then cf.Position else cf * V3(0, s.Y * (i - 2) * 0.38, 0)
		local depth, surface, flow = Water.at(p.X, p.Z)
		local sub = surface - (p.Y - r)
		if depth > 0.03 and sub > 0 then
			any = true
			local q = math.clamp(sub / (2 * r), 0, 1)
			local frac = q * q * (3 - 2 * q) -- submerged share of a sphere
			local v = part:GetVelocityAtPosition(p)
			local up = vol * frac * Workspace.Gravity * dt
			local rel = flow - v
			-- quadratic drag plus the added mass of dragged water; clamped so it can never overshoot
			local k = math.min(0.45 / pts, frac * dt * (0.9 * rel.Magnitude * math.pi * r * r + 1.6 * vol) / math.max(mass, 0.05))
			part:ApplyImpulseAtPosition(V3(0, up, 0) + rel * (mass * k), p)
			-- entry splash
			if not b.wet and b.vel.Y < -3 then
				Water.splash(p, math.max(0.6, r), math.min(1.2, -b.vel.Y * 0.05 * math.sqrt(b.volume + 0.1)), v)
				Effects.burst("splash", V3(p.X, surface, p.Z), 6 + -b.vel.Y * b.radius * 3)
				Sound.at("Splash", p, math.min(1.4, -b.vel.Y * 0.06), 1.3 - math.min(0.6, b.radius))
			elseif v.Magnitude > 3 and math.random() < 0.25 then
				Water.splash(p, math.max(0.5, r), 0.04 * math.min(v.Magnitude, 10), v)
			end
		end
	end
	if any then
		-- still water also damps spin
		part.AssemblyAngularVelocity *= 1 - math.min(0.5, dt * 1.8)
	end
	wetten(b, any)
end

local wakeTurn = 0
function Bodies.step(dt: number, pos: Vector3)
	wakeTurn = (wakeTurn + 1) % 10
	for i = #Bodies.list, 1, -1 do
		local b = Bodies.list[i]
		local part = b.part
		if not b or b.busy then
			continue
		end
		if (i + wakeTurn) % 10 == 0 then
			local near = b.held or (part.Position - pos).Magnitude < Config.WakeRadius
			if near ~= b.awake then
				b.awake = near
				part.Anchored = not near
			end
			if b.awake and part.Position.Y < Ground.field:height(part.Position.X, part.Position.Z) - 4 then
				-- slipped through during a fast teleport: put it back on the sand
				local p = part.Position
				part.CFrame = CFrame.new(p.X, Ground.field:height(p.X, p.Z) + b.radius, p.Z)
				part.AssemblyLinearVelocity = Vector3.zero
			end
		end
		if b.awake then
			float(b, dt)
			local v = part.AssemblyLinearVelocity
			-- landing: speed vanished against the sand
			local lost = b.vel - v
			if b.vel.Y < -5 and lost.Y < -3.5 and not b.wet then
				local p = part.Position
				local y = Ground.field:height(p.X, p.Z)
				local low = math.min(part.Size.X, part.Size.Y, part.Size.Z) * 0.5
				if p.Y - y < low + b.radius + 0.4 then
					local hard = math.min(1, -b.vel.Y / 26) * math.min(1, part.Mass ^ 0.33 * 0.6)
					local r = math.clamp(b.radius * 1.15, 0.55, 2.2)
					Ground.field:displace(p.X, p.Z, r, r * 0.55 * hard, v.X * 0.1, v.Z * 0.1)
					Effects.burst("sand", V3(p.X, y + 0.05, p.Z), 24 * hard)
					Sound.at("Dig", p, hard)
				end
			end
			b.vel, b.spin = v, part.AssemblyAngularVelocity
		end
	end
end

-- Solids big enough to part the water.
function Bodies.obstacles(out: { { number } })
	for _, b in Bodies.list do
		if b.awake and b.radius > 0.4 and not b.held and b.vel.Magnitude < 1.5 and b.kind == "rock" then
			local p, s = b.part.Position, b.part.Size
			table.insert(out, { p.X, p.Z, math.max(s.X, s.Z) * 0.55, p.Y + s.Y * 0.45, p.Y })
		end
	end
end

return Bodies
