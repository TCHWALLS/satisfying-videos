--!strict
-- Boots the island, then runs it. Order inside a frame matters:
--   PreSimulation: water -> forces on everything -> sand
--   PreRender:     camera -> hands -> drawing
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Castaway")
local Config = require(Shared.Config)
local Textures = require(Shared.Textures)
local Island = require(Shared.Island)
local Hud = require(script.Hud)
local Factory = require(script.Factory)
local Ground = require(script.Ground)
local Water = require(script.Water)
local Effects = require(script.Effects)
local Fire = require(script.Fire)
local Bodies = require(script.Bodies)
local Flora = require(script.Flora)
local Player = require(script.Player)
local Hands = require(script.Hands)
local Survival = require(script.Survival)
local Sky = require(script.Sky)

local player = Players.LocalPlayer
local ready = ReplicatedStorage:WaitForChild("CastawayReady") :: RemoteEvent

Hud.build()
Workspace.Gravity = Config.Gravity
for _, t in { Enum.CoreGuiType.Backpack, Enum.CoreGuiType.PlayerList, Enum.CoreGuiType.Health, Enum.CoreGuiType.EmotesMenu } do
	pcall(StarterGui.SetCoreGuiEnabled, StarterGui, t, false)
end

-- generation ------------------------------------------------------------------------------
-- Yield whenever a slice has used up a frame's worth of time.
local slice = os.clock()
local label = ""
local function breathe(k: number)
	if os.clock() - slice > 0.03 then
		Hud.loading(label, k)
		task.wait()
		slice = os.clock()
	end
end
local function stage(text: string, k: number)
	label = text
	Hud.loading(text, k)
	task.wait()
	slice = os.clock()
end

local started = os.clock()
Sky.build()
Effects.build()
stage("Raising the island", 0.02)
Ground.generate(function(k)
	breathe(0.02 + k * 0.16)
end)
for i, name in Textures.names() do
	stage("Weathering surfaces", 0.18 + i * 0.035)
	local size = if name == "sand" then Config.SandTextureSize elseif name == "leaf" or name == "skin" then 256 else Config.TextureSize
	local set = Textures.make(name, size, function()
		breathe(0.18 + i * 0.035)
	end)
	local alpha = if name == "foam" then Enum.AlphaMode.Transparency else Enum.AlphaMode.Overlay
	Factory.material(name, set, alpha)
end
stage("Laying down sand", 0.42)
Ground.build(function(k)
	breathe(0.42 + k * 0.2)
end)
Flora.templates(function(text)
	stage(text:sub(1, 1):upper() .. text:sub(2), 0.66)
end)
stage("Scattering driftwood", 0.72)
Flora.plant(function(k)
	breathe(0.72 + k * 0.1)
end)
stage("Filling the sea", 0.84)
local ripples = Textures.ripples(Config.RippleSize, Config.RippleFrames, function()
	breathe(0.86)
end)
Water.build(ripples, function()
	breathe(0.9)
end)
stage("Waking up", 0.94)
Hands.build(Color3.fromRGB(214, 164, 128), function()
	breathe(0.95)
end)

-- spawn ----------------------------------------------------------------------------------------
-- Wash up just above the waterline, on the sheltered side, facing the trees.
local function shore(): (Vector3, number)
	local a = math.atan2(0.557, 0.83) + 0.35
	local dx, dz = math.cos(a), math.sin(a)
	local r = 300
	while r > 20 and Island.coast(dx * r, dz * r) < 11 do
		r -= 1
	end
	local x, z = dx * r, dz * r
	return Vector3.new(x, Ground.field:height(x, z), z), math.atan2(dx, dz)
end

local running = false
local function spawnIn()
	ready:FireServer()
end
local function onCharacter(char: Model)
	local at, yaw = shore()
	running = false
	Hands.releaseAll()
	Player.attach(char, at)
	Player.yaw, Player.pitch = yaw, -0.12
	Ground.update(at, true)
	Water.teleport(at)
	Survival.reset()
	-- let the surf settle into the beach before anyone sees it
	for _ = 1, 90 do
		Water.step(1 / 30, at)
	end
	local colors = char:FindFirstChildOfClass("BodyColors")
	if colors then
		Hands.setTone(colors.RightArmColor3)
	end
	Player.release()
	running = true
	Hud.reveal(3.5)
	local h = char:WaitForChild("Humanoid") :: Humanoid
	h.Died:Once(function()
		Hands.releaseAll()
		Hud.cover(3)
		task.wait(5)
		spawnIn()
	end)
end
player.CharacterAdded:Connect(onCharacter) -- CharacterAutoLoads is off, so there is never one already
spawnIn()

-- input --------------------------------------------------------------------------------------------
-- Mouse buttons ARE your arms: left button = right hand, right button = left hand.
local learned = {}
local function teach(key: string, message: string, seconds: number?)
	if not learned[key] then
		learned[key] = true
		Hud.say(message, seconds or 7)
	end
end

local function use()
	for _, side in { 1, -1 } do
		local b = Hands.held(side)
		if b and b.kind == "nuthalf" then
			if b.stage == 1 then
				b.stage = 2
				Survival.drink(24)
				Hud.say("Cool coconut water. The flesh is still in there.")
			else
				Survival.eat(17)
				Hud.say("You scrape the shell clean. The husk will burn.")
				b.stage = 1
				b.kind = "husk"
			end
			return
		elseif b and b.kind == "nut" then
			Hud.say("It needs cracking open. Something hard would do it.")
			return
		end
	end
