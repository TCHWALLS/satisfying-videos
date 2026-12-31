--!strict
--!native
--!optimize 2
-- Plain-table mesh used by every generator. One attribute set per vertex; seams are duplicated vertices.
local MeshData = {}
MeshData.__index = MeshData

export type MeshData = typeof(setmetatable(
	{} :: {
		p: { Vector3 },
		n: { Vector3 },
		uv: { Vector2 },
		c: { Color3 },
		a: { number },
		t: { { number } },
	},
	MeshData
))

local WHITE = Color3.new(1, 1, 1)

function MeshData.new(): MeshData
	return setmetatable({ p = {}, n = {}, uv = {}, c = {}, a = {}, t = {} }, MeshData)
end

function MeshData.vert(self: MeshData, p: Vector3, n: Vector3?, uv: Vector2?, c: Color3?, a: number?): number
	local i = #self.p + 1
	self.p[i] = p
	self.n[i] = n or Vector3.yAxis
	self.uv[i] = uv or Vector2.zero
	self.c[i] = c or WHITE
	self.a[i] = a or 1
	return i
end

-- Counter-clockwise when seen from the front.
function MeshData.tri(self: MeshData, a: number, b: number, c: number)
	self.t[#self.t + 1] = { a, b, c }
end

function MeshData.quad(self: MeshData, a: number, b: number, c: number, d: number)
	self:tri(a, b, c)
	self:tri(a, c, d)
end

function MeshData.append(self: MeshData, o: MeshData, cf: CFrame?, tint: Color3?)
	local base = #self.p
	for i, p in o.p do
		self.p[base + i] = if cf then cf * p else p
		self.n[base + i] = if cf then cf:VectorToWorldSpace(o.n[i]) else o.n[i]
		self.uv[base + i] = o.uv[i]
		local c = o.c[i]
		self.c[base + i] = if tint then Color3.new(c.R * tint.R, c.G * tint.G, c.B * tint.B) else c
		self.a[base + i] = o.a[i]
	end
	for _, t in o.t do
		self.t[#self.t + 1] = { base + t[1], base + t[2], base + t[3] }
	end
end

function MeshData.clone(self: MeshData): MeshData
	local m = MeshData.new()
	m:append(self)
	return m
end

function MeshData.scale(self: MeshData, s: Vector3)
	for i, p in self.p do
		self.p[i] = p * s
		self.n[i] = (self.n[i] / s).Unit
	end
end

-- Smooth normals, welding vertices that share a position. `crease` (cosine) keeps sharp edges:
-- a face only contributes to a vertex if it is within that angle of the vertex's own faces.
function MeshData.smooth(self: MeshData, crease: number?)
	local limit = crease or -2
	local groups: { [string]: { { any } } } = {}
	local fn = table.create(#self.t)
	local own: { Vector3 } = table.create(#self.p, Vector3.zero)
	local keys = table.create(#self.p)
	for i, p in self.p do
		keys[i] = string.format("%d,%d,%d", math.round(p.X * 2000), math.round(p.Y * 2000), math.round(p.Z * 2000))
	end
	for i, t in self.t do
		local a, b, c = self.p[t[1]], self.p[t[2]], self.p[t[3]]
		local n = (b - a):Cross(c - a)
		fn[i] = n
		for _, v in t do
			own[v] += n
			local g = groups[keys[v]]
			if not g then
				g = {}
				groups[keys[v]] = g
			end
			g[#g + 1] = { n, if n.Magnitude > 1e-12 then n.Unit else Vector3.zero }
		end
	end
	for i = 1, #self.p do
		local g = groups[keys[i]]
		if g then
			local o = own[i]
			local ref = if o.Magnitude > 1e-12 then o.Unit else Vector3.yAxis
			local sum = Vector3.zero
			for _, f in g do
				if f[2]:Dot(ref) > limit then
					sum += f[1]
				end
			end
			self.n[i] = if sum.Magnitude > 1e-12 then sum.Unit else ref
		end
	end
end

function MeshData.bounds(self: MeshData): (Vector3, Vector3)
	local lo, hi = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, p in self.p do
		lo = lo:Min(p)
		hi = hi:Max(p)
	end
	return lo, hi
end

-- Move the bounding-box centre to the origin (MeshParts are positioned by it). Returns the offset removed.
function MeshData.recenter(self: MeshData): Vector3
	local lo, hi = self:bounds()
	local mid = (lo + hi) / 2
	for i, p in self.p do
		self.p[i] = p - mid
	end
	return mid
end

-- Signed volume and centroid (closed meshes).
function MeshData.volume(self: MeshData): (number, Vector3)
	local v, c = 0, Vector3.zero
	for _, t in self.t do
		local a, b, d = self.p[t[1]], self.p[t[2]], self.p[t[3]]
		local s = a:Dot(b:Cross(d)) / 6
		v += s
		c += (a + b + d) * (s / 4)
	end
	return v, if math.abs(v) > 1e-9 then c / v else Vector3.zero
end

-- Box-project UVs: every triangle is mapped along its dominant axis. Splits vertices where axes meet.
function MeshData.boxUV(self: MeshData, tile: number)
	local map: { [number]: number } = {}
	local count = #self.p
	local p, uv = self.p, self.uv
	for _, t in self.t do
		local a, b, c = p[t[1]], p[t[2]], p[t[3]]
		local n = (b - a):Cross(c - a)
		local x, y, z = math.abs(n.X), math.abs(n.Y), math.abs(n.Z)
		local axis = if y >= x and y >= z then 1 elseif x >= z then 2 else 3
		local neg = if (axis == 1 and n.Y < 0) or (axis == 2 and n.X < 0) or (axis == 3 and n.Z < 0) then 3 else 0
		for k = 1, 3 do
			local v = t[k]
			local key = v * 6 + axis - 1 + neg
			local id = map[key]
			if not id then
				local q = p[v]
				local u = if axis == 1 then Vector2.new(q.X, if neg == 0 then q.Z else -q.Z)
					elseif axis == 2 then Vector2.new(if neg == 0 then -q.Z else q.Z, -q.Y)
					else Vector2.new(if neg == 0 then q.X else -q.X, -q.Y)
				count += 1
				id = count
				p[id] = q
				self.n[id] = self.n[v]
				uv[id] = u / tile
				self.c[id] = self.c[v]
				self.a[id] = self.a[v]
				map[key] = id
			end
			t[k] = id
		end
	end
	self:compact()
end

-- Drop vertices no triangle uses.
function MeshData.compact(self: MeshData)
	local map, k = {}, 0
	local q = MeshData.new()
	for _, t in self.t do
		for i = 1, 3 do
			local v = t[i]
			local id = map[v]
			if not id then
				k += 1
				id = k
				map[v] = id
				q.p[id], q.n[id], q.uv[id], q.c[id], q.a[id] = self.p[v], self.n[v], self.uv[v], self.c[v], self.a[v]
			end
			t[i] = id
		end
	end
	self.p, self.n, self.uv, self.c, self.a = q.p, q.n, q.uv, q.c, q.a
end

return MeshData
