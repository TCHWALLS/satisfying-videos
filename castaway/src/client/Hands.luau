--!strict
--!native
-- Picking things up. The hand travels to a real point on the object's surface, the palm seats against
-- it, each finger curls until it touches, and only then does the arm take the weight. Held objects stay
-- fully physical: they lag, sag and knock against the world according to their mass.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Castaway")
local Config = require(Shared.Config)
local HandModel = require(Shared.HandModel)
local Noise = require(Shared.Noise)
local Factory = require(script.Parent.Factory)
local Bodies = require(script.Parent.Bodies)
local Ground = require(script.Parent.Ground)
local Player = require(script.Parent.Player)
local Effects = require(script.Parent.Effects)
local Sound = require(script.Parent.Sound)
local Flora = require(script.Parent.Flora)
local Water = require(script.Parent.Water)

local Hands = {}
local V3 = Vector3.new
local PALM = V3(-0.012, -0.066, -0.215) -- centre of the palm surface in hand space
local FLIP = V3(-1, 1, 1)
type Body = Bodies.Body
type Hand = {
	side: number, -- 1 right, -1 left
	live: Factory.Live?,
	outP: { Vector3 },
	outN: { Vector3 },
	pose: { { number } },
	want: { { number } },
	shown: number, -- signature of the last skinned pose
	cf: CFrame,
	from: CFrame,
	phase: string, -- idle | reach | close | hold
	t: number,
	time: number,
	body: Body?,
	grip: CFrame, -- hand relative to object
	gripPose: { { number } }?,
	arm: CFrame,
	upper: MeshPart?,
	upperSize: Vector3,
	vis: { number },
	nis: { number },
}
local skin: HandModel.Skinned
local hands: { [number]: Hand } = {}
Hands.hands = hands

-- one shared carry rig per held body
type Carry = {
	body: Body,
	both: boolean,
	ap: AlignPosition,
	ao: AlignOrientation,
	att: Attachment,
	lift: number, -- 0..1 raising progress
	start: CFrame,
	turn: CFrame, -- extra rotation chosen by the player
	keep: CFrame, -- two-handed: object rotation relative to the view when grabbed
	swing: Vector3,
	reach: number,
}
local carries: { [Body]: Carry } = {}

function Hands.build(tone: Color3, progress: () -> ())
	skin = HandModel.build(Config.HandVoxel, progress)
	local arm = Factory.part(HandModel.upperArm(), { material = "skin", tint = tone })
	for _, side in { 1, -1 } do
		local upper: MeshPart? = nil
		if arm then
			upper = if side == 1 then arm else arm:Clone();
			(upper :: MeshPart).Name = "UpperArm";
			(upper :: MeshPart).Parent = Workspace
		end
		local m = skin.mesh:clone()
		if side == -1 then
			for i, p in m.p do
				m.p[i] = p * FLIP
				m.n[i] *= FLIP
			end
			for _, t in m.t do
				t[2], t[3] = t[3], t[2]
			end
		end
		local count = #m.p
		Factory.pinBounds(m, V3(1.5, 1.5, 1.5))
		local live = Factory.live(m, { material = "skin", tint = tone })
		if live then
			live.part.Name = if side == 1 then "RightHand" else "LeftHand"
			live.part.CanCollide = false
			live.part.Parent = Workspace
		end
		hands[side] = {
			side = side, live = live, outP = table.create(count), outN = table.create(count),
			pose = HandModel.pose(0.3), want = HandModel.pose(0.3), shown = -1,
			cf = CFrame.new(0, -50, 0), from = CFrame.new(), phase = "idle", t = 0, time = 0.3, body = nil,
			grip = CFrame.new(), gripPose = nil, arm = CFrame.new(),
			upper = upper, upperSize = if arm then arm.Size else Vector3.one,
			vis = if live then table.move(live.v, 1, count, 1, {}) else {},
			nis = if live then table.move(live.n, 1, count, 1, {}) else {},
		}
	end
end

function Hands.setTone(tone: Color3)
	for _, h in hands do
		for _, part in { h.live and h.live.part, h.upper } :: { any } do
			local sa = part and part:FindFirstChildOfClass("SurfaceAppearance")
			if sa then
				sa.Color = tone
			end
		end
	end
end

-- grip solving -------------------------------------------------------------------------------
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include

