--!strict
--!native
--!optimize 2
-- Draws the sand (coarse chunks far away, half-stud detail near you) and keeps an exact triangle
-- collision surface under the player. No Roblox Terrain voxels anywhere.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Castaway")
local Config = require(Shared.Config)
local SandField = require(Shared.SandField)
local Island = require(Shared.Island)
local MeshData = require(Shared.MeshData)
local Factory = require(script.Parent.Factory)

local Ground = {}
local rf = buffer.readf32
local floor, clamp, min, max, sqrt = math.floor, math.clamp, math.min, math.max, math.sqrt
local V3 = Vector3.new

local field = SandField.new()
Ground.field = field
local folder: Folder
local HALF, CELL, CHUNK, N = field.half, field.cell, Config.ChunkSize, field.n
local COUNT = Config.WorldSize / CHUNK
local PER = CHUNK / CELL -- fine cells per chunk edge
local TALL = 60 -- pinned half-height of near chunks

-- colours ------------------------------------------------------------------
local soilN = Config.WorldSize / 2 + 1
local soil = buffer.create(soilN * soilN * 4)
local DRY, WET, SOIL = V3(0.965, 0.88, 0.735), V3(0.60, 0.525, 0.43), V3(0.47, 0.37, 0.27)

local function soilAt(x: number, z: number): number
	local i, j = clamp(floor((x + HALF) / 2 + 0.5), 0, soilN - 1), clamp(floor((z + HALF) / 2 + 0.5), 0, soilN - 1)
	return rf(soil, (j * soilN + i) * 4)
end
Ground.soilAt = soilAt

local function colorAt(x: number, z: number, y: number): Color3
	local w = field:wetness(x, z)
	local c = DRY:Lerp(SOIL, soilAt(x, z)):Lerp(WET, w)
	if y < -1 then -- seabed goes greener and dimmer with depth
		c = c:Lerp(V3(0.42, 0.46, 0.38), min(0.8, (-1 - y) * 0.05))
	end
	return Color3.new(c.X, c.Y, c.Z)
end

local function normalAt(i: number, j: number): Vector3
	local h = field.h
	local l, r = max(i - 1, 0), min(i + 1, N - 1)
	local u, d = max(j - 1, 0), min(j + 1, N - 1)
	local nx = rf(h, (j * N + l) * 4) - rf(h, (j * N + r) * 4)
	local nz = rf(h, (u * N + i) * 4) - rf(h, (d * N + i) * 4)
	local ny = 2 * CELL
	local k = 1 / sqrt(nx * nx + ny * ny + nz * nz)
	return V3(nx * k, ny * k, nz * k)
end

-- far chunks -----------------------------------------------------------------
type Far = { part: MeshPart?, dirty: boolean, building: boolean }
local far: { [number]: Far } = {}

local function buildFar(ci: number, cj: number): MeshPart?
	local m = MeshData.new()
	local step = Config.FarCell / CELL
	local k = PER / step
	local x0, z0 = ci * CHUNK - HALF, cj * CHUNK - HALF
	local function vert(a: number, b: number, drop: number): number
		local i, j = ci * PER + a * step, cj * PER + b * step
		local y = rf(field.h, (j * N + i) * 4)
		local x, z = i * CELL - HALF, j * CELL - HALF
		return m:vert(V3(x, y - drop, z), normalAt(i, j), Vector2.new((x - x0) / Config.TileSize, (z - z0) / Config.TileSize), colorAt(x, z, y))
	end
	for b = 0, k do
		for a = 0, k do
			vert(a, b, 0)
		end
	end
	local w = k + 1
	for b = 0, k - 1 do
		for a = 1, k do
			local o = b * w + a
			m:quad(o, o + w, o + w + 1, o + 1)
		end
	end
	-- skirts hide hairline cracks where detail levels meet
	local function skirt(ax: number, az: number, bx: number, bz: number)
		for q = 0, k - 1 do
			local a1, b1 = ax + (bx - ax) * q / k, az + (bz - az) * q / k
			local a2, b2 = ax + (bx - ax) * (q + 1) / k, az + (bz - az) * (q + 1) / k
			local p1, p2 = vert(a1, b1, 0), vert(a2, b2, 0)
			local d1, d2 = vert(a1, b1, 1.2), vert(a2, b2, 1.2)
			m:quad(p1, d1, d2, p2)
		end
	end
	skirt(0, k, k, k)
	skirt(k, 0, 0, 0)
	skirt(k, k, k, 0)
	skirt(0, 0, 0, k)
	local mid = m:recenter()
	local part = Factory.part(m, { material = "sand" })
	if part then
		part.Name = "Sand"
		part.CFrame = CFrame.new(mid)
		part.Parent = folder
	end
	return part
