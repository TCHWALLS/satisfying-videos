--!strict
-- First-person body: weighty camera, footprints, wading, swimming, leaning in to reach things.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Castaway")
local Noise = require(Shared.Noise)
local Ground = require(script.Parent.Ground)
local Water = require(script.Parent.Water)
local Effects = require(script.Parent.Effects)
local Sound = require(script.Parent.Sound)

local Player = {
	yaw = 0,
	pitch = -0.1,
	eye = CFrame.new(), -- camera without the reach lean
	camera = CFrame.new(),
	velocity = Vector3.zero,
	burden = 0, -- mass being carried
	strength = 1, -- from survival
	swimming = false,
	depth = 0,
	underwater = false,
	lookLocked = false, -- the hands own the mouse right now
	reach = nil :: Vector3?,
	kick = Vector3.zero, -- camera shake impulse
}
local V3 = Vector3.new

local character: Model?, root: BasePart?, humanoid: Humanoid?
local crouch, crouchTarget = 0, 0
local bob, stride, side = 0, 0, 1
local lean, leanPitch = Vector3.zero, 0
local shake, shakeV = Vector3.zero, Vector3.zero
local bank = 0
local lastVy = 0
local landing, landingV = 0, 0
local swimForce: VectorForce?

function Player.attach(char: Model, spawnAt: Vector3)
	character = char
	local h = char:WaitForChild("Humanoid") :: Humanoid
	local r = char:WaitForChild("HumanoidRootPart") :: BasePart
	humanoid, root = h, r
	r.Anchored = true
	char:PivotTo(CFrame.new(spawnAt + V3(0, 3.2, 0)))
	h.UseJumpPower = false
	h.JumpHeight = 3.4
	h.WalkSpeed = 9
	h.BreakJointsOnDeath = false
	h.CameraOffset = Vector3.zero
	local function dress(p: Instance)
		if p:IsA("BasePart") then
			p.CollisionGroup = "Body"
			p.LocalTransparencyModifier = 1
			p.CastShadow = false
		end
	end
	for _, p in char:GetDescendants() do
		dress(p)
	end
	char.DescendantAdded:Connect(dress)
	local a = Instance.new("Attachment")
	a.Parent = r
	local f = Instance.new("VectorForce")
	f.Attachment0 = a
	f.RelativeTo = Enum.ActuatorRelativeTo.World
	f.ApplyAtCenterOfMass = true
	f.Force = Vector3.zero
	f.Parent = r
	swimForce = f
	Player.swimming = false
end

function Player.release()
	if root then
		root.Anchored = false
	end
end

function Player.position(): Vector3
	return if root then root.Position else Vector3.zero
end
function Player.alive(): boolean
	return humanoid ~= nil and humanoid.Health > 0 and root ~= nil and root.Parent ~= nil
end
function Player.humanoid(): Humanoid?
	return humanoid
end
function Player.model(): Model?
	return character
end

function Player.look(dx: number, dy: number)
	-- heavy loads slow your turn
	local k = 0.0034 / (1 + Player.burden * 0.045)
	Player.yaw -= dx * k
	Player.pitch = math.clamp(Player.pitch - dy * k, -1.45, 1.42)
end

UserInputService.InputBegan:Connect(function(input, busy)
	if busy then
		return
	end
	if input.KeyCode == Enum.KeyCode.C or input.KeyCode == Enum.KeyCode.LeftControl or input.KeyCode == Enum.KeyCode.ButtonB then
		crouchTarget = 1 - crouchTarget
	end
end)

local function footfall(r: BasePart, speed: number)
	side = -side
	local move = V3(r.AssemblyLinearVelocity.X, 0, r.AssemblyLinearVelocity.Z)
	if move.Magnitude < 0.5 then
		return
	end
	local f = move.Unit
	local at = r.Position + f:Cross(Vector3.yAxis) * side * 0.42 + f * 0.3
	local y = Ground.field:height(at.X, at.Z)
	if r.Position.Y - y > 4 then
		return -- standing on something else
	end
	if Player.depth > 0.25 then
		Water.splash(at, 0.8, math.min(0.35, Player.depth * 0.35) * math.min(1, speed / 9), move * 0.4)
		Effects.burst("splash", V3(at.X, y + Player.depth, at.Z), 5 + speed * 0.7, V3(0, 1, 0) + f * 0.4)
		Sound.at("Splash", at, 0.12 + speed * 0.018, 1.5)
		return
	end
	local wet = Ground.field:wetness(at.X, at.Z)
	local soft = (0.13 - 0.05 * wet) * (1 - 0.5 * Ground.soilAt(at.X, at.Z)) * (1 + Player.burden * 0.05)
	Ground.field:displace(at.X, at.Z, 0.62, soft, -f.X * 0.6, -f.Z * 0.6)
	if speed > 11 and wet < 0.4 then
		Effects.burst("sand", V3(at.X, y + 0.05, at.Z), 5, V3(0, 1, 0) - f)
	end
	Sound.at("StepSand", at, 0.15 + speed * 0.02, 1 + 0.2 * wet)