-- Surface point and normal of `part` seen from outside along -dir through its centre line
local function surface(part: BasePart, through: Vector3, dir: Vector3): (Vector3, Vector3)
	params.FilterDescendantsInstances = { part }
	local far = part.Size.Magnitude + 1
	local hit = Workspace:Raycast(through + dir * far, -dir * far * 2, params)
	if hit then
		return hit.Position, hit.Normal
	end
	return through + dir * math.min(part.Size.X, part.Size.Y, part.Size.Z) * 0.5, dir
end

local function solveGrip(h: Hand, b: Body, through: Vector3, approach: Vector3, forward: Vector3)
	local part = b.part
	local at, normal = surface(part, through, approach)
	normal = normal:Lerp(approach, 0.35).Unit -- palms don't follow every bump
	local f = forward - normal * forward:Dot(normal)
	if f.Magnitude < 0.05 then
		f = normal:Cross(Vector3.xAxis)
	end
	f = f.Unit
	-- hand space: -Z fingers, +Y back of the hand (away from the object)
	local rot = CFrame.fromMatrix(Vector3.zero, f:Cross(normal), normal, -f)
	local palm = if h.side == 1 then PALM else PALM * FLIP
	local cf = CFrame.new(at) * rot * CFrame.new(-palm)
	local rel = part.CFrame:ToObjectSpace(cf)
	h.grip = rel
	h.gripPose = HandModel.wrap(function(p: Vector3): number
		if h.side == -1 then
			p *= FLIP
		end
		return Bodies.inside(b, rel * p)
	end, 1)
end

-- carrying ---------------------------------------------------------------------------------------
local function newCarry(b: Body, both: boolean): Carry
	local part = b.part
	part.Anchored = false
	part.CollisionGroup = "Held"
	b.held = true
	b.awake = true
	local att = Instance.new("Attachment")
	att.Parent = part
	local ap = Instance.new("AlignPosition")
	ap.Mode = Enum.PositionAlignmentMode.OneAttachment
	ap.Attachment0 = att
	ap.ApplyAtCenterOfMass = true
	ap.ForceLimitMode = Enum.ForceLimitMode.Magnitude
	ap.MaxForce = Config.ArmForce * (if both then 1.8 else 1)
	ap.MaxVelocity = 60
	ap.Responsiveness = math.clamp(48 / (1 + part.Mass * 0.22), 9, 48)
	ap.Position = part.Position
	ap.Parent = part
	local ao = Instance.new("AlignOrientation")
	ao.Mode = Enum.OrientationAlignmentMode.OneAttachment
	ao.Attachment0 = att
	ao.MaxTorque = Config.ArmForce * (if both then 3 else 1.6)
	ao.Responsiveness = math.clamp(40 / (1 + part.Mass * 0.25), 8, 40)
	ao.CFrame = part.CFrame.Rotation
	ao.Parent = part
	local yaw = CFrame.Angles(0, Player.yaw, 0)
	local c: Carry = {
		body = b, both = both, ap = ap, ao = ao, att = att, lift = 0, start = part.CFrame, turn = CFrame.new(),
		keep = yaw:Inverse() * part.CFrame.Rotation, swing = Vector3.zero, reach = 0,
	}
	carries[b] = c
	return c
end

local function endCarry(b: Body)
	local c = carries[b]
	if c then
		carries[b] = nil
		c.ap:Destroy()
		c.ao:Destroy()
		c.att:Destroy()
	end
	b.held = false
	if b.part.Parent then
		b.part.CollisionGroup = "Default"
	end
end

local function letGo(h: Hand)
	local b = h.body
	h.body = nil
	h.gripPose = nil
	h.phase = "idle"
	h.want = HandModel.pose(0.12, 0.5)
	if b then
		for _, o in hands do
			if o.body == b then
				o.body = nil
				o.gripPose = nil
				o.phase = "idle"
				o.want = HandModel.pose(0.12, 0.5)
			end
		end
		endCarry(b)
	end
end

function Hands.drop(side: number)
	local h = hands[side]
	if h and h.body then
		letGo(h)
	end
end

function Hands.throw(side: number)
	local h = hands[side]
	local b = h and h.body
	if not b or h.phase ~= "hold" then
		return
	end
	local both = carries[b] and carries[b].both
	letGo(h)
	local m = b.part.AssemblyMass
	-- constant effort, so light things fly and heavy things drop at your feet
	local speed = math.min(44, (if both then 62 else 46) / (0.75 + m ^ 0.72)) * (0.6 + 0.4 * Player.strength)
	b.part.AssemblyLinearVelocity = Player.velocity + Player.camera.LookVector * speed + V3(0, speed * 0.12, 0)
	b.part.AssemblyAngularVelocity = Player.camera.RightVector * -(4 + speed * 0.2)
	Player.kick += V3(-0.25, 0, 0)
