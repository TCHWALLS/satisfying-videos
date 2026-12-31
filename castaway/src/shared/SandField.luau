--!strict
--!native
--!optimize 2
-- The deformable ground. One big heightfield in a buffer; digging, footprints, craters,
-- slumping at the angle of repose, and erosion all conserve sand volume.
local Config = require(script.Parent.Config)
local Island = require(script.Parent.Island)

local SandField = {}
SandField.__index = SandField

local rf, wf = buffer.readf32, buffer.writef32
local floor, clamp, sqrt = math.floor, math.clamp, math.sqrt

export type SandField = typeof(setmetatable(
	{} :: {
		n: number,
		cell: number,
		half: number,
		h: buffer,
		base: buffer,
		wet: buffer,
		wetN: number,
		active: { { number } },
		onChanged: ((number, number, number, number) -> ())?,
	},
	SandField
))

local MAX_DIG = 9 -- bedrock this far below the original surface

function SandField.new(size: number?): SandField
	local cell = Config.SandCell
	local world = size or Config.WorldSize
	local n = world / cell + 1
	local wetN = world
	return setmetatable({
		n = n,
		cell = cell,
		half = world / 2,
		h = buffer.create(n * n * 4),
		base = buffer.create(n * n * 4),
		wet = buffer.create(wetN * wetN * 4),
		wetN = wetN,
		active = {},
		onChanged = nil,
	}, SandField)
end

-- Fill from the island function. Calls progress(0..1) so the caller can yield.
function SandField.generate(self: SandField, progress: ((number) -> ())?)
	local n, cell, half, h, base = self.n, self.cell, self.half, self.h, self.base
	for j = 0, n - 1 do
		local z = j * cell - half
		local row = j * n
		for i = 0, n - 1 do
			local y = Island.height(i * cell - half, z)
			wf(h, (row + i) * 4, y)
			wf(base, (row + i) * 4, y)
		end
		if progress and j % 16 == 0 then
			progress(j / n)
		end
	end
	self:initWet()
end

function SandField.initWet(self: SandField)
	local m = self.wetN
	for j = 0, m - 1 do
		for i = 0, m - 1 do
			local y = self:height(i + 0.5 - self.half, j + 0.5 - self.half)
			wf(self.wet, (j * m + i) * 4, clamp((0.55 - y) / 0.5, 0, 1))
		end
	end
end

function SandField.height(self: SandField, x: number, z: number): number
	local n, h = self.n, self.h
	local fx = clamp((x + self.half) / self.cell, 0, n - 1.001)
	local fz = clamp((z + self.half) / self.cell, 0, n - 1.001)
	local i, j = floor(fx), floor(fz)
	fx -= i
	fz -= j
	local o = (j * n + i) * 4
	local a, b = rf(h, o), rf(h, o + 4)
	local c, d = rf(h, o + n * 4), rf(h, o + n * 4 + 4)
	return (a + (b - a) * fx) * (1 - fz) + (c + (d - c) * fx) * fz
end

function SandField.normal(self: SandField, x: number, z: number): Vector3
	local e = self.cell
	local dx = self:height(x - e, z) - self:height(x + e, z)
	local dz = self:height(x, z - e) - self:height(x, z + e)
	return Vector3.new(dx, 2 * e, dz).Unit
end

function SandField.wetness(self: SandField, x: number, z: number): number
	local m = self.wetN
	local fx = clamp(x + self.half - 0.5, 0, m - 1.001)
	local fz = clamp(z + self.half - 0.5, 0, m - 1.001)
	local i, j = floor(fx), floor(fz)
	fx -= i
	fz -= j
	local w, o = self.wet, (j * m + i) * 4
	return (rf(w, o) * (1 - fx) + rf(w, o + 4) * fx) * (1 - fz)
		+ (rf(w, o + m * 4) * (1 - fx) + rf(w, o + m * 4 + 4) * fx) * fz
end

local function range(self: SandField, x: number, z: number, r: number): (number, number, number, number)
	local n, c, half = self.n, self.cell, self.half
	return clamp(floor((x - r + half) / c), 1, n - 2),
		clamp(floor((z - r + half) / c), 1, n - 2),
		clamp(math.ceil((x + r + half) / c), 1, n - 2),
		clamp(math.ceil((z + r + half) / c), 1, n - 2)
end

local function changed(self: SandField, x0: number, z0: number, x1: number, z1: number)
	if self.onChanged then
		self.onChanged(x0, z0, x1, z1)
	end
end

