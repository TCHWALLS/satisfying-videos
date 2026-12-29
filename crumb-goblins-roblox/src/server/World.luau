--!strict
-- Builds the six islands out of blocks when the server starts.
local Config = require(game:GetService("ReplicatedStorage").Shared.Config)
local World = {}
local function hex(c: string): Color3 return Color3.fromHex(c) end
local function sign(parent: Instance, text: string, height: number, width: number): TextLabel
	local g = Instance.new("BillboardGui")
	g.Name = "Sign"; g.Size = UDim2.fromScale(width, width / 5); g.StudsOffsetWorldSpace = Vector3.new(0, height, 0); g.MaxDistance = 170; g.LightInfluence = 0
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1); t.BackgroundTransparency = 1; t.TextScaled = true; t.Font = Enum.Font.Arcade; t.Text = text; t.TextColor3 = hex("fff7e6"); t.TextStrokeColor3 = hex("33203a"); t.TextStrokeTransparency = 0
	t.Parent = g; g.Parent = parent
	return t
end
function World.build(): (Folder, TextLabel)
	local rng = Random.new(7)
	local world = Instance.new("Folder"); world.Name = "World"
	local boardText: TextLabel
	for i, Z in Config.ZONES do
		local zone = Instance.new("Folder"); zone.Name = "Zone" .. i; zone.Parent = world
		local oz = Config.zoneZ(i)
		local function box(color: string, x: number, y: number, z: number, w: number, h: number, d: number, name: string?): Part
			local p = Instance.new("Part")
			p.Name = name or "Block"; p.Anchored = true; p.Material = Enum.Material.SmoothPlastic; p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
			p.Size = Vector3.new(w, h, d); p.CFrame = CFrame.new(x, y, z + oz); p.Color = hex(color)
			p.Parent = zone
			return p
		end
		for a = -5, 5 do for b = -5, 5 do
			box(Z.ground[(a + b) % 2 + 1], a * 16, -2, b * 16, 16, 4, 16).CastShadow = false
			if math.max(math.abs(a), math.abs(b)) == 5 then box(Z.side, a * 16, -9 - rng:NextNumber() * 4, b * 16, 16, 12, 16).CastShadow = false end
		end end
		box(Z.side, 0, -20, 0, 120, 24, 120); box(Z.side, 0, -40, 0, 70, 18, 70)
		for _, s in { -1, 1 } do for q = 0, 4 do
			local x, z = s * (76 + rng:NextNumber() * 5), -68 + q * 28 + rng:NextNumber() * 8
			local c = Z.tree
			if i == 1 then box("8a5a34", x, 6, z, 4, 12, 4); box(c, x, 16, z, 16, 8, 16); box(c, x, 22, z, 9, 6, 9)
			elseif i == 2 then box("f6e6f5", x, 5, z, 5, 10, 5); box(c, x, 12, z, 16, 5, 16); box("ffffff", x + 4, 15, z + 4, 3, 2, 3)
			elseif i == 3 then box(c, x, 4, z, 14, 8, 12); box("5a3825", x + 2, 11, z, 8, 6, 8); box("ffcf5c", x - 4, 9, z + 4, 3, 3, 3)
			elseif i == 4 then for k = 0, 3 do box(if k % 2 == 1 then "ffffff" else c, x, 4 + k * 4.4, z, 16 - k * 4, 4.4, 16 - k * 4) end
			elseif i == 5 then box("3d3038", x, 4, z, 14, 8, 14); box("3d3038", x, 10.5, z, 9, 5, 9); box(c, x, 14, z, 6, 2, 6).Material = Enum.Material.Neon
			else for k = 0, 3 do box(if k % 2 == 1 then "ffffff" else c, x, 3 + k * 5.6, z, 6.4 - k * 1.2, 5.6, 6.4 - k * 1.2) end end
		end end
		for q = 0, 4 do box(if q % 2 == 1 then "33203a" else "ffd166", Config.PAD.X - 12 + q * 6, 0.25, Config.PAD.Z, 6, 0.5, 26, if q == 2 then "Pad" else nil) end
		sign((zone :: any).Pad, "Burp pad", 13, 22)
		local jar = box("8fd3f4", Config.JAR.X, 7, Config.JAR.Z, 13, 14, 13, "Jar"); box("d9963f", Config.JAR.X, 5, Config.JAR.Z, 13.4, 8, 13.4); box("33203a", Config.JAR.X, 15, Config.JAR.Z, 15, 3, 15); box("ffd166", Config.JAR.X, 18, Config.JAR.Z, 4, 3, 4)
		sign(jar, "Cookie jar", 16, 22)
		local jp = Instance.new("ProximityPrompt"); jp.ActionText = "Open"; jp.ObjectText = "Cookie jar"; jp.MaxActivationDistance = 18; jp.RequiresLineOfSight = false; jp.HoldDuration = 0; jp.Parent = jar
		local nextZone = Config.ZONES[i + 1]
		if nextZone then
			local len = Config.GAP - Config.HALF * 2
			for q = 0, 4 do box(if q % 2 == 1 then "fff7e6" else "e07a95", 0, -1.5, -Config.HALF - len / 5 * (q + 0.5), 24, 3, len / 5) end
			for _, s in { -1, 1 } do box("33203a", s * 13, 3, -Config.HALF - len / 2, 2, 9, len) end
			local gate = box("d3305f", 0, 12, -Config.HALF + 3, 30, 24, 3, "Gate"); gate.Transparency = 0.25; gate:SetAttribute("Zone", i + 1)
			sign(gate, nextZone.name .. ": " .. Config.format(nextZone.cost), 16, 40)
			local gp = Instance.new("ProximityPrompt"); gp.ActionText = "Unlock"; gp.ObjectText = nextZone.name; gp.MaxActivationDistance = 22; gp.RequiresLineOfSight = false; gp.HoldDuration = 0; gp.Parent = gate
		end
		if i == 1 then
			local spawnAt = Instance.new("SpawnLocation")
			spawnAt.Anchored = true; spawnAt.Size = Vector3.new(20, 1, 12); spawnAt.CFrame = CFrame.new(0, 0, 74); spawnAt.Color = hex("fff7e6"); spawnAt.Material = Enum.Material.SmoothPlastic; spawnAt.Neutral = true; spawnAt.Parent = zone
			local board = box("33203a", -40, 15, 87, 44, 28, 2, "Board")
			local gui = Instance.new("SurfaceGui"); gui.Face = Enum.NormalId.Front; gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; gui.PixelsPerStud = 20
			boardText = Instance.new("TextLabel"); boardText.Size = UDim2.fromScale(0.94, 0.94); boardText.Position = UDim2.fromScale(0.03, 0.03); boardText.BackgroundTransparency = 1; boardText.TextColor3 = hex("ffd166"); boardText.Font = Enum.Font.Arcade; boardText.TextScaled = true; boardText.Text = "Biggest eaters"; boardText.Parent = gui; gui.Parent = board
		end
	end
	for _ = 1, 50 do
		local c = Instance.new("Part"); c.Name = "Cloud"; c.Anchored = true; c.CanCollide = false; c.CanQuery = false; c.CastShadow = false; c.Color = hex("ffffff"); c.Material = Enum.Material.SmoothPlastic
		c.Size = Vector3.new(rng:NextNumber(30, 80), 8, rng:NextNumber(20, 50)); c.CFrame = CFrame.new(rng:NextNumber(-320, 320), rng:NextNumber(-100, -70), rng:NextNumber(-1250, 150)); c.Parent = world
	end
	return world, boardText
end
return World