end

local function begin(h: Hand, b: Body, time: number)
	h.body = b
	h.phase = "reach"
	h.t = 0
	h.time = time
	h.from = Player.camera:ToObjectSpace(h.cf)
	local open = math.clamp(0.32 - b.radius * 0.8, -0.28, 0.3)
	h.want = HandModel.pose(open, 0.8)
end

-- What are we looking at?
local look = RaycastParams.new()
look.FilterType = Enum.RaycastFilterType.Exclude
export type Aim = { kind: string, body: Body?, position: Vector3 }
function Hands.aim(): Aim?
	local ignore: { Instance } = {}
	local model = Player.model()
	if model then
		table.insert(ignore, model)
	end
	for b in carries do
		table.insert(ignore, b.part)
	end
	look.FilterDescendantsInstances = ignore
	local cf = Player.eye
	local reach = Config.ReachDistance
	local hit = Workspace:Raycast(cf.Position, cf.LookVector * reach, look)
	local body = hit and Bodies.byPart[hit.Instance]
	if not body or body.busy then
		-- forgiving aim for small things
		local near = Workspace:Spherecast(cf.Position, 0.35, cf.LookVector * reach, look)
		local nb = near and Bodies.byPart[near.Instance]
		if near and nb and not nb.busy then
			return { kind = "body", body = nb, position = near.Position }
		end
	end
	if not hit then
		return nil
	end
	if body and not body.busy then
		return { kind = "body", body = body, position = hit.Position }
	elseif hit.Instance.Name == "Ground" then
		return { kind = "sand", body = nil, position = hit.Position }
	elseif Flora.isTrunk(hit.Instance) then
		return { kind = "tree", body = nil, position = hit.Position }
	end
	return { kind = "solid", body = nil, position = hit.Position }
end

function Hands.canLift(b: Body): boolean
	return b.part.Mass < Config.MaxLiftMass * (0.6 + 0.4 * Player.strength)
end

function Hands.grab(side: number, aim: Aim): boolean
	local h = hands[side]
	local b = aim.body
	if not h or not b or h.phase ~= "idle" or h.body or b.held or b.busy or not Hands.canLift(b) then
		return false
	end
	local part = b.part
	local mass = part.Mass
	local cam = Player.eye
	local both = mass > Config.OneHandMass or (not b.long and b.radius > 0.62) or b.kind == "log"
	local other = hands[-side]
	if both and (other.body or other.phase ~= "idle") then
		return false
	end
	b.held = true -- reserve it, so it isn't frozen or grabbed twice mid-reach
	b.awake = true
	part.Anchored = false
	local dist = (aim.position - cam.Position).Magnitude
	local time = 0.26 + dist * 0.045 + math.min(0.25, mass * 0.03)
	local flat = V3(cam.LookVector.X, 0, cam.LookVector.Z)
	flat = if flat.Magnitude > 0.01 then flat.Unit else Vector3.zAxis
	local right = flat:Cross(Vector3.yAxis)
	if both then
		for _, o in { h, other } do
			local out = right * o.side
			local through = part.Position
			local forward = flat + V3(0, -0.25, 0)
			if b.long then
				local axis = part.CFrame.YVector
				if math.abs(axis:Dot(right)) > 0.35 then
					-- hands spaced along the log, scooped underneath
					through = part.Position + axis * math.sign(axis:Dot(out)) * part.Size.Y * 0.24
					out = (Vector3.yAxis * 0.35 - flat * 0.9).Unit
					forward = V3(0, -1, 0) + flat * 0.4
				end
			end
			solveGrip(o, b, through, (out + V3(0, 0.15, 0)).Unit, forward)
			begin(o, b, time * 1.15)
		end
	else
		local approach, through, forward
		if b.long then
			-- wrap around the shaft where you aimed
			local axis = part.CFrame.YVector
			local along = math.clamp((aim.position - part.Position):Dot(axis), -part.Size.Y * 0.4, part.Size.Y * 0.4)
			through = part.Position + axis * along
			local up = Vector3.yAxis - flat * 0.35
			approach = up - axis * up:Dot(axis)
			approach = if approach.Magnitude > 0.05 then approach.Unit else -flat
			forward = axis:Cross(approach)
			if forward:Dot(flat) < 0 then
				forward = -forward
			end
		else
			-- over the top and slightly toward you, the way you'd palm a stone off the sand
			approach = (Vector3.yAxis * 0.8 - flat * 0.35 + right * side * 0.3).Unit
			through = part.Position
			forward = flat - right * side * 0.25
		end
		solveGrip(h, b, through, approach, forward)
		begin(h, b, time)
	end
	return true
