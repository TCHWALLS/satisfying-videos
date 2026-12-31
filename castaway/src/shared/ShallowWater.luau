--!strict
--!native
--!optimize 2
-- Shallow-water equations on a staggered grid that follows the player.
-- Mass-conserving and never negative, so waves genuinely run up the beach, drain back,
-- fill holes you dig, split around rocks and carry sand.
local Config = require(script.Parent.Config)

local ShallowWater = {}
ShallowWater.__index = ShallowWater

local rf, wf = buffer.readf32, buffer.writef32
local abs, max, min, floor, sqrt, clamp = math.abs, math.max, math.min, math.floor, math.sqrt, math.clamp
local EPS = 0.004

export type ShallowWater = typeof(setmetatable(
	{} :: {
		n: number,
		x0: number,
		z0: number,
		h: buffer,
		bed: buffer,
		rock: buffer,
		u: buffer,
		v: buffer,
		u2: buffer,
		v2: buffer,
		foam: buffer,
		foam2: buffer,
		sed: buffer,
		sed2: buffer,
		coast: buffer,
		out: buffer,
		energy: number,
	},
	ShallowWater
))

function ShallowWater.new(n: number): ShallowWater
	local function b()
		return buffer.create(n * n * 4)
	end
	return setmetatable({
		n = n,
		x0 = 0,
		z0 = 0, -- world position of cell (0,0) centre
		h = b(), -- water depth
		bed = b(), -- sand height
		rock = b(), -- extra solid height from boulders / objects sitting in the water
		u = b(), -- velocity through the +x face of each cell
		v = b(), -- velocity through the +z face
		u2 = b(),
		v2 = b(),
		foam = b(),
		foam2 = b(),
		sed = b(), -- suspended sand, studs of thickness
		sed2 = b(),
		coast = b(),
		out = b(),
		energy = 0,
	}, ShallowWater)
end

type Sampler = (number, number) -> number

function ShallowWater.reset(self: ShallowWater, x0: number, z0: number, bedAt: Sampler, coastAt: Sampler, surfaceAt: (number, number, number) -> number)
	local n = self.n
	self.x0, self.z0 = x0, z0
	for _, b in { self.u, self.v, self.foam, self.sed, self.rock } do
		buffer.fill(b, 0, 0)
	end
	for j = 0, n - 1 do
		for i = 0, n - 1 do
			self:initCell(i, j, bedAt, coastAt, surfaceAt)
		end
	end
end

function ShallowWater.initCell(self: ShallowWater, i: number, j: number, bedAt: Sampler, coastAt: Sampler, surfaceAt: (number, number, number) -> number)
	local o = (j * self.n + i) * 4
	local x, z = self.x0 + i, self.z0 + j
	local bed, coast = bedAt(x, z), coastAt(x, z)
	wf(self.bed, o, bed)
	wf(self.coast, o, coast)
	-- only open sea starts wet; dry pits inland below sea level stay dry until water reaches them
	wf(self.h, o, if coast < 6 then max(0, surfaceAt(x, z, coast) - bed) else 0)
	wf(self.u, o, 0)
	wf(self.v, o, 0)
	wf(self.foam, o, 0)
	wf(self.sed, o, 0)
	wf(self.rock, o, 0)
end

-- Slide the window by whole cells, keeping the live state where old and new overlap.
function ShallowWater.scroll(self: ShallowWater, di: number, dj: number, bedAt: Sampler, coastAt: Sampler, surfaceAt: (number, number, number) -> number)
	local n = self.n
	local fields = { self.h, self.bed, self.rock, self.u, self.v, self.foam, self.sed, self.coast }
	local tmp = self.out
	local w = n - abs(di)
	for _, f in fields do
		if w > 0 then
			for j = 0, n - 1 do
				local sj = j + dj
				if sj >= 0 and sj < n then
					buffer.copy(tmp, (j * n + max(0, -di)) * 4, f, (sj * n + max(0, di)) * 4, w * 4)
				end
			end
		end
		buffer.copy(f, 0, tmp, 0, n * n * 4)
	end
	self.x0 += di
	self.z0 += dj
	for j = 0, n - 1 do
		local sj = j + dj
		for i = 0, n - 1 do
			local si = i + di
			if si < 0 or sj < 0 or si >= n or sj >= n then
				self:initCell(i, j, bedAt, coastAt, surfaceAt)
			end
		end
	end
