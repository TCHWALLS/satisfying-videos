-- LocalScript, StarterPlayerScripts. Plays each training zone's exercise on every player who is training,
-- moves the zone's machine with them, and swings the rod when someone casts. R15 avatars only.
-- The server sets two attributes on a player: Plot (1 to 6) and Training (zone level, or nil when not training).
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local MoveData = require(ReplicatedStorage:WaitForChild("MoveData"))
local CastData = require(ReplicatedStorage:WaitForChild("CastData"))
local Models = ReplicatedStorage:WaitForChild("Models")
local remotes = ReplicatedStorage:WaitForChild("CastRemotes")
local me = Players.LocalPlayer
local RANGE = 250 -- players further from the camera are not animated
local SWING_FROM, SWING_TO = 0.6, 1.25 -- the part of the practice cast used for a real cast

-- Values between two keys: right arm, left arm, legs, waist, height, turn, mover
local function sample(move, t)
	local keys = move.keys
	t = t % move.time
	local i = 1
	while i < #keys - 1 and t >= keys[i + 1][1] do
		i = i + 1
	end
	local a, b = keys[i], keys[i + 1]
	local u = (t - a[1]) / (b[1] - a[1])
	if not move.linear then
		u = u * u * (3 - 2 * u)
	end
	local out = {}
	for k = 2, #a do
		out[k - 1] = a[k] + (b[k] - a[k]) * u
	end
	return out
end

local function moverOffset(mover, m)
	local x = mover.axis
	if mover.kind == "spin" then
		local pivot = Vector3.new(mover.pivot[1], mover.pivot[2], mover.pivot[3])
		return CFrame.new(pivot) * CFrame.fromAxisAngle(Vector3.new(x[1], x[2], x[3]), math.rad(mover.amount * m)) * CFrame.new(-pivot)
	end
	local d = mover.amount * m
	return CFrame.new(x[1] * d, x[2] * d, x[3] * d)
end

local function still(model)
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = true
			part.CanCollide = false
			part.CanQuery = false
		end
	end
end

local function rope()
	local p = Instance.new("Part")
	p.Name = "Rope"
	p.Color = Color3.fromRGB(255, 230, 176)
	p.Material = Enum.Material.Fabric
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.Parent = workspace
	return p
end

local function span(part, a, b)
	part.Size = Vector3.new(0.25, 0.25, (b - a).Magnitude)
	part.CFrame = CFrame.lookAt((a + b) / 2, b)
end

local function spark(cf, fx)
	local p = Instance.new("Part")
	p.Transparency = 1
	p.Size = Vector3.new(1, 1, 1)
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CFrame = cf * CFrame.new(fx[2], fx[3], fx[4])
	local e = Instance.new("ParticleEmitter")
	e.Color = ColorSequence.new(Color3.fromHex(fx[5]))
	e.LightEmission = 1
	e.Lifetime = NumberRange.new(0.4, 0.8)
	e.Speed = NumberRange.new(10, 18)
	e.SpreadAngle = Vector2.new(60, 60)
	e.Acceleration = Vector3.new(0, -40, 0)
	e.Enabled = false
	e.Parent = p
	p.Parent = workspace
	e:Emit(18)
	task.delay(1, function()
		p:Destroy()
	end)
end

local function flash(model, on)
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.Transparency = on and 0 or 1
		end
	end
end

local active = {} -- player -> what they are doing now
local casts = {} -- player -> when their cast started

local function stop(player)
	local a = active[player]
	if not a then
		return
	end
	active[player] = nil
	for _, name in { "item", "rope", "cable" } do
		if a[name] then
			a[name]:Destroy()
		end
	end
	if a.mover and a.mover.Parent then
		if a.move.mover.kind == "flash" then
			flash(a.mover, false)
		else
			a.mover:PivotTo(a.zone:GetPivot())
		end
	end
	local rod = player.Character and player.Character:FindFirstChild("FishingRod")
	if rod then
		for _, part in rod:GetDescendants() do
			if part:IsA("BasePart") then
				part.LocalTransparencyModifier = 0
			end
		end
	end
end

local function zoneOf(plot)
	for _, zone in CollectionService:GetTagged("TrainingZone") do
		if zone:GetAttribute("Plot") == plot then
			return zone
		end
	end
	return nil
end

local function start(player, character, level, zone)
	local move = MoveData.moves[level]
	local a = { level = level, zone = zone, character = character, move = move, time = 0, mover = zone:FindFirstChild("Mover") }
	local rod = character:FindFirstChild("FishingRod")
	if rod then
		if move.item == "Rod" then
			a.item = rod:Clone()
			for _, d in a.item:GetDescendants() do
				if d:IsA("WeldConstraint") then
					d:Destroy()
				end
			end
		end
		for _, part in rod:GetDescendants() do
			if part:IsA("BasePart") then
				part.LocalTransparencyModifier = 1 -- hide the worn rod while the exercise has its own prop
			end
		end
	end
	if move.item and move.item ~= "Rod" then
		a.item = Models[move.item]:Clone()
	end
	if a.item then
		still(a.item)
		a.item.Parent = workspace
	end
	a.rope = move.rope and rope() or nil
	a.cable = move.cable and rope() or nil
	active[player] = a
end

