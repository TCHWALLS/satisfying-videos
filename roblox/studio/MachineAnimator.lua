--!nonstrict
-- Moves the separate parts of machines, stations and gear on the client, using ReplicatedStorage.MachineMotion.
-- The model must have gone through PrepareModels (its pivot is the model's own origin and axes). Parts must be anchored.
--   local m = MachineAnimator.new(model)   m.running = false stops it   m:SetState("Lid", 1) opens a hinge or gate (0..1)
-- Everything runs on one shared clock, so the arrows on neighbouring belts line up.
local RunService, RS = game:GetService("RunService"), game:GetService("ReplicatedStorage")
local Motion = require(RS:WaitForChild("MachineMotion"))
local M = {}
M.__index = M
M.CullDistance = 200
local live, TAU = {}, math.pi * 2
local function vec(t) return Vector3.new(t[1], t[2], t[3]) end

-- movement of one part in model space at time t
function M.offset(d, centre, t, state)
	local axis, k = vec(d.axis), d.kind
	if k == "belt" then return CFrame.new(axis * ((t * d.speed / d.step % 1) - 0.5) * d.step) end
	if k == "slide" then return CFrame.new(axis * d.dist * (0.5 - 0.5 * math.cos(t / d.period * TAU))) end
	if k == "gate" then return CFrame.new(axis * d.dist * state) end
	local angle = k == "spin" and t * d.speed % 360 or k == "beltTurn" and ((t * d.speed / d.step % 1) - 0.5) * d.step
		or k == "swing" and d.angle * math.sin(t / d.period * TAU) or d.angle * state
	local p = d.pivot and vec(d.pivot) or centre
	return CFrame.new(p) * CFrame.fromAxisAngle(axis, math.rad(angle)) * CFrame.new(-p)
end

function M.new(model)
	local name = model:GetAttribute("Model") or model.Name
	local motions = Motion[name]
	if not motions then return nil end
	local self = setmetatable({model = model, parts = {}, running = true, clock = nil}, M)
	local frame = model:GetPivot()
	for part, d in motions do
		local p = model:FindFirstChild(name .. "_" .. part, true)
		if p then self.parts[part] = {part = p, rest = frame:ToObjectSpace(p.CFrame), d = d, state = 0} end
	end
	live[self] = true
	return self
end

function M:SetState(part, value) self.parts[part].state = value end
function M:Destroy() live[self] = nil end

function M:Step(t)
	if not self.running then t = self.stopped or t end
	self.stopped = t
	local frame, scale = self.model:GetPivot(), self.model:GetScale()
	assert(scale == 1, "machine models are used at their original size")
	for _, p in self.parts do
		local o = M.offset(p.d, p.rest.Position, t, p.state)
		local carrier = p.d.with and self.parts[p.d.with]
		if carrier then o = M.offset(carrier.d, carrier.rest.Position, t, carrier.state) * o end
		p.part.CFrame = frame * o * p.rest
	end
end

if RunService:IsClient() then
	RunService.PreRender:Connect(function()
		local t, cam = workspace:GetServerTimeNow() % 3600, workspace.CurrentCamera
		for m in live do
			if not m.model.Parent then live[m] = nil
			elseif (m.model:GetPivot().Position - cam.CFrame.Position).Magnitude < M.CullDistance then m:Step(t) end
		end
	end)
end
return M
