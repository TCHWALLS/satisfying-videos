--!strict
-- Heat, ignition, spread and burning out. Anything registered as fuel can catch; water puts it out.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Castaway")
local Noise = require(Shared.Noise)
local Water = require(script.Parent.Water)
local Effects = require(script.Parent.Effects)
local Sound = require(script.Parent.Sound)

local Fire = {}

export type Fuel = {
	part: BasePart,
	need: number, -- heat before it catches
	fuel: number, -- seconds of burning
	full: number,
	heat: number,
	damp: number,
	tinder: boolean,
	burning: boolean,
	lit: number, -- seconds since it caught
	rig: { Instance },
	light: PointLight?,
	tint: SurfaceAppearance?,
	onBurnt: (() -> ())?,
}
local fuels: { [BasePart]: Fuel } = {}
local burning: { Fuel } = {}
Fire.burning = burning

function Fire.add(part: BasePart, need: number, seconds: number, tinder: boolean, onBurnt: (() -> ())?): Fuel
	local f: Fuel = {
		part = part, need = need, fuel = seconds, full = seconds, heat = 0, damp = 0, tinder = tinder,
		burning = false, lit = 0, rig = {}, light = nil, tint = part:FindFirstChildOfClass("SurfaceAppearance"), onBurnt = onBurnt,
	}
	fuels[part] = f
	return f
end

function Fire.remove(part: BasePart)
	local f = fuels[part]
	if f then
		Fire.quench(f, false)
		fuels[part] = nil
	end
end

function Fire.get(part: BasePart): Fuel?
	return fuels[part]
end

local function seq(a: number, b: number, c: number): NumberSequence
	return NumberSequence.new({ NumberSequenceKeypoint.new(0, a), NumberSequenceKeypoint.new(0.3, b), NumberSequenceKeypoint.new(1, c) })
end

-- a fire starts as a lick of flame and takes a few seconds to fill out
local function size(f: Fuel): number
	local s = f.part.Size
	return math.clamp((s.X * s.Y * s.Z) ^ (1 / 3), 0.35, 1.6)
end
local function grown(f: Fuel): number
	return 0.22 + 0.78 * Noise.smooth(0, if f.tinder then 3 else 5, f.lit)
end
local function feed(f: Fuel)
	local flame = f.rig[1]
	if flame and flame:IsA("ParticleEmitter") then
		local g, w = grown(f), size(f)
		flame.Rate = (30 + 26 * w) * g
		flame.Size = seq(w * 0.5 * g, w * 0.95 * g, 0.05)
	end
end

function Fire.ignite(f: Fuel)
	if f.burning or f.fuel <= 0 or f.damp > 0.5 then
		return
	end
	f.burning = true
	f.lit = 0
	table.insert(burning, f)
	local size = size(f)
	local flame = Instance.new("ParticleEmitter")
	flame.Texture = "rbxasset://textures/particles/fire_main.dds"
	flame.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 226, 150)),
		ColorSequenceKeypoint.new(0.35, Color3.fromRGB(255, 150, 50)),
		ColorSequenceKeypoint.new(1, Color3.fromRGB(190, 40, 10)),
	})
	flame.LightEmission = 0.9
	flame.LightInfluence = 0
	flame.Brightness = 4
	flame.Size = seq(size * 0.5, size * 0.95, 0.05)
	flame.Transparency = seq(0.55, 0.25, 1)
	flame.Lifetime = NumberRange.new(0.35, 0.85)
	flame.Rate = 30 + 26 * size
	flame.Speed = NumberRange.new(0.5, 2)
	flame.Acceleration = Vector3.new(0, 9, 0)
	flame.SpreadAngle = Vector2.new(18, 18)
	flame.Rotation = NumberRange.new(0, 360)
	flame.RotSpeed = NumberRange.new(-90, 90)
	flame.Shape = Enum.ParticleEmitterShape.Box
	flame.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	flame.EmissionDirection = Enum.NormalId.Top
	flame.WindAffectsDrag = true
	flame.Drag = 0.6
	flame.Parent = f.part
	local smoke = Instance.new("ParticleEmitter")
	smoke.Texture = "rbxasset://textures/particles/smoke_main.dds"
	smoke.Color = ColorSequence.new(Color3.fromRGB(70, 66, 62), Color3.fromRGB(150, 148, 146))
	smoke.Size = seq(size * 0.5, size * 1.6, size * 4.5)
	smoke.Transparency = seq(0.92, 0.82, 1)
	smoke.Lifetime = NumberRange.new(2.5, 5)
	smoke.Rate = 7
	smoke.Speed = NumberRange.new(2, 4)
	smoke.Acceleration = Vector3.new(0, 2.2, 0)
	smoke.Drag = 0.5
	smoke.WindAffectsDrag = true
	smoke.Rotation = NumberRange.new(0, 360)
	smoke.LightInfluence = 1
	smoke.Parent = f.part
	local ember = Instance.new("ParticleEmitter")
	ember.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	ember.Color = ColorSequence.new(Color3.fromRGB(255, 150, 60))
	ember.LightEmission = 1
	ember.LightInfluence = 0
	ember.Brightness = 5
	ember.Size = NumberSequence.new(0.05)
	ember.Lifetime = NumberRange.new(0.8, 2.2)
	ember.Rate = 5
	ember.Speed = NumberRange.new(2, 6)
	ember.Acceleration = Vector3.new(0, 4, 0)
	ember.SpreadAngle = Vector2.new(35, 35)
	ember.WindAffectsDrag = true
	ember.Drag = 1
	ember.Parent = f.part
	f.rig = { flame, smoke, ember }
	feed(f)
	-- a few shadow-casting lights look far better than many flat ones
	local lights = 0
	for _, b in burning do
		if b.light then
			lights += 1
		end
	end
	if lights < 5 then
		local l = Instance.new("PointLight")
		l.Color = Color3.fromRGB(255, 148, 62)
		l.Range = 26
		l.Shadows = lights < 2
		l.Parent = f.part
		f.light = l
		table.insert(f.rig, l)
	end
	local crackle = Sound.loop("Fire", f.part)
	if crackle then
		crackle.Volume = 0.5
		table.insert(f.rig, crackle)
	end