end

-- Physics side: speed, wading drag, swimming. Runs before each simulation step.
function Player.simulate(dt: number)
	local h, r, force = humanoid, root, swimForce
	if not (h and r and force) or not Player.alive() then
		return
	end
	local pos = r.Position
	local depth, surface, flow = Water.at(pos.X, pos.Z)
	Player.depth = depth
	local feet = pos.Y - 2.9
	local immersed = math.clamp((surface - feet) / 5, 0, 1)
	if depth < 0.02 then
		immersed = 0
	end

	local run = UserInputService:IsKeyDown(Enum.KeyCode.LeftShift) or UserInputService:IsGamepadButtonDown(Enum.UserInputType.Gamepad1, Enum.KeyCode.ButtonL3)
	local speed = (if run then 15.5 else 9) * (1 - 0.45 * crouch) * (0.6 + 0.4 * Player.strength) / (1 + Player.burden * 0.075)
	speed *= 1 - 0.75 * Noise.smooth(0.05, 0.75, immersed)
	-- uphill is work
	local n = Ground.field:normal(pos.X, pos.Z)
	local move = h.MoveDirection
	speed *= math.clamp(1 + n:Dot(move) * 0.9, 0.45, 1.1)
	h.WalkSpeed += (speed - h.WalkSpeed) * math.min(1, dt * 7)

	local mass = r.AssemblyMass
	local v = r.AssemblyLinearVelocity
	local swim = Player.swimming
	if not swim and immersed > 0.72 then
		swim = true
	elseif swim and (immersed < 0.5 or depth < 3) then
		swim = false
	end
	if swim ~= Player.swimming then
		Player.swimming = swim
		h.PlatformStand = swim
		r.AssemblyAngularVelocity = Vector3.zero
		if swim then
			Sound.at("Splash", pos, 0.8, 0.8)
		else
			h:ChangeState(Enum.HumanoidStateType.GettingUp)
			r.CFrame = CFrame.new(r.Position) * CFrame.Angles(0, Player.yaw, 0)
		end
	end
	if swim then
		local look = Player.eye.LookVector
		local stroke = 0.75 + 0.35 * math.sin(os.clock() * 4.2)
		local want = Vector3.zero
		if move.Magnitude > 0.1 then
			local flat = V3(look.X, 0, look.Z)
			local forward = if flat.Magnitude > 0.01 then move:Dot(flat.Unit) else 0
			want = (move + Vector3.yAxis * look.Y * forward * (if look.Y < -0.25 or Player.underwater then 1.1 else 0)) * (if run then 8.5 else 6) * stroke * (0.55 + 0.45 * Player.strength)
		end
		if UserInputService:IsKeyDown(Enum.KeyCode.Space) then
			want += V3(0, 5, 0)
		end
		-- a floating body: neutral a little below the surface, bobbing with the actual waves
		local floatY = surface - 1.35
		local lift = math.clamp((floatY - pos.Y) * 26 - v.Y * 5, -30, 46)
		if want.Y < -1 then
			lift = -v.Y * 2
		end
		local drag = (flow + want - v) * 3.2
		force.Force = V3(drag.X, Workspace.Gravity + lift + (if math.abs(want.Y) > 0.5 then (want.Y - v.Y) * 3 else 0), drag.Z) * mass
		r.AssemblyAngularVelocity = Vector3.zero
	elseif immersed > 0.03 then
		-- wading: partial buoyancy and the shove of each wave
		local shove = (flow - V3(v.X, 0, v.Z)) * (2.6 * immersed)
		local limit = 26
		if shove.Magnitude > limit then
			shove = shove.Unit * limit
		end
		force.Force = V3(shove.X, Workspace.Gravity * immersed * 0.75, shove.Z) * mass
	else
		force.Force = Vector3.zero
	end
	Player.velocity = v
