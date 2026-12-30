-- LocalScript, StarterPlayerScripts. Runs the screen, the timing bar and every catch you can see: yours up close, other players' in the distance.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Casting = require(ReplicatedStorage:WaitForChild("Casting"))
local CatchAnimator = require(ReplicatedStorage:WaitForChild("CatchAnimator"))
local CatchData = require(ReplicatedStorage:WaitForChild("CatchData"))
local CatchMoves = require(ReplicatedStorage:WaitForChild("CatchMoves"))
local CatchRules = require(ReplicatedStorage:WaitForChild("CatchRules"))
local GameUI = require(ReplicatedStorage:WaitForChild("GameUI"))
local Mutations = require(ReplicatedStorage:WaitForChild("Mutations"))
local RigData = require(ReplicatedStorage:WaitForChild("RigData"))
local ShopData = require(ReplicatedStorage:WaitForChild("ShopData"))
local castRemotes = ReplicatedStorage:WaitForChild("CastRemotes")
local catchRemotes = ReplicatedStorage:WaitForChild("CatchRemotes")
local gameRemotes = ReplicatedStorage:WaitForChild("GameRemotes")
local player = Players.LocalPlayer
local HAND = Vector3.new(0, 0.6, -6) -- where a reeled-in fish ends up, in front of the end of the pier
local TIMING = { Perfect = "7DFFE8", Great = "8DFF7A", Good = "FFE14A", Weak = "FF9D8A" }

local ui
local state = {}
local aiming = nil
local lines = {} -- player -> { hook, bobber, beam, start, flight, fish, show, step }

local function offset()
	return math.sin((os.clock() - aiming) * 3.4)
end

ui = GameUI.new({
	cast = function()
		if aiming then
			local missed = math.abs(offset())
			aiming = nil
			ui.phase("idle")
			castRemotes.Cast:FireServer(missed)
		elseif not lines[player] then
			aiming = os.clock()
			ui.phase("aim")
		end
	end,
	choose = function(choice)
		ui.card(nil)
		catchRemotes.Choice:FireServer(choice)
		if choice == "swim" then
			ui.big("...")
		end
	end,
	action = function(action, key)
		gameRemotes.Action:FireServer(action, key)
	end,
})
ui.phase("idle")

UserInputService.InputBegan:Connect(function(input, handled)
	local kind = input.UserInputType
	if not handled and state.training and not ui.windowOpen() and (kind == Enum.UserInputType.MouseButton1 or kind == Enum.UserInputType.Touch) then
		castRemotes.Tap:FireServer()
	end
end)
local function merge(new)
	for key, value in new do
		state[key] = value
	end
	ui.state(new)
end
castRemotes.State.OnClientEvent:Connect(merge)
gameRemotes.State.OnClientEvent:Connect(merge)

local function incomeMultiplier()
	local total = 1
	for _, info in ShopData.passes do
		if info.income and state.owned and state.owned[info.key] then
			total = total * info.income
		end
	end
	return total
end

local function finish(who)
	local line = lines[who]
	if not line then
		return
	end
	lines[who] = nil
	if line.show then
		line.show.stop()
	end
	line.bobber:Destroy()
	if who == player then
		ui.card(nil)
		ui.big()
		ui.phase("idle")
		workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
	end
end

-- Puts the fish in the water, at the size and in the colours it has now.
local function bring(line)
	if line.show then
		line.show.stop()
	end
	line.show = CatchAnimator.start(line.fish.creature, line.hook, HAND, CatchRules.scale(line.fish))
	Mutations.paint(line.show.model, line.fish.creature, CatchData.mutation[line.fish.mutation].name)
	local box = RigData[line.fish.creature].box
	line.size = math.max(box[4], box[5], box[6]) * CatchRules.scale(line.fish)
end

local function choose(who, line)
	line.show.play("restless")
	line.choosing = os.clock()
	if who == player then
		ui.big()
		ui.card(line.fish, incomeMultiplier())
	end
end

castRemotes.Landed.OnClientEvent:Connect(function(who, distance, _, timing)
	finish(who)
	local bobber = Instance.new("Part")
	bobber.Shape = Enum.PartType.Ball
	bobber.Size = Vector3.new(2, 2, 2)
	bobber.Material = Enum.Material.Neon
	bobber.Color = who:GetAttribute("VIP") and Color3.fromRGB(255, 200, 31) or Color3.fromRGB(255, 59, 78)
	bobber.Anchored = true
	bobber.CanCollide = false
	local floatEnd = Instance.new("Attachment")
	floatEnd.Parent = bobber
	local hand = who.Character and who.Character:FindFirstChild("RightHand")
	if hand then
		local handEnd = hand:FindFirstChild("LineEnd") or Instance.new("Attachment")
		handEnd.Name = "LineEnd"
		handEnd.Position = Vector3.new(0, 3, -4)
		handEnd.Parent = hand
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = handEnd, floatEnd
		beam.Width0, beam.Width1 = 0.12, 0.12
		beam.FaceCamera = true
		beam.Color = ColorSequence.new(Color3.new(1, 1, 1))
		beam.Transparency = NumberSequence.new(0)
		beam.Parent = bobber
	end
	bobber.Parent = workspace
	lines[who] = { hook = Vector3.new(0, 0, -distance), distance = distance, bobber = bobber, start = os.clock(), flight = 1 + distance / 480, size = 9, line = 0 }
	if who == player then
		ui.phase("busy")
		ui.big(timing .. "!", math.floor(distance) .. " studs", TIMING[timing])
		workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable
	end
end)

