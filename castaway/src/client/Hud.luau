--!strict
-- As little interface as possible: a loading veil, a dot, and a line of text that fades away.
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local Hud = {}
local gui: ScreenGui, dot: Frame, hint: TextLabel, veil: Frame, status: TextLabel, bar: Frame, vitals: TextLabel
local FONT = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.Medium)

local function make(class: string, props: { [string]: any }, parent: Instance): any
	local i = Instance.new(class)
	for k, v in props do
		(i :: any)[k] = v
	end
	i.Parent = parent
	return i
end

local function text(props: { [string]: any }, parent: Instance): TextLabel
	local t = make("TextLabel", {
		BackgroundTransparency = 1, FontFace = FONT, TextColor3 = Color3.new(1, 1, 1), TextSize = 17,
		TextStrokeTransparency = 0.8, AnchorPoint = Vector2.new(0.5, 0.5),
	}, parent)
	for k, v in props do
		t[k] = v
	end
	return t
end

function Hud.build()
	gui = make("ScreenGui", { Name = "Castaway", IgnoreGuiInset = true, ResetOnSpawn = false, DisplayOrder = 10 }, Players.LocalPlayer:WaitForChild("PlayerGui"))
	dot = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(4, 4),
		BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.6, BorderSizePixel = 0,
	}, gui)
	make("UICorner", { CornerRadius = UDim.new(1, 0) }, dot)
	hint = text({ Position = UDim2.fromScale(0.5, 0.86), Size = UDim2.new(0.9, 0, 0, 48), Text = "", TextTransparency = 1, TextWrapped = true }, gui)
	vitals = text({ Position = UDim2.fromScale(0.5, 0.93), Size = UDim2.new(0.9, 0, 0, 24), Text = "", TextSize = 15, TextTransparency = 0.25 }, gui)
	veil = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(12, 17, 20), BorderSizePixel = 0, ZIndex = 5 }, gui)
	status = text({ Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, 0, 0, 30), Text = "", ZIndex = 6 }, veil)
	local track = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.5, 26), Size = UDim2.new(0.24, 0, 0, 2),
		BackgroundColor3 = Color3.fromRGB(60, 72, 76), BorderSizePixel = 0, ZIndex = 6,
	}, veil)
	bar = make("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = Color3.fromRGB(224, 214, 186), BorderSizePixel = 0, ZIndex = 7 }, track)
end

function Hud.loading(label: string, k: number)
	status.Text = label
	bar.Size = UDim2.fromScale(math.clamp(k, 0, 1), 1)
end

function Hud.reveal(time: number)
	status.Text = ""
	bar.Visible = false
	for _, d in veil:GetChildren() do
		(d :: any).Visible = false
	end
	TweenService:Create(veil, TweenInfo.new(time, Enum.EasingStyle.Sine), { BackgroundTransparency = 1 }):Play()
end
function Hud.cover(time: number)
	TweenService:Create(veil, TweenInfo.new(time), { BackgroundTransparency = 0 }):Play()
end

local token = 0
function Hud.say(message: string, seconds: number?)
	token += 1
	local mine = token
	hint.Text = message
	TweenService:Create(hint, TweenInfo.new(0.35), { TextTransparency = 0.1 }):Play()
	task.delay(seconds or 4, function()
		if token == mine then
			TweenService:Create(hint, TweenInfo.new(0.8), { TextTransparency = 1 }):Play()
		end
	end)
end

function Hud.aim(active: boolean)
	dot.BackgroundTransparency = if active then 0.1 else 0.65
	dot.Size = if active then UDim2.fromOffset(6, 6) else UDim2.fromOffset(4, 4)
end

function Hud.vitals(water: number, food: number, warmth: number)
	local t = {}
	if water < 35 then table.insert(t, if water < 12 then "Dying of thirst" else "Thirsty") end
	if food < 30 then table.insert(t, if food < 10 then "Starving" else "Hungry") end
	if warmth < 45 then table.insert(t, if warmth < 20 then "Freezing" else "Cold") end
	vitals.Text = table.concat(t, "   ·   ")
end

return Hud