end

local function sample(b: buffer, n: number, fx: number, fz: number): number
	fx = clamp(fx, 0, n - 1.001)
	fz = clamp(fz, 0, n - 1.001)
	local i, j = floor(fx), floor(fz)
	fx -= i
	fz -= j
	local o = (j * n + i) * 4
	local a, c = rf(b, o), rf(b, o + n * 4)
	return (a + (rf(b, o + 4) - a) * fx) * (1 - fz) + (c + (rf(b, o + n * 4 + 4) - c) * fx) * fz
end

-- target(x, z, coast) = analytic sea surface used to drive the edges. Pass nil for a closed tank.
function ShallowWater.step(self: ShallowWater, dt: number, target: ((number, number, number) -> number)?)
	local n, g = self.n, Config.WaterGravity
	local h, bed, rock, u, v = self.h, self.bed, self.rock, self.u, self.v
	local u2, v2 = self.u2, self.v2
	local n4 = n * 4
	local vmax = 0.45 / dt

	-- 1. momentum: self-advection (gives bores and backwash inertia), pressure gradient, bed friction
	for j = 0, n - 1 do
		for i = 0, n - 1 do
			local o = (j * n + i) * 4
			local hc = rf(h, o)
			local zc = rf(bed, o) + rf(rock, o)
			local uc, vc = rf(u, o), rf(v, o)
			if i < n - 1 then
				local hr = rf(h, o + 4)
				local zr = rf(bed, o + 4) + rf(rock, o + 4)
				local nu = 0
				if hc > EPS or hr > EPS then
					if uc ~= 0 then
						local vm = 0.5 * (vc + (if j > 0 then rf(v, o - n4) else 0))
						nu = sample(u, n, i - uc * dt, j - vm * dt)
					end
					local ec, er = zc + hc, zr + hr
					nu -= g * dt * (er - ec)
					local hf = if nu > 0 then hc else hr
					nu /= 1 + dt * (0.012 * abs(nu) / max(hf, 0.05) + 0.03)
					-- a dry bank higher than the water next to it is a wall
					if (hc <= EPS and zc >= er) or (hr <= EPS and zr >= ec) then
						nu = 0
					end
				end
				wf(u2, o, clamp(nu, -vmax, vmax))
			else
				wf(u2, o, 0)
			end
			if j < n - 1 then
				local hd = rf(h, o + n4)
				local zd = rf(bed, o + n4) + rf(rock, o + n4)
				local nv = 0
				if hc > EPS or hd > EPS then
					if vc ~= 0 then
						local um = 0.5 * (uc + (if i > 0 then rf(u, o - 4) else 0))
						nv = sample(v, n, i - um * dt, j - vc * dt)
					end
					local ec, ed = zc + hc, zd + hd
					nv -= g * dt * (ed - ec)
					local hf = if nv > 0 then hc else hd
					nv /= 1 + dt * (0.012 * abs(nv) / max(hf, 0.05) + 0.03)
					if (hc <= EPS and zc >= ed) or (hd <= EPS and zd >= ec) then
						nv = 0
					end
				end
				wf(v2, o, clamp(nv, -vmax, vmax))
			else
				wf(v2, o, 0)
			end
		end
	end
	self.u, self.u2 = u2, u
	self.v, self.v2 = v2, v
	u, v = u2, v2

	-- 2. limit each cell's outflow to the water it holds
	local out = self.out
	for j = 0, n - 1 do
		for i = 0, n - 1 do
			local o = (j * n + i) * 4
			local hc = rf(h, o)
			local f = max(0, rf(u, o)) + max(0, rf(v, o))
			if i > 0 then f += max(0, -rf(u, o - 4)) end
			if j > 0 then f += max(0, -rf(v, o - n4)) end
			local q = f * dt
			wf(out, o, if q > 1 then hc / q else hc) -- effective depth available to leave
		end
	end

	-- 3. move the water; track sediment with it
	local foam, foam2, depth2 = self.foam, self.foam2, self.sed2 -- sed2 doubles as scratch for the new depth
	local decay = 1 - 0.32 * dt
	local energy = 0
	for j = 0, n - 1 do
		for i = 0, n - 1 do
			local o = (j * n + i) * 4
			local hc, oc = rf(h, o), rf(out, o)
			local ur, vd = rf(u, o), rf(v, o)
			local ul = if i > 0 then rf(u, o - 4) else 0
			local vu = if j > 0 then rf(v, o - n4) else 0
			local fr = if ur > 0 then ur * oc elseif i < n - 1 then ur * rf(out, o + 4) else 0
			local fl = if ul > 0 then ul * rf(out, o - 4) else ul * oc
			local fd = if vd > 0 then vd * oc elseif j < n - 1 then vd * rf(out, o + n4) else 0
			local fu = if vu > 0 then vu * rf(out, o - n4) else vu * oc
			local dh = (fl - fr + fu - fd) * dt
			local nh = hc + dh
			if nh < 0 then nh = 0 end
			wf(depth2, o, nh)

			-- foam: made where the surface steepens and piles up, carried by the flow
			local cu, cv = 0.5 * (ul + ur), 0.5 * (vu + vd)
			local fm = 0
			if nh > EPS then
				fm = sample(foam, n, i - cu * dt, j - cv * dt) * decay
				local sp = sqrt(cu * cu + cv * cv)
				local rise = dh / dt
				if rise > 0.5 and nh < 5 then
					fm += (rise - 0.5) * 1.5 * dt
				end
				if nh < 0.5 and sp > 2.2 then
					fm += (sp - 2.2) * 0.55 * dt
				end
				if fm > 1 then fm = 1 end
				energy += sp * min(nh, 1)
			end
			wf(foam2, o, fm)
		end
	end
	self.h, self.sed2 = depth2, h
	h = self.h
	self.foam, self.foam2 = foam2, foam
	self.energy = energy / (n * n)

	-- 4. drive the edges from the open sea
	if target then
		local band = 10
		for j = 0, n - 1 do
			local ej = min(j, n - 1 - j)
			for i = 0, n - 1 do
				local e = min(ej, min(i, n - 1 - i))
				if e < band then
					local o = (j * n + i) * 4
					local z = rf(bed, o)
					if z < -0.6 then
						local coast = rf(self.coast, o)
						local s = target(self.x0 + i, self.z0 + j, coast)
						local w = (1 - e / band)
						w = w * w * min(1, (-0.6 - z) * 0.7)
						local hc = rf(h, o)
						local want = max(0, s - z - rf(self.rock, o))
						if e > 0 then w *= min(1, dt * 14) end
						wf(h, o, hc + (want - hc) * w)
						if e == 0 then
							wf(self.u, o, rf(self.u, o) * 0.9)
							wf(self.v, o, rf(self.v, o) * 0.9)
						end
					end
				end
			end
		end
	end
