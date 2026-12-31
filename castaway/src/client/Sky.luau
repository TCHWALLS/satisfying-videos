--!strict
-- Sun, air, clouds and lens. Exposure and haze follow the time of day.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")
local Shared = ReplicatedStorage:WaitForChild("Castaway")
local Config = require(Shared.Config)
local Noise = require(Shared.Noise)
local Survival = require(script.Parent.Survival)
local Flora = require(script.Parent.Flora)
local Player = require(script.Parent.Player)
local Water = require(script.Parent.Water)
local Sound = require(script.Parent.Sound)

local Sky = { hour = Config.StartHour, daylight = 1 }
local air: Atmosphere, grade: ColorCorrectionEffect, blur: BlurEffect, focus: DepthOfFieldEffect, clouds: Clouds, bloom: BloomEffect, rays: SunRaysEffect
local surf: Sound?, wind: Sound?

local function make(class: string, props: { [string]: any }, parent: Instance): any
	local i = Instance.new(class)
	for k, v in props do
		(i :: any)[k] = v
	end
	i.Parent = parent
	return i
end

function Sky.build()
	for _, c in Lighting:GetChildren() do
		if c:IsA("PostEffect") or c:IsA("Atmosphere") or c:IsA("Sky") then
			c:Destroy()
		end
	end
	Lighting.LightingStyle = Enum.LightingStyle.Realistic
	Lighting.PrioritizeLightingQuality = true
	Lighting.GlobalShadows = true
	Lighting.EnvironmentDiffuseScale = 1
	Lighting.EnvironmentSpecularScale = 1
	Lighting.GeographicLatitude = 18
	Lighting.Ambient = Color3.new(0, 0, 0)
	make("Sky", { SunAngularSize = 9, MoonAngularSize = 8, StarCount = 5000, CelestialBodiesShown = true }, Lighting)
	air = make("Atmosphere", { Density = 0.27, Offset = 0.1, Glare = 0.2, Haze = 1.2 }, Lighting)
	bloom = make("BloomEffect", { Intensity = 0.35, Size = 28, Threshold = 1.5 }, Lighting)
	rays = make("SunRaysEffect", { Intensity = 0.05, Spread = 0.6 }, Lighting)
	grade = make("ColorCorrectionEffect", { Contrast = 0.06, Saturation = -0.04 }, Lighting)
	blur = make("BlurEffect", { Size = 0 }, Lighting)
	focus = make("DepthOfFieldEffect", { FarIntensity = 0.06, FocusDistance = 12, InFocusRadius = 60, NearIntensity = 0 }, Lighting)
	clouds = make("Clouds", { Cover = 0.52, Density = 0.35, Color = Color3.fromRGB(255, 252, 246) }, Workspace.Terrain)
	surf = Sound.loop("Surf")
	wind = Sound.loop("Wind")
end

local clock = 0
function Sky.update(dt: number)
	clock += dt
	local before = Sky.hour
	-- nights pass a little faster than days
	local rate = 24 / (Config.DayLengthMinutes * 60) * (if Sky.hour > 19.5 or Sky.hour < 5 then 1.6 else 0.86)
	Sky.hour = (Sky.hour + dt * rate) % 24
	if Sky.hour < before then
		Survival.day += 1
	end
	Lighting.ClockTime = Sky.hour
	local h = Sky.hour
	local day = Noise.smooth(5.4, 7.6, h) * (1 - Noise.smooth(17, 18.8, h))
	Sky.daylight = day
	local low = math.exp(-((h - 6.6) / 1.0) ^ 2) + math.exp(-((h - 17.7) / 0.95) ^ 2) -- golden hours
	Lighting.Brightness = 0.6 + 2.7 * day + 0.4 * low
	Lighting.ExposureCompensation = 0.12 * (1 - day) - 0.12 * day + 0.12 * low
	Lighting.OutdoorAmbient = Color3.fromRGB(22, 28, 42):Lerp(Color3.fromRGB(104, 112, 122), day)
	Lighting.ColorShift_Top = Color3.new(0, 0, 0):Lerp(Color3.fromRGB(74, 40, 12), math.min(1, low))
	Lighting.ShadowSoftness = 0.12 + 0.1 * low
	air.Haze = 1.1 + 1.5 * low
	air.Glare = 0.15 + 0.5 * low
	air.Color = Color3.fromRGB(196, 212, 226):Lerp(Color3.fromRGB(255, 206, 158), math.min(1, low))
	air.Decay = Color3.fromRGB(104, 128, 154):Lerp(Color3.fromRGB(190, 110, 76), math.min(1, low))

	-- weather drifts slowly
	local gust = 0.5 + math.noise(clock * 0.013, 3.1) * 0.9
	local speed = 4 + 9 * math.clamp(gust, 0, 1)
	local a = 0.4 + math.noise(clock * 0.004, 8.2)
	Flora.wind = Vector3.new(math.cos(a) * speed, 0, math.sin(a) * speed)
	Workspace.GlobalWind = Flora.wind
	clouds.Cover = 0.5 + 0.16 * math.noise(clock * 0.006, 1.7)

	-- senses
	local under = Player.underwater
	local weak = 1 - math.clamp((Player.strength - 0.25) / 0.6, 0, 1)
	if under then
		air.Density = 0.72
		air.Color = Color3.fromRGB(40, 118, 122)
		air.Decay = Color3.fromRGB(8, 48, 62)
		air.Haze = 6
		blur.Size = 7
		grade.TintColor = Color3.fromRGB(150, 218, 216)
	else
		air.Density = 0.27 + 0.05 * low
		blur.Size = math.max(0, weak - 0.4) * 9 * (0.6 + 0.4 * math.sin(clock * 1.3))
		grade.TintColor = Color3.new(1, 1, 1):Lerp(Color3.fromRGB(255, 240, 222), math.min(1, low * 0.6))
	end
	grade.Saturation = -0.04 - 0.5 * weak
	grade.Brightness = -0.06 * weak
	focus.FarIntensity = 0.06 + 0.25 * weak
	bloom.Intensity = 0.32 + 0.3 * low
	rays.Intensity = 0.04 + 0.07 * low

	if surf then
		surf.Volume = math.clamp(0.1 + Water.energy * 1.4, 0, 1.2)
		surf.PlaybackSpeed = 0.92 + math.min(0.16, Water.energy * 0.3)
	end
	if wind then
		wind.Volume = speed / 26
	end
end

return Sky
