--!strict
--!native
--!optimize 2
-- A first-person hand and forearm grown from a signed-distance skeleton, then skinned.
-- Rest pose, right hand: wrist at origin, fingers along -Z, palm facing -Y, thumb toward -X.
local MeshData = require(script.Parent.MeshData)
local Noise = require(script.Parent.Noise)

local Hand = {}
type Mesh = MeshData.MeshData
local V3 = Vector3.new

-- base position, segment lengths, radii (base, tip), splay (radians, + is toward thumb)
Hand.fingers = {
	{ base = V3(-0.118, 0.008, -0.335), len = { 0.150, 0.092, 0.074 }, r = { 0.0375, 0.0265 }, splay = 0.075 }, -- index
	{ base = V3(-0.040, 0.016, -0.352), len = { 0.165, 0.104, 0.078 }, r = { 0.0385, 0.0270 }, splay = 0.012 }, -- middle
	{ base = V3(0.036, 0.010, -0.338), len = { 0.152, 0.096, 0.076 }, r = { 0.0365, 0.0258 }, splay = -0.05 }, -- ring
	{ base = V3(0.103, -0.004, -0.305), len = { 0.118, 0.070, 0.064 }, r = { 0.0325, 0.0228 }, splay = -0.13 }, -- little
	{ base = V3(-0.085, -0.028, -0.085), len = { 0.160, 0.118, 0.090 }, r = { 0.0520, 0.0310 }, splay = 0 }, -- thumb
}
-- the thumb leaves the palm at its own angle
local THUMB_DIR = V3(-0.68, -0.2, -0.7).Unit
local THUMB_AXIS = THUMB_DIR:Cross(V3(0.45, -0.85, -0.1)).Unit

Hand.ELBOW = V3(0, 0, 0.98)

export type Pose = { { number } } -- [finger][joint] = curl in radians

function Hand.pose(curl: number, spread: number?): Pose
	local s = spread or 0
	local p = {}
	for f = 1, 5 do
		p[f] = if f == 5 then { curl * 0.45, curl * 0.5, curl * 0.6, s } else { curl * 0.95, curl * 1.15, curl * 0.75, s }
	end
	return p
end

-- World-of-the-hand transforms of each finger joint for a pose: [finger][1..4] (4 = tip)
function Hand.joints(pose: Pose): { { CFrame } }
	local out = {}
	for f, d in Hand.fingers do
		local q = pose[f]
		local cf
		if f == 5 then
			cf = CFrame.lookAt(d.base, d.base + THUMB_DIR, -THUMB_AXIS:Cross(THUMB_DIR))
			-- opposition: swing across the palm as it curls
			cf = CFrame.new(d.base) * CFrame.fromAxisAngle(V3(0, 0, -1), -(q[4] or 0) * 0.5) * cf.Rotation
		else
			cf = CFrame.new(d.base) * CFrame.Angles(0, d.splay * (1 + (q[4] or 0)), 0)
		end
		local chain = {}
		for j = 1, 3 do
			cf *= CFrame.Angles(-q[j], 0, 0)
			chain[j] = cf
			cf *= CFrame.new(0, 0, -d.len[j])
		end
		chain[4] = cf
		out[f] = chain
	end
	return out
end

local function capsule(p: Vector3, a: Vector3, b: Vector3, ra: number, rb: number): number
	local ab = b - a
	local t = math.clamp((p - a):Dot(ab) / ab:Dot(ab), 0, 1)
	return (p - a - ab * t).Magnitude - (ra + (rb - ra) * t)
end

local function smin(a: number, b: number, k: number): number
	local h = math.max(k - math.abs(a - b), 0) / k
	return math.min(a, b) - h * h * k * 0.25
end

local REST: { { CFrame } }

local function fingerSdf(p: Vector3, f: number): number
	local d = Hand.fingers[f]
	local j = REST[f]
	local r0, r3 = d.r[1], d.r[2]
	local r1, r2 = r0 + (r3 - r0) * 0.38, r0 + (r3 - r0) * 0.7
	local tip = j[4].Position + j[3].LookVector * -r3 * 0.9
	local a = capsule(p, j[1].Position, j[2].Position, r0, r1 * 0.97)
	local b = capsule(p, j[2].Position, j[3].Position, r1 * 1.04, r2 * 0.97)
	local c = capsule(p, j[3].Position, tip, r2 * 1.03, r3)
	local s = smin(smin(a, b, 0.018), c, 0.015)
	-- nail: a shallow plate on the back of the tip
	local l = j[3]:PointToObjectSpace(p)
	local up = l.Y
	if up > 0 then
		local nz = (l.Z + d.len[3] * 0.72) / (d.len[3] * 0.36)
		local nx = l.X / (r3 * 0.74)
		local q = nx * nx + nz * nz
		if q < 1 then
			s -= 0.0035 * math.min(1, (1 - q) * 5)
		end
	end
	return s