end

-- Erosion/deposition for every `stride`-th row starting at `phase`; returns nothing,
-- calls add(x, z, dy) for each changed cell so the caller edits the real sand.
function ShallowWater.erode(self: ShallowWater, dt: number, phase: number, stride: number, add: (number, number, number) -> (), rest: ((number, number) -> number)?)
	local n, h, u, v, sed, bed = self.n, self.h, self.u, self.v, self.sed, self.bed
	local n4 = n * 4
	for j = 2 + phase, n - 3, stride do
		for i = 2, n - 3 do
			local o = (j * n + i) * 4
			local s = rf(sed, o)
			local hc = rf(h, o)
			if (hc > 0.01 or s > 0) and hc < 3 and rf(self.rock, o) == 0 then
				local cu = 0.5 * (rf(u, o) + rf(u, o - 4))
				local cv = 0.5 * (rf(v, o) + rf(v, o - n4))
				local sp = sqrt(cu * cu + cv * cv)
				local z = rf(bed, o)
				-- loose, humped sand goes first: curvature of the bed
				local lap = 0.25 * (rf(bed, o + 4) + rf(bed, o - 4) + rf(bed, o + n4) + rf(bed, o - n4)) - z
				local cap = 0
				if hc > 0.01 and sp > 1.4 then
					cap = min(0.05, (sp - 1.4) * 0.006 * min(1, hc * 5)) * clamp(1 - lap * 5, 0, 3)
					if rest then -- scoured sand gets firmer the deeper it is cut, piled sand is loose: the beach finds a balance
						cap *= clamp(1 + (z - rest(self.x0 + i, self.z0 + j)) * 2.5, 0, 2.5)
					end
				end
				local dz
				if cap > s then
					dz = -(cap - s) * min(1, dt * 1.6)
				else
					dz = (s - cap) * min(1, dt * 1.1)
				end
				-- moving water also planes the bed smooth
				local plane = if hc > 0.01 then clamp(lap * min(0.3, sp * 0.05) * dt, -0.02, 0.02) else 0
				wf(sed, o, s - dz)
				if plane ~= 0 then
					-- take the planed sand from / give it to the suspended load so volume is conserved
					local s2 = rf(sed, o) - plane
					if s2 < 0 then
						plane += s2
						s2 = 0
					end
					wf(sed, o, s2)
				end
				local d = dz + plane
				if abs(d) > 1e-5 then
					wf(bed, o, z + d)
					add(self.x0 + i, self.z0 + j, d)
				end
				-- suspended sand drifts with the current: hand a share to the downstream cell
				local s3 = rf(sed, o)
				if s3 > 1e-5 and sp > 0.2 then
					local share = s3 * min(0.4, sp * dt)
					local d2 = if abs(cu) > abs(cv) then (if cu > 0 then o + 4 else o - 4) else (if cv > 0 then o + n4 else o - n4)
					wf(sed, o, s3 - share)
					wf(sed, d2, rf(sed, d2) + share)
				end
			end
		end
	end