end

-- near chunks ------------------------------------------------------------------
type Near = {
	live: Factory.Live,
	ci: number,
	cj: number,
	d: { number }?, -- dirty rect, local fine-cell coordinates
	recolor: number,
}
local near: { Near } = {}
local W = PER + 1

local function nearTemplate(): MeshData.MeshData
	local m = MeshData.new()
	for b = 0, PER do
		for a = 0, PER do
			local x, z = a * CELL, b * CELL
			m:vert(V3(x - CHUNK / 2, 0, z - CHUNK / 2), Vector3.yAxis, Vector2.new(x / Config.TileSize, z / Config.TileSize))
		end
	end
	for b = 0, PER - 1 do
		for a = 1, PER do
			local o = b * W + a
			-- alternate diagonals so ridges don't all lean one way
			if (a + b) % 2 == 0 then
				m:tri(o, o + W, o + W + 1)
				m:tri(o, o + W + 1, o + 1)
			else
				m:tri(o, o + W, o + 1)
				m:tri(o + 1, o + W, o + W + 1)
			end
		end
	end
	Factory.pinBounds(m, V3(CHUNK / 2, TALL, CHUNK / 2))
	return m
end

local function writeNear(c: Near, a0: number, b0: number, a1: number, b1: number, colors: boolean): number
	a0, b0, a1, b1 = max(a0, 0), max(b0, 0), min(a1, PER), min(b1, PER)
	if a1 < a0 or b1 < b0 then
		return 0
	end
	local live = c.live
	local total = (a1 - a0 + 1) * (b1 - b0 + 1)
	local vi, ni, ps, ns = table.create(total), table.create(total), table.create(total), table.create(total)
	local ci, cs = nil :: any, nil :: any
	if colors then
		ci, cs = table.create(total), table.create(total)
	end
	local bi, bj = c.ci * PER, c.cj * PER
	local k = 0
	for b = b0, b1 do
		for a = a0, a1 do
			k += 1
			local id = b * W + a + 1
			local i, j = bi + a, bj + b
			local y = rf(field.h, (j * N + i) * 4)
			vi[k] = live.v[id]
			ps[k] = V3(a * CELL - CHUNK / 2, y, b * CELL - CHUNK / 2)
			ni[k] = live.n[id]
			ns[k] = normalAt(i, j)
			if colors then
				ci[k] = live.c[id]
				cs[k] = colorAt(i * CELL - HALF, j * CELL - HALF, y)
			end
		end
	end
	live.mesh:BatchSetValues(vi, ps)
	live.mesh:BatchSetValues(ni, ns)
	if colors then
		live.mesh:BatchSetValues(ci, cs)
	end
	return total
end

local function showFar(ci: number, cj: number, visible: boolean)
	local f = far[cj * COUNT + ci]
	if f and f.part then
		f.part.Transparency = if visible then 0 else 1
	end
end