-- Press or scoop: removes a bowl of radius r and heaps it as a rim out to r*1.9.
-- `push` (unit-ish vector) biases where the sand is thrown. Returns volume moved.
function SandField.displace(self: SandField, x: number, z: number, r: number, depth: number, pushX: number?, pushZ: number?): number
	local n, c, half, h, base = self.n, self.cell, self.half, self.h, self.base
	local px, pz = pushX or 0, pushZ or 0
	local outer = r * 1.9
	local i0, j0, i1, j1 = range(self, x, z, outer)
	local removed, weight = 0, 0
	for j = j0, j1 do
		local dz = j * c - half - z
		for i = i0, i1 do
			local dx = i * c - half - x
			local q = sqrt(dx * dx + dz * dz) / r
			local o = (j * n + i) * 4
			if q < 1 then
				local k = 1 - q * q
				local y = rf(h, o)
				local ny = math.max(y - depth * k, rf(base, o) - MAX_DIG)
				removed += y - ny
				wf(h, o, ny)
			elseif q < 1.9 then
				local k = (1.9 - q) * (q - 0.9)
				weight += k * math.max(0.05, 1 + (dx * px + dz * pz) / (q * r) * 1.4)
			end
		end
	end
	if removed <= 0 then
		return 0
	end
	if weight > 0 then
		local s = removed / weight
		for j = j0, j1 do
			local dz = j * c - half - z
			for i = i0, i1 do
				local dx = i * c - half - x
				local q = sqrt(dx * dx + dz * dz) / r
				if q >= 1 and q < 1.9 then
					local o = (j * n + i) * 4
					local k = (1.9 - q) * (q - 0.9) * math.max(0.05, 1 + (dx * px + dz * pz) / (q * r) * 1.4)
					wf(h, o, rf(h, o) + s * k)
				end
			end
		end
	end
	self:wake(x, z, outer + 1)
	changed(self, i0, j0, i1, j1)
	return removed * c * c
end

-- Mark a region as unstable so relax() will slump it.
function SandField.wake(self: SandField, x: number, z: number, r: number)
	local i0, j0, i1, j1 = range(self, x, z, r)
	for _, a in self.active do
		if a[1] <= i1 and a[3] >= i0 and a[2] <= j1 and a[4] >= j0 and (a[3] - a[1]) < 60 and (a[4] - a[2]) < 60 then
			a[1], a[2], a[3], a[4] = math.min(a[1], i0), math.min(a[2], j0), math.max(a[3], i1), math.max(a[4], j1)
			return
		end
	end
	table.insert(self.active, { i0, j0, i1, j1 })
end

-- One slumping pass over every active region. Damp sand holds a steeper face than dry.
function SandField.relax(self: SandField)
	local n, c, h, half = self.n, self.cell, self.h, self.half
	for idx = #self.active, 1, -1 do
		local a = self.active[idx]
		local moved = 0
		for j = a[2], a[4] do
			local row = j * n
			local z = j * c - half
			for i = a[1], a[3] do
				local o = (row + i) * 4
				local y = rf(h, o)
				local wet = 0
				local lx, lo = 0, 0
				-- steepest of the four neighbours
				local d = y - rf(h, o + 4)
				if d > lx then lx, lo = d, o + 4 end
				d = y - rf(h, o - 4)
				if d > lx then lx, lo = d, o - 4 end
				d = y - rf(h, o + n * 4)
				if d > lx then lx, lo = d, o + n * 4 end
				d = y - rf(h, o - n * 4)
				if d > lx then lx, lo = d, o - n * 4 end
				if lx > 0.33 then -- under 34 degrees nothing can slide, skip the wetness lookup
					wet = self:wetness(i * c - half, z)
					local limit = c * (0.67 + 0.85 * wet * (1 - math.max(0, wet - 0.9) * 8))
					if lx > limit then
						local m = (lx - limit) * 0.3
						wf(h, o, y - m)
						wf(h, lo, rf(h, lo) + m)
						moved += m
					end
				end
			end
		end
		changed(self, a[1] - 1, a[2] - 1, a[3] + 1, a[4] + 1)
		if moved < 0.02 then
			table.remove(self.active, idx)
		end
	end
end

-- Add (or remove) sand spread over the 1-stud square centred on x,z. Used by water erosion.
function SandField.addCell(self: SandField, x: number, z: number, dy: number)
	local n, c, h = self.n, self.cell, self.h
	local i = floor((x + self.half) / c + 0.5)
	local j = floor((z + self.half) / c + 0.5)
	if i < 2 or j < 2 or i > n - 3 or j > n - 3 then
		return
	end
	-- tent over 3x3 fine cells; weights sum to 4 fine cells == one 1-stud cell
	for dj = -1, 1 do
		for di = -1, 1 do
			local w = (if di == 0 then 1 else 0.5) * (if dj == 0 then 1 else 0.5)
			local o = ((j + dj) * n + i + di) * 4
			wf(h, o, rf(h, o) + dy * w)
		end
	end
end

-- height of the untouched beach
function SandField.rest(self: SandField, x: number, z: number): number
	local i = clamp(floor((x + self.half) / self.cell + 0.5), 0, self.n - 1)
	local j = clamp(floor((z + self.half) / self.cell + 0.5), 0, self.n - 1)
	return rf(self.base, (j * self.n + i) * 4)
end

function SandField.volume(self: SandField): number
	local s = 0
	for k = 0, self.n * self.n - 1 do
		s += rf(self.h, k * 4)
	end
	return s * self.cell * self.cell
end

return SandField