end

function ShallowWater.contains(self: ShallowWater, x: number, z: number): boolean
	local i, j = x - self.x0, z - self.z0
	return i >= 1 and j >= 1 and i <= self.n - 2 and j <= self.n - 2
end

-- depth, surface height, velocity x, velocity z at a world point inside the window
function ShallowWater.query(self: ShallowWater, x: number, z: number): (number, number, number, number)
	local n = self.n
	local fx, fz = x - self.x0, z - self.z0
	local d = sample(self.h, n, fx, fz)
	local b = sample(self.bed, n, fx, fz) + sample(self.rock, n, fx, fz)
	return d, b + d, sample(self.u, n, fx - 0.5, fz), sample(self.v, n, fx, fz - 0.5)
end

-- Something hit or pushed the water. Moves volume from the middle to a ring (no water is created).
function ShallowWater.splash(self: ShallowWater, x: number, z: number, r: number, amount: number, vx: number?, vz: number?)
	local n, h = self.n, self.h
	local ci, cj = x - self.x0, z - self.z0
	local R = r * 2.2 + 1
	local i0, i1 = max(1, floor(ci - R)), min(n - 2, math.ceil(ci + R))
	local j0, j1 = max(1, floor(cj - R)), min(n - 2, math.ceil(cj + R))
	local taken, weight = 0, 0
	for pass = 1, 2 do
		for j = j0, j1 do
			for i = i0, i1 do
				local q = sqrt((i - ci) ^ 2 + (j - cj) ^ 2)
				local o = (j * n + i) * 4
				local hc = rf(h, o)
				if hc > 0.03 then
					if q < r + 0.5 then
						if pass == 1 then
							local t = min(hc * 0.6, amount * (1 - q / (r + 0.5)))
							wf(h, o, hc - t)
							taken += t
							if vx then
								wf(self.u, o, rf(self.u, o) + vx * 0.35)
								wf(self.v, o, rf(self.v, o) + (vz or 0) * 0.35)
							end
							wf(self.foam, o, min(1, rf(self.foam, o) + amount * 0.9))
						end
					elseif q < R then
						local w = R - q
						if pass == 1 then
							weight += w
						elseif weight > 0 then
							wf(h, o, hc + taken * w / weight)
						end
					end
				end
			end
		end
		if pass == 1 and weight == 0 then
			-- nowhere to push it: put it back in the middle
			local o = (clamp(floor(cj + 0.5), 1, n - 2) * n + clamp(floor(ci + 0.5), 1, n - 2)) * 4
			wf(h, o, rf(h, o) + taken)
			return
		end
	end
end

function ShallowWater.volume(self: ShallowWater): number
	local s = 0
	for k = 0, self.n * self.n - 1 do
		s += rf(self.h, k * 4)
	end
	return s
end

return ShallowWater
