--!strict
--!native
--!optimize 2
-- Procedural geometry for everything on the island.
local MeshData = require(script.Parent.MeshData)
local Noise = require(script.Parent.Noise)
local Fracture = require(script.Parent.Fracture)

local Shapes = {}
type Mesh = MeshData.MeshData
local TAU = math.pi * 2
local V3, V2 = Vector3.new, Vector2.new
local sin, cos = math.sin, math.cos
local fbm, smooth = Noise.fbm, Noise.smooth

Shapes.FRESH_ROCK = Color3.new(1, 0.97, 0.92)
Shapes.FRESH_WOOD = Color3.fromRGB(255, 226, 172)

local icoCache: { [number]: { any } } = {}
local function icosphere(level: number): ({ Vector3 }, { { number } })
	if icoCache[level] then
		return icoCache[level][1], icoCache[level][2]
	end
	local g = (1 + math.sqrt(5)) / 2
	local p = {}
	for _, v in { V3(-1, g, 0), V3(1, g, 0), V3(-1, -g, 0), V3(1, -g, 0), V3(0, -1, g), V3(0, 1, g), V3(0, -1, -g), V3(0, 1, -g), V3(g, 0, -1), V3(g, 0, 1), V3(-g, 0, -1), V3(-g, 0, 1) } do
		p[#p + 1] = v.Unit
	end
	local t = { { 1, 12, 6 }, { 1, 6, 2 }, { 1, 2, 8 }, { 1, 8, 11 }, { 1, 11, 12 }, { 2, 6, 10 }, { 6, 12, 5 }, { 12, 11, 3 }, { 11, 8, 7 }, { 8, 2, 9 }, { 4, 10, 5 }, { 4, 5, 3 }, { 4, 3, 7 }, { 4, 7, 9 }, { 4, 9, 10 }, { 5, 10, 6 }, { 3, 5, 12 }, { 7, 3, 11 }, { 9, 7, 8 }, { 10, 9, 2 } }
	for _ = 1, level do
		local mid, nt = {}, {}
		local function half(a: number, b: number): number
			local k = if a < b then a * 100000 + b else b * 100000 + a
			if not mid[k] then
				p[#p + 1] = (p[a] + p[b]).Unit
				mid[k] = #p
			end
			return mid[k]
		end
		for _, f in t do
			local a, b, c = half(f[1], f[2]), half(f[2], f[3]), half(f[3], f[1])
			table.insert(nt, { f[1], a, c })
			table.insert(nt, { f[2], b, a })
			table.insert(nt, { f[3], c, b })
			table.insert(nt, { a, b, c })
		end
		t = nt
	end
	icoCache[level] = { p, t }
	return p, t
end

-- Water-worn stone: a lumpy ellipsoid with worn-flat facets, pits and patchy colour. Mean radius ~1.
function Shapes.rock(seed: number, level: number, stretch: Vector3, facets: number): Mesh
	local function rand(i: number): number
		return Noise.hash(i, seed, 77)
	end
	local planes = {}
	for i = 1, facets do
		local z = rand(i * 3) * 2 - 1
		local a = rand(i * 3 + 1) * TAU
		local r = math.sqrt(1 - z * z)
		planes[i] = { V3(r * cos(a), z, r * sin(a)), 0.7 + rand(i * 3 + 2) * 0.25 }
	end
	local ps, ts = icosphere(level)
	local m = MeshData.new()
	for _, d in ps do
		local r = 1 + 0.2 * fbm(d.X * 0.9 + seed, d.Y * 0.9, d.Z * 0.9, 2)
		local p = d * r
		for _, pl in planes do
			local over = p:Dot(pl[1]) - pl[2]
			if over > -0.05 then
				-- soft clamp gives rounded, worn edges rather than razor facets
				p -= pl[1] * (if over > 0.05 then over * 0.93 else (over + 0.05) ^ 2 * 4.6)
			end
		end
		local pit = fbm(d.X * 4 + seed, d.Y * 4, d.Z * 4, 3)
		p += d * (0.035 * pit + 0.02 * fbm(d.X * 13, d.Y * 13 + seed, d.Z * 13, 2) - 0.05 * smooth(0.25, 0.5, -pit))
		local patch = smooth(-0.15, 0.25, fbm(d.X * 1.7, d.Y * 1.7 + seed * 1.3, d.Z * 1.7, 3))
		local k = 0.78 + 0.22 * patch + 0.25 * pit
		m:vert(p * stretch, d, nil, Color3.new(k * (0.93 + 0.07 * patch), k * 0.94, k * (0.96 - 0.05 * patch)))
	end
	for _, t in ts do
		m:tri(t[1], t[2], t[3])
	end
	m:boxUV(1.7)
	m:smooth()
	m:recenter()
	return m
end

-- One joint of palm trunk. Unit height, radius 0.5 (scaled by the part). Ring scars bulge like the real thing.
function Shapes.trunk(seed: number, radial: number, rows: number, rings: number): Mesh
	local m = MeshData.new()
	local bark, scar = Color3.fromRGB(196, 176, 146), Color3.fromRGB(118, 100, 80)
	for j = 0, rows do
		local v = j / rows
		for i = 0, radial do
			local a = i / radial * TAU
			local cx, cz = cos(a), sin(a)
			-- each ring is slightly tilted and wavy
			local rv = v * rings + 0.1 * sin(a + seed) + 0.07 * math.noise(cx * 2 + seed, cz * 2, 1.5)
			local f = rv - math.floor(rv)
			local edge = smooth(0.74, 0.97, f) - smooth(0.97, 1, f)
			local r = 0.5 * (0.93 + 0.085 * edge - 0.03 * smooth(0, 0.12, f) * (1 - f) + 0.03 * fbm(cx * 2.4, v * 3 + seed, cz * 2.4, 3))
			local tone = 1 + 0.35 * fbm(cx * 3 + seed, v * 7, cz * 3, 3)
			local c = bark:Lerp(scar, math.clamp(smooth(0.86, 0.99, f) + (1 - smooth(0, 0.07, f)) * 0.7, 0, 1))
			m:vert(V3(cx * r, v - 0.5, cz * r), V3(cx, 0, cz), V2(i / radial * 2, v * 1.6), Color3.new(math.min(1, c.R * tone), math.min(1, c.G * tone), math.min(1, c.B * tone)))
		end
	end
	local w = radial + 1
	for j = 0, rows - 1 do
		for i = 1, radial do
			local a = j * w + i
			m:quad(a, a + w, a + w + 1, a + 1)
		end
	end
	Shapes.endCaps(m, 0, rows * w, radial, false)
	m:smooth(0.2)
	-- weld shading across the wrap seam is handled by smooth()'s position key
	return m
end

-- Rough fibrous wood faces closing the top and bottom rings
function Shapes.endCaps(m: Mesh, bottom: number, top: number, count: number, open: boolean)
	for side = 0, 1 do
		local start = if side == 0 then bottom else top
		local up = if side == 0 then -1 else 1
		local ringIds = {}
		local mid = Vector3.zero
		local last = if open then count + 1 else count
		for i = 1, last do
			mid += m.p[start + i]
		end
		mid /= last
		local rings = 3
		for r = 0, rings - 1 do
			ringIds[r] = {}
			for i = 1, count + 1 do
				local p = m.p[start + i]:Lerp(mid, r / rings)
				local jag = if r > 0 then 0.012 * math.noise(p.X * 19, p.Z * 19, up * 3.3) else 0
				local k = 0.82 + 0.3 * math.noise(p.X * 23, p.Z * 23, 7.7)
				local F = Shapes.FRESH_WOOD
				ringIds[r][i] = m:vert(p + V3(0, jag, 0), V3(0, up, 0), V2(p.X, p.Z), Color3.new(math.min(1, F.R * k), F.G * k, F.B * k * 0.9))
			end
		end
		local c = m:vert(mid, V3(0, up, 0), V2(0, 0), Shapes.FRESH_WOOD)
		for r = 0, rings - 1 do
			for i = 1, count do
				local a, b = ringIds[r][i], ringIds[r][i + 1]
				if r < rings - 1 then
					local d, e = ringIds[r + 1][i], ringIds[r + 1][i + 1]
					if side == 1 then m:quad(b, a, d, e) else m:quad(a, b, e, d) end
				elseif side == 1 then
					m:tri(b, a, c)
				else
					m:tri(a, b, c)
				end
			end
		end
	end
end

-- Half of a split log: bark on the round side, torn pale fibres on the flat. Unit height, radius 0.5.
function Shapes.halfLog(seed: number): Mesh
	local m = MeshData.new()
	local radial, rows = 14, 16
	local bark, scar = Color3.fromRGB(196, 176, 146), Color3.fromRGB(118, 100, 80)
	local w = radial + 1
	local function torn(x: number, v: number): number
		return 0.045 * fbm(x * 9 + seed, v * 1.6, seed * 1.7, 3) + 0.02 * math.noise(x * 31, v * 2.5, seed)
	end
	for j = 0, rows do
		local v = j / rows
		for i = 0, radial do
			local a = i / radial * math.pi
			local f = (v * 3) % 1
			local r = 0.5 * (0.93 + 0.085 * smooth(0.74, 0.97, f) + 0.03 * fbm(cos(a) * 2.4, v * 3 + seed, sin(a) * 2.4, 3))
			local x, z = cos(a) * r, sin(a) * r
			if i == 0 or i == radial then
				z = torn(x, v)
			end
			m:vert(V3(x, v - 0.5, z), V3(cos(a), 0, sin(a)), V2(i / radial, v * 1.6), bark:Lerp(scar, smooth(0.86, 0.99, f)))
		end
	end
	for j = 0, rows - 1 do
		for i = 1, radial do
			local a = j * w + i
			m:quad(a, a + w, a + w + 1, a + 1)
		end
	end
	local flat, cols = #m.p, 12
	for j = 0, rows do
		local v = j / rows
		local left, right = m.p[j * w + radial + 1], m.p[j * w + 1]
		for i = 0, cols do
			local p = left:Lerp(right, i / cols)
			if i > 0 and i < cols then
				p = V3(p.X, p.Y, torn(p.X, v))
			end
			local k = 0.86 + 0.32 * math.noise(p.X * 27, v * 2, seed + 3.3)
			local F = Shapes.FRESH_WOOD
			m:vert(p, V3(0, 0, -1), V2(p.X * 1.5, v * 1.6), Color3.new(math.min(1, F.R * k), math.min(1, F.G * k), F.B * k * 0.94))
		end
	end
	for j = 0, rows - 1 do
		for i = 1, cols do
			local a = flat + j * (cols + 1) + i
			m:quad(a, a + cols + 1, a + cols + 2, a + 1)
		end
	end
	for side = 0, 1 do
		local row = if side == 0 then 0 else rows
		local up = if side == 0 then -1 else 1
		local arc = {}
		for i = 1, w do
			arc[i] = m:vert(m.p[row * w + i], V3(0, up, 0), V2(m.p[row * w + i].X, m.p[row * w + i].Z), Shapes.FRESH_WOOD)
		end
		local c = m:vert((m.p[row * w + 1] + m.p[row * w + w]) / 2, V3(0, up, 0), V2(0, 0), Shapes.FRESH_WOOD)
		for i = 1, radial do
			if side == 1 then m:tri(arc[i + 1], arc[i], c) else m:tri(arc[i], arc[i + 1], c) end
		end
	end
	m:smooth(0.3)
	m:recenter()
	return m
end

-- Cut a V notch into a trunk mesh that is already in studs. Everything past the wedge is pushed back
-- to it, with splintered pale wood. dir points from the axis to the axe side.
function Shapes.notch(m: Mesh, y: number, dir: Vector3, radius: number, depth: number, seed: number)
	local open = 0.95 -- wedge slope
	for i, p in m.p do
		local limit = radius - depth + math.abs(p.Y - y) * open
		local d = p:Dot(dir)
		if d > limit then
			local splinter = radius * (0.09 * math.noise(p.X * 9 + seed, p.Y * 2.2, p.Z * 9) + 0.05 * math.noise(p.X * 27, p.Y * 5, p.Z * 27 + seed))
			m.p[i] = p - dir * (d - limit + splinter)
			local k = 0.84 + 0.4 * math.noise(p.X * 14, p.Y * 3, p.Z * 14 + seed)
			local F = Shapes.FRESH_WOOD
			m.c[i] = Color3.new(math.min(1, F.R * k), math.min(1, F.G * k), math.clamp(F.B * k * 0.92, 0, 1))
		end
	end
	m:smooth(0.35)
end

-- Palm frond: arching midrib with ~45 real leaflets a side. Base at origin, grows along -Z.
function Shapes.frond(seed: number, length: number, droop: number, dry: boolean): Mesh
	local m = MeshData.new()
	local STEPS = 14
	local green, tip = Color3.fromRGB(104, 138, 58), Color3.fromRGB(176, 176, 84)
	local rib = Color3.fromRGB(168, 160, 92)
	if dry then
		green, tip, rib = Color3.fromRGB(176, 138, 88), Color3.fromRGB(206, 170, 116), Color3.fromRGB(150, 116, 74)
	end
	local function spine(s: number): (Vector3, Vector3, Vector3)
		local function at(q: number): Vector3
			return V3(0.35 * sin(seed) * q * q, 1.1 * q - droop * q * q * (1 + 0.25 * q), -length * q * (1 - 0.13 * q * q))
		end
		local p = at(s)
		local f = (at(s + 0.01) - p).Unit
		local right = f:Cross(Vector3.yAxis).Unit
		return p, f, right
	end
	-- rib: tapered triangular tube
	for i = 0, STEPS do
		local s = i / STEPS
		local p, f, right = spine(s)
		local up = right:Cross(f)
		local w = 0.13 * (1 - s) ^ 0.8 + 0.012
		m:vert(p + right * w, (right + up).Unit, V2(0.5, s), rib)
		m:vert(p + up * w * 0.6, up, V2(0.5, s), rib)
		m:vert(p - right * w, (up - right).Unit, V2(0.5, s), rib)
		m:vert(p - up * w * 0.8, -up, V2(0.5, s), rib)
	end
	for i = 0, STEPS - 1 do
		for k = 1, 4 do
			local a, b = i * 4 + k, i * 4 + k % 4 + 1
			m:quad(b, b + 4, a + 4, a)
		end
	end
	local COUNT = 44
	for i = 1, COUNT do
		local s = 0.13 + 0.86 * (i / COUNT) ^ 0.92
		for side = -1, 1, 2 do
			local h = Noise.hash(i, side + 5, seed)
			if not (dry and h > 0.72) then
				local p, f, right = spine(math.min(1, s + 0.012 * side * h))
				local up = right:Cross(f)
				local len = length * 0.29 * (sin(math.pi * math.min(1, 0.16 + s * 0.8)) ^ 0.7) * (0.86 + 0.25 * h)
				local lean = 0.35 + 0.75 * s
				local dirOut = (right * side + f * lean + up * (0.28 - 0.3 * s + 0.16 * (h - 0.5))).Unit
				local w = 0.115 * (1 - 0.45 * s) * (0.85 + 0.3 * h)
				local wide = (f - dirOut * f:Dot(dirOut)).Unit
				local sag = (if dry then 0.62 else 0.34) + 0.25 * h
				local shade = 0.8 + 0.35 * Noise.hash(i, side + 9, seed + 3)
				local base = #m.p
				local SEG = 3
				for q = 0, SEG do
					local u = q / SEG
					local c = p + dirOut * len * u - V3(0, sag * len * u * u, 0)
					local ww = w * (if q == 0 then 0.55 elseif q == SEG then 0.05 else 1 - 0.45 * (u - 0.33))
					local col = green:Lerp(tip, u * u * 0.8)
					col = Color3.new(math.min(1, col.R * shade), math.min(1, col.G * shade), math.min(1, col.B * shade))
					local nn = (dirOut:Cross(wide) * side)
					nn = if nn.Y < 0 then -nn else nn
					-- slight V fold so each leaflet catches light on one face
					m:vert(c - wide * ww, (nn + wide * 0.35).Unit, V2(0, u), col)
					m:vert(c + wide * ww, (nn - wide * 0.35).Unit, V2(1, u), col)
				end
				for q = 0, SEG - 1 do
					local a = base + q * 2 + 1
					if side == 1 then m:quad(a, a + 1, a + 3, a + 2) else m:quad(a + 1, a, a + 2, a + 3) end
				end
			end
		end
	end
	return m
end

-- Broad-leaved beach shrub (sea grape / naupaka): rosettes of cupped leaves on woody stems.
function Shapes.bush(seed: number): Mesh
	local m = MeshData.new()
	local n = 0
	local function rnd(): number
		n += 1
		return Noise.hash(n, seed, 31)
	end
	local stem = Color3.fromRGB(112, 92, 70)
	for _ = 1, 13 do
		local a, tilt, len = rnd() * TAU, 0.25 + rnd() * 0.75, 1.3 + rnd() * 1.5
		local dir = V3(cos(a) * sin(tilt), cos(tilt), sin(a) * sin(tilt))
		local side = dir:Cross(V3(sin(a), 0.1, -cos(a))).Unit
		local base = V3(cos(a), 0, sin(a)) * 0.2 * rnd() - V3(0, 0.2, 0)
		local tipP = base + dir * len + V3(0, 0.25 * len, 0)
		local b = #m.p
		local up2 = dir:Cross(side)
		for q = 0, 1 do
			local p, w = if q == 0 then base else tipP, 0.045 - 0.025 * q
			for k = 0, 2 do
				local ang = k / 3 * TAU
				local o = side * cos(ang) + up2 * sin(ang)
				m:vert(p + o * w, o, V2(k / 3, q), stem)
			end
		end
		for k = 1, 3 do
			local k2 = k % 3 + 1
			m:quad(b + k, b + k2, b + 3 + k2, b + 3 + k)
		end
		for whorl = 0, 3 do
			local centre = tipP:Lerp(base, whorl * 0.17)
			for q = 1, 5 do
				local la = q / 5 * TAU + whorl * 0.7 + rnd() * 0.5
				local flat = side * cos(la) + up2 * sin(la)
				local out = (flat + dir * (0.75 - whorl * 0.25) + V3(0, 0.12, 0)).Unit
				local l, w = 0.42 + 0.2 * rnd(), 0.15 + 0.06 * rnd()
				local across = out:Cross(dir)
				across = if across.Magnitude > 0.05 then across.Unit else side
				local nn = across:Cross(out).Unit
				if nn.Y < 0 then nn, across = -nn, -across end
				local g = 0.72 + 0.4 * rnd()
				local col = Color3.new(math.min(1, 0.36 * g + 0.08 * rnd()), math.min(1, 0.54 * g), 0.2 * g)
				local c0 = #m.p
				for r = 0, 4 do
					local u = r / 4
					local ww = w * ({ 0.12, 0.8, 1, 0.85, 0.1 })[r + 1]
					local c = centre + out * l * u - nn * (0.35 * l * u * u)
					m:vert(c - across * ww + nn * ww * 0.3, (nn + across * 0.4).Unit, V2(0, u), col)
					m:vert(c, nn, V2(0.5, u), col)
					m:vert(c + across * ww + nn * ww * 0.3, (nn - across * 0.4).Unit, V2(1, u), col)
				end
				for r = 0, 3 do
					local x = c0 + r * 3 + 1
					m:quad(x, x + 1, x + 4, x + 3)
					m:quad(x + 1, x + 2, x + 5, x + 4)
				end
			end
		end
	end
	return m
end

function Shapes.grass(seed: number): Mesh
	local m = MeshData.new()
	for i = 1, 34 do
		local a, r = Noise.hash(i, 1, seed) * TAU, Noise.hash(i, 2, seed) ^ 0.6 * 0.42
		local len = 0.7 + 1.0 * Noise.hash(i, 3, seed)
		local lean = 0.25 + 0.75 * Noise.hash(i, 4, seed)
		local root = V3(cos(a) * r, -0.12, sin(a) * r)
		local out = V3(cos(a + 0.6), 0, sin(a + 0.6))
		local side = V3(-out.Z, 0, out.X)
		local dead = Noise.hash(i, 5, seed)
		local col = Color3.fromRGB(122, 142, 66):Lerp(Color3.fromRGB(204, 180, 116), if dead > 0.6 then 0.9 else dead * 0.5)
		local b = #m.p
		for q = 0, 4 do
			local u = q / 4
			local p = root + V3(0, len * (u - 0.3 * lean * u * u), 0) + out * (lean * len * 0.8 * u * u)
			local w = 0.028 * (1 - u * 0.9)
			local nn = (out * -0.4 + V3(0, 1, 0)).Unit
			local k = 0.62 + 0.38 * u
			local cc = Color3.new(col.R * k, col.G * k, col.B * k)
			m:vert(p - side * w, nn, V2(0, u), cc)
			m:vert(p + side * w, nn, V2(1, u), cc)
		end
		for q = 0, 3 do
			local x = b + q * 2 + 1
			m:quad(x + 1, x, x + 2, x + 3)
		end
	end
	return m
end

-- Driftwood: a bent, tapered, knotty stick. Length 1 along Y, radius ~0.5 (part-scaled).
function Shapes.stick(seed: number): Mesh
	local m = MeshData.new()
	local radial, rows = 9, 16
	local pale, dark = Color3.fromRGB(205, 192, 172), Color3.fromRGB(128, 112, 94)
	for j = 0, rows do
		local v = j / rows
		local bx, bz = 0.7 * math.noise(v * 1.7, seed, 0.5), 0.7 * math.noise(v * 1.7, seed, 9.5)
		for i = 0, radial do
			local a = i / radial * TAU
			local knot = smooth(0.35, 0.6, fbm(cos(a) + seed, v * 6, sin(a), 2))
			local r = (0.34 - 0.12 * v) * (1 + 0.25 * knot + 0.16 * fbm(cos(a) * 2, v * 9 + seed, sin(a) * 2, 2))
			m:vert(V3(cos(a) * r + bx, v - 0.5, sin(a) * r + bz), V3(cos(a), 0, sin(a)), V2(i / radial, v * 3), pale:Lerp(dark, math.clamp(0.5 + fbm(cos(a) * 2, v * 4 + seed, sin(a) * 2, 3), 0, 1)))
		end
	end
	local w = radial + 1
	for j = 0, rows - 1 do
		for i = 1, radial do
			local a = j * w + i
			m:quad(a, a + w, a + w + 1, a + 1)
		end
	end
	Shapes.endCaps(m, 0, rows * w, radial, false)
	m:smooth(0.2)
	m:recenter()
	return m
end

-- Coconut in its husk: rounded three-sided ovoid with a stem scar.
function Shapes.coconut(seed: number, open: boolean): Mesh
	local ps, ts = icosphere(3)
	local m = MeshData.new()
	local a1, a2 = Color3.fromRGB(150, 112, 70), Color3.fromRGB(96, 70, 46)
	for _, d in ps do
		local a = math.atan2(d.Z, d.X)
		local r = 1 + 0.06 * cos(a * 3) * (1 - d.Y * d.Y) + 0.02 * fbm(d.X * 4 + seed, d.Y * 1.5, d.Z * 4, 3)
		local p = V3(d.X * 0.8, d.Y * (if d.Y > 0 then 1.12 else 1), d.Z * 0.8) * r
		m:vert(p, d, nil, a1:Lerp(a2, math.clamp(0.5 + fbm(a * 2, d.Y * 0.7, seed, 3), 0, 1)))
	end
	for _, t in ts do
		m:tri(t[1], t[2], t[3])
	end
	m:boxUV(1.5)
	m:smooth()
	if open then
		-- crack it with the same fracture code, then sink the cut face into a bowl of white flesh
		local _, half = Fracture.split(m, V3(0, 0.06, 0), Vector3.yAxis, 0.05, 1.5, Color3.new(1, 0, 1), seed)
		m = half or m
		local widest = 0
		for i, c in m.c do
			if c.G == 0 then
				widest = math.max(widest, V2(m.p[i].X, m.p[i].Z).Magnitude)
			end
		end
		for i, c in m.c do
			if c.G == 0 then
				local p = m.p[i]
				local q = V2(p.X, p.Z).Magnitude / widest
				local bowl = smooth(0.9, 0.74, q)
				m.p[i] = V3(p.X, p.Y - bowl * 0.66 * math.sqrt(math.max(0, 1 - q * q)), p.Z)
				m.c[i] = Color3.fromRGB(116, 84, 56):Lerp(Color3.fromRGB(253, 251, 243), bowl)
			end
		end
		m:smooth(0.3)
	end
	m:recenter()
	return m
end

return Shapes
