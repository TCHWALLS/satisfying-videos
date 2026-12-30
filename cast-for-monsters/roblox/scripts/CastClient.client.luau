-- LocalScript, StarterPlayerScripts. Power readout, tap to train, timing bar, and the bobber flying down the lane.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Casting = require(ReplicatedStorage:WaitForChild("Casting"))
local CastData = require(ReplicatedStorage:WaitForChild("CastData"))
local remotes = ReplicatedStorage:WaitForChild("CastRemotes")
local player = Players.LocalPlayer
local state = nil
local aiming = nil

local gui = Instance.new("ScreenGui")
gui.Name = "Casting"
gui.ResetOnSpawn = false
gui.Parent = player:WaitForChild("PlayerGui")

local function label(position, size, height)
	local t = Instance.new("TextLabel")
	t.AnchorPoint = Vector2.new(0.5, 1)
	t.Position = position
	t.Size = UDim2.new(0.8, 0, 0, height)
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.FredokaOne
	t.TextSize = size
	t.TextColor3 = Color3.new(1, 1, 1)
	t.TextStrokeTransparency = 0
	t.Text = ""
	t.Parent = gui
	return t
end
local power = label(UDim2.new(0.5, 0, 1, -150), 34, 36)
local info = label(UDim2.new(0.5, 0, 1, -122), 20, 24)

local button = Instance.new("TextButton")
button.AnchorPoint = Vector2.new(0.5, 1)
button.Position = UDim2.new(0.5, 0, 1, -56)
button.Size = UDim2.new(0, 200, 0, 54)
button.BackgroundColor3 = Color3.fromRGB(255, 210, 31)
button.Font = Enum.Font.FredokaOne
button.TextSize = 28
button.Text = "Cast"
button.Parent = gui
Instance.new("UICorner").Parent = button

-- Timing bar: coloured from the same table the server scores with, so what you see is what counts.
local bar = Instance.new("Frame")
bar.AnchorPoint = Vector2.new(0.5, 1)
bar.Position = UDim2.new(0.5, 0, 1, -200)
bar.Size = UDim2.new(0, 320, 0, 26)
bar.BackgroundColor3 = Color3.fromRGB(255, 59, 78)
bar.BorderSizePixel = 0
bar.Visible = false
bar.Parent = gui
local COLORS = { Color3.fromRGB(42, 255, 224), Color3.fromRGB(61, 220, 74), Color3.fromRGB(255, 210, 31) }
for i = 3, 1, -1 do
	local band = Instance.new("Frame")
	band.AnchorPoint = Vector2.new(0.5, 0)
	band.Position = UDim2.fromScale(0.5, 0)
	band.Size = UDim2.fromScale(CastData.timing[i].within, 1)
	band.BackgroundColor3 = COLORS[i]
	band.BorderSizePixel = 0
	band.ZIndex = 5 - i
	band.Parent = bar
end
local needle = Instance.new("Frame")
needle.AnchorPoint = Vector2.new(0.5, 0.5)
needle.Size = UDim2.new(0, 6, 1, 12)
needle.BackgroundColor3 = Color3.new(1, 1, 1)
needle.ZIndex = 6
needle.Parent = bar

local function offset()
	return math.sin((os.clock() - aiming) * 3.4)
end

button.Activated:Connect(function()
	if aiming then
		remotes.Cast:FireServer(math.abs(offset()))
		aiming = nil
		bar.Visible = false
		button.Text = "Cast"
	else
		aiming = os.clock()
		bar.Visible = true
		button.Text = "Release"
	end
end)

UserInputService.InputBegan:Connect(function(input, handled)
	local kind = input.UserInputType
	if not handled and state and state.training and (kind == Enum.UserInputType.MouseButton1 or kind == Enum.UserInputType.Touch) then
		remotes.Tap:FireServer()
	end
end)

remotes.State.OnClientEvent:Connect(function(new)
	state = new
	power.Text = "Power " .. Casting.short(new.power)
	local reach = Casting.distance(Casting.strength(new.power, new.rod))
	local text = "Reach " .. math.floor(reach) .. " studs, zone " .. Casting.zoneAt(reach)
	if new.training then
		text = text .. "  (+" .. Casting.short(Casting.gain(new.gym, new.rebirths)) .. "/s, tap for double)"
	end
	info.Text = text
end)

local flying = {}
remotes.Landed.OnClientEvent:Connect(function(who, distance, zone, timing)
	local bobber = Instance.new("Part")
	bobber.Shape = Enum.PartType.Ball
	bobber.Size = Vector3.new(2, 2, 2)
	bobber.Material = Enum.Material.Neon
	bobber.Color = Color3.fromRGB(255, 59, 78)
	bobber.Anchored = true
	bobber.CanCollide = false
	bobber.Parent = workspace
	table.insert(flying, { part = bobber, start = os.clock(), time = 0.9 + distance / 500, distance = distance })
	if who == player then
		info.Text = timing .. "! " .. math.floor(distance) .. " studs, zone " .. zone
	end
end)

RunService.RenderStepped:Connect(function()
	if aiming then
		needle.Position = UDim2.fromScale(0.5 + offset() / 2, 0.5)
	end
	for i = #flying, 1, -1 do
		local f = flying[i]
		local t = (os.clock() - f.start) / f.time
		local u = math.min(t, 1)
		local y = u < 1 and 9 * (1 - u) + math.sin(u * math.pi) * (10 + f.distance * 0.1) or math.sin(os.clock() * 4) * 0.3
		f.part.Position = Vector3.new(0, y, 1 - (f.distance + 1) * u)
		if t * f.time > f.time + 3 then
			f.part:Destroy()
			table.remove(flying, i)
		end
	end
end)
