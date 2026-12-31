--!strict
--!native
--!optimize 2
-- The sea. A live shallow-water sim around the player, stitched into an analytic ocean that runs
-- to the horizon. Drives erosion and wet sand; answers "how deep / how fast is the water here?".
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Castaway")
local Config = require(Shared.Config)
local ShallowWater = require(Shared.ShallowWater)
local Waves = require(Shared.Waves)
local Island = require(Shared.Island)
local MeshData = require(Shared.MeshData)
local Factory = require(script.Parent.Factory)
local Ground = require(script.Parent.Ground)

local Water = {}
local rf, wf = buffer.readf32, buffer.writef32
local floor, clamp, min, max, sqrt, exp = math.floor, math.clamp, math.min, math.max, math.sqrt, math.exp
local V3 = Vector3.new

local n = Config.WaterCells
local SNAP = Config.TileSize
local half = n / 2
local TALL = 40
local sim = ShallowWater.new(n)
Water.sim = sim
Water.time = 0
Water.energy = 0

local field = Ground.field
local surface: Factory.Live, foamLayer: Factory.Live, ocean: Factory.Live
local folder: Folder

local function bedAt(x: number, z: number): number
	if math.abs(x) < field.half and math.abs(z) < field.half then
		return field:height(x, z)
	end
	return Island.height(x, z)
end
local function analytic(x: number, z: number, coast: number): number
	return Waves.height(x, z, Water.time, coast)
end

-- mesh layouts ----------------------------------------------------------------
local LOOPS = 21
local LIVE_LOOPS = 14
local SIDE = n - 1
local RIM = SIDE * 4
local loopOut = {}
do
	local d, step = 0, 1.3
	for k = 0, LOOPS - 1 do
		loopOut[k] = d
		d += step
		step *= 1.42
	end
	local s = (Config.OceanRadius - half) / loopOut[LOOPS - 1]
	for k = 4, LOOPS - 1 do -- keep the first loops tight, stretch the rest to the horizon
		loopOut[k] *= 1 + (s - 1) * ((k - 3) / (LOOPS - 4)) ^ 2
	end
end
-- rim index 0..RIM-1 -> sim cell
local function rimCell(k: number): (number, number)
	if k < SIDE then
		return k, 0
	elseif k < 2 * SIDE then
		return SIDE, k - SIDE
	elseif k < 3 * SIDE then
		return SIDE - (k - 2 * SIDE), SIDE
	end
	return 0, SIDE - (k - 3 * SIDE)
end

local function patchMesh(uvTile: number): MeshData.MeshData
	local m = MeshData.new()
	for j = 0, SIDE do
		for i = 0, SIDE do
			m:vert(V3(i - half, 0, j - half), Vector3.yAxis, Vector2.new(i / uvTile, j / uvTile))
		end
	end
	for j = 0, SIDE - 1 do
		for i = 1, SIDE do
			local o = j * n + i
			m:quad(o, o + n, o + n + 1, o + 1)
		end
	end
	Factory.pinBounds(m, V3(half, TALL, half))
	return m
end

local oceanXZ = {} -- local x,z per ocean vertex
local oceanCoast = buffer.create(LOOPS * RIM * 4)
local oceanBed = buffer.create(LOOPS * RIM * 4)

local function oceanMesh(): MeshData.MeshData
	local m = MeshData.new()
	for l = 0, LOOPS - 1 do
		local s = 1 + loopOut[l] / (SIDE / 2)
		for k = 0, RIM - 1 do
			local i, j = rimCell(k)
			local x, z = (i - SIDE / 2) * s + SIDE / 2 - half, (j - SIDE / 2) * s + SIDE / 2 - half
			local id = m:vert(V3(x, 0, z), Vector3.yAxis, Vector2.new((x + half) / Config.TileSize, (z + half) / Config.TileSize))
			oceanXZ[id] = { x, z }
		end
	end
	for l = 0, LOOPS - 2 do
		for k = 0, RIM - 1 do
			local a, b = l * RIM + k + 1, l * RIM + (k + 1) % RIM + 1
			m:quad(a, b, b + RIM, a + RIM)
		end
	end
	Factory.pinBounds(m, V3(Config.OceanRadius + 20, TALL, Config.OceanRadius + 20))
	return m
