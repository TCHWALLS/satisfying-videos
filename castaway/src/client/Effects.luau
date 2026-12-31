--!strict
-- One-shot particle bursts. Emitters are pooled and use textures that ship with Roblox.
local Workspace = game:GetService("Workspace")

local Effects = {}
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"

local function seq(...: number): NumberSequence
	local args = { ... }
	local keys = {}
	for i = 1, #args, 2 do
		table.insert(keys, NumberSequenceKeypoint.new(args[i], args[i + 1]))
	end
	return NumberSequence.new(keys)
end

type Kind = { emitter: ParticleEmitter, at: Attachment }
local kinds: { [string]: Kind } = {}

local function make(name: string, props: { [string]: any })
	local a = Instance.new("Attachment")
	a.Name = "FX_" .. name
	a.Parent = Workspace.Terrain
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = a
	kinds[name] = { emitter = e, at = a }
end

function Effects.build()
	make("sand", {
		Texture = SMOKE, Color = ColorSequence.new(Color3.fromRGB(226, 204, 164)), LightInfluence = 1,
		Size = seq(0, 0.12, 1, 0.7), Transparency = seq(0, 0.35, 1, 1), Lifetime = NumberRange.new(0.35, 0.8),
		Speed = NumberRange.new(2, 7), SpreadAngle = Vector2.new(55, 55), Acceleration = Vector3.new(0, -26, 0), Drag = 2,
		Rotation = NumberRange.new(0, 360),
	})
	make("splash", {
		Texture = SMOKE, Color = ColorSequence.new(Color3.fromRGB(236, 246, 248)), LightInfluence = 1,
		Size = seq(0, 0.1, 0.3, 0.3, 1, 0.12), Transparency = seq(0, 0.25, 1, 1), Lifetime = NumberRange.new(0.4, 0.9),
		Speed = NumberRange.new(5, 13), SpreadAngle = Vector2.new(38, 38), Acceleration = Vector3.new(0, -42, 0),
		Rotation = NumberRange.new(0, 360),
	})
	make("spark", {
		Texture = SPARK, Color = ColorSequence.new(Color3.fromRGB(255, 210, 120), Color3.fromRGB(255, 96, 20)), LightEmission = 1, LightInfluence = 0,
		Brightness = 6, Size = seq(0, 0.07, 1, 0.01), Transparency = seq(0, 0, 1, 0.3), Lifetime = NumberRange.new(0.15, 0.5),
		Speed = NumberRange.new(6, 16), SpreadAngle = Vector2.new(70, 70), Acceleration = Vector3.new(0, -40, 0), Drag = 1,
	})
	make("stone", {
		Texture = SMOKE, Color = ColorSequence.new(Color3.fromRGB(176, 170, 164)), LightInfluence = 1,
		Size = seq(0, 0.08, 1, 0.55), Transparency = seq(0, 0.3, 1, 1), Lifetime = NumberRange.new(0.3, 0.9),
		Speed = NumberRange.new(1, 5), SpreadAngle = Vector2.new(180, 180), Drag = 4, Rotation = NumberRange.new(0, 360),
	})
	make("wood", {
		Texture = SPARK, Color = ColorSequence.new(Color3.fromRGB(232, 200, 146)), LightInfluence = 1,
		Size = seq(0, 0.11, 1, 0.08), Transparency = seq(0, 0, 0.85, 0, 1, 1), Lifetime = NumberRange.new(0.5, 1.1),
		Speed = NumberRange.new(4, 11), SpreadAngle = Vector2.new(48, 48), Acceleration = Vector3.new(0, -46, 0),
		Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-500, 500),
	})
	make("smoulder", {
		Texture = SMOKE, Color = ColorSequence.new(Color3.fromRGB(150, 146, 140)), LightInfluence = 1,
		Size = seq(0, 0.12, 1, 1.1), Transparency = seq(0, 0.6, 0.3, 0.7, 1, 1), Lifetime = NumberRange.new(0.8, 1.7),
		Speed = NumberRange.new(0.6, 1.8), SpreadAngle = Vector2.new(16, 16), Acceleration = Vector3.new(0, 1.2, 0), Drag = 0.6,
		WindAffectsDrag = true, Rotation = NumberRange.new(0, 360),
	})
	make("steam", {
		Texture = SMOKE, Color = ColorSequence.new(Color3.new(1, 1, 1)), LightInfluence = 1,
		Size = seq(0, 0.4, 1, 2.6), Transparency = seq(0, 0.5, 1, 1), Lifetime = NumberRange.new(0.8, 1.8),
		Speed = NumberRange.new(2, 5), SpreadAngle = Vector2.new(30, 30), Acceleration = Vector3.new(0, 4, 0), Drag = 1,
		Rotation = NumberRange.new(0, 360),
	})
end

function Effects.burst(name: string, pos: Vector3, count: number, dir: Vector3?)
	local k = kinds[name]
	if not k or count < 1 then
		return
	end
	local d = dir or Vector3.yAxis
	if d.Magnitude < 0.01 then
		d = Vector3.yAxis
	end
	-- emitters fire along the attachment's Y axis
	local side = if math.abs(d.Unit.Y) > 0.95 then Vector3.xAxis else Vector3.yAxis
	local right = side:Cross(d.Unit).Unit
	k.at.WorldCFrame = CFrame.fromMatrix(pos, right, d.Unit)
	k.emitter:Emit(math.min(60, math.floor(count)))
end

return Effects
