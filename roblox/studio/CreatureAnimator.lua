--!nonstrict
-- Plays the clips in ReplicatedStorage.CreatureClips on the skinned creatures. Client only: Bone.Transform does not replicate.
-- The model must have gone through PrepareModels first, so its pivot carries the axes the clips were made in.
--   local anim = CreatureAnimator.new(model, require(Clips.Slime))
--   anim:SetLoop("Walk")            -- base loop, crossfades
--   anim:Play("Attack", {onHit = function() end})  -- one-shot on top, then back to the loop. Death holds its last frame.
local RunService = game:GetService("RunService")
local Animator = {}
Animator.__index = Animator
Animator.CullDistance = 300
local live = {}

local function sample(clip, t)
	local n, i, j, a = clip.keys, 0, 0, 0
	if n > 1 then
		local p = clip.loop and (t / clip.dur % 1) * n or math.clamp(t / clip.dur, 0, 1) * (n - 1)
		i = math.floor(p); a = p - i
		if clip.loop then i = i % n; j = (i + 1) % n else i = math.min(i, n - 1); j = math.min(i + 1, n - 1) end
	end
	return i, j, a
end

local function boneCFrame(k, n, i, j, a, scale)
	local w = #k / n
	local x, y = i * w, j * w
	local function v(o) return k[x + o] + (k[y + o] - k[x + o]) * a end
	local r = CFrame.fromEulerAnglesYXZ(math.rad(v(1)), math.rad(v(2)), math.rad(v(3)))
	return w == 6 and CFrame.new(v(4) * scale, v(5) * scale, v(6) * scale) * r or r
end

function Animator.new(model, clips)
	local self = setmetatable({model = model, clips = clips, bones = {}, pose = {}, from = {}, time = 0, fade = 1, fadeTime = 0.15, loop = "Idle", speed = 1}, Animator)
	local frame, world = model:GetPivot(), {}
	local function rest(b)
		if not world[b] then world[b] = (b.Parent:IsA("Bone") and rest(b.Parent) or b.Parent.CFrame) * b.CFrame end
		return world[b]
	end
	for _, b in model:GetDescendants() do
		if b:IsA("Bone") then
			-- how this bone is turned relative to the model's own axes; clips are written in model axes
			self.bones[b.Name] = {bone = b, turn = frame:ToObjectSpace(rest(b)).Rotation}
			self.pose[b.Name] = CFrame.identity
		end
	end
	self.scale = model:GetScale()
	self:_start("Idle", 0)
	live[self] = true
	return self
end

function Animator:_start(name, fade)
	local clip = assert(self.clips[name], "no clip " .. name)
	self.name, self.clip, self.time, self.hitDone = name, clip, 0, false
	self.from = table.clone(self.pose)
	self.fade, self.fadeTime = 0, fade
end

function Animator:SetLoop(name, speed)
	self.loopSpeed = speed or 1
	if self.loop == name then return end
	self.loop = name
	if not self.action then self:_start(name, 0.2) end
end

function Animator:Play(name, opts)
	opts = opts or {}
	if self.dead then return end
	self.dead = name == "Death"
	self.action, self.onHit, self.onEnd, self.speed = name, opts.onHit, opts.onEnd, opts.speed or 1
	self:_start(name, opts.fade or 0.1)
end

function Animator:Step(dt)
	local clip = self.clip
	self.time += dt * (self.action and self.speed or self.loopSpeed or 1)
	if self.action and clip.hit and not self.hitDone and self.time >= clip.hit then
		self.hitDone = true
		if self.onHit then self.onHit() end
	end
	if self.action and not clip.loop and self.time >= clip.dur and not self.dead then
		local done = self.onEnd
		self.action = nil
		self:_start(self.loop, 0.15)
		clip = self.clip
		if done then done() end
	end
	self.fade = self.fadeTime > 0 and math.min(1, self.fade + dt / self.fadeTime) or 1
	local i, j, a = sample(clip, self.time)
	for name, b in self.bones do
		local keys = clip.bones[name]
		local d = keys and boneCFrame(keys, clip.keys, i, j, a, self.scale) or CFrame.identity
		if self.fade < 1 then d = (self.from[name] or CFrame.identity):Lerp(d, self.fade) end
		self.pose[name] = d
		b.bone.Transform = b.turn:Inverse() * d * b.turn
	end
end

function Animator:Destroy() live[self] = nil end

if RunService:IsClient() then
	RunService.PreSimulation:Connect(function(dt)
		local cam = workspace.CurrentCamera
		local eye = cam and cam.CFrame.Position
		for a in live do
			if not a.model.Parent then live[a] = nil
			elseif not eye or (a.model:GetPivot().Position - eye).Magnitude < Animator.CullDistance then a:Step(dt) end
		end
	end)
end
return Animator