end

-- look ----------------------------------------------------------------------------
local SHALLOW, MID, DEEP, SILT = V3(0.63, 0.86, 0.8), V3(0.13, 0.5, 0.52), V3(0.02, 0.15, 0.24), V3(0.66, 0.55, 0.4)
local function tint(depth: number, silt: number): (Color3, number)
	-- Beer-Lambert: red dies first, then green
	local a = exp(-depth * 0.30)
	local b = exp(-depth * 0.075)
	local c = DEEP:Lerp(MID, b):Lerp(SHALLOW, a)
	if silt > 0.001 then
		c = c:Lerp(SILT, min(0.7, silt * 14))
	end
	return Color3.new(c.X, c.Y, c.Z), clamp(0.16 + 0.8 * (1 - exp(-depth * 0.33)), 0, 0.97) * min(1, depth * 9)
end

-- buffers reused every frame
local P, NM, C, A = table.create(n * n), table.create(n * n), table.create(n * n), table.create(n * n)
local FP, FA, FUV = table.create(n * n), table.create(n * n), table.create(n * n)
local dispX, dispZ = buffer.create(n * n * 4), buffer.create(n * n * 4)
local top = buffer.create(n * n * 4) -- rendered surface height
local surfaceV, surfaceN, surfaceC, foamV, foamC, foamU, oceanV, oceanN, oceanC

local horizon: { { any } } = {}
local ripple: EditableImage?
local rippleFrames: { buffer }

function Water.build(ripples: { buffer }, progress: () -> ())
	folder = Instance.new("Folder")
	folder.Name = "Water"
	folder.Parent = Workspace
	rippleFrames = ripples
	local size = Config.RippleSize
	ripple = Factory.image(size, ripples[1])
	local flat = buffer.create(16 * 16 * 4)
	buffer.fill(flat, 0, 255)
	local white = Factory.image(16, flat)
	local smooth = buffer.create(16 * 16 * 4)
	for i = 0, 255 do
		buffer.writeu32(smooth, i * 4, 0xFF0F0F0F) -- roughness ~0.06
	end
	local gloss = Factory.image(16, smooth)
	local maps: { [string]: any } = {}
	if white then maps.ColorMap = Content.fromObject(white) end
	if ripple then maps.NormalMap = Content.fromObject(ripple) end
	if gloss then maps.RoughnessMap = Content.fromObject(gloss) end
	Factory.liveMaterial("water", maps, Enum.AlphaMode.Transparency)

	local function layer(mesh: MeshData.MeshData, material: string, name: string): Factory.Live
		local l = assert(Factory.live(mesh, { material = material }), "Out of editable mesh memory for water")
		l.part.Name = name
		l.part.CastShadow = false
		l.part.Transparency = 0.02 -- smooth alpha blending path
		l.part.Parent = folder
		progress()
		return l
	end
	surface = layer(patchMesh(Config.TileSize), "water", "Surface")
	foamLayer = layer(patchMesh(Config.TileSize / 2), "foam", "Foam")
	ocean = layer(oceanMesh(), "water", "Ocean")
	-- beyond the mesh: nothing but horizon and haze
	local R = Config.OceanRadius - 1
	for gx = -2, 2 do
		for gz = -2, 2 do
			if gx ~= 0 or gz ~= 0 then
				local slab = Instance.new("Part")
				slab.Name = "Horizon"
				slab.Anchored = true
				slab.CanCollide, slab.CanTouch, slab.CanQuery, slab.CastShadow = false, false, false, false
				slab.Size = V3(2 * R, 1, 2 * R)
				slab.Material = Enum.Material.SmoothPlastic
				slab.Color = Color3.new(0.035, 0.19, 0.27)
				slab.Reflectance = 0.12
				slab.Parent = folder
				table.insert(horizon, { slab, gx * 2 * R, gz * 2 * R } :: any)
			end
		end
	end
	local function head(t: { number }, count: number): { number }
		return table.move(t, 1, count, 1, table.create(count))
	end
	surfaceV, surfaceN, surfaceC = head(surface.v, n * n), head(surface.n, n * n), head(surface.c, n * n)
	foamV, foamC, foamU = head(foamLayer.v, n * n), head(foamLayer.c, n * n), head(foamLayer.u, n * n)
	oceanV, oceanN, oceanC = head(ocean.v, LIVE_LOOPS * RIM), head(ocean.n, LIVE_LOOPS * RIM), head(ocean.c, LOOPS * RIM)