local function placeNear(c: Near, ci: number, cj: number)
	local old = far[c.cj * COUNT + c.ci]
	if old then
		showFar(c.ci, c.cj, true)
	end
	c.ci, c.cj, c.d = ci, cj, nil
	writeNear(c, 0, 0, PER, PER, true)
	c.live.part.CFrame = CFrame.new((ci + 0.5) * CHUNK - HALF, 0, (cj + 0.5) * CHUNK - HALF)
	showFar(ci, cj, false)
end

-- collision ----------------------------------------------------------------------
type Slot = { x: number, z: number, wedges: { WedgePart }, off: boolean }
type Ring = { cell: number, n: number, drop: number, slots: { [number]: Slot }, cx: number, cz: number }
local fine: Ring, coarse: Ring
local THICK = 1.2
local MATERIAL = PhysicalProperties.new(1.6, 0.9, 0.02, 1, 1) -- sand: grippy, dead bounce

-- Exact right-triangle decomposition: one 3D triangle = two wedges, extruded downward.
function Ground.triangle(w1: BasePart, w2: BasePart, a: Vector3, b: Vector3, c: Vector3)
	local ab, ac, bc = b - a, c - a, c - b
	local abd, acd, bcd = ab:Dot(ab), ac:Dot(ac), bc:Dot(bc)
	if abd > acd and abd > bcd then
		c, a = a, c
	elseif acd > bcd and acd > abd then
		a, b = b, a
	end
	ab, ac, bc = b - a, c - a, c - b
	local right = ac:Cross(ab).Unit
	local up = bc:Cross(right).Unit
	local back = bc.Unit
	local height = math.abs(ab:Dot(up))
	local down = if right.Y > 0 then right * (-THICK / 2) else right * (THICK / 2)
	w1.Size = V3(THICK, height, math.abs(ab:Dot(back)))
	w1.CFrame = CFrame.fromMatrix((a + b) / 2 + down, right, up, back)
	w2.Size = V3(THICK, height, math.abs(ac:Dot(back)))
	w2.CFrame = CFrame.fromMatrix((a + c) / 2 + down, -right, up, -back)
end

local function makeRing(cell: number, n: number, drop: number): Ring
	local r: Ring = { cell = cell, n = n, drop = drop, slots = {}, cx = 1e9, cz = 1e9 }
	for k = 0, n * n - 1 do
		local wedges = {}
		for q = 1, 4 do
			local w = Instance.new("WedgePart")
			w.Name = "Ground"
			w.Anchored = true
			w.Transparency = 1
			w.CastShadow = false
			w.CanTouch = false
			w.CustomPhysicalProperties = MATERIAL
			w.Material = Enum.Material.Sand
			w.CFrame = CFrame.new(0, -300, 0)
			w.Parent = folder
			wedges[q] = w
		end
		r.slots[k] = { x = 1e9, z = 1e9, wedges = wedges, off = false }
		if k % 64 == 0 then
			task.wait()
		end
	end
	return r
end

local function writeSlot(r: Ring, s: Slot)
	local x, z, c = s.x * r.cell, s.z * r.cell, r.cell
	local function p(px: number, pz: number): Vector3
		return V3(px, field:height(px, pz) - r.drop, pz)
	end
	local a, b, d, e = p(x, z), p(x + c, z), p(x, z + c), p(x + c, z + c)
	local w = s.wedges
	Ground.triangle(w[1], w[2], a, b, e)
	Ground.triangle(w[3], w[4], a, e, d)
end

local function setOff(s: Slot, off: boolean)
	if s.off ~= off then
		s.off = off
		for _, w in s.wedges do
			w.CanCollide = not off
			w.CanQuery = not off
		end
	end
end