local handlers = {}
function handlers.bite(who, line)
	task.delay(math.max(0, line.start + line.flight + 0.7 - os.clock()), function()
		if lines[who] ~= line then
			return
		end
		bring(line)
		if who == player then
			ui.big("Bite!", nil, "FFE14A")
		end
		line.show.play("bite", function()
			choose(who, line)
		end)
	end)
end
-- After "swim" the fish is out of sight for a moment, then we find out.
local function reveal(who, line, text, small, colour, wait)
	if who == player then
		ui.big(text, small, colour)
	end
	task.delay(wait, function()
		if lines[who] == line and not line.leaving then
			choose(who, line)
		end
	end)
end
function handlers.nothing(who, line)
	reveal(who, line, "Still there", nil, "DFF3FF", 0.8)
end
function handlers.grow(who, line)
	bring(line)
	line.show.play("restless")
	reveal(who, line, CatchData.size[line.fish.size].name .. "!", "It grew", "8DFF7A", 1.4)
end
function handlers.mutate(who, line)
	Mutations.paint(line.show.model, line.fish.creature, CatchData.mutation[line.fish.mutation].name)
	reveal(who, line, CatchData.mutation[line.fish.mutation].name .. "!", "It mutated", "FFB0F8", 1.4)
end
function handlers.eaten(who, line)
	bring(line)
	if who == player then
		ui.big("Something bigger ate it!", nil, "FFC46A")
	end
	line.show.play("bite", function()
		choose(who, line)
	end)
end
function handlers.lost(who, line)
	line.leaving = true
	line.show.play("escape", function()
		task.wait(0.9)
		if lines[who] == line then
			finish(who)
		end
	end)
	task.delay(line.show.snap(), function()
		if lines[who] == line then
			line.snapped = true
			if who == player then
				ui.big("It got away", RigData[line.fish.creature].name .. " broke the line", "FFB0A8")
			end
		end
	end)
end
function handlers.land(who, line)
	line.leaving = true
	line.reeling = os.clock()
	line.haul = CatchMoves.moves[line.fish.creature].land[1][2]
	if who == player then
		ui.card(nil)
		ui.big()
	end
	local fish = line.fish
	local income = CatchRules.worth(fish) * incomeMultiplier()
	task.delay(line.haul, function()
		if lines[who] == line and who == player then
			ui.big(CatchRules.title(fish), "$" .. Casting.short(income) .. "/s", GameUI.RarityLight[fish.rarity])
		end
	end)
	line.show.play("land", function()
		task.wait(1.1)
		if lines[who] == line then
			finish(who)
		end
	end)
end

catchRemotes.Update.OnClientEvent:Connect(function(who, what, fish)
	local line = lines[who]
	if not line then
		return -- joined halfway through someone else's catch
	end
	line.fish = fish
	line.choosing = nil
	if what == "bite" then
		handlers.bite(who, line)
	elseif what == "land" then
		if line.show then
			handlers.land(who, line)
		else
			finish(who)
		end
	elseif line.show then
		line.diving = os.clock()
		task.delay(1.7, function()
			line.diving = nil
			if lines[who] == line then
				handlers[what](who, line)
			end
		end)
	end
end)

RunService.RenderStepped:Connect(function(dt)
	if aiming then
		ui.needle(offset())
	end
	for who, line in lines do
		local now = os.clock()
		local u = math.min(1, (now - line.start) / line.flight)
		local y = u < 1 and 9 * (1 - u) + math.sin(u * math.pi) * (10 + line.distance * 0.1) or math.sin(now * 4) * 0.3
		local at = Vector3.new(0, y, 1 - (line.distance + 1) * u)
		if line.show then
			local mouth = line.show.mouth()
			at = mouth or at
			line.show.sink = line.diving and math.sin(math.min(1, (now - line.diving) / 1.7) * math.pi) or 0
		end
		line.bobber.Position = at
		line.bobber.Transparency = line.show and 1 or 0
		local beam = line.bobber:FindFirstChildOfClass("Beam")
		if beam then
			beam.Enabled = not line.snapped
		end
		if who == player then
			if line.choosing then
				ui.time(1 - (now - line.choosing) / CatchData.seconds)
			end
			local camera = workspace.CurrentCamera
			local near = line.reeling and math.clamp((now - line.reeling) / line.haul, 0, 1) or 0
			local target = (line.show and line.hook or at):Lerp(HAND, near)
			local away = u < 1 and 26 or (14 + line.size * (camera.ViewportSize.X < camera.ViewportSize.Y and 1.75 or 1.2)) * (1 - near * 0.25)
			local eye = Vector3.new(math.min(17 + near * 12, away * 0.42), math.max(5, away * 0.4) + target.Y, target.Z + away)
			local look = target + Vector3.new(0, line.size * 0.16 - away * (line.choosing and 0.25 or 0.04), 0)
			camera.CFrame = camera.CFrame:Lerp(CFrame.lookAt(eye, look), 1 - math.exp(-dt * (u < 1 and 7 or 4)))
		end
	end
end)
Players.PlayerRemoving:Connect(finish)
