-- GameUI (ModuleScript, ReplicatedStorage). Draws the whole screen: cash and Power, upgrades, the catch card, shop, fish index and rebirth.
-- Same layout as the viewer. Icons and fish are the voxel models themselves, so there are no images to upload.
-- CastClient builds it once with GameUI.new(callbacks) and calls the functions it returns.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local CastData = require(script.Parent:WaitForChild("CastData"))
local Casting = require(script.Parent:WaitForChild("Casting"))
local CatchData = require(script.Parent:WaitForChild("CatchData"))
local CatchRules = require(script.Parent:WaitForChild("CatchRules"))
local RigData = require(script.Parent:WaitForChild("RigData"))
local ShopData = require(script.Parent:WaitForChild("ShopData"))
local TankData = require(script.Parent:WaitForChild("TankData"))

local INK = Color3.fromHex("10283F")
local WHITE = Color3.new(1, 1, 1)
local C = {
	gold = { "FFC81F", "D98A00" },
	green = { "37D64F", "1A9A35" },
	blue = { "2AA5FF", "0F6FD0" },
	pink = { "FF4FA0", "C21F6C" },
	purple = { "A45BFF", "6F2CC8" },
	teal = { "1FD8C0", "0F9A8C" },
	red = { "FF4B55", "C01F34" },
	grey = { "8FA2B3", "6C8092" },
}
local RARITY = { "7F95A8", "33C254", "2A90FF", "B04AFF", "FF9D1F", "FF3B6E" }
local RARITY_LIGHT = { "DFE9F1", "8DFF7A", "8ACCFF", "DCB0FF", "FFC46A", "FF9AB4" }
local OMEN = { "DFF3FF", "C9B8FF", "BAFFB0", "FFB8B0" }
local ZONES = { "Shallows", "Coral Reef", "Kelp Forest", "Deep Blue", "Shipwreck Graveyard", "Frozen Sea", "Toxic Tide", "Lava Ocean", "Sunken Atlantis", "Space Tide" }

local GameUI = { Zones = ZONES, RarityLight = RARITY_LIGHT }
local short = Casting.short

local function make(class, props, parent)
	local o = Instance.new(class)
	for key, value in props do
		o[key] = value
	end
	o.Parent = parent
	return o
end