end

local function palmSdf(p: Vector3): number
	-- metacarpals fused into a flattened slab, plus thenar and hypothenar pads
	local s = 9
	for f = 1, 4 do
		local b = Hand.fingers[f].base
		s = smin(s, capsule(p, V3(b.X * 0.62, 0.004, -0.03), b, 0.066, 0.045), 0.05)
	end
	s = smin(s, capsule(p, V3(-0.055, -0.028, -0.07), V3(-0.105, -0.034, -0.205), 0.058, 0.046), 0.05)
	s = smin(s, capsule(p, V3(0.066, -0.026, -0.06), V3(0.082, -0.022, -0.235), 0.05, 0.04), 0.045)
	-- web of the thumb
	s = smin(s, capsule(p, V3(-0.12, -0.02, -0.16), V3(-0.115, -0.004, -0.27), 0.032, 0.03), 0.06)
	-- hollow of the palm
	local hollow = (p - V3(-0.012, -0.098, -0.205)).Magnitude - 0.055
	return math.max(s, -hollow) + 0
end

local function armSdf(p: Vector3): number
	-- oval wrist swelling into the forearm: one continuous taper, so no lumps
	local z = math.clamp(p.Z, -0.02, 1)
	local r = 0.074 + 0.056 * Noise.smooth(0.06, 0.6, z) - 0.012 * Noise.smooth(0.65, 1, z)
	local flat = 1.2 - 0.14 * Noise.smooth(0, 0.5, z)
	local s = math.sqrt((p.X * (2.05 - flat)) ^ 2 + (p.Y * flat) ^ 2 + (p.Z - z) ^ 2) - r
	-- ulna bump
	return smin(s, (p - V3(0.062, 0.05, 0.045)).Magnitude - 0.024, 0.04)
end

local function sdf(p: Vector3): (number, number)
	local best, id = 9, 0
	local s = palmSdf(p)
	for f = 1, 5 do
		local b = Hand.fingers[f].base
		if (p - b).Magnitude < 0.5 then
			local d = fingerSdf(p, f)
			if d < best then
				best, id = d, f
			end
			-- fingers blend into the palm, never into each other
			s = if d < s then smin(d, s, 0.03) else smin(s, d, 0.03)
		end
	end
	s = smin(s, armSdf(p), 0.07)
	-- tendons and creases
	if p.Z < 0.05 and p.Z > -0.36 and p.Y > 0.02 then
		s += 0.0022 * math.cos((p.X + 0.12) * 82) * Noise.smooth(-0.05, -0.2, p.Z)
	end
	return s, if best < s + 0.02 then id else 0
end

export type Skinned = {
	mesh: Mesh,
	bone: { { number } }, -- [vertex] = {finger, jointA, jointB, weightB} ; finger 0 = palm(0)/forearm(1) blend
}