end

function Fire.quench(f: Fuel, steam: boolean)
	if not f.burning then
		return
	end
	f.burning = false
	f.heat = 0
	local i = table.find(burning, f)
	if i then
		table.remove(burning, i)
	end
	for _, r in f.rig do
		if r:IsA("ParticleEmitter") then
			r.Enabled = false
			task.delay(5, r.Destroy, r)
		else
			r:Destroy()
		end
	end
	f.rig = {}
	f.light = nil
	if steam then
		Effects.burst("steam", f.part.Position, 14)
	end
end

-- Hot sparks landing near dry tinder. Returns true if something caught.
function Fire.spark(pos: Vector3, strength: number): boolean
	for part, f in fuels do
		if f.tinder and not f.burning and f.damp < 0.1 then
			local d = (part.Position - pos).Magnitude - part.Size.Magnitude * 0.25
			if d < 3.6 then
				f.heat += strength * (1 - math.max(d, 0) / 3.6)
				-- it smokes more the closer it is to catching
				Effects.burst("smoulder", part.Position, 1 + 7 * math.min(1, f.heat / f.need))
				if f.heat > f.need then
					Fire.ignite(f)
					return true
				end
			end
		end
	end
	return false
end

-- Warmth felt at a point, roughly 0..2
function Fire.warmth(pos: Vector3): number
	local w = 0
	for _, f in burning do
		local d = (f.part.Position - pos).Magnitude
		w += math.max(0, 1 - d / 14)
	end
	return math.min(w, 2)
end

local clock, now = 0, 0
function Fire.update(dt: number)
	now += dt
	for _, f in burning do
		local l = f.light
		if l then
			-- irregular flicker, plus a slight wander so shadows dance
			l.Brightness = (2.4 + 1.3 * math.noise(now * 7, f.full) + 0.6 * math.noise(now * 19, f.full)) * math.min(1, f.fuel / 6) * grown(f)
		end
	end
	clock += dt
	if clock < 0.2 then
		return
	end
	local step = clock
	clock = 0
	for i = #burning, 1, -1 do
		local f = burning[i]
		if not f.part.Parent then
			Fire.remove(f.part)
			continue
		end
		f.fuel -= step
		if f.lit < 6 then
			f.lit += step
			feed(f)
		end
		local pos = f.part.Position
		local depth, surface = Water.at(pos.X, pos.Z)
		if depth > 0.05 and pos.Y - f.part.Size.Y * 0.3 < surface then
			f.damp = 1
			Fire.quench(f, true)
			continue
		end
		local burnt = 1 - f.fuel / f.full
		if f.tint then
			local k = 1 - 0.88 * Noise.smooth(0, 0.35, burnt)
			f.tint.Color = Color3.new(k, k * 0.97, k * 0.94)
		end
		-- heat what is around, mostly upward
		local power = math.clamp(f.part.Size.Magnitude * 0.7, 0.8, 3)
		for part, other in fuels do
			if not other.burning and other.fuel > 0 then
				local off = part.Position - pos
				local gap = math.max(0, off.Magnitude - (part.Size.Magnitude + f.part.Size.Magnitude) * 0.22)
				if gap < 3.2 then
					local rise = if off.Y > 0 then 1.7 else 0.7
					local gain = power * rise / (0.6 + gap * gap)
					if other.damp > 0 then
						other.damp = math.max(0, other.damp - gain * step * 0.03)
					else
						other.heat += gain * step
						if other.heat > other.need then
							Fire.ignite(other)
						end
					end
				end
			end
		end
		if f.fuel <= 0 then
			local cb = f.onBurnt
			Fire.quench(f, false)
			Effects.burst("stone", pos, 12)
			if cb then
				cb()
			end
		end
	end
	for _, f in fuels do
		if not f.burning then
			f.heat = math.max(0, f.heat - step * (if f.tinder then 0.08 else 0.35)) -- embers linger in tinder
			f.damp = math.max(0, f.damp - step * 0.006)
		end
	end
end

function Fire.soak(part: BasePart)
	local f = fuels[part]
	if f then
		if f.burning then
			Fire.quench(f, true)
		end
		f.damp = 1
	end
end

return Fire