end

-- digging with bare hands -------------------------------------------------------------------------
local digT = 0
function Hands.dig(aim: Aim)
	local h = hands[1]
	if h.phase ~= "idle" or h.body or digT > 0 then
		return
	end
	digT = 0.55
	h.phase = "dig"
	h.t = 0
	h.from = Player.camera:ToObjectSpace(h.cf)
	local at = aim.position
	local flat = V3(Player.eye.LookVector.X, 0, Player.eye.LookVector.Z)
	flat = if flat.Magnitude > 0.01 then flat.Unit else Vector3.zAxis
	h.grip = CFrame.fromMatrix(at, flat:Cross(Vector3.yAxis), (V3(0, 1, 0) + flat * 0.8).Unit) -- world space here
	Player.reach = at
	task.delay(0.26, function()
		-- wet sand comes up in bigger scoops than dry, which runs back in
		local wet = Ground.field:wetness(at.X, at.Z)
		Ground.field:displace(at.X, at.Z, 0.95, 0.34 + 0.16 * wet, -flat.X, -flat.Z)
		Effects.burst("sand", at, 14, V3(0, 1, 0) - flat * 1.4)
		Sound.at("Dig", at, 0.6)
		local d = Water.at(at.X, at.Z)
		if d > 0.05 then
			Water.splash(at, 1, 0.3)
			Effects.burst("splash", at, 8)
		end
	end)
end

-- arms ---------------------------------------------------------------------------------------------
local SHOULDER = V3(0.62, -0.95, 0.35)
local function elbow(h: Hand, cam: CFrame, wrist: Vector3): Vector3
	local shoulder = cam * (if h.side == 1 then SHOULDER else SHOULDER * FLIP)
	local upper, lower = 1.05, 0.98
	local d = wrist - shoulder
	local len = math.clamp(d.Magnitude, 0.2, upper + lower - 0.02)
	local dir = d.Unit
	local a = (upper * upper - lower * lower + len * len) / (2 * len)
	local height = math.sqrt(math.max(0, upper * upper - a * a))
	local hint = cam:VectorToWorldSpace(V3(0.75 * h.side, -1, 0.25))
	hint = (hint - dir * hint:Dot(dir))
	hint = if hint.Magnitude > 0.01 then hint.Unit else -Vector3.yAxis
	-- when the reach is long the shoulder comes forward: keep the forearm attached to the wrist
	return wrist - dir * (len - a) + hint * height
end

local function draw(h: Hand, dt: number, cam: CFrame)
	local live = h.live
	if not live then
		return
	end
	-- fingers have their own speed: quick to open, firm to close
	local k = 1 - math.exp(-dt * (if h.phase == "close" then 17 else 11))
	local sig = 0
	for f = 1, 5 do
		for j = 1, 4 do
			local a = h.pose[f][j] or 0
			a += ((h.want[f][j] or 0) - a) * k
			h.pose[f][j] = a
			sig += a * (f * 7 + j)
		end
	end
	local e = elbow(h, cam, h.cf.Position)
	local l = h.cf:PointToObjectSpace(e)
	if h.side == -1 then
		l *= FLIP
	end
	-- forearm runs along +Z in the rest pose; wrists only bend so far
	local dir = l.Unit
	if dir.Z < 0.25 then
		dir = V3(dir.X, dir.Y, 0.25).Unit
	end
	local arm = CFrame.lookAt(Vector3.zero, -dir)
	h.arm = h.arm:Lerp(arm, 1 - math.exp(-dt * 20))
	local x, y, z = h.arm:ToOrientation()
	sig += (x + y * 3 + z * 5) * 2
	live.part.CFrame = h.cf
	local upper = h.upper
	if upper then
		-- from where the forearm really ends (wrists only bend so far) back to the shoulder
		local tip = h.arm * V3(0, 0, 0.9)
		local from = h.cf * (if h.side == 1 then tip else tip * FLIP)
		local span = cam * (if h.side == 1 then SHOULDER else SHOULDER * FLIP) - from
		local y = span.Unit
		from -= y * 0.13 -- the rounded end sits inside the forearm, so the elbow bends without a gap
		span += y * 0.13
		local len = span.Magnitude
		upper.Size = V3(h.upperSize.X, len, h.upperSize.Z)
		upper.CFrame = CFrame.fromMatrix(from + span / 2, y:Cross(cam.LookVector).Unit, y)
	end
	if math.abs(sig - h.shown) > 0.012 then
		h.shown = sig
		HandModel.skin(skin, h.pose, h.arm, h.side == -1, h.outP, h.outN)
		live.mesh:BatchSetValues(h.vis, h.outP)
		live.mesh:BatchSetValues(h.nis, h.outN)
	end
