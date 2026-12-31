-- lune run tests/scene.luau <outdir>   A real slice of the generated island + live water, for preview.html?view=beach
local load = require("./loader")
local fs = require("@lune/fs")
local r = require("@lune/roblox")
local V3, V2, C3 = r.Vector3.new, r.Vector2.new, r.Color3
local Config, SandField, Shallow, Waves, Island, Noise = load("Config"), load("SandField"), load("ShallowWater"), load("Waves"), load("Island"), load("Noise")
local out = require("@lune/process").args[1]
local rf = buffer.readf32
local f = SandField.new() f:generate()
local a = math.atan2(0.557, 0.83) + 0.35
local rr = 300 while Island.coast(math.cos(a) * rr, math.sin(a) * rr) < 2 do rr -= 1 end
local cx, cz = math.floor(math.cos(a) * rr), math.floor(math.sin(a) * rr)
local n = Config.WaterCells
local w, t = Shallow.new(n), 0
local surf = function(x, z, c) return Waves.height(x, z, t, c) end
w:reset(cx - n // 2, cz - n // 2, function(x, z) return f:height(x, z) end, Island.coast, surf)
for s = 1, 60 * 24 do t += 1 / 60 w:step(1 / 60, surf) if s % 4 == 0 then w:erode(16 / 60, s // 4 % 4, 4, function(x, z, d) f:addCell(x, z, d) end) end end
local function grid(name, x0, z0, nx, nz, step, fn)
	local nv, nt = nx * nz, (nx - 1) * (nz - 1) * 2
	local b = buffer.create(8 + nv * 48 + nt * 12) buffer.writeu32(b, 0, nv) buffer.writeu32(b, 4, nt)
	local o = 8
	for j = 0, nz - 1 do for i = 0, nx - 1 do
		local x, z = x0 + i * step, z0 + j * step
		for _, v in { fn(x, z, i, j) } do buffer.writef32(b, o, v) o += 4 end
	end end
	for j = 0, nz - 2 do for i = 0, nx - 2 do local q = j * nx + i for _, v in { q, q + nx, q + nx + 1, q, q + nx + 1, q + 1 } do buffer.writeu32(b, o, v) o += 4 end end end
	fs.writeFile(`{out}/{name}.mesh`, b)
end
local function wet(x, z, y)
	if w:contains(x, z) then local d = w:query(x, z) if d > 0.01 then return 1 end end
	return math.clamp((1.15 - y) / 0.55, 0, 1)
end
local function sand(x, z)
	local e = 0.5 local y = f:height(x, z)
	local nx, nz = f:height(x - e, z) - f:height(x + e, z), f:height(x, z - e) - f:height(x, z + e)
	local k = 1 / math.sqrt(nx * nx + 1 + nz * nz)
	local s, q = Island.soil(x, z), wet(x, z, y)
	local c = (V3(0.965, 0.88, 0.735):Lerp(V3(0.47, 0.37, 0.27), s)):Lerp(V3(0.60, 0.525, 0.43), q)
	return x, y, z, nx * k, k, nz * k, x / 16, z / 16, c.X, c.Y, c.Z, 1
end
grid("ground", cx - 90, cz - 90, 361, 361, 0.5, sand)
grid("far", -316, -316, 159, 159, 4, function(x, z) local p = { sand(x, z) } if math.abs(x - cx) < 88 and math.abs(z - cz) < 88 then p[2] -= 3 end return table.unpack(p) end)
local function tint(d) local A, B = math.exp(-d * 0.30), math.exp(-d * 0.075) local c = V3(0.02, 0.15, 0.24):Lerp(V3(0.13, 0.5, 0.52), B):Lerp(V3(0.63, 0.86, 0.8), A) return c, math.clamp(0.16 + 0.8 * (1 - math.exp(-d * 0.33)), 0, 0.97) * math.min(1, d * 9) end
local function top(i, j)
	i, j = math.clamp(i, 0, n - 1), math.clamp(j, 0, n - 1)
	local o = (j * n + i) * 4 local d, b = rf(w.h, o), rf(w.bed, o)
	if d > 0.012 then return b + d end
	local s, c = 0, 0
	for _, q in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do local ii, jj = i + q[1], j + q[2] if ii >= 0 and jj >= 0 and ii < n and jj < n then local p = (jj * n + ii) * 4 if rf(w.h, p) > 0.012 then s += rf(w.h, p) + rf(w.bed, p) c += 1 end end end
	return if c > 0 then math.min(s / c, b - 0.03) else b - 0.3
end
for _, layer in { "water", "foam" } do
	grid("sea_" .. layer, w.x0, w.z0, n, n, 1, function(x, z, i, j)
		local o = (j * n + i) * 4 local nx, nz = top(i - 1, j) - top(i + 1, j), top(i, j - 1) - top(i, j + 1)
		local k = 1 / math.sqrt(nx * nx + 4 + nz * nz) local d = rf(w.h, o)
		if layer == "water" then local c, al = tint(d) return x, top(i, j), z, nx * k, 2 * k, nz * k, x / 16, z / 16, c.X, c.Y, c.Z, al end
		local q = rf(w.foam, o)
		return x, top(i, j) + 0.03, z, nx * k, 2 * k, nz * k, x / 8, z / 8, 1, 1, 1, if d > 0.012 then math.min(1, q * q * 1.5 + q * 0.25) else 0
	end)
end
local S = 15
grid("ocean", cx - 1500, cz - 1500, 201, 201, S, function(x, z) local c = Island.coast(x, z) local col, al = tint(math.max(0.05, -Island.height(x, z)))
	local inside = x > w.x0 - S and x < w.x0 + n + S and z > w.z0 - S and z < w.z0 + n + S
	return x, if inside then -0.6 else 0, z, 0, 1, 0, x / 16, z / 16, col.X, col.Y, col.Z, if inside and c > -20 then 0 else al end)
local list = {}
local k = 0
local function rnd() k += 1 return Noise.hash(k, 3, 91) end
for _, q in { { "palm", 46, 34, 150, 9 }, { "bush", 110, 32, 160, 3 }, { "grass", 260, 26, 90, 1 }, { "rock", 60, -4, 40, 2 } } do
	local c, tries = 0, 0
	while c < q[2] and tries < 9000 do tries += 1 local x, z = rnd() * 560 - 280, rnd() * 560 - 280 local d = Island.coast(x, z)
		if q[1] ~= "palm" and math.abs(x - cx) + math.abs(z - cz) > 170 then continue end
		if d > q[3] and d < q[4] and (q[1] == "rock" or rnd() < 0.25 + Island.soil(x, z)) then c += 1 table.insert(list, `["{q[1]}",{x},{f:height(x, z)},{z},{rnd()},{rnd()}]`) end end
end
fs.writeFile(out .. "/scene.json", `\{"cx":{cx},"cz":{cz},"y":{f:height(cx, cz)},"items":[{table.concat(list, ",")}]\}`)