end

local function placeWindow()
	local origin = CFrame.new(sim.x0 + half, Config.SeaLevel, sim.z0 + half)
	surface.part.CFrame = origin
	foamLayer.part.CFrame = origin + V3(0, 0.025, 0)
	ocean.part.CFrame = origin
	for _, s in horizon do
		s[1].CFrame = origin + V3(s[2], -0.55, s[3])
	end
	local cs, as = table.create(LOOPS * RIM), table.create(LOOPS * RIM)
	for id = 1, LOOPS * RIM do
		local q = oceanXZ[id]
		local x, z = q[1] + sim.x0 + half, q[2] + sim.z0 + half
		local coast, bed
		if id <= LIVE_LOOPS * RIM then
			coast, bed = Island.coast(x, z), bedAt(x, z)
		else
			coast, bed = -500, -34
		end
		wf(oceanCoast, (id - 1) * 4, coast)
		wf(oceanBed, (id - 1) * 4, bed)
		cs[id], as[id] = tint(max(0.05, -bed), 0)
	end
	ocean.mesh:BatchSetValues(oceanC, cs)
	ocean.mesh:BatchSetValues(oceanC, as)
end

function Water.teleport(pos: Vector3)
	local x0 = floor((pos.X - half) / SNAP + 0.5) * SNAP
	local z0 = floor((pos.Z - half) / SNAP + 0.5) * SNAP
	sim:reset(x0, z0, bedAt, Island.coast, analytic)
	placeWindow()
end

local function follow(pos: Vector3)
	local x0 = floor((pos.X - half) / SNAP + 0.5) * SNAP
	local z0 = floor((pos.Z - half) / SNAP + 0.5) * SNAP
	local di, dj = x0 - sim.x0, z0 - sim.z0
	-- hysteresis so pacing on a boundary doesn't thrash
	if math.abs(pos.X - (sim.x0 + half)) < SNAP * 0.75 then di = 0 end
	if math.abs(pos.Z - (sim.z0 + half)) < SNAP * 0.75 then dj = 0 end
	if di == 0 and dj == 0 then
		return
	end
	if math.abs(di) >= n or math.abs(dj) >= n then
		Water.teleport(pos)
		return
	end
	sim:scroll(di, dj, bedAt, Island.coast, analytic)
	buffer.fill(dispX, 0, 0)
	buffer.fill(dispZ, 0, 0)
	placeWindow()
end

-- solids standing in the water ----------------------------------------------------
-- list of {x, z, radius, topY}
function Water.setObstacles(list: { { number } })
	local new = sim.out -- scratch
	buffer.fill(new, 0, 0)
	for _, o in list do
		local r = o[3]
		local ci, cj = o[1] - sim.x0, o[2] - sim.z0
		if ci > -r and cj > -r and ci < n + r and cj < n + r then
			for j = max(0, floor(cj - r)), min(n - 1, math.ceil(cj + r)) do
				for i = max(0, floor(ci - r)), min(n - 1, math.ceil(ci + r)) do
					local q = ((i - ci) ^ 2 + (j - cj) ^ 2) / (r * r)
					if q < 1 then
						local k = (j * n + i) * 4
						local tall = o[4] - (o[4] - o[5]) * q * 0.6 - rf(sim.bed, k)
						if tall > rf(new, k) then
							wf(new, k, tall)
						end
					end
				end
			end
		end
	end
end

-- (setObstacles, continued) solids that arrive displace the water already there
local function applyObstacles()
	local new = sim.out
	for k = 0, n * n - 1 do
		local a, b = rf(new, k * 4), rf(sim.rock, k * 4)
		if a > b then
			wf(sim.h, k * 4, max(0, rf(sim.h, k * 4) - (a - b)))
		end
		wf(sim.rock, k * 4, a)
	end
end
Water.applyObstacles = applyObstacles

-- stepping ---------------------------------------------------------------------------
local acc, erodePhase, bedPhase = 0, 0, 0
local touched = false
local function restHeight(x: number, z: number): number
	return field:rest(x, z)
