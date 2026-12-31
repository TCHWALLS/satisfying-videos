--!strict
--!native
--!optimize 2
-- Splits a closed mesh along a plane. Both halves get the same rough break surface, so shards
-- really do fit back together.
local MeshData = require(script.Parent.MeshData)
local Noise = require(script.Parent.Noise)

local Fracture = {}
type Mesh = MeshData.MeshData

function Fracture.split(mesh: Mesh, point: Vector3, normal: Vector3, rough: number, tile: number, fresh: Color3, seed: number): (Mesh?, Mesh?)
	normal = normal.Unit
	local front, back = MeshData.new(), MeshData.new()
	local dist = table.create(#mesh.p)
	for i, p in mesh.p do
		local d = (p - point):Dot(normal)
		if math.abs(d) < 1e-5 then
			d = 1e-5
		end
		dist[i] = d
	end
	local mapF, mapB = {}, {}
	local function copy(m: Mesh, map: any, v: number): number
		local id = map[v]
		if not id then
			id = m:vert(mesh.p[v], mesh.n[v], mesh.uv[v], mesh.c[v], mesh.a[v])
			map[v] = id
		end
		return id
	end
	local rim: { Vector3 } = {}
	local cutF, cutB = {}, {}
	local function cut(a: number, b: number): (number, number)
		local key = if a < b then a * 1e6 + b else b * 1e6 + a
		if cutF[key] then
			return cutF[key], cutB[key]
		end
		local t = dist[a] / (dist[a] - dist[b])
		local p = mesh.p[a]:Lerp(mesh.p[b], t)
		local n = mesh.n[a]:Lerp(mesh.n[b], t)
		local uv = mesh.uv[a]:Lerp(mesh.uv[b], t)
		local c = mesh.c[a]:Lerp(mesh.c[b], t)
		rim[#rim + 1] = p
		cutF[key] = front:vert(p, n, uv, c)
		cutB[key] = back:vert(p, n, uv, c)
		return cutF[key], cutB[key]
	end
	for _, t in mesh.t do
		local a, b, c = t[1], t[2], t[3]
		local sa, sb, sc = dist[a] > 0, dist[b] > 0, dist[c] > 0
		if sa == sb and sb == sc then
			local m, map = if sa then front else back, if sa then mapF else mapB
			m:tri(copy(m, map, a), copy(m, map, b), copy(m, map, c))
		else
			-- rotate so `a` is the lone vertex
			if sa == sc then
				a, b, c = b, c, a
			elseif sa == sb then
				a, b, c = c, a, b
			end
			local abF, abB = cut(a, b)
			local acF, acB = cut(a, c)
			local lone, pair = front, back
			local lm, pm = mapF, mapB
			local lab, lac, pab, pac = abF, acF, abB, acB
			if dist[a] < 0 then
				lone, pair, lm, pm = back, front, mapB, mapF
				lab, lac, pab, pac = abB, acB, abF, acF
			end
			lone:tri(copy(lone, lm, a), lab, lac)
			pair:quad(pab, copy(pair, pm, b), copy(pair, pm, c), pac)
		end
	end
	if #rim < 3 or #front.t == 0 or #back.t == 0 then
		return nil, nil
	end

	-- cap: rings shrinking to the rim's centre, displaced into a rough conchoidal face
	local centre = Vector3.zero
	for _, p in rim do
		centre += p
	end
	centre /= #rim
	local ux = (if math.abs(normal.Y) < 0.9 then Vector3.yAxis else Vector3.xAxis):Cross(normal).Unit
	local uy = normal:Cross(ux)
	local pts = {}
	for _, p in rim do
		local d = p - centre
		pts[#pts + 1] = { math.atan2(d:Dot(uy), d:Dot(ux)), p }
	end
	table.sort(pts, function(a, b)
		return a[1] < b[1]
	end)
	-- merge points duplicated along texture seams
	local ring: { Vector3 } = {}
	for _, e in pts do
		local last = ring[#ring]
		if not last or (last - e[2]).Magnitude > 1e-3 then
			ring[#ring + 1] = e[2]
		end
	end
	local n = #ring
	if n < 3 then
		return nil, nil
	end
	local size = 0
	for _, p in ring do
		size = math.max(size, (p - centre).Magnitude)
	end
	local RINGS = 5
	local cap: { { Vector3 } } = {}
	for r = 0, RINGS - 1 do
		local k = 1 - r / RINGS
		cap[r + 1] = {}
		for i, p in ring do
			local q = centre:Lerp(p, k)
			local a, b = (q - centre):Dot(ux) / size, (q - centre):Dot(uy) / size
			local ripple = math.sin(((a + 0.8) ^ 2 + (b + 0.3) ^ 2) * 9 + seed) * 0.25
			local h = (Noise.fbm(a * 2.1 + seed, b * 2.1, seed * 0.37, 3) + ripple) * rough * size * math.min(1, (1 - k) * 2.5)
			cap[r + 1][i] = q + normal * h
		end
	end
	for side = 1, 2 do
		local m = if side == 1 then front else back
		local out = if side == 1 then -normal else normal
		local start = MeshData.new()
		for r = 1, RINGS do
			for i = 1, n do
				local q = cap[r][i]
				local d = q - centre
				start:vert(q, out, Vector2.new(d:Dot(ux), d:Dot(uy)) / tile, fresh)
			end
		end
		local mid = start:vert(centre + normal * (Noise.fbm(seed, 0, seed * 0.37, 3) * rough * size), out, Vector2.zero, fresh)
		for r = 0, RINGS - 1 do
			for i = 1, n do
				local j = i % n + 1
				local a, b = r * n + i, r * n + j
				if r < RINGS - 1 then
					local c, d = a + n, b + n
					if side == 2 then start:quad(a, b, d, c) else start:quad(b, a, c, d) end
				else
					if side == 2 then start:tri(a, b, mid) else start:tri(b, a, mid) end
				end
			end
		end
		start:smooth(0.6)
		m:append(start)
	end
	return front, back
end

return Fracture
