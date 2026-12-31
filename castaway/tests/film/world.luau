--!nocheck
--!native
-- Runs the real client at full quality on a simulated clock, with proper rigid bodies, and writes
-- everything it would have drawn to disk for render.html. Used by fire.luau.
local E = require("../engine")
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local R = require("@lune/roblox")
local V3, CF = R.Vector3, R.CFrame
local wf, w32, w8 = buffer.writef32, buffer.writeu32, buffer.writeu8
local M = E.methods

local W = { E = E, now = 0, dt = 1 / 60 }

-- simulated time -------------------------------------------------------------------------------
local queue = {}
local function resume(co, ...)
	local ok, err = coroutine.resume(co, ...)
	if not ok then error(debug.traceback(co, tostring(err))) end
end
local T = E.task
function T.spawn(f, ...)
	local co = if type(f) == "thread" then f else coroutine.create(f)
	resume(co, ...)
	return co
end
function T.delay(t, f, ...)
	local a = table.pack(...)
	table.insert(queue, { W.now + (t or 0), if type(f) == "thread" then f else coroutine.create(f), a })
end
function T.defer(f, ...) T.delay(0, f, ...) end
function T.wait(n)
	local t = W.now
	table.insert(queue, { t + (n or 0), coroutine.running(), { n = 0 } })
	coroutine.yield()
	return W.now - t
end
function T.cancel() end
local function pump()
	local q = queue
	queue = {}
	for _, e in q do
		if e[1] <= W.now + 1e-9 then resume(e[2], table.unpack(e[3], 1, e[3].n)) else table.insert(queue, e) end
	end
end
W.pump = pump

-- module loading: globals become locals so Luau's native fast paths stay on --------------------------
local loaded = {}
-- file access yields to Lune's scheduler, so read sources up front and write only from the main thread
local source = {}
for _, d in { "src/shared/", "src/client/", "src/server/" } do for _, f in fs.readDir(d) do source[d .. f] = fs.readFile(d .. f) end end
local writes = {}
local function flush() for _, w in writes do fs.writeFile(w[1], w[2]) end writes = {} end
local fakeOs = table.freeze({ clock = function() return W.now end, time = os.time })
local names, values = {}, {}
for k, v in E.globals do table.insert(names, k) table.insert(values, v) end
table.insert(names, "os") table.insert(values, fakeOs)
values[table.find(names, "task")] = T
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
	local src, head = source[path], ""
	while src:sub(1, 3) == "--!" do
		local e = src:find("\n")
		head ..= src:sub(1, e)
		src = src:sub(e + 1)
	end
	local fn = luau.load(head:gsub("strict", "nocheck") .. "local script, require, " .. table.concat(names, ", ") .. " = ... " .. src, { debugName = path, codegenEnabled = true })
	return fn(node, function(m)
		if loaded[m] == nil then loaded[m] = run(m.__path, m) end
		return loaded[m]
	end, table.unpack(values))
end
local function get(root, name)
	for _, c in root.__kids do
		if c.__p.Name == name then
			if loaded[c] == nil then loaded[c] = run(c.__path, c) end
			return loaded[c]
		end
	end
end
function W.client(n) return get(client, n) end
function W.shared(n) return get(shared, n) end

local Config = W.shared("Config")
-- the renderer paints with full-size textures exported separately, so skip painting them here
for k, v in { RippleFrames = 32, RippleSize = 8, TextureSize = 8, SandTextureSize = 8 } do Config[k] = v end
Config.FineCells, Config.CoarseCells = 8, 4 -- collision wedges: our physics reads the heightfield itself

-- meshes ------------------------------------------------------------------------------------------
local OUT
local meshes, meshCount = {}, 0 -- id -> {m, size}
local function byte(x) return math.clamp(math.floor(x * 255 + 0.5), 0, 255) end
local function encode(m)
	local nv, nt = #m.p, #m.t
	local P, N, U, C = buffer.create(nv * 12), buffer.create(nv * 12), buffer.create(nv * 8), buffer.create(nv * 4)
	for i = 1, nv do
		local p, n, u, c, o = m.p[i], m.n[i], m.uv[i], m.c[i], (i - 1) * 12
		wf(P, o, p.X) wf(P, o + 4, p.Y) wf(P, o + 8, p.Z)
		wf(N, o, n.X) wf(N, o + 4, n.Y) wf(N, o + 8, n.Z)
		wf(U, (i - 1) * 8, u.X) wf(U, (i - 1) * 8 + 4, u.Y)
		o = (i - 1) * 4
		w8(C, o, byte(c.R)) w8(C, o + 1, byte(c.G)) w8(C, o + 2, byte(c.B)) w8(C, o + 3, byte(m.a[i]))
	end
	local I = buffer.create(nt * 12)
	for i, t in m.t do for k = 1, 3 do w32(I, (i - 1) * 12 + k * 4 - 4, t[k] - 1) end end
	return { P, N, U, C }, I