end
local function addSand(x: number, z: number, dy: number)
	field:addCell(x, z, dy)
	touched = true
end

function Water.step(dt: number, pos: Vector3)
	follow(pos)
	acc = min(acc + dt, Config.WaterStep * 3)
	while acc >= Config.WaterStep do
		acc -= Config.WaterStep
		Water.time += Config.WaterStep
		sim:step(Config.WaterStep, analytic)
	end
	Water.energy = Water.energy + (sim.energy - Water.energy) * min(1, dt * 2)

	erodePhase = (erodePhase + 1) % 6
	touched = false
	sim:erode(min(dt, 0.05) * 6, erodePhase, 6, addSand, restHeight)

	-- pull hand-dug / slumped changes back into the sim bed, soak and dry the sand, a few rows a frame
	bedPhase = (bedPhase + 1) % 8
	local wet, m = field.wet, field.wetN
	local rowsChanged = touched
	for j = bedPhase, n - 1, 8 do
		for i = 0, n - 1 do
			local o = (j * n + i) * 4
			local x, z = sim.x0 + i, sim.z0 + j
			if math.abs(x) < field.half - 1 and math.abs(z) < field.half - 1 then
				local y = field:height(x, z)
				local old = rf(sim.bed, o)
				if math.abs(y - old) > 0.002 then
					wf(sim.bed, o, y)
				end
				local w = ((floor(z + field.half)) * m + floor(x + field.half)) * 4
				local d = rf(sim.h, o)
				local s = rf(wet, w)
				if d > 0.015 then
					s = min(1, s + dt * 8 * 2.2)
				else
					-- capillary fringe near sea level never fully dries
					local floorWet = clamp((0.5 - y) / 0.6, 0, 0.85)
					s = max(floorWet, s - dt * 8 * 0.018)
				end
				wf(wet, w, s)
			end
		end
	end
	if rowsChanged and erodePhase == 0 then
		local i0, j0 = floor((sim.x0 + field.half) * 2), floor((sim.z0 + field.half) * 2)
		-- only the surf strip actually moves; the ground module refreshes it in slices anyway
		Ground.surfChanged(i0, j0, i0 + n * 2, j0 + n * 2)
	end
end

