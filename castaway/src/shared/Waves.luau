--!strict
--!native
--!optimize 2
-- Analytic sea state. Open-ocean swell far out; near the island, surf that wraps to face the beach.
-- The shallow-water sim takes over from this near the player.
local Config = require(script.Parent.Config)
local Island = require(script.Parent.Island)
local Noise = require(script.Parent.Noise)

local Waves = {}
local TAU = math.pi * 2
local sin, cos, sqrt, exp = math.sin, math.cos, math.sqrt, math.exp
local smooth = Noise.smooth

type Swell = { kx: number, kz: number, w: number, a: number, p: number }
local swells: { Swell } = {}
do
	local g = Config.WaterGravity
	for i, s in { { 96, 0.0, 1 }, { 61, 0.35, 0.62 }, { 43, -0.42, 0.42 }, { 27, 0.8, 0.2 }, { 17, -0.9, 0.12 } } do
		local k = TAU / s[1]
		local a = 0.6 + s[2]
		swells[i] = { kx = cos(a) * k, kz = sin(a) * k, w = sqrt(g * k), a = s[3] * 0.5 * Config.SwellHeight, p = i * 1.93 }
	end
end

local SURF_K = TAU / 58
local SURF_W = TAU / Config.SurfPeriod

-- Surface height above sea level. `coast` = Island.coast(x,z) (cache it; it is static)
function Waves.height(x: number, z: number, t: number, coast: number, fade: number?): number
	local off = -coast
	local swell = smooth(40, 130, off) * (fade or 1)
	local y = 0
	if swell > 0 then
		for _, s in swells do
			y += s.a * sin(x * s.kx + z * s.kz - s.w * t + s.p)
		end
		y *= swell
	end
	local surf = smooth(-4, 14, off) * (1 - smooth(95, 170, off)) * (fade or 1)
	if surf > 0 then
		-- sets: groups of bigger waves, drifting along the shore
		local group = 0.72 + 0.45 * sin(t * 0.11 + x * 0.012) * sin(t * 0.067 - z * 0.015 + 1.7)
		local ph = off * SURF_K + t * SURF_W + 1.1 * math.noise(x * 0.012, z * 0.012, 5.5)
		-- peaky crests, flat troughs, growing as they shoal
		local s = sin(ph)
		local crest = exp(2.2 * (s - 1)) - 0.33
		y += Config.SurfHeight * 1.5 * surf * group * crest * (1.25 - 0.45 * smooth(20, 95, off))
	end
	return y
end

function Waves.coast(x: number, z: number): number
	return Island.coast(x, z)
end

return Waves