end
local function join(list)
	local n = 0
	for _, b in list do n += buffer.len(b) end
	local out, o = buffer.create(n), 0
	for _, b in list do buffer.copy(out, o, b) o += buffer.len(b) end
	return out
end
local function u32s(...) local a = { ... } local b = buffer.create(#a * 4) for i, v in a do w32(b, i * 4 - 4, v) end return b end
local function f32s(a) local b = buffer.create(#a * 4) for i, v in a do wf(b, i * 4 - 4, v) end return b end
local function saveMesh(m)
	meshCount += 1
	local lo, hi = V3.one * 1e9, V3.one * -1e9
	for _, p in m.p do lo = lo:Min(p) hi = hi:Max(p) end
	local streams, idx = encode(m)
	table.insert(writes, { `{OUT}/mesh/{meshCount}.bin`, join({ u32s(#m.p, #m.t), streams[1], streams[2], streams[3], streams[4], idx }) })
	meshes[meshCount] = { m = m, size = hi - lo, streams = streams, nv = #m.p }
	return meshCount
end
W.meshes = meshes

local liveList = {}
E.Mesh.BatchSetValues = function(self, ids, vals)
	local rec = self.rec
	if not rec or #ids == 0 then return end
	if rec.hand then return end -- skinned once per recorded frame below
	local nv = rec.nv
	local k = (ids[1] - 101) // nv
	local base = 101 + k * nv
	rec.dirty[k + 1] = true
	if k == 3 and type(vals[1]) == "number" then
		local C = rec.streams[4]
		for i, id in ids do w8(C, (id - base) * 4 + 3, byte(vals[i])) end
	elseif k == 3 then
		local C = rec.streams[4]
		for i, id in ids do local c, o = vals[i], (id - base) * 4 w8(C, o, byte(c.R)) w8(C, o + 1, byte(c.G)) w8(C, o + 2, byte(c.B)) end
	elseif k == 2 then
		local U = rec.streams[3]
		for i, id in ids do local v, o = vals[i], (id - base) * 8 wf(U, o, v.X) wf(U, o + 4, v.Y) end
	else
		local P = rec.streams[k + 1]
		for i, id in ids do local v, o = vals[i], (id - base) * 12 wf(P, o, v.X) wf(P, o + 4, v.Y) wf(P, o + 8, v.Z) end
	end
end
local Factory = W.client("Factory")
local function tag(p, id, o)
	p:SetAttribute("mesh", id)
	p:SetAttribute("mat", o.material or "none")
end
local part0, live0 = Factory.part, Factory.live
function Factory.part(m, o)
	local id = saveMesh(m)
	local p = part0(m, o)
	if p then tag(p, id, o) end
	return p
end
function Factory.live(m, o)
	local id = saveMesh(m)
	local l = live0(m, o)
	tag(l.part, id, o)
	local rec = meshes[id]
	rec.id, rec.dirty = id, {}
	l.mesh.rec = rec
	liveList[id] = rec
	return l
end

-- sound events ----------------------------------------------------------------------------------------
W.events = {}
W.frame = 0
W.recording = false
local Sound = W.client("Sound")
function Sound.at(name, pos, volume, pitch)
	if W.recording then
		local l = W.client("Player").camera:PointToObjectSpace(pos)
		table.insert(W.events, string.format('["%s",%d,%.3f,%.3f,%.2f,%.2f]', name, W.frame, volume, pitch or 1, l.X / math.max(1, l.Magnitude), l.Magnitude))
	end
end

-- particles: the game's emitters, simulated from their own properties -------------------------------------
local parts = {} -- live particles
W.particles = parts
local rnd = Random and Random.new or nil
local seedR = 1
local function rand() seedR = (seedR * 48271) % 2147483647 return seedR / 2147483647 end
local function seqAt(s, t)
	local k = s.Keypoints
	for i = 2, #k do
		if t <= k[i].Time then
			local a, b = k[i - 1], k[i]
			return a, b, (t - a.Time) / math.max(1e-6, b.Time - a.Time)
		end
	end
	return k[#k], k[#k], 0
end
local function numAt(s, t, d)
	if not s then return d end
	local a, b, f = seqAt(s, t)
	return a.Value + (b.Value - a.Value) * f
end
local function between(r, d) if not r then return d end return r.Min + (r.Max - r.Min) * rand() end
local function emit(em, age)
	local p, host = em.__p, em.Parent
	if not host then return end
	local cf, size = host.__p.WorldCFrame, nil
	if not cf then cf, size = host.CFrame, host.Size end
	local spread = p.SpreadAngle
	local dir = cf * CF.Angles(math.rad((rand() * 2 - 1) * (spread and spread.X or 0)), 0, math.rad((rand() * 2 - 1) * (spread and spread.Y or 0)))
	local at = cf.Position
	if size then at = cf * V3.new((rand() - 0.5) * size.X, (rand() - 0.5) * size.Y, (rand() - 0.5) * size.Z) end
	local tex = p.Texture or ""
	table.insert(parts, {
		em = em, p = p, pos = at, v = dir.YVector * between(p.Speed, 5), age = age or 0, life = between(p.Lifetime, 5),
		rot = math.rad(between(p.Rotation, 0)), spin = math.rad(between(p.RotSpeed, 0)), seed = rand(),
		kind = if tex:find("fire") then 0 elseif tex:find("smoke") then 1 else (if (p.LightEmission or 0) > 0.5 then 2 else 3),
	})
end
function M.Emit(s, n) for _ = 1, n do emit(s) end end
local emitters = {}
local newRaw = E.new
E.globals.Instance.new = function(class, parent)
	local i = newRaw(class, parent)
	if class == "ParticleEmitter" then table.insert(emitters, i) end
	return i
end
local function stepParticles(dt, wind)
	for i = #emitters, 1, -1 do
		local e = emitters[i]
		if rawget(e, "__dead") then
			table.remove(emitters, i)
		elseif e.__p.Rate and e.__p.Enabled ~= false and e.Parent then
			local due = (rawget(e, "due") or 0) + e.__p.Rate * dt
			while due >= 1 do due -= 1 emit(e, due / e.__p.Rate) end
			rawset(e, "due", due)
		end
	end
	for i = #parts, 1, -1 do
		local q = parts[i]
		q.age += dt
		if q.age >= q.life then
			parts[i] = parts[#parts]
			parts[#parts] = nil
			continue
		end
		local p = q.p
		q.v += (p.Acceleration or V3.zero) * dt
		local drag = p.Drag or 0
		if drag > 0 then
			local k = 2 ^ (-drag * dt)
			local air = if p.WindAffectsDrag then wind * 0.35 else V3.zero
			q.v = air + (q.v - air) * k
		end
		q.pos += q.v * dt
		q.rot += q.spin * dt
	end
end

-- shapes for contact --------------------------------------------------------------------------------------
local Bodies
local function round(part) return part.Name == "Trunk" or part.Name == "log" or part.Name == "stick" or part.Name == "half" end
local function meshOf(part) local id = part.__attr.mesh return id and meshes[id] end
-- the direction (part space) that the most surface faces: on a shard, the broken face
function W.flat(part)
	local rec = meshOf(part)
	local P, rf = rec.streams[1], buffer.readf32
	local s = part.Size / rec.size
	local ns = {}
	for _, t in rec.m.t do
		local function at(k) local o = t[k] * 12 - 12 return V3.new(rf(P, o), rf(P, o + 4), rf(P, o + 8)) * s end
		table.insert(ns, (at(2) - at(1)):Cross(at(3) - at(1)))
	end
	local best, dir = 0, V3.yAxis
	for i = 0, 299 do
		local y = 1 - (i + 0.5) / 150
		local r, a = math.sqrt(1 - y * y), i * 2.39996
		local d, sum = V3.new(r * math.cos(a), y, r * math.sin(a)), 0
		for _, n in ns do local k = n:Dot(d) if k > 0 and k * k > 0.85 * n:Dot(n) then sum += k end end
		if sum > best then best, dir = sum, d end
	end
	return dir, best
end
local function rayMesh(part, o, d)
	local rec = meshOf(part)
	if not rec then return nil end
	local s = part.Size / rec.size
	local cf = part.CFrame
	local lo, ld = cf:PointToObjectSpace(o) / s, cf:VectorToObjectSpace(d) / s
	local ox, oy, oz, dx, dy, dz = lo.X, lo.Y, lo.Z, ld.X, ld.Y, ld.Z
	local P = rec.streams[1]
	local rf = buffer.readf32
	local best, bn = 1, nil
	for _, t in rec.m.t do
		local a, b, c = t[1] * 12 - 12, t[2] * 12 - 12, t[3] * 12 - 12
		local ax, ay, az = rf(P, a), rf(P, a + 4), rf(P, a + 8)
		local e1x, e1y, e1z = rf(P, b) - ax, rf(P, b + 4) - ay, rf(P, b + 8) - az
		local e2x, e2y, e2z = rf(P, c) - ax, rf(P, c + 4) - ay, rf(P, c + 8) - az
		local px, py, pz = dy * e2z - dz * e2y, dz * e2x - dx * e2z, dx * e2y - dy * e2x
		local det = e1x * px + e1y * py + e1z * pz
		if math.abs(det) > 1e-12 then
			local tx, ty, tz = ox - ax, oy - ay, oz - az
			local u = (tx * px + ty * py + tz * pz) / det
			if u >= 0 and u <= 1 then
				local qx, qy, qz = ty * e1z - tz * e1y, tz * e1x - tx * e1z, tx * e1y - ty * e1x
				local v = (dx * qx + dy * qy + dz * qz) / det
				if v >= 0 and u + v <= 1 then
					local k = (e2x * qx + e2y * qy + e2z * qz) / det
					if k > 0 and k < best then
						best = k
						bn = V3.new(e1y * e2z - e1z * e2y, e1z * e2x - e1x * e2z, e1x * e2y - e1y * e2x)
					end
				end
			end
		end
	end
	if not bn then return nil end
	local n = cf:VectorToWorldSpace(bn / s).Unit
	if n:Dot(d) > 0 then n = -n end
	return best, n
end
local function inWorld(p) while p do if p == E.workspace then return true end p = rawget(p, "__parent") end return false end
function M.Raycast(_, o, d, params)
	local include = tostring(params.FilterType):find("Include")
	local list = params.FilterDescendantsInstances
	local best, inst, normal = 1.0001, nil, nil
	local function test(p)
		local reach = p.Size.Magnitude / 2
		local along = math.clamp((p.CFrame.Position - o):Dot(d) / d:Dot(d), 0, 1)
		if (o + d * along - p.CFrame.Position).Magnitude > reach then return end
		local t, n = rayMesh(p, o, d)
		if t and t < best then best, inst, normal = t, p, n end
	end
	if include then
		for _, p in list do test(p) end
	else
		for p in E.parts do
			if p.__p.CanQuery == true and p.__attr.mesh and p.__p.CFrame and (p.__p.CFrame.Position - o).Magnitude < d.Magnitude + 8 and inWorld(p) then
				local skip = false
				for _, f in list do if f == p then skip = true end end
				if not skip then test(p) end
			end
		end
		for s = 1, 120 do
			local t = s / 120
			local p = o + d * t
			if t < best and p.Y < E.groundHeight(p.X, p.Z) then best, inst, normal = t, E.groundPart, V3.yAxis break end
		end
	end
	if inst then return { Instance = inst, Position = o + d * best, Normal = normal, Distance = d.Magnitude * best, Material = inst.Material } end
	return nil
end
function M.GetClosestPointOnSurface(s, p)
	local l, h = s.CFrame:PointToObjectSpace(p), s.Size / 2
	if round(s) then
		local r, f = math.min(h.X, h.Z) * 0.93, V3.new(l.X, 0, l.Z)
		if math.abs(l.Y) > h.Y then return s.CFrame * ((if f.Magnitude > r then f.Unit * r else f) + V3.new(0, math.sign(l.Y) * h.Y, 0)) end
		return s.CFrame * ((if f.Magnitude > 1e-3 then f.Unit else V3.xAxis) * r + V3.new(0, math.clamp(l.Y, -h.Y, h.Y), 0))
	end
	local b = Bodies.byPart[s]
	if b and l.Magnitude > 1e-3 then
		local u = l.Unit
		return s.CFrame * (u * (Bodies.inside(b, u * 0.01) + 0.01))
	end
	return s.CFrame * V3.new(math.clamp(l.X, -h.X, h.X), math.clamp(l.Y, -h.Y, h.Y), math.clamp(l.Z, -h.Z, h.Z))
end

-- rigid bodies -----------------------------------------------------------------------------------------------
W.hinge = nil -- {part, point, limit}: a felled trunk stays on its stump until it has tipped over
local shapes = {} -- part -> local contact points
local function pointsOf(part)
	local s = shapes[part]
	if s and s.size == part.Size then return s.pts end
	local rec = meshOf(part)
	local k = part.Size / rec.size
	local pts = {}
	if part.Name == "Trunk" or part.Name == "log" then
		local h = part.Size / 2 * 0.95
		for e = -1, 1 do for q = 0, 7 do local a = q * math.pi / 4 table.insert(pts, V3.new(math.cos(a) * h.X, e * h.Y, math.sin(a) * h.Z)) end end
	else
		-- the outermost vertex in each of 60 directions
		local best = {}
		local step = math.max(1, #rec.m.p // 400)
		for q = 0, 59 do
			local y = 1 - 2 * (q + 0.5) / 60
			local r, a = math.sqrt(1 - y * y), q * 2.39996
			local dir, top, at = V3.new(math.cos(a) * r, y, math.sin(a) * r), -1e9, nil
			for i = 1, #rec.m.p, step do local v = rec.m.p[i] * k local d = v:Dot(dir) if d > top then top, at = d, v end end
			if not best[at] then best[at] = true table.insert(pts, at) end
		end
	end
	shapes[part] = { size = part.Size, pts = pts }
	return pts
end
local groups, weldCount = {}, -1
local function groupOf(part)
	-- everything welded to this part
	local seen, list = { [part] = true }, { part }
	local i = 1
	while list[i] do
		for _, w in W.welds do
			local a, b = w.__p.Part0, w.__p.Part1
			local o = if a == list[i] then b elseif b == list[i] then a else nil
			if o and not seen[o] and rawget(o, "__parent") then seen[o] = true table.insert(list, o) end
		end
		i += 1
	end
	return list
end
W.welds = {}
local instNew = E.globals.Instance.new
E.globals.Instance.new = function(class, parent)
	local i = instNew(class, parent)
	if class == "WeldConstraint" then table.insert(W.welds, i) end
	return i
end
values[table.find(names, "Instance")] = E.globals.Instance

local function sandNormal(x, z)
	local h = E.groundHeight
	return V3.new(h(x - 0.4, z) - h(x + 0.4, z), 0.8, h(x, z - 0.4) - h(x, z + 0.4)).Unit
end
local function solve(g, dt)
	local gravity = E.workspace.Gravity
	local n = 6
	local h = dt / n
	g.landed = false
	for _ = 1, n do
		g.v += V3.new(0, -gravity * h, 0)
		local rot = g.rot
		local function invI(t) return rot:VectorToWorldSpace(rot:VectorToObjectSpace(t) * g.inv) end
		if g.hinge then
			-- swing about the splintered stump
			local r = g.pos - g.hinge
			local axis = V3.yAxis:Cross(V3.new(r.X, 0, r.Z))
			local flat = axis.Magnitude
			if flat > 1e-3 then
				local spin = g.w:Dot(axis.Unit) + gravity * flat / (r:Dot(r) * 1.33) * h
				g.w = axis.Unit * spin
			end
			g.v = g.w:Cross(r)
			if r.Unit.Y < 0.2 then g.hinge = nil end
		end
		local deep, push = 0, V3.zero
		local touching = 0
		for pass = 1, 2 do
			for _, q in g.pts do
				local r = rot * q
				local p = g.pos + r
				local gap = E.groundHeight(p.X, p.Z) - p.Y
				if gap > 0 then
					touching += 1
					local nrm = sandNormal(p.X, p.Z)
					if gap > deep then deep, push = gap, nrm end
					local u = g.v + g.w:Cross(r)
					local un = u:Dot(nrm)
					if un < 0 then
						local rn = r:Cross(nrm)
						local j = -un * (if un < -4 then 1.08 else 1) / (1 / g.m + rn:Dot(invI(rn)))
						g.v += nrm * (j / g.m)
						g.w += invI(r:Cross(nrm * j))
						u = g.v + g.w:Cross(r)
						local ut = u - nrm * u:Dot(nrm)
						local s = ut.Magnitude
						if s > 1e-4 then
							local t = ut / s
							local rt = r:Cross(t)
							local f = math.min(0.75 * j, s / (1 / g.m + rt:Dot(invI(rt))))
							g.v -= t * (f / g.m)
							g.w -= invI(r:Cross(t * f))
						end
					end
				end
			end
		end
		if touching > 0 then
			g.landed = true
			g.v *= 1 - 1.2 * h
			g.w *= 1 - 7 * h -- sand swallows spin
			g.pos += push * math.max(0, deep - 0.02) * 0.4
		end
		g.pos += g.v * h
		local a = g.w.Magnitude
		if a > 1e-5 then g.rot = (CF.fromAxisAngle(g.w / a, a * h) * rot) end
	end
end
local function boxInv(m, s) return V3.new(12 / (m * (s.Y ^ 2 + s.Z ^ 2)), 12 / (m * (s.X ^ 2 + s.Z ^ 2)), 12 / (m * (s.X ^ 2 + s.Y ^ 2))) end

local still = {}
W.rest = {} -- part -> {cf, t}: glide into a stacked pose once released
local function solid(p) return p.__p.CanCollide == true and p.__attr.mesh and p.Name ~= "Boulder" end
local ids, idCount = setmetatable({}, { __mode = "k" }), 0
local function idOf(p) if not ids[p] then idCount += 1 ids[p] = idCount end return ids[p] end
local function pairOf(p, q) return idOf(p) * 1e6 + idOf(q) end
local touching, touchedNow = {}, {} -- Touched fires when a contact begins, not while it lasts
function W.physics(dt)
	Bodies = Bodies or W.client("Bodies")
	-- awake, loose parts
	local pinned = {}
	local done = {}
	for p in E.parts do
		if p.__p.Anchored == false and p ~= E.root and not done[p] and inWorld(p) then
			local pin, turn
			for _, c in p.__kids do if c.__class == "AlignPosition" then pin = c elseif c.__class == "AlignOrientation" then turn = c end end
			if pin then
				table.insert(pinned, { p, pin, turn })
				W.rest[p] = nil
				still[p] = nil
			elseif W.rest[p] then
				local r = W.rest[p]
				r.from = r.from or p.CFrame
				r.t = (r.t or 0) + dt
				local e = math.min(1, r.t / r.time)
				p.__p.CFrame = r.from:Lerp(r.cf, e * e * (3 - 2 * e))
				p.__p.AssemblyLinearVelocity = V3.zero
			else
				local list = if #W.welds > 0 and p.Name == "Trunk" or p.Name == "Frond" then groupOf(p) else { p }
				local lead, key = p, nil
				for _, q in list do done[q] = true if groups[q] then key = q end end
				local g = key and groups[key]
				local stale = not g or g.count ~= #list
				if not stale and #list > 1 then for _, q in list do if not g.off[q] then stale = true end end end -- a carved mesh swapped in
				if stale then
					local old = g
					-- mass properties of the whole assembly
					local m, com = 0, V3.zero
					for _, q in list do if q.Name ~= "Frond" then local k = q.Mass m += k com += q.CFrame.Position * k end end
					com /= m
					g = { count = #list, m = m, pos = com, rot = if #list == 1 then p.CFrame.Rotation else CF.new(), v = V3.zero, w = V3.zero, pts = {}, off = {}, list = list }
					if #list == 1 then
						g.inv = boxInv(m, p.Size:Max(V3.one * 0.15))
						g.pts = pointsOf(p)
					else
						local top = list[1]
						local I = 0
						for _, q in list do if q.Name ~= "Frond" then I += q.Mass * ((q.CFrame.Position - com).Magnitude ^ 2 + 0.3) end end
						g.inv = V3.one / I
						for _, q in list do if q.Name ~= "Frond" then for _, c in pointsOf(q) do table.insert(g.pts, q.CFrame * c - com) end end end
					end
					for _, q in list do
						g.off[q] = CF.new(com):Inverse() * q.CFrame
						if #list == 1 then g.off[q] = CF.new() end
						local v, w = q.AssemblyLinearVelocity, q.AssemblyAngularVelocity
						if v.Magnitude > g.v.Magnitude then g.v = v end
						if w.Magnitude > g.w.Magnitude then g.w = w end
					end
					if old and old.tree and #list > 1 then g.hinge, g.tree = old.hinge, true end
					if W.hinge and #list > 1 then g.hinge = W.hinge g.tree = true W.hinge = nil end
					for _, q in list do groups[q] = g end
					still[p] = nil
				elseif #list == 1 then
					-- pick up anything the game did since last step (water, throws, teleports)
					g.pos, g.rot = p.CFrame.Position, p.CFrame.Rotation
					g.v, g.w = p.AssemblyLinearVelocity, p.AssemblyAngularVelocity
				end
				if (still[g] or 0) < 0.5 then
					local before = g.v.Magnitude
					solve(g, dt)
					if g.tree and g.landed and before > 4 then
						-- the crown hits the beach: a thud and a line of dust (the film's own touch, the game is silent here)
						g.tree = nil
						local FX = W.client("Effects")
						Sound.at("TreeLand", g.pos, 1)
						for _, q in list do
							local at = q.CFrame.Position
							FX.burst("sand", V3.new(at.X, E.groundHeight(at.X, at.Z) + 0.2, at.Z), 14)
						end
					end
					if g.v.Magnitude < 0.6 and g.w.Magnitude < 0.6 then still[g] = (still[g] or 0) + dt else still[g] = 0 end
				else
					g.v, g.w = V3.zero, V3.zero
				end
				local base = CF.new(g.pos) * g.rot
				for _, q in list do
					q.__p.CFrame = base * g.off[q]
					q.__p.AssemblyLinearVelocity = g.v
					q.__p.AssemblyAngularVelocity = g.w
				end
			end
		end
	end
	touchedNow = {}
	-- held things chase the hand and knock on what is in the way
	for _, e in pinned do
		local p, pin, turn = e[1], e[2], e[3]
		groups[p] = nil
		local v = (pin.Position - p.Position) * math.min(1 / dt, pin.Responsiveness)
		local at = p.Position + v * dt
		local rot = p.CFrame.Rotation:Lerp(turn.CFrame.Rotation, 1 - math.exp(-turn.Responsiveness * dt))
		p.__p.CFrame = CF.new(at) * rot
		local me = Bodies.byPart[p]
		if v.Magnitude > 1 and me then
			for q in E.parts do
				if q ~= p and solid(q) and q.__p.CFrame and (q.__p.CFrame.Position - at).Magnitude < q.__p.Size.Magnitude * 0.5 + p.Size.Magnitude * 0.5 and inWorld(q) and not W.rest[q] then
					local a = M.GetClosestPointOnSurface(q, at)
					local d = at - a
					local outward = at - q.CFrame.Position
					if round(q) then outward -= q.CFrame.YVector * outward:Dot(q.CFrame.YVector) if (q.CFrame:PointToObjectSpace(at)).Y > q.Size.Y * 0.5 then outward = q.CFrame.YVector * outward.Magnitude end end
					local u = outward.Unit
					local lu = p.CFrame:VectorToObjectSpace(-u)
					local mine = Bodies.inside(me, lu * 0.01) + 0.01
					if me.long then mine = math.min(p.Size.X, p.Size.Z) * 0.4 end
					local gap = d:Dot(u) - mine * 0.92
					W.closest = math.min(W.closest or 9, gap)
					local pair = pairOf(p, q)
					if touching[pair] and gap < 0.03 and v:Dot(u) < 1 then touchedNow[pair] = true end -- drawing back ends the contact
					if gap < 0 then
						local vn = v:Dot(u)
						if vn < 0 then
							p.__p.AssemblyLinearVelocity = v
							me.vel = v
							if vn < -2.5 and not touching[pair] then touchedNow[pair] = true p.Touched:Fire(q) end
							v -= u * vn * 1.25
						end
						if rawget(p, "__parent") == nil then break end
						at += u * -gap
						p.__p.CFrame = CF.new(at) * rot
					end
				end
			end
		end
		p.__p.AssemblyLinearVelocity = v
	end
	touching = touchedNow
	-- the player
	local r = E.root
	if r and not r.Anchored then
		local hum, v = E.humanoid, r.AssemblyLinearVelocity
		local want = hum.MoveDirection * hum.WalkSpeed
		local k = 1 - math.exp(-dt * 9)
		v = V3.new(v.X + (want.X - v.X) * k, v.Y - E.workspace.Gravity * dt, v.Z + (want.Z - v.Z) * k)
		local at = r.Position + v * dt
		local y = E.groundHeight(at.X, at.Z) + 2.95
		hum.__p.FloorMaterial = R.Enum.Material.Air
		if at.Y <= y + 0.12 then
			at = V3.new(at.X, r.Position.Y + (y - r.Position.Y) * math.min(1, dt * 14), at.Z)
			v = V3.new(v.X, 0, v.Z)
			hum.__p.FloorMaterial = R.Enum.Material.Sand
		end
		r.__p.AssemblyLinearVelocity = v
		r.__p.CFrame = CF.new(at)
	end
end

-- boot ------------------------------------------------------------------------------------------------------------
function W.boot(out)
	OUT = out
	for _, d in { out, out .. "/mesh", out .. "/frames" } do if not fs.isDir(d) then fs.writeDir(d) end end
	math.randomseed(11)
	run("src/server/init.server.luau", E.new("Script", E.service("ServerScriptService")))
	local remote = E.service("ReplicatedStorage"):FindFirstChild("CastawayReady")
	rawset(remote, "__server", remote.OnServerEvent)
	local Ground, Island = W.client("Ground"), W.shared("Island")
	E.groundHeight = function(x, z) if math.abs(x) < 319 and math.abs(z) < 319 then return Ground.field:height(x, z) end return Island.height(x, z) end
	Bodies = W.client("Bodies")
	W.main = T.spawn(function() run("src/client/init.client.luau", client) end)
	for _ = 1, 4000 do
		if E.root and not E.root.Anchored then break end
		W.now += 1 / 60
		pump()
		flush()
	end
	assert(E.root and not E.root.Anchored, "player never spawned " .. debug.traceback(W.main))
	-- hand meshes are skinned once per recorded frame instead of every tick
	local HM = W.shared("HandModel")
	W.skin = HM.skin
	for _, h in W.client("Hands").hands do
		h.live.mesh.rec.hand = h
	end
	HM.skin = function(s) W.skinned = s end
end

-- one tick of the game ---------------------------------------------------------------------------------------------
local RS = E.service("RunService")
function W.tick(dt)
	W.now += dt
	E.render(dt)
	RS.PreSimulation:Fire(dt)
	W.physics(dt)
	stepParticles(dt, W.client("Flora").wind)
	pump()
end

-- recording ------------------------------------------------------------------------------------------------------------
local MATS = { none = 0, sand = 1, rock = 2, fiber = 3, leaf = 4, skin = 5, water = 6, foam = 7 }
local known, nextId = {}, 0 -- part -> {id, cf, size, tint, transparency}
local function sa(p) for _, c in p.__kids do if c.__class == "SurfaceAppearance" then return c.__p.Color end end return nil end
W.meta = {}
function W.write(cut)
	local Player, Hands, Sky, Water, Fire = W.client("Player"), W.client("Hands"), W.client("Sky"), W.client("Water"), W.client("Fire")
	local adds, dels, ups = {}, {}, {}
	for p in known do
		if not E.parts[p] or not inWorld(p) then table.insert(dels, known[p].id) known[p] = nil end
	end
	for p in E.parts do
		local id = p.__attr.mesh
		if not id then continue end
		local k = known[p]
		if not k then
			if not inWorld(p) then continue end
			nextId += 1
			k = { id = nextId }
			known[p] = k
			local flags = (if p.__p.DoubleSided then 1 else 0) + (if p.__p.CastShadow == false then 0 else 2) + (if meshes[id].dirty then 4 else 0)
			table.insert(adds, u32s(nextId, id, MATS[p.__attr.mat], flags))
		end
		local cf, size, tint, tr = p.__p.CFrame, p.__p.Size, sa(p), p.__p.Transparency or 0
		if k.cf ~= cf or k.size ~= size or k.tint ~= tint or k.tr ~= tr then
			k.cf, k.size, k.tint, k.tr = cf, size, tint, tr
			local x, y, z, a, b, c, d, e, f, g, h, i = cf:GetComponents()
			local s = size / meshes[id].size
			table.insert(ups, u32s(k.id))
			table.insert(ups, f32s({ x, y, z, a, b, c, d, e, f, g, h, i, s.X, s.Y, s.Z, if tint then tint.R else 1, if tint then tint.G else 1, if tint then tint.B else 1, tr }))
		end
	end
	local lives, liveN = {}, 0
	for id, rec in liveList do
		if rec.hand then
			local h = rec.hand
			W.skin(W.skinned, h.pose, h.arm, h.side == -1, h.outP, h.outN)
			local P, N = rec.streams[1], rec.streams[2]
			for i, p in h.outP do
				local n, o = h.outN[i], i * 12 - 12
				wf(P, o, p.X) wf(P, o + 4, p.Y) wf(P, o + 8, p.Z) wf(N, o, n.X) wf(N, o + 4, n.Y) wf(N, o + 8, n.Z)
			end
			rec.dirty = { true, true }
		end
		local mask = 0
		for k = 1, 4 do if rec.dirty[k] then mask += 2 ^ (k - 1) end end
		if mask > 0 then
			liveN += 1
			table.insert(lives, u32s(id, mask))
			for k = 1, 4 do if rec.dirty[k] then table.insert(lives, rec.streams[k]) end end
			rec.dirty = {}
		end
	end
	local eye = Player.camera.Position
	local ps = {}
	for _, q in parts do
		local t = q.age / q.life
		local a, b, f = seqAt(q.p.Color, t)
		local c = a.Value:Lerp(b.Value, f)
		for _, v in { q.pos.X, q.pos.Y, q.pos.Z, numAt(q.p.Size, t, 1), 1 - numAt(q.p.Transparency, t, 0), c.R, c.G, c.B, q.rot, q.kind, t, q.seed, q.v.X, q.v.Y, q.v.Z, q.p.Brightness or 1 } do table.insert(ps, v) end
	end
	local ls, ln = {}, 0
	for _, f in Fire.burning do
		if f.light then ln += 1 local p = f.part.Position for _, v in { p.X, p.Y, p.Z, f.light.Brightness or 1 } do table.insert(ls, v) end end
	end
	local x, y, z, a, b, c, d, e, f, g, h, i = Player.camera:GetComponents()
	W.frame += 1
	fs.writeFile(string.format("%s/frames/%05d.bin", OUT, W.frame), join({
		f32s({ x, y, z, a, b, c, d, e, f, g, h, i, W.fov or 72, Sky.hour, W.now, Water.time, if cut then 1 else 0, W.fade or 1 }),
		u32s(#adds, #dels, #ups // 2, liveN, #parts, ln),
		join(adds), u32s(table.unpack(dels)), join(ups), join(lives), f32s(ps), f32s(ls),
	}))
	local power = 0
	for _, q in Fire.burning do power += math.min(1, q.part.Size.Magnitude * 0.25) end
	flush()
	table.insert(W.meta, string.format("[%.3f,%.3f,%.3f,%.2f]", power, Water.energy, Player.velocity.Magnitude, W.shared("Island").coast(eye.X, eye.Z)))
end
function W.finish()
	fs.writeFile(OUT .. "/log.json", `\{"frames":{W.frame},"events":[{table.concat(W.events, ",")}],"meta":[{table.concat(W.meta, ",")}]\}`)
end

return W