local function joints(character)
	local function of(part, name)
		local p = character:FindFirstChild(part)
		return p and p:FindFirstChild(name)
	end
	local j = {
		armR = of("RightUpperArm", "RightShoulder"), armL = of("LeftUpperArm", "LeftShoulder"),
		legR = of("RightUpperLeg", "RightHip"), legL = of("LeftUpperLeg", "LeftHip"),
		waist = of("UpperTorso", "Waist"), root = of("LowerTorso", "Root"),
		elbowR = of("RightLowerArm", "RightElbow"), elbowL = of("LeftLowerArm", "LeftElbow"),
		kneeR = of("RightLowerLeg", "RightKnee"), kneeL = of("LeftLowerLeg", "LeftKnee"),
	}
	return j.armR and j.armL and j.legR and j.legL and j.waist and j.root and j or nil
end

local function pose(character, k)
	local j = joints(character)
	if not j then
		return
	end
	local r = math.rad
	j.armR.Transform = CFrame.Angles(r(k[1]), 0, r(k[2]))
	j.armL.Transform = CFrame.Angles(r(k[3]), 0, r(k[4]))
	j.legR.Transform = CFrame.Angles(r(k[5]), 0, 0)
	j.legL.Transform = CFrame.Angles(r(k[6]), 0, 0)
	j.waist.Transform = CFrame.Angles(r(k[7]), r(k[8]), 0)
	j.root.Transform = CFrame.new(0, k[9], 0) * CFrame.Angles(0, r(k[10]), 0)
	for _, name in { "elbowR", "elbowL", "kneeR", "kneeL" } do
		if j[name] then
			j[name].Transform = CFrame.new()
		end
	end
end

local tapped = 0
UserInputService.InputBegan:Connect(function(input, handled)
	if not handled and (input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch) then
		tapped = os.clock()
	end
end)
remotes:WaitForChild("Landed").OnClientEvent:Connect(function(who)
	casts[who] = os.clock()
end)
Players.PlayerRemoving:Connect(function(player)
	stop(player)
	casts[player] = nil
end)

-- PreSimulation runs after the default animations, so these poses win over them.
RunService.PreSimulation:Connect(function(dt)
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local level = player:GetAttribute("Training")
		local near = root and (root.Position - workspace.CurrentCamera.CFrame.Position).Magnitude < RANGE
		local training = level and near and humanoid and humanoid.MoveDirection.Magnitude < 0.1 and humanoid.FloorMaterial ~= Enum.Material.Air
		local zone = training and zoneOf(player:GetAttribute("Plot"))
		local a = active[player]
		if a and (not zone or a.level ~= level or a.zone ~= zone or a.character ~= character) then
			stop(player)
			a = nil
		end
		if zone and not a and zone:GetAttribute("Level") == level then
			start(player, character, level, zone)
			a = active[player]
			if player == me then -- line up with the machine
				local at = zone:GetPivot() * CFrame.new(a.move.at[1], 0, a.move.at[2]) * CFrame.Angles(0, math.rad(a.move.face), 0)
				root.CFrame = CFrame.new(at.X, root.Position.Y, at.Z) * at.Rotation
			end
		end
		if a then
			local before = a.time % a.move.time
			a.time = a.time + dt * (player == me and os.clock() - tapped < 0.3 and 1.7 or 1)
			local now = a.time % a.move.time
			a.k = sample(a.move, a.time)
			pose(character, a.k)
			for _, fx in a.move.fx do
				if (before <= fx[1] and (now > fx[1] or now < before)) or (before > fx[1] and now > fx[1] and now < before) then
					spark(zone:GetPivot(), fx)
				end
			end
		elseif casts[player] and near then
			local t = SWING_FROM + os.clock() - casts[player]
			if t < SWING_TO then
				pose(character, sample(MoveData.moves[1], t))
			else
				casts[player] = nil
			end
		end
	end
end)

-- Props, machines and ropes follow once the body has moved.
RunService.PreRender:Connect(function()
	for player, a in active do
		local c = a.character
		local right, left, torso = c:FindFirstChild("RightHand"), c:FindFirstChild("LeftHand"), c:FindFirstChild("UpperTorso")
		if right and left and torso and a.k and a.zone.Parent then
			local k, move, origin = a.k, a.move, a.zone:GetPivot()
			local hands = (right.Position + left.Position) / 2
			if a.item then
				a.item:PivotTo(CFrame.new(move.one and right.Position or hands) * torso.CFrame.Rotation * CFrame.Angles(math.rad(k[1] + move.grip), 0, 0))
			end
			local offset = CFrame.new()
			if a.mover then
				if move.mover.kind == "flash" then
					local on = k[11] > 0.5
					if on ~= a.lit then
						a.lit = on
						flash(a.mover, on)
					end
				else
					offset = moverOffset(move.mover, k[11])
					a.mover:PivotTo(origin * offset)
				end
			end
			if a.rope then
				local p = CFrame.new(move.rope[1], move.rope[2], move.rope[3])
				span(a.rope, hands, (origin * (move.ride and offset * p or p)).Position)
			end
			if a.cable then
				local from, to = move.cable[1], move.cable[2]
				span(a.cable, (origin * CFrame.new(from[1], from[2], from[3])).Position, (origin * offset * CFrame.new(to[1], to[2], to[3])).Position)
			end
		end
	end
end)
