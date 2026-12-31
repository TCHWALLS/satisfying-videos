-- lune run tests/physics.luau
local load = require("./loader")
local Config, SandField, Shallow = load("Config"), load("SandField"), load("ShallowWater")
local Waves, Island = load("Waves"), load("Island")
local only = require("@lune/process").args[1] -- water | sand | beach, or everything

local fails = 0
local function check(name, ok, detail)
	print((if ok then "  ok   " else "  FAIL ") .. name .. "  " .. (detail or ""))
	if not ok then fails += 1 end
end
local rf = buffer.readf32

if not only or only == "water" then
	print("water")
	local w = Shallow.new(48)
	local bed = function(x, z) return -3 + 1.5 * math.sin(x * 0.3) * math.cos(z * 0.25) + (if x > 36 then (x - 36) * 0.4 else 0) end
	w:reset(0, 0, bed, function() return -50 end, function() return 0 end)
	local v0 = w:volume()
	for _ = 1, 600 do w:step(1 / 60) end
	local maxu = 0
	for k = 0, 48 * 48 - 1 do maxu = math.max(maxu, math.abs(rf(w.u, k * 4)), math.abs(rf(w.v, k * 4))) end
	check("still water stays still", maxu < 1e-3, `max speed {maxu}`)
	check("still water conserves mass", math.abs(w:volume() / v0 - 1) < 1e-4, `{w:volume() / v0}`)
	w:reset(0, 0, function() return -2 end, function() return -50 end, function(x) return if x < 16 then 1.5 else -1.8 end)
	v0 = w:volume()
	local minh, peak = 1, 0
	for s = 1, 900 do
		w:step(1 / 60)
		if s % 30 == 0 then
			for k = 0, 48 * 48 - 1 do local h = rf(w.h, k * 4) minh = math.min(minh, h) peak = math.max(peak, h) end
		end
	end
	check("dam break conserves mass", math.abs(w:volume() / v0 - 1) < 1e-3, `{w:volume() / v0}`)
	check("dam break never negative / bounded", minh >= 0 and peak < 5, `min {minh} peak {peak}`)
	v0 = w:volume()
	w:splash(20, 20, 1.5, 0.8)
	check("splash conserves mass", math.abs(w:volume() / v0 - 1) < 1e-4)
end

if not only or only == "sand" then
	print("sand")
	local s = SandField.new(64)
	for k = 0, s.n * s.n - 1 do buffer.writef32(s.h, k * 4, 3) buffer.writef32(s.base, k * 4, 3) end
	local v0 = s:volume()
	for _ = 1, 6 do s:displace(0, 0, 2, 1) end
	check("digging conserves sand", math.abs(s:volume() - v0) < 0.5, `{s:volume() - v0}`)
	local before = s:height(0, 0)
	local passes = 0
	while #s.active > 0 and passes < 3000 do s:relax() passes += 1 end
	local steep = 0
	for x = -8, 8, 0.5 do for z = -8, 8, 0.5 do steep = math.max(steep, math.abs(s:height(x, z) - s:height(x + 0.5, z)) / 0.5) end end
	check("hole slumps to angle of repose", steep < 0.8, `slope {steep} ({math.deg(math.atan(steep))} deg) after {passes} passes, floor {before} -> {s:height(0, 0)}`)
	check("slumping conserves sand", math.abs(s:volume() - v0) < 0.5, `{s:volume() - v0}`)
end