-- drawing ------------------------------------------------------------------------------
local drawClock, tick = 0, 0
local shownFrame = -1
function Water.render(dt: number)
	-- ripples: one small texture upload per frame, looping
	if ripple then
		local f = floor(Water.time * 14) % #rippleFrames
		if f ~= shownFrame then
			shownFrame = f
			ripple:WritePixelsBuffer(Vector2.zero, Vector2.new(Config.RippleSize, Config.RippleSize), rippleFrames[f + 1])
		end
	end
	drawClock += dt
	if drawClock < 1 / Config.WaterRenderHz then
		return
	end
	local step = drawClock
	drawClock = 0
	tick += 1

	local h, bed, u, v, foam, sed = sim.h, sim.bed, sim.u, sim.v, sim.foam, sim.sed
	local rock, n4 = sim.rock, n * 4
	-- surface heights; dry cells borrow the level next door so the waterline slides into the sand
	for j = 0, n - 1 do
		for i = 0, n - 1 do
			local o = (j * n + i) * 4
			local d, b = rf(h, o), rf(bed, o) + rf(rock, o)
			local y
			if d > 0.012 then
				y = b + d
			else
				local s, c = 0, 0
				if i > 0 and rf(h, o - 4) > 0.012 then s += rf(bed, o - 4) + rf(rock, o - 4) + rf(h, o - 4) c += 1 end
				if i < n - 1 and rf(h, o + 4) > 0.012 then s += rf(bed, o + 4) + rf(rock, o + 4) + rf(h, o + 4) c += 1 end
				if j > 0 and rf(h, o - n4) > 0.012 then s += rf(bed, o - n4) + rf(rock, o - n4) + rf(h, o - n4) c += 1 end
				if j < n - 1 and rf(h, o + n4) > 0.012 then s += rf(bed, o + n4) + rf(rock, o + n4) + rf(h, o + n4) c += 1 end
				y = if c > 0 then min(s / c, b - 0.03) else b - 0.3
			end
			wf(top, o, y)
		end
	end
	local colorsToo = tick % 2 == 0
	local relax = exp(-step * 0.55)
	for j = 0, n - 1 do
		for i = 0, n - 1 do
			local o = (j * n + i) * 4
			local k = j * n + i + 1
			local y = rf(top, o)
			local l, r = if i > 0 then rf(top, o - 4) else y, if i < n - 1 then rf(top, o + 4) else y
			local a, c = if j > 0 then rf(top, o - n4) else y, if j < n - 1 then rf(top, o + n4) else y
			local nx, nz = l - r, a - c
			local inv = 1 / sqrt(nx * nx + 4 + nz * nz)
			local p = V3(i - half, y, j - half)
			P[k] = p
			NM[k] = V3(nx * inv, 2 * inv, nz * inv)
			local d = rf(h, o)
			local cu, cv = rf(u, o), rf(v, o)
			local dx, dz = (rf(dispX, o) + cu * step) * relax, (rf(dispZ, o) + cv * step) * relax
			wf(dispX, o, dx)
			wf(dispZ, o, dz)
			FP[k] = p
			-- foam texture rides the flow
			FUV[k] = Vector2.new((i - dx) / 8, (j - dz) / 8)
			local f = rf(foam, o)
			FA[k] = if d > 0.012 then min(1, f * f * 1.5 + f * 0.25) else 0
			if colorsToo then
				C[k], A[k] = tint(d, rf(sed, o))
			end
		end
	end
	surface.mesh:BatchSetValues(surfaceV, P)
	surface.mesh:BatchSetValues(surfaceN, NM)
	foamLayer.mesh:BatchSetValues(foamV, FP)
	foamLayer.mesh:BatchSetValues(foamU, FUV)
	foamLayer.mesh:BatchSetValues(foamC, FA)
	if colorsToo then
		surface.mesh:BatchSetValues(surfaceC, C)
		surface.mesh:BatchSetValues(surfaceC, A)
	end

	-- ocean loops: loop 0 copies the sim's edge so the seam is invisible
	local t = Water.time
	local count = LIVE_LOOPS * RIM
	local op, on = table.create(count), table.create(count)
	for l = 0, LIVE_LOOPS - 1 do
		local fade = 1 - clamp((loopOut[l] - 110) / 260, 0, 1)
		for k = 0, RIM - 1 do
			local id = l * RIM + k + 1
			local q = oceanXZ[id]
			local y
			if l == 0 then
				local i, j = rimCell(k)
				y = rf(top, (j * n + i) * 4)
			else
				y = Waves.height(q[1] + sim.x0 + half, q[2] + sim.z0 + half, t, rf(oceanCoast, (id - 1) * 4), fade)
			end
			op[id] = V3(q[1], y, q[2])
		end
	end
	for l = 0, LIVE_LOOPS - 1 do
		for k = 0, RIM - 1 do
			local id = l * RIM + k + 1
			-- tangents along the loop and outward
			local a = op[l * RIM + (k + 1) % RIM + 1] - op[l * RIM + (k - 1) % RIM + 1]
			local b = op[min(l + 1, LIVE_LOOPS - 1) * RIM + k + 1] - op[max(l - 1, 0) * RIM + k + 1]
			local c = a:Cross(b)
			on[id] = if c.Y > 1e-6 then c.Unit elseif c.Y < -1e-6 then -c.Unit else Vector3.yAxis
		end
	end
	ocean.mesh:BatchSetValues(oceanV, op)
	ocean.mesh:BatchSetValues(oceanN, on)
end

-- queries --------------------------------------------------------------------------------
-- depth, surfaceY, velocity
function Water.at(x: number, z: number): (number, number, Vector3)
	if sim:contains(x, z) then
		local d, y, vx, vz = sim:query(x, z)
		return d, y, V3(vx, 0, vz)
	end
	local coast = Island.coast(x, z)
	if coast > 8 then
		return 0, -1000, Vector3.zero
	end
	local y = analytic(x, z, coast)
	local d = y - bedAt(x, z)
	return max(0, d), y, Vector3.zero
end

function Water.splash(pos: Vector3, radius: number, amount: number, vel: Vector3?)
	if sim:contains(pos.X, pos.Z) then
		sim:splash(pos.X, pos.Z, radius, amount, if vel then vel.X else nil, if vel then vel.Z else nil)
	end
end

return Water
