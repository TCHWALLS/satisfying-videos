-- CreatureAnimator (ModuleScript, ReplicatedStorage). Client-side joint animation.
-- Every imported mesh keeps its file name (Body_1, Tail1_1, Jaw_1, Body_Glow_5DFFD6 ...),
-- and RigData says where each joint is, so no bones or uploaded animations are needed.
--
--   local Animator = require(ReplicatedStorage.CreatureAnimator)
--   local stop = Animator.play(model)          -- model.Name must match a RigData entry
--   ...move the model by moving its PrimaryPart; everything else follows
local RunService = game:GetService("RunService")
local RigData = require(script.Parent:WaitForChild("RigData"))

local Animator = {}
local active = {}
local connection = nil

local function v3(t)
	return Vector3.new(t[1], t[2], t[3])
end

-- Works out where each mesh sits relative to the main body mesh, at whatever scale it was imported.
function Animator.setup(model)
	local data = RigData[model:GetAttribute("Creature") or model.Name]
	if not data then
		return nil
	end
	local byName = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			byName[d.Name] = d
		end
	end
	local rootInfo = data.meshes[1]
	for _, info in data.meshes do
		if info.name == "Body_1" then
			rootInfo = info
		end
	end
	local root = byName[rootInfo.name]
	if not root then
		return nil
	end
	local scale = root.Size.Magnitude / v3(rootInfo.size).Magnitude
	local rig = { root = root, scale = scale, parts = {}, joints = data.joints, t0 = math.random() * 10 }
	rig.rootInv = CFrame.new(v3(rootInfo.center) * scale):Inverse()
	for _, info in data.meshes do
		local part = byName[info.name]
		if part and part ~= root then
			table.insert(rig.parts, { part = part, joint = info.part, rest = CFrame.new(v3(info.center) * scale) })
		end
	end
	model.PrimaryPart = root
	return rig
end

-- Joint transforms in the model's own space at time t. Parents always come before children.
function Animator.pose(rig, t)
	local world = {}
	for _, j in rig.joints do
		local parent = (j.parent and world[j.parent]) or CFrame.new()
		if j.amp ~= 0 then
			local pivot = CFrame.new(v3(j.pivot) * rig.scale)
			local angle = math.rad(j.amp) * math.sin(t * j.freq * math.pi * 1.2 + j.phase)
			world[j.name] = parent * pivot * CFrame.fromAxisAngle(v3(j.axis), angle) * pivot:Inverse()
		else
			world[j.name] = parent
		end
	end
	return world
end

local function step()
	local now = os.clock()
	local camera = workspace.CurrentCamera
	local parts, frames = {}, {}
	for model, rig in active do
		if not rig.root:IsDescendantOf(workspace) then
			active[model] = nil
		elseif (rig.root.Position - camera.CFrame.Position).Magnitude < 400 then
			local world = Animator.pose(rig, now + rig.t0)
			local base = rig.root.CFrame * rig.rootInv
			for _, p in rig.parts do
				table.insert(parts, p.part)
				table.insert(frames, base * world[p.joint] * p.rest)
			end
		end
	end
	if #parts > 0 then
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

function Animator.play(model)
	local rig = Animator.setup(model)
	if not rig then
		warn("CreatureAnimator: no rig for " .. model:GetFullName())
		return function() end
	end
	active[model] = rig
	if not connection then
		connection = RunService.RenderStepped:Connect(step)
	end
	return function()
		active[model] = nil
	end
end

return Animator
