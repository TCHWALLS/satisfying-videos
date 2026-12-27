-- Drives every model tagged "Creature". The server only sets attributes on the model:
--   Loop   = "Idle" | "Walk" | "Charge" | ...   (leave it unset to pick Idle or Walk from how fast the model is moving)
--   Action = "Attack#12"                        (clip name, then a counter so the same clip can be sent twice in a row)
-- Damage is decided on the server: wait clip.hit seconds after setting Action, then do the hit check there.
local CollectionService, RS, RunService = game:GetService("CollectionService"), game:GetService("ReplicatedStorage"), game:GetService("RunService")
local Animator, Clips = require(RS:WaitForChild("CreatureAnimator")), RS:WaitForChild("CreatureClips")
local active = {}
local function add(model)
	local clips = Clips:FindFirstChild(model:GetAttribute("Creature") or model.Name)
	if not clips or active[model] then return end
	local a = {anim = Animator.new(model, require(clips)), last = model:GetPivot().Position, speed = 0}
	active[model] = a
	local function action()
		local s = model:GetAttribute("Action")
		local name = s and string.match(s, "^(%w+)")
		if name and a.anim.clips[name] then a.anim:Play(name) end
	end
	model:GetAttributeChangedSignal("Action"):Connect(action)
	action()
end
CollectionService:GetInstanceAddedSignal("Creature"):Connect(add)
CollectionService:GetInstanceRemovedSignal("Creature"):Connect(function(m) if active[m] then active[m].anim:Destroy(); active[m] = nil end end)
for _, m in CollectionService:GetTagged("Creature") do task.spawn(add, m) end
RunService.Heartbeat:Connect(function(dt)
	for model, a in active do
		local p = model:GetPivot().Position
		a.speed += ((p - a.last).Magnitude / math.max(dt, 1 / 240) - a.speed) * math.min(1, dt * 8)
		a.last = p
		local loop = model:GetAttribute("Loop") or (a.speed > 0.6 and "Walk" or "Idle")
		if a.anim.clips[loop] then a.anim:SetLoop(loop) end
	end
end)