-- Naive surface nets over the SDF.
function Hand.build(voxel: number, progress: (() -> ())?): Skinned
	REST = Hand.joints(Hand.pose(0))
	local lo, hi = V3(-0.42, -0.24, -0.76), V3(0.24, 0.2, 1.0)
	local nx, ny, nz = math.ceil((hi.X - lo.X) / voxel), math.ceil((hi.Y - lo.Y) / voxel), math.ceil((hi.Z - lo.Z) / voxel)
	local sx, sxy = nx + 1, (nx + 1) * (ny + 1)
	local g = buffer.create(sxy * (nz + 1) * 4)
	for k = 0, nz do
		for j = 0, ny do
			for i = 0, nx do
				buffer.writef32(g, (k * sxy + j * sx + i) * 4, (sdf(lo + V3(i, j, k) * voxel)))
			end
		end
		if progress then
			progress()
		end
	end
	local function at(i: number, j: number, k: number): number
		return buffer.readf32(g, (k * sxy + j * sx + i) * 4)
	end
	local m = MeshData.new()
	local ids: { [number]: number } = {}
	for k = 0, nz - 1 do
		for j = 0, ny - 1 do
			for i = 0, nx - 1 do
				local sum, count = Vector3.zero, 0
				local function edge(ax: number, ay: number, az: number, bx: number, by: number, bz: number)
					local a, b = at(i + ax, j + ay, k + az), at(i + bx, j + by, k + bz)
					if (a < 0) ~= (b < 0) then
						local t = a / (a - b)
						sum += V3(ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t)
						count += 1
					end
				end
				edge(0, 0, 0, 1, 0, 0) edge(0, 1, 0, 1, 1, 0) edge(0, 0, 1, 1, 0, 1) edge(0, 1, 1, 1, 1, 1)
				edge(0, 0, 0, 0, 1, 0) edge(1, 0, 0, 1, 1, 0) edge(0, 0, 1, 0, 1, 1) edge(1, 0, 1, 1, 1, 1)
				edge(0, 0, 0, 0, 0, 1) edge(1, 0, 0, 1, 0, 1) edge(0, 1, 0, 0, 1, 1) edge(1, 1, 0, 1, 1, 1)
				if count > 0 then
					ids[k * sxy + j * sx + i] = m:vert(lo + (V3(i, j, k) + sum / count) * voxel)
				end
			end
		end
	end
	for k = 1, nz - 1 do
		for j = 1, ny - 1 do
			for i = 1, nx - 1 do
				local a = at(i, j, k) < 0
				local o = k * sxy + j * sx + i
				if a ~= (at(i + 1, j, k) < 0) then
					local q = { ids[o - sx - sxy], ids[o - sxy], ids[o], ids[o - sx] }
					if a then m:quad(q[1], q[2], q[3], q[4]) else m:quad(q[4], q[3], q[2], q[1]) end
				end
				if a ~= (at(i, j + 1, k) < 0) then
					local q = { ids[o - 1 - sxy], ids[o - 1], ids[o], ids[o - sxy] }
					if a then m:quad(q[1], q[2], q[3], q[4]) else m:quad(q[4], q[3], q[2], q[1]) end
				end
				if a ~= (at(i, j, k + 1) < 0) then
					local q = { ids[o - 1 - sx], ids[o - sx], ids[o], ids[o - 1] }
					if a then m:quad(q[1], q[2], q[3], q[4]) else m:quad(q[4], q[3], q[2], q[1]) end
				end
			end
		end
	end
	-- normals from the field itself: smoother than from triangles
	local e = voxel * 0.6
	for i, p in m.p do
		m.n[i] = V3(
			(sdf(p + V3(e, 0, 0))) - (sdf(p - V3(e, 0, 0))),
			(sdf(p + V3(0, e, 0))) - (sdf(p - V3(0, e, 0))),
			(sdf(p + V3(0, 0, e))) - (sdf(p - V3(0, 0, e)))
		).Unit
	end

	-- skin weights and colour
	local bone = table.create(#m.p)
	for i, p in m.p do
		local _, f = sdf(p)
		local col = Vector3.one * (0.96 + 0.05 * Noise.fbm(p.X * 14, p.Y * 14, p.Z * 7, 3))
		if p.Y < 0 and p.Z < 0.02 then
			col *= V3(1.04, 0.95, 0.92) -- palm runs pinker
		end
		if f == 0 then
			bone[i] = { 0, 0, 1, Noise.smooth(-0.03, 0.09, p.Z) }
		else
			local d = Hand.fingers[f]
			local l = REST[f][1]:PointToObjectSpace(p)
			local along = -l.Z
			local soft = 0.028
			local a, b, w = 1, 2, 0
			if along < d.len[1] * 0.5 then
				a, b = 0, 1
				w = Noise.smooth(-soft * 1.3, soft * 1.3, along)
			elseif along < d.len[1] + d.len[2] * 0.5 then
				a, b = 1, 2
				w = Noise.smooth(-soft, soft, along - d.len[1])
			else
				a, b = 2, 3
				w = Noise.smooth(-soft, soft, along - d.len[1] - d.len[2])
			end
			bone[i] = { f, a, b, w }
			-- knuckles and tips flush, nails paler
			local knuckle = math.exp(-((along - d.len[1]) / 0.022) ^ 2) + math.exp(-((along - d.len[1] - d.len[2]) / 0.018) ^ 2)
			local up = REST[f][3]:PointToObjectSpace(p)
			if up.Y > 0 then
				col *= V3(1, 1 - 0.09 * knuckle, 1 - 0.1 * knuckle)
				local nzq = (up.Z + d.len[3] * 0.72) / (d.len[3] * 0.36)
				local nxq = up.X / (d.r[2] * 0.74)
				if nxq * nxq + nzq * nzq < 1 then
					col = V3(1.1, 0.98, 0.95)
				end
			end
			col *= V3(1, 1 - 0.07 * Noise.smooth(0.7, 1, along / (d.len[1] + d.len[2] + d.len[3])), 1)
		end
		m.c[i] = Color3.new(math.clamp(col.X, 0, 1), math.clamp(col.Y, 0, 1), math.clamp(col.Z, 0, 1))
		-- cylindrical-ish UVs are plenty for fine skin grain
		m.uv[i] = Vector2.new((p.X + p.Y * 0.8) * 2.6, p.Z * 2.6)
	end
	return { mesh = m, bone = bone }
end

-- Elbow to shoulder, along +Y from -0.5 to 0.5 (stretched to fit). Only ever glimpsed on a long reach,
-- but without it the forearm would end in mid-air.
function Hand.upperArm(): Mesh
	local m = MeshData.new()
	local RINGS, SIDES = 14, 18
	for i = 0, RINGS do
		local t = i / RINGS
		local y = t - 0.5
		local r = 0.121 + 0.05 * Noise.smooth(0, 0.75, t)
		if t < 0.12 then -- round the elbow off
			r *= math.sqrt(math.max(0, 1 - (1 - t / 0.12) ^ 2))
		end
		for k = 0, SIDES do
			local a = k / SIDES * math.pi * 2
			local out = V3(math.cos(a), 0, math.sin(a))
			m:vert(out * r + V3(0, y, 0), (out + V3(0, if t < 0.12 then -(1 - t / 0.12) * 2 else -0.1, 0)).Unit, Vector2.new(k / SIDES * 2, t * 2.6), Color3.new(0.97, 0.97, 0.97))
		end
	end
	for i = 0, RINGS - 1 do
		for k = 1, SIDES do
			local a = i * (SIDES + 1) + k
			m:quad(a, a + SIDES + 1, a + SIDES + 2, a + 1)
		end
	end
	return m
end

-- Linear-blend skinning. forearm = transform of the forearm relative to the hand (bend at the wrist).
-- mirror = true makes a left hand. Writes into outP / outN.
function Hand.skin(s: Skinned, pose: Pose, forearm: CFrame, mirror: boolean, outP: { Vector3 }, outN: { Vector3 })
	local joints = Hand.joints(pose)
	local xf: { { CFrame } } = {}
	for f = 1, 5 do
		xf[f] = {}
		for j = 1, 3 do
			xf[f][j] = joints[f][j] * REST[f][j]:Inverse()
		end
	end
	local P, N, B = s.mesh.p, s.mesh.n, s.bone
	local flip = V3(-1, 1, 1)
	for i = 1, #P do
		local p, n, b = P[i], N[i], B[i]
		local f, w = b[1], b[4]
		local rp, rn = p, n
		if f == 0 then
			if w > 0 then
				rp = p:Lerp(forearm * p, w)
				rn = n:Lerp(forearm:VectorToWorldSpace(n), w)
			end
		else
			local x = xf[f]
			if b[2] > 0 then
				rp = x[b[2]] * p
				rn = x[b[2]]:VectorToWorldSpace(n)
			end
			if w > 0 then
				local cb = x[b[3]]
				rp = rp:Lerp(cb * p, w)
				rn = rn:Lerp(cb:VectorToWorldSpace(n), w)
			end
		end
		if mirror then
			rp *= flip
			rn *= flip
		end
		outP[i] = rp
		outN[i] = rn
	end
end

-- Curl every finger until it meets the object. inside(p) > 0 means p (hand space) is within the object.
function Hand.wrap(inside: (Vector3) -> number, maxCurl: number): Pose
	local pose = Hand.pose(0)
	local limit = { 1.5, 1.7, 1.15 }
	for f = 1, 5 do
		local d = Hand.fingers[f]
		local k = if f == 5 then 0.62 else 1
		-- open slightly past straight so big rocks can be cupped
		local open = -0.32
		for j = 1, 3 do
			pose[f][j] = if j == 1 then open else 0
		end
		local function touching(joint: number): boolean
			local js = Hand.joints(pose)[f]
			for s = joint, 3 do
				for q = 1, 2 do
					local pad = js[s] * V3(0, -(d.r[1] + (d.r[2] - d.r[1]) * s / 3) * 0.86, -d.len[s] * q / 2)
					if inside(pad) > 0 then
						return true
					end
				end
			end
			return false
		end
		for j = 1, 3 do
			local a = pose[f][j]
			local top = limit[j] * k * maxCurl
			while a < top do
				pose[f][j] = a + 0.05
				if touching(j) then
					pose[f][j] = a
					break
				end
				a += 0.05
			end
		end
	end
	return pose
end

return Hand
