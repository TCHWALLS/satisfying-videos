--!strict
--!native
--!optimize 2
local Noise = {}

local mnoise, floor = math.noise, math.floor

function Noise.fbm(x: number, y: number, z: number, octaves: number): number
	local sum, amp, norm = 0, 1, 0
	for _ = 1, octaves do
		sum += mnoise(x, y, z) * amp
		norm += amp
		amp *= 0.5
		x, y, z = x * 2.03 + 11.7, y * 2.03 + 3.1, z * 2.03 + 7.9
	end
	return sum / norm
end

function Noise.smooth(a: number, b: number, x: number): number
	local t = math.clamp((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

function Noise.lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end

-- Integer hash -> [0,1)
function Noise.hash(x: number, y: number, seed: number): number
	local h = bit32.bxor((x * 374761393) % 4294967296, (y * 668265263) % 4294967296, (seed * 974634777) % 4294967296)
	h = bit32.bxor(h, bit32.rshift(h, 13))
	h = (bit32.band(h, 0xFFFF) * 60493 + bit32.lshift(bit32.band(bit32.rshift(h, 16) * 60493, 0xFFFF), 16)) % 4294967296
	h = bit32.bxor(h, bit32.rshift(h, 16))
	return h / 4294967296
end
local hash = Noise.hash

-- Value noise that repeats every (px, py) lattice cells, for seamless textures. Range -1..1
function Noise.tile(x: number, y: number, px: number, py: number, seed: number): number
	local ix, iy = floor(x), floor(y)
	local fx, fy = x - ix, y - iy
	local ux = fx * fx * fx * (fx * (fx * 6 - 15) + 10)
	local uy = fy * fy * fy * (fy * (fy * 6 - 15) + 10)
	local x0, x1 = ix % px, (ix + 1) % px
	local y0, y1 = iy % py, (iy + 1) % py
	local a, b = hash(x0, y0, seed), hash(x1, y0, seed)
	local c, d = hash(x0, y1, seed), hash(x1, y1, seed)
	local top = a + (b - a) * ux
	local bottom = c + (d - c) * ux
	return (top + (bottom - top) * uy) * 2 - 1
end
local tile = Noise.tile

-- u, v in 0..1; fx, fy = base lattice frequency (integers)
function Noise.tileFbm(u: number, v: number, fx: number, fy: number, octaves: number, seed: number): number
	local sum, amp, norm = 0, 1, 0
	for o = 1, octaves do
		sum += tile(u * fx, v * fy, fx, fy, seed + o * 17) * amp
		norm += amp
		amp *= 0.5
		fx *= 2
		fy *= 2
	end
	return sum / norm
end

-- Tileable Worley. Returns nearest and second nearest distance, and the cell's random id
function Noise.cells(u: number, v: number, f: number, seed: number): (number, number, number)
	local x, y = u * f, v * f
	local ix, iy = floor(x), floor(y)
	local d1, d2, id = 9, 9, 0
	for oy = -1, 1 do
		for ox = -1, 1 do
			local cx, cy = ix + ox, iy + oy
			local wx, wy = cx % f, cy % f
			local h = hash(wx, wy, seed)
			local dx = cx + h - x
			local dy = cy + hash(wx, wy, seed + 91) - y
			local d = dx * dx + dy * dy
			if d < d1 then
				d2 = d1
				d1 = d
				id = h
			elseif d < d2 then
				d2 = d
			end
		end
	end
	return math.sqrt(d1), math.sqrt(d2), id
end

return Noise