local function outline(parent, thickness, radius)
	make("UICorner", { CornerRadius = UDim.new(0, radius or 12) }, parent)
	make("UIStroke", { Color = INK, Thickness = thickness or 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, parent)
end

local function box(props, parent, radius, thickness)
	props.BorderSizePixel = 0
	local f = make("Frame", props, parent)
	outline(f, thickness, radius)
	return f
end

local function words(text, size, props, parent)
	local t = make("TextLabel", {
		BackgroundTransparency = 1,
		Font = Enum.Font.FredokaOne,
		Text = text,
		TextSize = size,
		TextColor3 = WHITE,
		TextWrapped = true,
		Size = UDim2.new(1, 0, 0, size + 6),
	}, nil)
	for key, value in props do
		t[key] = value
	end
	make("UIStroke", { Color = INK, Thickness = math.max(1.5, size / 11) }, t)
	t.Parent = parent
	return t
end

-- A chunky toy-brick button: bright face, darker lower edge, dark outline.
local function button(text, colour, props, parent, clicked)
	local b = make("TextButton", { AutoButtonColor = true, BackgroundColor3 = Color3.fromHex(C[colour][2]), BorderSizePixel = 0, Text = "" }, nil)
	for key, value in props do
		b[key] = value
	end
	outline(b, 3, 12)
	local face = make("Frame", { Name = "Face", BackgroundColor3 = Color3.fromHex(C[colour][1]), BorderSizePixel = 0, Size = UDim2.new(1, 0, 1, -6) }, b)
	make("UICorner", { CornerRadius = UDim.new(0, 12) }, face)
	make("UIGradient", { Rotation = 90, Color = ColorSequence.new(WHITE, Color3.fromRGB(214, 214, 214)) }, face)
	local label = words(text, props.TextSize or 20, { Name = "Label", Size = UDim2.new(1, -8, 1, -6), Position = UDim2.fromOffset(4, 0), ZIndex = 3 }, b)
	b.Parent = parent
	b.Activated:Connect(function()
		if b:GetAttribute("Off") ~= true then
			clicked()
		end
	end)
	return b, label
end

local function enable(b, on, colour)
	if b:GetAttribute("Off") == not on then
		return
	end
	b:SetAttribute("Off", not on)
	local pair = C[on and colour or "grey"]
	b.BackgroundColor3 = Color3.fromHex(pair[2])
	b.Face.BackgroundColor3 = Color3.fromHex(pair[1])
end

-- A voxel model as a picture. dark = an unseen fish, shown as a shape only.
local function picture(info, props, parent, dark, yaw)
	props.BackgroundTransparency = 1
	props.LightColor = WHITE
	props.LightDirection = Vector3.new(1, -1.5, 2)
	props.Ambient = Color3.fromRGB(170, 175, 200)
	if dark then
		props.ImageColor3 = Color3.new(0, 0, 0)
		props.ImageTransparency = 0.5
	end
	local view = make("ViewportFrame", props, parent)
	local source = ReplicatedStorage:WaitForChild("Models"):FindFirstChild(info.model)
	if source then
		local model = source:Clone()
		model.Parent = view
		local frame, size = model:GetBoundingBox()
		local camera = make("Camera", { FieldOfView = 20 }, view)
		local a = math.rad(yaw or -28)
		local away = Vector3.new(math.sin(a), 0.3, -math.cos(a)).Unit * (size.Magnitude * 0.5 / math.tan(math.rad(10)) * 0.92)
		camera.CFrame = CFrame.lookAt(frame.Position + away, frame.Position)
		view.CurrentCamera = camera
	end
	return view
end

local function icon(name, props, parent)
	return picture(ShopData.icons[name], props, parent)
end

function GameUI.new(on)
	local ui = {}
	local gui = make("ScreenGui", { Name = "Game", ResetOnSpawn = false, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, IgnoreGuiInset = false }, Players.LocalPlayer:WaitForChild("PlayerGui"))
	local root = make("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5) }, gui)
	local scale = make("UIScale", {}, root)
	local camera = workspace.CurrentCamera
	local function resize()
		local size = camera.ViewportSize
		scale.Scale = math.clamp(math.min(size.X / 900, size.Y / 620), 0.55, 1.35)
		root.Size = UDim2.fromScale(1 / scale.Scale, 1 / scale.Scale)
	end
	camera:GetPropertyChangedSignal("ViewportSize"):Connect(resize)
	resize()
	local hud = make("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, root)
	local idle = make("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, hud) -- hidden while a fish is on the line
	local latest = {}

	-- progress to the next zone
	local zoneName = words("", 24, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 8), Size = UDim2.fromOffset(460, 30) }, idle)
	local rail = box({ AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 42), Size = UDim2.fromOffset(420, 18), BackgroundColor3 = Color3.fromHex("17395A") }, idle, 8)
	local fill = make("Frame", { BackgroundColor3 = Color3.fromHex("FFC81F"), BorderSizePixel = 0, Size = UDim2.fromScale(0, 1) }, rail)
	make("UICorner", { CornerRadius = UDim.new(0, 8) }, fill)
	local nextZone = words("", 16, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 64), Size = UDim2.fromOffset(420, 22) }, idle)

	-- cash and Power
	local function pill(name, y)
		local p = box({ AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 12, 1, y), Size = UDim2.fromOffset(190, 54), BackgroundColor3 = Color3.fromHex("17395A"), BackgroundTransparency = 0.2 }, hud, 14)
		icon(name, { Size = UDim2.fromOffset(46, 46), Position = UDim2.fromOffset(4, 4) }, p)
		local big = words("", 26, { Position = UDim2.fromOffset(54, 3), Size = UDim2.new(1, -60, 0, 28), TextXAlignment = Enum.TextXAlignment.Left }, p)
		local small = words("", 14, { Position = UDim2.fromOffset(54, 31), Size = UDim2.new(1, -60, 0, 18), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Color3.fromHex("C9F5CF") }, p)
		return big, small
	end
	local cash, earning = pill("Cash1", -74)
	local power, gaining = pill("Power", -12)

	-- shop, fish index, rebirth
	local open = {}
	for i, entry in { { "shop", "Shop", "Shop", "red" }, { "index", "Index", "Fish", "blue" }, { "rebirth", "Rebirth", "Rebirth", "purple" } } do
		local b, label = button(entry[3], entry[4], { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 12, 0.42, (i - 2) * 92), Size = UDim2.fromOffset(82, 84), TextSize = 17 }, idle, function()
			open[entry[1]]()
		end)
		label.Position = UDim2.fromOffset(2, 50)
		label.Size = UDim2.new(1, -4, 0, 24)
		icon(entry[2], { Size = UDim2.fromOffset(52, 52), Position = UDim2.fromOffset(15, 2), ZIndex = 2 }, b)
	end

	-- upgrades
	local upgrades = {}
	for i, entry in { { "gym", "Train", "Training", "teal" }, { "rod", "Rod", "Rod", "blue" }, { "tank", "TankSpace", "Tank", "pink" } } do
		local b, label = button("", entry[4], { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -12, 0.42, (i - 2) * 74), Size = UDim2.fromOffset(206, 66), TextSize = 18 }, idle, function()
			on.action(entry[1])
		end)
		label.Position = UDim2.fromOffset(60, 4)
		label.Size = UDim2.new(1, -66, 0, 24)
		label.TextXAlignment = Enum.TextXAlignment.Left
		local cost = words("", 15, { Position = UDim2.fromOffset(60, 30), Size = UDim2.new(1, -66, 0, 20), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 }, b)
		icon(entry[2], { Size = UDim2.fromOffset(50, 50), Position = UDim2.fromOffset(5, 5), ZIndex = 2 }, b)
		upgrades[entry[1]] = { button = b, label = label, cost = cost, name = entry[3], colour = entry[4] }
	end

	-- cast button and timing bar, coloured from the same table the server scores with
	local castButton, castLabel = button("Cast", "gold", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.fromOffset(210, 74), TextSize = 36 }, hud, function()
		on.cast()
	end)
	local bar = box({ AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -106), Size = UDim2.fromOffset(380, 30), BackgroundColor3 = Color3.fromHex("FF3B4E"), Visible = false }, hud, 9, 4)
	for i, colour in { "FFD21F", "3DDC4A", "2AFFE0" } do
		make("Frame", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0), Size = UDim2.fromScale(CastData.timing[4 - i].within, 1), BackgroundColor3 = Color3.fromHex(colour), BorderSizePixel = 0, ZIndex = 1 + i }, bar)
	end
	local needle = box({ AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.new(0, 8, 1, 14), BackgroundColor3 = WHITE, ZIndex = 6 }, bar, 4, 2)

	-- big words in the middle of the screen
	local big = words("", 58, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.16), Size = UDim2.new(1, -20, 0, 64), ZIndex = 8 }, hud)
	local sub = words("", 24, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.16, 66), Size = UDim2.new(1, -20, 0, 30), ZIndex = 8 }, hud)
	local bigScale = make("UIScale", {}, big)
	function ui.big(text, small, colour)
		big.Text, sub.Text = text or "", small or ""
		big.TextColor3 = Color3.fromHex(colour or "FFFFFF")
		sub.TextColor3 = big.TextColor3
		if text and text ~= "" then
			bigScale.Scale = 0.3
			TweenService:Create(bigScale, TweenInfo.new(0.35, Enum.EasingStyle.Back), { Scale = 1 }):Play()
		end
	end

	-- the choice
	local card = box({ AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = UDim2.fromOffset(540, 286), BackgroundColor3 = Color3.fromHex("255C97"), Visible = false, ZIndex = 5 }, hud, 18, 4)
	local title = words("", 30, { Position = UDim2.fromOffset(10, 8), Size = UDim2.new(1, -20, 0, 34) }, card)
	local worth = words("", 22, { Position = UDim2.fromOffset(10, 42), Size = UDim2.new(1, -20, 0, 26), RichText = true }, card)
	local sign = box({ Position = UDim2.fromOffset(14, 74), Size = UDim2.new(1, -28, 0, 34) }, card, 10)
	local signText = make("TextLabel", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Font = Enum.Font.FredokaOne, TextSize = 19, TextColor3 = INK, Text = "" }, sign)
	local odds = {}
	for i, entry in { { "loss", "gets away" }, { "grow", "grows" }, { "mutate", "mutates" }, { "eaten", "bigger fish eats it" } } do
		local cell = make("Frame", { BackgroundColor3 = INK, BackgroundTransparency = 0.35, BorderSizePixel = 0, Position = UDim2.new((i - 1) / 4, i == 1 and 14 or 7, 0, 118), Size = UDim2.new(0.25, i % 3 == 1 and -21 or -10, 0, 58) }, card)
		make("UICorner", { CornerRadius = UDim.new(0, 10) }, cell)
		odds[entry[1]] = words("", 23, { Position = UDim2.fromOffset(0, 3), TextColor3 = Color3.fromHex(i == 1 and "FFB0A8" or "FFFFFF") }, cell)
		words(entry[2], 13, { Position = UDim2.fromOffset(2, 31), Size = UDim2.new(1, -4, 0, 24) }, cell)
	end
	local reel = button("Reel in", "green", { Position = UDim2.fromOffset(14, 188), Size = UDim2.new(0.5, -21, 0, 66), TextSize = 28 }, card, function()
		on.choose("reel")
	end)
	local swim = button("Let it swim", "blue", { Position = UDim2.new(0.5, 7, 0, 188), Size = UDim2.new(0.5, -21, 0, 66), TextSize = 28 }, card, function()
		on.choose("swim")
	end)
	local clock = make("Frame", { BackgroundColor3 = Color3.fromHex("FFC81F"), BorderSizePixel = 0, Position = UDim2.new(0, 14, 1, -20), Size = UDim2.new(1, -28, 0, 8) }, card)
	make("UICorner", { CornerRadius = UDim.new(0, 4) }, clock)
	local function percent(v)
		return (v >= 10 or v % 1 < 0.05) and string.format("%.0f%%", v) or string.format("%.1f%%", v)
	end
	function ui.card(fish, multiplier)
		card.Visible = fish ~= nil
		if not fish then
			return
		end
		local last = CatchRules.last(fish)
		title.Text = CatchRules.title(fish)
		worth.Text = string.format('<font color="#%s">%s</font>  <font color="#8DFF7A">$%s/s</font>', RARITY_LIGHT[fish.rarity], CatchData.rarity[fish.rarity].name, short(CatchRules.worth(fish) * multiplier))
		local omen = last and 4 or CatchRules.sign(fish)
		sign.BackgroundColor3 = Color3.fromHex(OMEN[omen])
		signText.Text = last and "It is worn out. Time to reel it in" or CatchData.omen[omen].name
		local chance = last and { loss = 0, grow = 0, mutate = 0, eaten = 0 } or CatchRules.chances(fish)
		for key, label in odds do
			label.Text = last and "" or percent(chance[key])
			label.Parent.Visible = not last
		end
		swim.Visible = not last
		reel.Size = last and UDim2.new(1, -28, 0, 66) or UDim2.new(0.5, -21, 0, 66)
	end
	function ui.time(part)
		clock.Size = UDim2.new(math.clamp(part, 0, 1), -28, 0, 8)
	end

	-- windows
	local shade = make("TextButton", { AutoButtonColor = false, Text = "", BackgroundColor3 = Color3.fromHex("0B1F33"), BackgroundTransparency = 0.5, Size = UDim2.fromScale(1, 1), Visible = false, ZIndex = 20 }, root)
	local panel = box({ AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(760, 540), BackgroundColor3 = Color3.fromHex("3A90DC"), Active = true, ZIndex = 21 }, shade, 20, 4)
	local showing = nil
	function ui.close()
		shade.Visible = false
		showing = nil
	end
	shade.Activated:Connect(ui.close)
	local function window(kind, name, iconName, colour, tabs, tab, pick)
		showing = kind
		shade.Visible = true
		for _, child in panel:GetChildren() do
			if child:IsA("GuiObject") then
				child:Destroy()
			end
		end
		local head = make("Frame", { BackgroundColor3 = Color3.fromHex(C[colour][1]), BorderSizePixel = 0, Size = UDim2.new(1, 0, 0, 62) }, panel)
		make("UICorner", { CornerRadius = UDim.new(0, 20) }, head)
		icon(iconName, { Size = UDim2.fromOffset(54, 54), Position = UDim2.fromOffset(10, 4) }, head)
		words(name, 34, { Position = UDim2.fromOffset(74, 12), Size = UDim2.new(1, -150, 0, 40), TextXAlignment = Enum.TextXAlignment.Left }, head)
		button("X", "red", { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -10, 0, 7), Size = UDim2.fromOffset(48, 48), TextSize = 26 }, head, ui.close)
		local top = 72
		if tabs then
			local row = make("ScrollingFrame", { BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromOffset(12, top), Size = UDim2.new(1, -24, 0, 54), ScrollBarThickness = 0, ScrollingDirection = Enum.ScrollingDirection.X, AutomaticCanvasSize = Enum.AutomaticSize.X, CanvasSize = UDim2.new() }, panel)
			make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 8), VerticalAlignment = Enum.VerticalAlignment.Center }, row)
			make("UIPadding", { PaddingLeft = UDim.new(0, 4), PaddingRight = UDim.new(0, 4) }, row)
			for i, text in tabs do
				button(text, i == tab and "gold" or "blue", { Size = UDim2.fromOffset(34 + #text * 10, 42), TextSize = 18 }, row, function()
					pick(i)
				end)
			end
			top = 130
		end
		local body = make("ScrollingFrame", { BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromOffset(12, top), Size = UDim2.new(1, -24, 1, -top - 10), ScrollBarThickness = 8, AutomaticCanvasSize = Enum.AutomaticSize.Y, CanvasSize = UDim2.new() }, panel)
		make("UIPadding", { PaddingTop = UDim.new(0, 5), PaddingLeft = UDim.new(0, 5), PaddingBottom = UDim.new(0, 8) }, body)
		return body
	end

	function open.shop(tab)
		tab = tab or 1
		local body = window("shop", "Shop", "Shop", "red", { "Forever", "Special fish", "Boosts" }, tab, open.shop)
		make("UIGridLayout", { CellSize = UDim2.fromOffset(226, 256), CellPadding = UDim2.fromOffset(12, 12), SortOrder = Enum.SortOrder.LayoutOrder }, body)
		local function item(info, order, colour)
			local own = latest.owned and latest.owned[info.key]
			local cell = box({ BackgroundColor3 = Color3.fromHex(colour), LayoutOrder = order }, body, 15)
			local spot = { Size = UDim2.fromOffset(104, 104), Position = UDim2.new(0.5, -52, 0, 4) }
			if info.pet then
				local fish = TankData.fish[info.pet[1]]
				local view = picture(fish, spot, cell, false, -48)
				view.Ambient = info.pet[2] == 2 and Color3.fromRGB(255, 200, 60) or Color3.fromRGB(230, 140, 255)
			else
				icon(info.icon, spot, cell)
			end
			words(info.name, 22, { Position = UDim2.fromOffset(4, 108), Size = UDim2.new(1, -8, 0, 26) }, cell)
			local text = info.text
			if info.cash and tab == 3 then
				text = text .. "\n$" .. short(math.max(info.least, info.cash * 3600 * (latest.income or 0)))
			elseif info.power and tab == 3 then
				text = text .. "\n+" .. short(math.max(info.least, info.power * 3600 * (latest.gain or 0))) .. " Power"
			end
			words(text, 15, { Position = UDim2.fromOffset(6, 134), Size = UDim2.new(1, -12, 0, 60), Font = Enum.Font.GothamBold }, cell)
			local b = button(own and "Owned" or (utf8.char(0xE002) .. " " .. info.robux), "green", { Position = UDim2.new(0, 10, 1, -58), Size = UDim2.new(1, -20, 0, 50), TextSize = 25 }, cell, function()
				on.action("buy", info.key)
			end)
			enable(b, not own, "green")
		end
		if tab == 3 then
			for i, info in ShopData.products do
				item(info, i, info.cash and "1F9A48" or "1F6FD0")
			end
		else
			for i, info in ShopData.passes do
				if (info.pet ~= nil) == (tab == 2) then
					item(info, i, tab == 2 and "E0543A" or "7A3BD8")
				end
			end
		end
	end

	function open.index(zone)
		zone = zone or Casting.zoneAt(latest.distance or 0)
		local seen, count = {}, 0
		for _, name in latest.seen or {} do
			seen[name] = true
			count = count + 1
		end
		local body = window("index", "Fish " .. count .. "/110", "Index", "blue", ZONES, zone, open.index)
		make("UIGridLayout", { CellSize = UDim2.fromOffset(136, 150), CellPadding = UDim2.fromOffset(9, 9), SortOrder = Enum.SortOrder.LayoutOrder }, body)
		for rarity, names in CatchRules.roster[zone] do
			for _, name in names do
				local cell = box({ BackgroundColor3 = Color3.fromHex(RARITY[rarity]), LayoutOrder = rarity }, body, 13)
				picture(TankData.fish[name], { Size = UDim2.fromOffset(100, 96), Position = UDim2.new(0.5, -50, 0, 2) }, cell, not seen[name], -48)
				words(seen[name] and RigData[name].name or "???", 16, { Position = UDim2.new(0, 2, 0, 98), Size = UDim2.new(1, -4, 0, 22) }, cell)
				local info = CatchData.rarity[rarity]
				words(info.name .. ", " .. info.chance .. "%", 13, { Position = UDim2.new(0, 2, 0, 122), Size = UDim2.new(1, -4, 0, 20) }, cell)
			end
		end
	end

	function open.rebirth()
		local body = window("rebirth", "Rebirth", "Rebirth", "purple")
		local times = latest.rebirths or 0
		local zone = Casting.rebirthZone(times)
		icon("Rebirth", { Size = UDim2.fromOffset(150, 150), Position = UDim2.new(0.5, -75, 0, 0) }, body)
		words("Training x" .. times + 1 .. (zone and " to x" .. times + 2 or ""), 34, { Position = UDim2.fromOffset(0, 156), Size = UDim2.new(1, 0, 0, 40) }, body)
		words(zone and "Your Power goes back to 1. You keep your fish, cash, rod, tank and training zone." or "You have done every rebirth.", 19, { Position = UDim2.new(0.1, 0, 0, 204), Size = UDim2.new(0.8, 0, 0, 70) }, body)
		local ready = zone ~= nil and (latest.best or 1) >= zone
		local b = button(not zone and "Max" or ready and "Rebirth" or "Reach " .. ZONES[zone], "purple", { Position = UDim2.new(0.5, -150, 0, 290), Size = UDim2.fromOffset(300, 66), TextSize = 26 }, body, function()
			on.action("rebirth")
			ui.close()
		end)
		enable(b, ready, "purple")
	end

	-- new: any of cash, income, tank, capacity, owned, seen, power, gym, rod, rebirths, best, gain, training
	function ui.state(new)
		local bought = false
		for key in new.owned or {} do
			bought = bought or not (latest.owned and latest.owned[key])
		end
		for key, value in new do
			latest[key] = value
		end
		local s = latest
		if not s.power or not s.cash then
			return
		end
		s.distance = Casting.distance(Casting.strength(s.power, s.rod))
		local zone = Casting.zoneAt(s.distance)
		local from = zone > 1 and CastData.length * (zone - 1) or CastData.shore
		cash.Text = "$" .. short(s.cash)
		earning.Text = "$" .. short(s.income) .. " a second"
		power.Text = short(s.power)
		gaining.Text = s.training and "+" .. short(s.gain) .. " a second, tap for more" or "Train in your circle"
		zoneName.Text = ZONES[zone] .. ", " .. math.floor(s.distance) .. " studs"
		fill.Size = UDim2.fromScale(math.clamp((s.distance - from) / (CastData.length * zone - from), 0, 1), 1)
		nextZone.Text = zone < #ZONES and ZONES[zone + 1] .. " at " .. short(CastData.reach[zone + 1] / CastData.rods[s.rod].mult) .. " Power" or "The last zone"
		local offers = {
			gym = { s.gym, CastData.gyms[s.gym + 1] },
			rod = { s.rod, CastData.rods[s.rod + 1] },
			tank = { s.tank, TankData.levels[s.tank + 1] },
		}
		for key, offer in offers do
			local u, level, nextItem = upgrades[key], offer[1], offer[2]
			u.label.Text = u.name .. " " .. level
			local gives = nextItem and (key == "gym" and short(nextItem.gain) .. "/s" or key == "rod" and "x" .. nextItem.mult or s.capacity + 1 .. " fish")
			u.cost.Text = nextItem and "$" .. short(nextItem.cost) .. ", " .. gives or "Max level"
			enable(u.button, nextItem ~= nil and s.cash >= nextItem.cost, u.colour)
		end
		if bought and showing == "shop" then
			open.shop()
		end
	end

	-- phase: "idle", "aim" or "busy" (from the cast until the fish is kept or gone)
	function ui.phase(phase)
		idle.Visible = phase == "idle"
		castButton.Visible = phase ~= "busy"
		bar.Visible = phase == "aim"
		castLabel.Text = phase == "aim" and "Release" or "Cast"
		if phase ~= "idle" then
			ui.close()
		end
	end
	function ui.needle(offset)
		needle.Position = UDim2.fromScale(0.5 + offset / 2, 0.5)
	end
	function ui.windowOpen()
		return showing ~= nil
	end
	return ui
end

return GameUI