if not only or only == "beach" then
	print("beach")
	local field = SandField.new()
	local t0 = os.clock()
	field:generate()
	print(`  (island generated in {os.clock() - t0}s, {field.n}^2 samples)`)
	local land, hi, lo = 0, -99, 99
	for x = -319, 319, 4 do for z = -319, 319, 4 do local y = field:height(x, z) if y > 0 then land += 16 end hi = math.max(hi, y) lo = math.min(lo, y) end end
	print(`  land {land} studs^2, peak {hi}, deepest {lo}`)
	-- stand on the shoreline along +x
	local x = 0
	while Island.height(x, 60) > 0 do x += 0.5 end
	print(`  shoreline at x={x}`)
	local n = Config.WaterCells
	local w = Shallow.new(n)
	local t = 0
	local bedAt = function(a, b) return field:height(a, b) end
	local surf = function(a, b, c) return Waves.height(a, b, t, c) end
	w:reset(math.floor(x) - n // 2, 60 - n // 2, bedAt, Island.coast, surf)
	local vol0 = field:volume()
	local top, bottom, foamMax, spd = -99, 99, 0, 0
	local mid = n // 2
	local series = {}
	local c0 = os.clock()
	local moved = 0
	for s = 1, 60 * 60 do
		t += 1 / 60
		w:step(1 / 60, surf)
		w:erode(4 / 60, s % 4, 4, function(a, b, d) moved += math.abs(d) field:addCell(a, b, d) end, function(a, b) return field:rest(a, b) end)
		if s > 600 and s % 15 == 0 then
			local edge = -99
			for i = 0, n - 1 do local o = (mid * n + i) * 4 local h = rf(w.h, o) if h > 0.02 then edge = math.max(edge, rf(w.bed, o) + h) end
				foamMax = math.max(foamMax, rf(w.foam, o)) spd = math.max(spd, math.abs(rf(w.u, o))) end
			top = math.max(top, edge) bottom = math.min(bottom, edge)
			table.insert(series, string.format("%.2f", edge))
		end
	end
	print(`  60s of surf in {os.clock() - c0}s wall = {(os.clock() - c0) / 3600 * 1000} ms/step`)
	check("surf runs up and drains back", top - bottom > 0.35, `run-up from {bottom} to {top} studs, peak speed {spd}, foam {foamMax}`)
	check("surf bounded", top < 5 and spd < 20)
	local sus = 0 for k = 0, n * n - 1 do sus += rf(w.sed, k * 4) end
	check("erosion conserves sand", math.abs(field:volume() - vol0 + sus) < math.max(5, moved * 0.02), `delta {field:volume() - vol0} suspended {sus} moved {moved}`)
	print("  edge heights: " .. table.concat(series, " ", 1, 60))
end
if only == "erosion" then -- slow: five minutes of surf on one stretch of beach
	print("erosion, 5 minutes")
	local field = SandField.new()
	field:generate()
	local x = 0
	while Island.height(x, 60) > 0 do x += 0.5 end
	local n = Config.WaterCells
	local w, t = Shallow.new(n), 0
	local ox, oz = math.floor(x) - n // 2, 60 - n // 2
	local surf = function(a, b, c) return Waves.height(a, b, t, c) end
	w:reset(ox, oz, function(a, b) return field:height(a, b) end, Island.coast, surf)
	local before, last = {}, 0
	for j = 0, n - 1 do for i = 0, n - 1 do before[j * n + i] = field:height(ox + i, oz + j) end end
	for minute = 1, 5 do
		for s = 1, 3600 do
			t += 1 / 60
			w:step(1 / 60, surf)
			w:erode(4 / 60, s % 4, 4, function(a, b, d) field:addCell(a, b, d) end, function(a, b) return field:rest(a, b) end)
		end
		local cut, fill, rough, spd = 0, 0, 0, 0
		for j = 1, n - 2 do for i = 1, n - 2 do
			local h = field:height(ox + i, oz + j)
			local d = h - before[j * n + i]
			cut, fill = math.min(cut, d), math.max(fill, d)
			-- checkerboard noise is how an unstable erosion model shows itself
			local l, r = field:height(ox + i - 1, oz + j) - before[j * n + i - 1], field:height(ox + i + 1, oz + j) - before[j * n + i + 1]
			rough = math.max(rough, math.abs(d - (l + r) / 2))
			spd = math.max(spd, math.abs(rf(w.u, (j * n + i) * 4)))
		end end
		print(string.format("  min %d  deepest cut %.2f  highest fill %.2f  roughness %.2f  speed %.1f", minute, cut, fill, rough, spd))
		if minute == 5 then
			check("cuts level off", cut > -0.45 and last - cut < 0.05, `last minute deepened {last - cut}`)
			check("no spikes or runaway", fill < 1 and rough < 0.3 and spd < 20)
		end
		last = cut
	end
end
print(if fails == 0 then "ALL PASS" else `{fails} FAILED`)
if fails > 0 then error("tests failed") end