end

-- Where the head goes. Called every frame before drawing.
function Player.updateCamera(dt: number)
	local r = root
	local cam = Workspace.CurrentCamera
	if not r then
		return
	end
	cam.CameraType = Enum.CameraType.Scriptable
	cam.FieldOfView = 72
	if not Player.lookLocked then
		local pad = UserInputService:GetGamepadState(Enum.UserInputType.Gamepad1)
		for _, i in pad do
			if i.KeyCode == Enum.KeyCode.Thumbstick2 and i.Position.Magnitude > 0.15 then
				Player.look(i.Position.X * 900 * dt, -i.Position.Y * 700 * dt)
			end
		end
	end
	crouch += (crouchTarget - crouch) * math.min(1, dt * 7)

	local v = r.AssemblyLinearVelocity
	local flat = V3(v.X, 0, v.Z).Magnitude
	local h = humanoid
	local grounded = h ~= nil and h.FloorMaterial ~= Enum.Material.Air and not Player.swimming
	if grounded and flat > 1 then
		stride += flat * dt
		local len = 2.5 + flat * 0.12
		if stride > len then
			stride -= len
			footfall(r, flat)
		end
		bob += (math.min(1, flat / 14) - bob) * math.min(1, dt * 6)
	else
		bob += (0 - bob) * math.min(1, dt * 5)
	end
	local phase = (stride / (2.5 + flat * 0.12)) * math.pi
	-- weight drops onto each foot: sharp at the bottom, slow over the top
	local dip = -math.abs(math.cos(phase)) * 0.16 * bob
	local sway = math.sin(phase) * side * 0.07 * bob

	-- landing compresses the knees
	if grounded and lastVy < -9 then
		landingV -= math.min(9, -lastVy * 0.35)
		local p = r.Position
		Ground.field:displace(p.X, p.Z, 1.1, math.min(0.4, -lastVy * 0.014))
		Effects.burst("sand", p - V3(0, 2.8, 0), 14)
	end
	lastVy = if grounded then 0 else v.Y
	landingV += (-landing * 130 - landingV * 15) * dt
	landing += landingV * dt

	shakeV += (-shake * 260 - shakeV * 20) * dt + Player.kick
	Player.kick = Vector3.zero
	shake += shakeV * dt

	local breath = math.sin(os.clock() * 1.5) * 0.012 * (2 - Player.strength)
	local eyeY = 1.95 - crouch * 1.75 + dip + landing + breath
	local floatRoll = 0
	if Player.swimming then
		eyeY = 1.75
		floatRoll = math.sin(os.clock() * 1.3) * 0.022
	end
	local rightSpeed = v:Dot(CFrame.Angles(0, Player.yaw, 0).RightVector)
	bank += (-rightSpeed * 0.0022 - bank) * math.min(1, dt * 6)
	local base = CFrame.new(r.Position + V3(0, eyeY, 0)) * CFrame.Angles(0, Player.yaw, 0)
	Player.eye = base * CFrame.new(sway, 0, 0) * CFrame.Angles(Player.pitch, 0, 0)

	-- bend toward whatever the hand is going for
	local target = Player.reach
	local wantLean = Vector3.zero
	local wantPitch = 0
	if target then
		local l = base:PointToObjectSpace(target)
		local far = math.max(0, l.Magnitude - 1.9)
		local d = l.Unit * math.min(far, 3.1)
		wantLean = V3(d.X * 0.55, d.Y * 0.9, d.Z * 0.6)
		wantPitch = -0.12
	end
	local k = 1 - math.exp(-dt * 6.5)
	lean = lean:Lerp(wantLean, k)
	leanPitch += (wantPitch - leanPitch) * k
	local cf = base * CFrame.new(lean + V3(sway, 0, 0)) * CFrame.Angles(Player.pitch + leanPitch + shake.X, shake.Y, bank + shake.Z + sway * 0.12 + floatRoll)
	-- never put the eye inside the sand
	local floorY = Ground.field:height(cf.Position.X, cf.Position.Z) + 0.35
	if cf.Position.Y < floorY then
		cf += V3(0, floorY - cf.Position.Y, 0)
	end
	Player.camera = cf
	cam.CFrame = cf
	cam.Focus = cf * CFrame.new(0, 0, -8)
	local depth, surface = Water.at(cf.Position.X, cf.Position.Z)
	Player.underwater = depth > 0.1 and cf.Position.Y < surface
end

return Player