end

-- per frame ------------------------------------------------------------------------------------------
Hands.work = { [1] = false, [-1] = false } -- mouse button held: that arm follows the mouse
Hands.spin = false -- R held: mouse rotates what you hold
Hands.extend = 0

function Hands.mouse(dx: number, dy: number): boolean
	local used = false
	for side = -1, 1, 2 do
		local h = hands[side]
		local b = h and h.body
		local c = b and carries[b]
		if c and h.phase == "hold" then
			if Hands.spin then
				c.turn = CFrame.Angles(-dy * 0.008, -dx * 0.008, 0) * c.turn
				used = true
			elseif Hands.work[side] or (c.both and (Hands.work[1] or Hands.work[-1])) then
				if side == 1 or not c.both or not Hands.work[1] then
					local s = c.swing + V3(dx, -dy, 0) * 0.0085
					c.swing = V3(math.clamp(s.X, -1.9, 1.9), math.clamp(s.Y, -1.7, 1.6), 0)
				end
				used = true
			end
		end
	end
	return used
end

local restBob = 0
function Hands.update(dt: number)
	local cam = Player.camera
	restBob += dt * (1 + Player.velocity.Magnitude * 0.35)
	digT = math.max(0, digT - dt)
	local reaching: Vector3? = nil
	local burden = 0

	for b, c in carries do
		if not b.part.Parent or b.busy then
			for _, h in hands do
				if h.body == b then
					letGo(h)
				end
			end
			endCarry(b)
			continue
		end
		burden += b.part.Mass
		local lead = if c.both then hands[1] else (if hands[1].body == b then hands[1] else hands[-1])
		c.lift = math.min(1, c.lift + dt / (0.32 + b.part.Mass * 0.07))
		local working = Hands.work[lead.side] or (c.both and Hands.work[-1])
		if not working then
			c.swing = c.swing:Lerp(Vector3.zero, 1 - math.exp(-dt * 7))
		end
		c.reach = math.clamp(c.reach + Hands.extend * 0.35, -0.3, 1.5)
		-- a swing arcs: reaching up draws back, striking down drives forward
		local sw = c.swing
		local drive = math.clamp(-sw.Y * 0.55, -0.45, 0.95) - math.abs(sw.X) * 0.12
		local sway = V3(math.sin(restBob * 1.1) * 0.012, math.sin(restBob * 2.2) * 0.014, 0)
		local target: CFrame
		if c.both then
			local size = b.part.Size
			local z = -1.35 - (if b.long then 0.35 else b.radius * 0.9) - c.reach - drive
			local yaw = CFrame.Angles(0, Player.yaw, 0)
			local pitchCF = cam.Rotation:Lerp(yaw, 0.55)
			target = CFrame.new(cam * V3(sw.X, -0.78 - math.min(0.4, size.Y * 0.05) + sw.Y, z)) * pitchCF * c.turn * (c.keep :: CFrame)
		else
			local s = lead.side
			-- natural carry: forearm up, palm turned in, wrist cocked by the swing
			local hold = CFrame.new(V3(0.56 * s + sw.X, -0.6 + sw.Y, -1.28 - c.reach - drive) + sway)
				* CFrame.Angles(0.2 + sw.Y * 0.5, 0.12 * s - sw.X * 0.25, 0)
				* CFrame.Angles(0, 0, -1.75 * s)
			target = cam * hold * c.turn * lead.grip:Inverse()
		end
		local e = Noise.smooth(0, 1, c.lift)
		local cf = c.start:Lerp(target, e)
		-- take the weight first: straight up a touch before coming toward you
		cf += V3(0, math.sin(e * math.pi) * 0.18, 0)
		c.ap.Position = cf.Position
		c.ao.CFrame = cf.Rotation
		c.ap.MaxForce = Config.ArmForce * (if c.both then 1.8 else 1) * (0.35 + 0.65 * Player.strength) * (0.4 + 0.6 * e)
		if c.lift < 0.45 then
			reaching = b.part.Position
		end
		-- dragged out of reach (snagged, or knocked away): you lose it
		if c.lift >= 1 and (b.part.Position - cam.Position).Magnitude > 7.5 then
			letGo(lead)
		end
	end
	Hands.extend = 0
	Player.burden = burden

	for _, h in hands do
		h.t += dt
		local b = h.body
		if h.phase == "idle" then
			local s = h.side
			local run = math.min(1, Player.velocity.Magnitude / 15)
			local swing = math.sin(restBob * 2.1 + (if s == 1 then 0 else math.pi)) * 0.12 * run
			local rest = CFrame.new(0.62 * s, -1.2 + 0.18 * run + math.sin(restBob * 1.3) * 0.01, -0.62 + swing) * CFrame.Angles(0.45 + swing, 0.18 * s, -1.25 * s)
			if Player.swimming then
				local q = os.clock() * 4.2
				rest = CFrame.new((0.45 + 0.4 * math.max(0, math.sin(q))) * s, -0.62, -1.25 + 0.5 * math.cos(q)) * CFrame.Angles(0.1, -0.5 * s * math.sin(q), -0.5 * s)
			end
			h.cf = h.cf:Lerp(cam * rest, 1 - math.exp(-dt * 12))
			-- never lag visibly behind a fast turn
			local l = cam:ToObjectSpace(h.cf)
			if (l.Position - rest.Position).Magnitude > 0.5 then
				h.cf = cam * l:Lerp(rest, 0.4)
			end
			if h.t > 0.35 then
				h.want = HandModel.pose(0.34 + 0.08 * math.sin(restBob * 0.7 + s))
			end
		elseif h.phase == "dig" then
			local e = Noise.smooth(0, 1, h.t / 0.24)
			local pull = Noise.smooth(0.24, 0.5, h.t)
			local goal = h.grip * CFrame.new(0, 0.05 - 0.28 * math.min(1, h.t / 0.26) + pull * 0.55, -0.15 + pull * 0.7) * CFrame.Angles(-0.7 + pull * 0.9, 0, 0)
			h.cf = (cam * h.from):Lerp(goal, e)
			h.want = HandModel.pose(0.42)
			if h.t > 0.52 then
				h.phase = "idle"
				h.t = 0
				Player.reach = nil
			else
				reaching = h.grip.Position
			end
		elseif b then
			if not b.part.Parent or b.busy then
				letGo(h)
				continue
			end
			local goal = b.part.CFrame * h.grip
			if h.phase == "reach" then
				local e = Noise.smooth(0, 1, h.t / h.time)
				local start = cam * h.from
				h.cf = start:Lerp(goal, e)
				-- approach from outside the surface, settling the last few centimetres along the palm
				local hover = (1 - Noise.smooth(0.55, 1, h.t / h.time)) * 0.32 * e
				h.cf += h.cf.YVector * hover
				reaching = b.part.Position
				if (b.part.Position - cam.Position).Magnitude > Config.ReachDistance + 3 then
					letGo(h)
				elseif h.t >= h.time then
					h.phase = "close"
					h.t = 0
					h.want = h.gripPose or h.want
					Sound.at("Dig", b.part.Position, 0.15, 1.5)
				end
			elseif h.phase == "close" then
				h.cf = goal
				reaching = b.part.Position
				if h.t > 0.17 then
					h.phase = "hold"
					h.t = 0
					if not carries[b] then
						local other = hands[-h.side]
						local p = b.part.Position
						-- it leaves a hollow where it sat
						local y = Ground.field:height(p.X, p.Z)
						if p.Y - y < b.radius + 0.4 then
							Ground.field:displace(p.X, p.Z, math.max(0.5, b.radius * 0.8), b.radius * 0.16)
							Effects.burst("sand", V3(p.X, y, p.Z), 5)
						end
						newCarry(b, other.body == b)
					end
				end
			else
				h.cf = goal
			end
		end
		draw(h, dt, cam)
	end
	if hands[1].phase ~= "dig" or reaching then
		Player.reach = reaching
	end
end

-- a blow travels up the arm
Bodies.onHit = function(b, heft)
	local c = carries[b]
	if c then
		local k = math.min(1, heft / 22)
		Player.kick += V3(0.5 * k, (math.random() - 0.5) * 0.4 * k, (math.random() - 0.5) * 0.5 * k)
		c.swing *= 0.55
	end
end

function Hands.held(side: number): Body?
	local h = hands[side]
	return if h and h.phase == "hold" then h.body else nil
end

function Hands.releaseAll()
	for _, h in hands do
		letGo(h)
	end
end

return Hands
