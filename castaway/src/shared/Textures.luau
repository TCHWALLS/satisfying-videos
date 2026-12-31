--!strict
--!native
--!optimize 2
-- Seamless PBR texture sets computed as raw RGBA buffers. Colour maps stay near-neutral so mesh
-- vertex colours can tint them. Each painter returns height (0..1), r, g, b (0..1), roughness, alpha.
local Config = require(script.Parent.Config)
local Noise = require(script.Parent.Noise)

local Textures = {}
local wu8, wu32 = buffer.writeu8, buffer.writeu32
local tile, tfbm, hash, cells, smooth = Noise.tile, Noise.tileFbm, Noise.hash, Noise.cells, Noise.smooth
local floor, clamp, sin, abs, exp = math.floor, math.clamp, math.sin, math.abs, math.exp
local TAU = math.pi * 2

type Painter = (u: number, v: number, x: number, y: number) -> (number, number, number, number, number, number)
export type Set = { size: number, color: buffer, normal: buffer, rough: buffer }

local painters: { [string]: { paint: Painter, bump: number } } = {}

-- Fine sand: wind ripples with sharp lee faces, coarse grains, shell flecks
painters.sand = {
	bump = 4.2,
	paint = function(u, v, x, y)
		local warp = tfbm(u, v, 3, 3, 4, 11)
		local warp2 = tfbm(u, v, 6, 6, 3, 23)
		local ph = (v * 21 + warp * 0.85 + warp2 * 0.28 + sin(u * TAU) * 0.35) % 1
		local ripple = if ph < 0.68 then smooth(0, 0.68, ph) else 1 - smooth(0.68, 1, ph)
		local strength = smooth(-0.45, 0.35, tfbm(u, v, 2, 2, 3, 5))
		local clump = tfbm(u, v, 40, 40, 3, 7)
		local grain = hash(x, y, 3)
		local g2 = hash(x // 2, y // 2, 9)
		local h = ripple * strength * 0.27 + clump * 0.045 + (grain - 0.5) * 0.06 + (g2 - 0.5) * 0.05
		local tone = 0.9 + 0.045 * warp + 0.035 * clump + (ripple - 0.5) * strength * 0.045
		tone += (grain - 0.5) * 0.12 + (g2 - 0.5) * 0.08
		local r, g, b = tone, tone * 0.985, tone * 0.965
		if g2 > 0.988 then -- dark mineral grains
			r, g, b = r * 0.8, g * 0.78, b * 0.77
		elseif g2 < 0.012 then -- shell
			r, g, b = 1, 0.99, 0.96
		end
		return h, r, g, b, 0.93 - 0.1 * grain, 1
	end,
}

-- Weathered volcanic stone: dark crystalline base, pale lichen crust with crisp edges, pits
painters.rock = {
	bump = 7,
	paint = function(u, v, x, y)
		local big = tfbm(u, v, 3, 3, 5, 41)
		local mid = tfbm(u, v, 9, 9, 4, 43)
		local fine = tfbm(u, v, 48, 48, 2, 47)
		local crust = smooth(-0.02, 0.06, big + mid * 0.55)
		local d1, d2 = cells(u + big * 0.02, v + mid * 0.02, 14, 53)
		local pit = 1 - smooth(0.1, 0.24, d1)
		local crack = 1 - smooth(0.0, 0.035, d2 - d1)
		local grain = hash(x, y, 13)
		local h = 0.5 + big * 0.2 + mid * 0.16 + fine * 0.07 + crust * 0.12 - pit * 0.18 - crack * 0.05 * smooth(0, 0.3, mid) + (grain - 0.5) * 0.04
		local dark = 0.5 + 0.12 * mid + 0.1 * fine + (grain - 0.5) * 0.13
		local pale = 0.75 + 0.12 * mid + 0.08 * fine + (grain - 0.5) * 0.1
		local t = dark + (pale - dark) * crust
		t *= 1 - 0.35 * pit
		if grain > 0.985 then
			t += 0.18
		end
		return h, clamp(t * (0.985 + 0.03 * crust), 0, 1), clamp(t * 0.98, 0, 1), clamp(t * (1.03 - 0.075 * crust), 0, 1), clamp(0.72 + 0.22 * crust + 0.05 * fine, 0, 1), 1
	end,
}

-- Long vertical fibres; used for bark, split wood, driftwood, husk
painters.fiber = {
	bump = 5,
	paint = function(u, v, x, y)
		local warp = tfbm(u, v, 3, 2, 3, 61) * 0.05
		local a = tfbm(u + warp, v, 26, 2, 4, 67)
		local b = tfbm(u + warp, v, 72, 4, 2, 71)
		local split = 1 - smooth(0.0, 0.16, abs(tfbm(u + warp, v, 14, 2, 3, 73)))
		local grain = hash(x, y // 3, 17)
		local h = 0.55 + a * 0.24 + b * 0.16 - split * 0.35 + (grain - 0.5) * 0.05
		local t = 0.82 + a * 0.13 + b * 0.12 - split * 0.4 + (grain - 0.5) * 0.08
		return h, clamp(t, 0, 1), clamp(t * 0.985, 0, 1), clamp(t * 0.96, 0, 1), 0.88 - 0.1 * b, 1
	end,
}

-- Leaf: midrib along v at u = .5, side veins, waxy
painters.leaf = {
	bump = 2.5,
	paint = function(u, v, x, y)
		local d = abs(u - 0.5)
		local rib = exp(-(d / 0.035) ^ 2)
		local vein = (v * 9 + d * 5) % 1
		local side = exp(-((vein - 0.5) / 0.1) ^ 2) * (1 - rib) * smooth(0.5, 0.3, d)
		local mott = tfbm(u, v, 8, 8, 4, 83)
		local edge = smooth(0.42, 0.5, d)
		local t = 0.86 + mott * 0.13 + rib * 0.16 + side * 0.09 - edge * 0.12
		local yellow = 0.06 * edge + 0.05 * math.max(0, mott)
		return 0.5 + rib * 0.35 + side * 0.12 + mott * 0.05, clamp(t + yellow, 0, 1), clamp(t, 0, 1), clamp(t * 0.93 - yellow, 0, 1), clamp(0.46 + 0.14 * mott + 0.1 * edge, 0, 1), 1
	end,
}

painters.skin = {
	bump = 1.8,
	paint = function(u, v, x, y)
		local d1, d2 = cells(u, v, 58, 97)
		local line = 1 - smooth(0.02, 0.2, d2 - d1)
		local mott = tfbm(u, v, 5, 5, 4, 101)
		local vein = smooth(0.1, 0.0, abs(tfbm(u, v, 3, 2, 2, 103)))
		local t = 0.93 + mott * 0.05 - line * 0.05
		return 0.6 - line * 0.3 + mott * 0.06, clamp(t + 0.02 * mott, 0, 1), clamp(t - 0.03 * mott - 0.012 * vein, 0, 1), clamp(t - 0.025 * mott, 0, 1), clamp(0.56 + 0.12 * line + 0.06 * mott, 0, 1), 1
	end,
}

-- Sea foam: ragged lace of bubbles, transparent in the holes
painters.foam = {
	bump = 3,
	paint = function(u, v, x, y)
		local wx, wy = tfbm(u, v, 5, 5, 3, 107) * 0.045, tfbm(u, v, 5, 5, 3, 109) * 0.045
		local a1, a2 = cells(u + wx, v + wy, 11, 113)
		local b1, b2 = cells(u + wx, v + wy, 27, 127)
		local lace = 1 - smooth(0.03, 0.3, a2 - a1)
		local lace2 = 1 - smooth(0.03, 0.34, b2 - b1)
		local cloud = tfbm(u, v, 4, 4, 4, 131)
		local bubble = hash(x // 2, y // 2, 19)
		local a = clamp(lace * 0.75 + lace2 * 0.45 + cloud * 0.55 + (bubble - 0.5) * 0.3, 0, 1)
		return a, 1, 1, 1, 0.75, clamp(a, 0, 1)
	end,
}

function Textures.names(): { string }
	return { "sand", "rock", "fiber", "leaf", "skin", "foam" }
end

-- Heavy: call step() between rows so a loading screen can breathe.
function Textures.make(name: string, size: number, step: (() -> ())?): Set
	local p = painters[name]
	local paint = p.paint
	local bytes = size * size * 4
	local color, normal, rough = buffer.create(bytes), buffer.create(bytes), buffer.create(bytes)
	local height = buffer.create(bytes)
	for y = 0, size - 1 do
		for x = 0, size - 1 do
			local h, r, g, b, ro, a = paint((x + 0.5) / size, (y + 0.5) / size, x, y)
			local o = (y * size + x) * 4
			buffer.writef32(height, o, h)
			wu32(color, o, floor(clamp(r, 0, 1) * 255 + 0.5) + floor(clamp(g, 0, 1) * 255 + 0.5) * 256 + floor(clamp(b, 0, 1) * 255 + 0.5) * 65536 + floor(clamp(a, 0, 1) * 255 + 0.5) * 16777216)
			local q = floor(clamp(ro, 0, 1) * 255 + 0.5)
			wu32(rough, o, q * 65793 + 4278190080)
		end
		if step and y % 16 == 0 then
			step()
		end
	end
	Textures.normals(height, normal, size, p.bump * size / 512)
	return { size = size, color = color, normal = normal, rough = rough }
end

function Textures.normals(height: buffer, out: buffer, size: number, bump: number)
	local rf = buffer.readf32
	local flip = if Config.FlipNormalGreen then -1 else 1
	for y = 0, size - 1 do
		local up, down = (y - 1) % size * size, (y + 1) % size * size
		for x = 0, size - 1 do
			local l, r = (x - 1) % size, (x + 1) % size
			local nx = (rf(height, (y * size + l) * 4) - rf(height, (y * size + r) * 4)) * bump
			local ny = (rf(height, (down + x) * 4) - rf(height, (up + x) * 4)) * bump * flip
			local k = 127.5 / math.sqrt(nx * nx + ny * ny + 1)
			local o = (y * size + x) * 4
			wu8(out, o, floor(nx * k + 128))
			wu8(out, o + 1, floor(ny * k + 128))
			wu8(out, o + 2, floor(k + 128))
			wu8(out, o + 3, 255)
		end
	end
end

-- Looping animated ripple normals: a sum of tileable travelling waves with real dispersion
-- (short waves slower), quantised so frame N wraps to frame 0.
function Textures.ripples(size: number, frames: number, step: (() -> ())?): { buffer }
	local waves = {}
	for i = 1, 26 do
		local a = (hash(i, 1, 7) - 0.5) * 2.6 + 0.5
		local k = 2 + floor(i ^ 1.22)
		local kx, ky = math.round(math.cos(a) * k), math.round(math.sin(a) * k)
		if kx == 0 and ky == 0 then
			kx = 1
		end
		local kk = math.sqrt(kx * kx + ky * ky)
		waves[i] = { kx, ky, math.max(1, math.round(math.sqrt(kk) * 0.8)), 0.9 / kk ^ 1.15, hash(i, 2, 7) * TAU }
	end
	-- sin(a+b) split so each wave costs one table lookup per axis
	local out = {}
	local N = 1024
	local lut = table.create(N)
	for i = 1, N do
		lut[i] = sin((i - 1) / N * TAU)
	end
	local height = buffer.create(size * size * 4)
	for f = 0, frames - 1 do
		for y = 0, size - 1 do
			for x = 0, size - 1 do
				local h = 0
				for _, w in waves do
					local ph = (w[1] * x + w[2] * y) / size - w[3] * f / frames + w[5] / TAU
					h += lut[floor((ph - floor(ph)) * N) % N + 1] * w[4]
				end
				buffer.writef32(height, (y * size + x) * 4, h)
			end
		end
		local b = buffer.create(size * size * 4)
		Textures.normals(height, b, size, 0.95 * size / 128)
		out[f + 1] = b
		if step then
			step()
		end
	end
	return out
end

return Textures