local function moveRing(r: Ring, cx: number, cz: number, holeX0: number?, holeZ0: number?, holeSize: number?)
	r.cx, r.cz = cx, cz
	local half = r.n // 2
	for gz = cz - half, cz - half + r.n - 1 do
		for gx = cx - half, cx - half + r.n - 1 do
			local s = r.slots[(gz % r.n) * r.n + gx % r.n]
			if s.x ~= gx or s.z ~= gz then
				s.x, s.z = gx, gz
				writeSlot(r, s)
			end
			if holeX0 and holeZ0 and holeSize then
				local x, z = gx * r.cell, gz * r.cell
				setOff(s, x >= holeX0 and z >= holeZ0 and x + r.cell <= holeX0 + holeSize and z + r.cell <= holeZ0 + holeSize)
			end
		end
	end
end

local stale: { [Slot]: Ring } = {}
local function invalidate(r: Ring, x0: number, z0: number, x1: number, z1: number)
	local half = r.n // 2
	for gz = max(floor(z0 / r.cell), r.cz - half), min(floor(z1 / r.cell), r.cz - half + r.n - 1) do
		for gx = max(floor(x0 / r.cell), r.cx - half), min(floor(x1 / r.cell), r.cx - half + r.n - 1) do
			stale[r.slots[(gz % r.n) * r.n + gx % r.n]] = r
		end
	end
end

