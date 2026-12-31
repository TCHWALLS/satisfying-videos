--!strict
--!native
--!optimize 2
-- Analytic island: a sand cay with a shallow shelf, berm, wind-blown dunes and a wooded interior.
local Config = require(script.Parent.Config)
local Noise = require(script.Parent.Noise)

local fbm, smooth = Noise.fbm, Noise.smooth
local mnoise = math.noise

local Island = {}

local seed = Config.Seed
local ox, oz = (seed * 0.137) % 97 + 0.31, (seed * 0.071) % 89 + 0.77

-- Signed distance-like value: >0 inland, <0 offshore, in studs.
function Island.coast(x: number, z: number): number
	local r = math.sqrt(x * x + z * z)
	local inv = if r > 1e-3 then 1 / r else 0
	local cx, cz = x * inv, z * inv
	local radius = 158
		+ 34 * mnoise(cx * 1.1 + ox, cz * 1.1 + oz, 0.5)
		+ 15 * mnoise(cx * 2.7 + ox, cz * 2.7 + oz, 4.5)
	-- A sheltered cove bitten out of one side
	local ang = cx * 0.83 + cz * 0.557
	radius -= 46 * smooth(0.8, 1, ang)
	local d = radius - r
	return d + 7 * mnoise(x * 0.021 + ox, z * 0.021 + oz, 2.5) + 1.6 * mnoise(x * 0.09, z * 0.09, ox)
end
local coast = Island.coast

function Island.height(x: number, z: number): number
	local d = coast(x, z)
	local h
	if d < 0 then
		local s = -d
		h = -s * 0.062 - 0.0009 * s * s -- gentle shelf, then falling away
		h += 1.1 * math.exp(-((s - 46) / 13) ^ 2) -- sandbar: this is where the surf stands up
		if h < -34 then
			h = -34
		end
		h += fbm(x * 0.05, z * 0.05, oz, 3) * math.min(s * 0.03, 0.9)
	else
		h = d * 0.075 * (1 - smooth(16, 60, d) * 0.6)
		h += 0.35 * math.exp(-((d - 24) / 5) ^ 2) -- storm berm
		local dune = smooth(26, 58, d)
		-- asymmetric dunes: gentle windward, steep lee
		local w = fbm(x * 0.017 + ox, z * 0.017, 1.5, 3)
		local ridge = 1 - math.abs(fbm(x * 0.026 + w * 0.9, z * 0.045 + ox, 8.5, 3)) * 2
		h += dune * (1.3 + 2.3 * w + 2.4 * ridge * ridge)
		h += smooth(70, 150, d) * (4 + 7 * fbm(x * 0.009, z * 0.009, ox, 3))
	end
	-- Trampled / wind-scoured unevenness that catches low sun
	local dry = smooth(8, 26, d)
	h += dry * (0.13 * fbm(x * 0.19, z * 0.19, 3.5, 2) + 0.05 * mnoise(x * 0.61, z * 0.61, 9.5))
	return h
end

-- 0 bare sand .. 1 forest floor
function Island.soil(x: number, z: number): number
	local d = coast(x, z)
	return smooth(46, 84, d + 16 * fbm(x * 0.03, z * 0.03, oz + 5, 3))
end

return Island
