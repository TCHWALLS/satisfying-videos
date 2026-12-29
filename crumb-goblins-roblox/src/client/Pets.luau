--!strict
-- Block-built pets that trail behind every player.
local Players = game:GetService("Players")
local Config = require(game:GetService("ReplicatedStorage").Shared.Config)
local Pets = {}
type Follower = { model: Model, pos: Vector3 }
local owned: { [Player]: { team: string, list: { Follower } } } = {}
function Pets.build(id: number): Model
	local p, m = Config.PETS[id], Instance.new("Model")
	local function box(c: string, x: number, y: number, z: number, w: number, h: number, d: number): Part
		local b = Instance.new("Part"); b.Anchored = true; b.CanCollide = false; b.CanQuery = false; b.CanTouch = false; b.Material = Enum.Material.SmoothPlastic; b.Color = Color3.fromHex(c)
		b.Size = Vector3.new(w, h, d) * 2; b.CFrame = CFrame.new(x * 2, y * 2, -z * 2); b.Parent = m
		return b
	end
	local c, k = p.color, (id - 1) % 6
	m.PrimaryPart = box(c, 0, 0.5, 0, 0.9, 0.8, 1); box(c, 0, 0.95, 0.45, 0.75, 0.65, 0.6); box(c, 0, 0.6, -0.65, 0.25, 0.25, 0.5)
	for _, s in { -1, 1 } do
		box("33203a", s * 0.2, 1.05, 0.77, 0.14, 0.2, 0.05)
		if k == 0 then box("ff8fab", s * 0.35, 1.4, 0.4, 0.35, 0.35, 0.12) elseif k == 1 then box(c, s * 0.55, 0.55, 0, 0.2, 0.45, 0.6)
		elseif k == 3 then box(c, s * 0.22, 1.5, 0.5, 0.12, 0.5, 0.12) elseif k == 4 then box("33203a", s * 0.5, 0.15, 0.2, 0.25, 0.25, 0.4)
		else box("fff7e6", s * 0.85, 0.85, -0.1, 0.9, 0.12, 0.8) end
	end
	if p.rarity == 3 then box("ffd166", 0, 1.45, 0.45, 0.5, 0.25, 0.4) end
	return m
end
local function clear(player: Player) local o = owned[player]; if o then for _, f in o.list do f.model:Destroy() end; owned[player] = nil end end
Players.PlayerRemoving:Connect(clear)
function Pets.step(dt: number, eye: Vector3)
	for _, player in Players:GetPlayers() do
		local char = player.Character
		local r = char and char:FindFirstChild("HumanoidRootPart")
		local team = player:GetAttribute("Team")
		if not r or not r:IsA("BasePart") or type(team) ~= "string" or (r.Position - eye).Magnitude > 260 then clear(player); continue end
		local o = owned[player]
		if not o or o.team ~= team then
			clear(player); o = { team = team, list = {} }; owned[player] = o
			for id in string.gmatch(team, "%d+") do local m = Pets.build(tonumber(id) :: number); m.Parent = workspace; table.insert(o.list, { model = m, pos = r.Position }) end
		end
		for i, f in o.list do
			local a = (i - (#o.list + 1) / 2) * 0.62
			local goal = (r.CFrame * CFrame.Angles(0, a, 0) * CFrame.new(0, -3, 8)).Position
			local gap = (goal - f.pos).Magnitude
			f.pos = if gap > 60 then goal else f.pos:Lerp(goal, math.min(1, dt * 7))
			local _, yaw = r.CFrame:ToOrientation()
			local hop = math.abs(math.sin(os.clock() * 7 + i)) * math.min(1.2, gap * 0.4)
			f.model:PivotTo(CFrame.new(f.pos + Vector3.new(0, 1 + hop, 0)) * CFrame.Angles(0, yaw, 0))
		end
	end
end
return Pets