-- public --------------------------------------------------------------------------
function Ground.markChanged(i0: number, j0: number, i1: number, j1: number)
	for _, c in near do
		local a0, b0 = i0 - 1 - c.ci * PER, j0 - 1 - c.cj * PER
		local a1, b1 = i1 + 1 - c.ci * PER, j1 + 1 - c.cj * PER
		if a1 >= 0 and b1 >= 0 and a0 <= PER and b0 <= PER then
			local d = c.d
			if d then
				d[1], d[2], d[3], d[4] = min(d[1], a0), min(d[2], b0), max(d[3], a1), max(d[4], b1)
			else
				c.d = { a0, b0, a1, b1 }
			end
		end
	end
	for cj = clamp(j0 // PER, 0, COUNT - 1), clamp(j1 // PER, 0, COUNT - 1) do
		for ci = clamp(i0 // PER, 0, COUNT - 1), clamp(i1 // PER, 0, COUNT - 1) do
			local f = far[cj * COUNT + ci]
			if f then
				f.dirty = true
			end
		end
	end
	if fine then
		local x0, z0, x1, z1 = i0 * CELL - HALF, j0 * CELL - HALF, i1 * CELL - HALF, j1 * CELL - HALF
		invalidate(fine, x0, z0, x1, z1)
		invalidate(coarse, x0, z0, x1, z1)
	end
end

-- Erosion touches a wide strip by tiny amounts: refresh it one slice at a time instead of all at once.
local surfTurn = 0
function Ground.surfChanged(i0: number, j0: number, i1: number, j1: number)
	surfTurn += 1
	for cj = clamp(j0 // PER, 0, COUNT - 1), clamp(j1 // PER, 0, COUNT - 1) do
		for ci = clamp(i0 // PER, 0, COUNT - 1), clamp(i1 // PER, 0, COUNT - 1) do
			local f = far[cj * COUNT + ci]
			-- only chunks that straddle the shoreline need a rebuild later
			if f and math.abs(field:height((ci + 0.5) * CHUNK - HALF, (cj + 0.5) * CHUNK - HALF)) < 3 then
				f.dirty = true
			end
		end
	end
	if fine then
		-- one row band of collision per call
		local z = fine.cz - fine.n // 2 + surfTurn % fine.n
		invalidate(fine, fine.cx - fine.n / 2, z, fine.cx + fine.n / 2, z)
	end
end

function Ground.generate(progress: (number) -> ())
	folder = Instance.new("Folder")
	folder.Name = "Ground"
	folder.Parent = Workspace
	field:generate(progress)
	for j = 0, soilN - 1 do
		for i = 0, soilN - 1 do
			buffer.writef32(soil, (j * soilN + i) * 4, Island.soil(i * 2 - HALF, j * 2 - HALF))
		end
	end
	field.onChanged = Ground.markChanged
end

function Ground.build(progress: (number) -> ())
	local done = 0
	for cj = 0, COUNT - 1 do
		for ci = 0, COUNT - 1 do
			far[cj * COUNT + ci] = { part = buildFar(ci, cj), dirty = false, building = false }
			done += 1
			if done % 6 == 0 then
				progress(done / (COUNT * COUNT) * 0.7)
			end
		end
	end
	fine = makeRing(1, Config.FineCells, 0)
	progress(0.8)
	coarse = makeRing(4, Config.CoarseCells, 0.3)
	progress(0.9)
	local template = nearTemplate()
	local r = Config.DetailRadius
	for _ = 1, (2 * r + 1) ^ 2 do
		local live = Factory.live(template, { material = "sand" })
		if live then
			live.part.Name = "SandDetail"
			live.part.Parent = folder
			table.insert(near, { live = live, ci = -99, cj = -99, d = nil, recolor = 0 })
		end
		task.wait()
	end
end

local colorTurn = 0
-- Call every frame with the player's position. `all` finishes everything now (loading, teleports).
function Ground.update(pos: Vector3, all: boolean?)
	-- collision first: it is what you stand on
	local sx, sz = floor(pos.X / 4 + 0.5), floor(pos.Z / 4 + 0.5)
	if coarse.cx ~= sx or coarse.cz ~= sz then
		moveRing(fine, sx * 4, sz * 4)
		local half = fine.n // 2
		moveRing(coarse, sx, sz, sx * 4 - half, sz * 4 - half, fine.n)
	end
	local budget = if all then math.huge else 140
	for s, r in stale do
		stale[s] = nil
		writeSlot(r, s)
		budget -= 1
		if budget <= 0 then
			break
		end
	end

	-- detail chunks
	local pc, pj = floor((pos.X + HALF) / CHUNK), floor((pos.Z + HALF) / CHUNK)
	local r = Config.DetailRadius
	local need = {}
	for cj = max(0, pj - r), min(COUNT - 1, pj + r) do
		for ci = max(0, pc - r), min(COUNT - 1, pc + r) do
			need[cj * COUNT + ci] = { ci, cj }
		end
	end
	local spare = {}
	for _, c in near do
		local key = c.cj * COUNT + c.ci
		if c.ci >= 0 and need[key] then
			need[key] = nil
		else
			table.insert(spare, c)
		end
	end
	for _, want in need do
		local c = table.remove(spare)
		if not c then
			break
		end
		placeNear(c, want[1], want[2])
		if not all then
			break -- one swap per frame keeps the frame time flat
		end
	end

	-- refresh edited vertices
	local verts = if all then math.huge else 2600
	for _, c in near do
		local d = c.d
		if d and c.ci >= 0 then
			c.d = nil
			verts -= writeNear(c, d[1], d[2], d[3], d[4], true)
			if verts <= 0 then
				break
			end
		end
	end
	-- wetness drifts even where nothing was dug
	colorTurn += 1
	if colorTurn % 9 == 0 and #near > 0 then
		local c = near[(colorTurn // 9) % #near + 1]
		if c.ci >= 0 then
			c.recolor = (c.recolor + 1) % 4
			local q = PER / 4
			writeNear(c, 0, c.recolor * q, PER, (c.recolor + 1) * q, true)
		end
	end

	-- rebuild one edited far chunk at a time, only once it is out of the detail area
	if colorTurn % 30 == 0 then
		for key, f in far do
			if f.dirty and not f.building then
				local ci, cj = key % COUNT, key // COUNT
				if math.abs(ci - pc) > r or math.abs(cj - pj) > r then
					f.dirty = false
					f.building = true
					task.spawn(function()
						local old = f.part
						f.part = buildFar(ci, cj) or old
						if old and f.part ~= old then
							old:Destroy()
						end
						f.building = false
						for _, c in near do
							if c.ci == ci and c.cj == cj then
								showFar(ci, cj, false)
							end
						end
					end)
					break
				end
			end
		end
	end
end

return Ground