end

local function grabOrDrop(side: number)
	if Hands.held(side) then
		Hands.drop(side)
		return
	end
	local aim = Hands.aim()
	if aim and aim.body then
		if not Hands.grab(side, aim) then
			if not Hands.canLift(aim.body) then
				Hud.say("Too heavy.", 2)
			end
		else
			teach("work", "Hold the left mouse button and move the mouse to swing it.  R turns it.  Scroll reaches.  G throws.", 9)
		end
	end
end

UserInputService.InputBegan:Connect(function(input, busy)
	if busy or not running then
		return
	end
	local k, t = input.KeyCode, input.UserInputType
	if t == Enum.UserInputType.MouseButton1 or k == Enum.KeyCode.ButtonR2 then
		if Hands.held(1) then
			Hands.work[1] = true
		else
			local aim = Hands.aim()
			if aim and aim.kind == "body" then
				grabOrDrop(1)
			elseif aim and aim.kind == "sand" then
				Hands.dig(aim)
			end
		end
	elseif t == Enum.UserInputType.MouseButton2 or k == Enum.KeyCode.ButtonL2 then
		if Hands.held(-1) then
			Hands.work[-1] = true
		else
			local aim = Hands.aim()
			if aim and aim.kind == "body" then
				grabOrDrop(-1)
			end
		end
	elseif k == Enum.KeyCode.E or k == Enum.KeyCode.ButtonR1 then
		grabOrDrop(1)
	elseif k == Enum.KeyCode.Q or k == Enum.KeyCode.ButtonL1 then
		grabOrDrop(-1)
	elseif k == Enum.KeyCode.G or k == Enum.KeyCode.ButtonY then
		Hands.throw(if Hands.held(1) then 1 else -1)
	elseif k == Enum.KeyCode.F or k == Enum.KeyCode.ButtonX then
		use()
	elseif k == Enum.KeyCode.R then
		Hands.spin = true
	end
end)
UserInputService.InputEnded:Connect(function(input)
	local k, t = input.KeyCode, input.UserInputType
	if t == Enum.UserInputType.MouseButton1 or k == Enum.KeyCode.ButtonR2 then
		Hands.work[1] = false
	elseif t == Enum.UserInputType.MouseButton2 or k == Enum.KeyCode.ButtonL2 then
		Hands.work[-1] = false
	elseif k == Enum.KeyCode.R then
		Hands.spin = false
	end
end)
UserInputService.InputChanged:Connect(function(input, busy)
	if not running then
		return
	end
	if input.UserInputType == Enum.UserInputType.MouseMovement then
		local d = input.Delta
		if not Hands.mouse(d.X, d.Y) then
			Player.look(d.X, d.Y)
		end
	elseif input.UserInputType == Enum.UserInputType.MouseWheel and not busy then
		Hands.extend += input.Position.Z
	end
end)
-- the default camera script would fight for the right mouse button
ContextActionService:UnbindAction("RbxCameraKeypress")

-- loop ------------------------------------------------------------------------------------------------
local function guard(name: string, fn: (...any) -> ())
	-- one broken system should never freeze the rest; report each once
	local reported = false
	return function(...)
		local ok, err = pcall(fn, ...)
		if not ok and not reported then
			reported = true
			warn(`[Castaway] {name}: {err}`)
		end
	end
end

local obstacleClock, relaxTurn = 0, 0
local simulate = guard("simulation", function(dt: number)
	local pos = Player.position()
	obstacleClock += dt
	if obstacleClock > 0.25 then
		obstacleClock = 0
		local list = table.clone(Flora.boulders)
		Bodies.obstacles(list)
		Water.setObstacles(list)
		Water.applyObstacles()
	end
	Water.step(dt, pos)
	Player.simulate(dt)
	Bodies.step(dt, pos)
	relaxTurn += 1
	if relaxTurn % 2 == 0 then
		Ground.field:relax()
	end
end)
local hudClock = 0
local render = guard("render", function(dt: number)
	UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
	UserInputService.MouseIconEnabled = false
	Player.updateCamera(dt)
	Hands.update(dt)
	Ground.update(Player.position())
	Water.render(dt)
	Flora.update(dt, Player.camera.Position)
	Fire.update(dt)
	Survival.update(dt, Sky.daylight)
	Sky.update(dt)
	hudClock += dt
	if hudClock > 0.12 then
		hudClock = 0
		local aim = Hands.aim()
		Hud.aim(aim ~= nil and aim.body ~= nil)
		Hud.vitals(Survival.water, Survival.food, Survival.warmth)
		if aim and aim.body then
			teach("grab", "Click to pick it up. Left button is your right hand, right button your left.")
		elseif aim and aim.kind == "sand" and Player.pitch < -0.7 then
			teach("dig", "Click the sand to dig.")
		elseif aim and aim.kind == "tree" then
			teach("tree", "Bare hands won't fell it. Crack two stones together until one leaves an edge.")
		end
	end
end)
RunService.PreSimulation:Connect(function(dt)
	if running then
		simulate(math.min(dt, 1 / 20))
	end
end)
RunService:BindToRenderStep("Castaway", Enum.RenderPriority.Camera.Value + 1, function(dt)
	if running then
		render(math.min(dt, 1 / 15))
	end
end)
print(string.format("[Castaway] island ready in %.1fs", os.clock() - started))
