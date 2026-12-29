--!strict
-- Draws the shared cakes. The server only sends column heights, so eating stays cheap on phones.
local Config = require(game:GetService("ReplicatedStorage").Shared.Config)
local Cakes = {}
local B = Config.BLOCK
type Block = { part: Part, y: number, v: number }
type Drawn = { model: Folder, cols: { [number]: { Block } } }
local heights: { [number]: { number } } = {}
local drawn: { [number]: Drawn } = {}
local falling: { [{ Block }]: Vector3 } = {}
Cakes.onEaten = function(_position: Vector3, _color: Color3) end

local function at(i: number, c: number): Vector3 local col = Config.CAKES[i][c]; return Vector3.new(col.x, 0, col.z + Config.zoneZ(i)) end
local function column(i: number, c: number, d: Drawn, drop: number)
	local colors, h, pos, blocks = Config.ZONES[i].colors, Config.CAKES[i][c].h, at(i, c), {}
	for l = h - heights[i][c] + 1, h do
		local p = Instance.new("Part")
		p.Anchored = true; p.Size = Vector3.one * B; p.Material = Enum.Material.SmoothPlastic; p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
		local shade = 0.92 + math.random() * 0.08
		local k = Color3.fromHex(if l == h then colors[4] else colors[(l - 1) % 3 + 1]); p.Color = Color3.new(k.R * shade, k.G * shade, k.B * shade)
		local y = (#blocks + 0.5) * B + drop
		p.CFrame = CFrame.new(pos.X, y, pos.Z); p.Parent = d.model
		table.insert(blocks, { part = p, y = y, v = 0 })
	end
	d.cols[c] = blocks
	if drop > 0 then falling[blocks] = pos end
end
local function erase(i: number)
	local d = drawn[i]; if not d then return end
	drawn[i] = nil; for _, b in d.cols do falling[b] = nil end; d.model:Destroy()
end
local function draw(i: number, drop: boolean)
	erase(i)
	local d: Drawn = { model = Instance.new("Folder"), cols = {} }
	d.model.Name = "Cake" .. i; d.model.Parent = workspace; drawn[i] = d
	task.spawn(function()
		for c in Config.CAKES[i] do
			if drawn[i] ~= d then return end
			column(i, c, d, if drop then 80 + math.random() * 30 else 0)
			if c % 25 == 0 then task.wait() end
		end
	end)
end
function Cakes.receive(i: number, kind: string, list: { number })
	if kind ~= "eat" then heights[i] = list; if drawn[i] then draw(i, kind == "refill") end; return end
	local h = heights[i]; if not h then return end
	for k = 1, #list, 2 do
		local c, left = list[k], list[k + 1]; h[c] = left
		local blocks = drawn[i] and drawn[i].cols[c]
		if blocks then
			local pos = at(i, c)
			while #blocks > left do local b = table.remove(blocks, 1) :: Block; Cakes.onEaten(pos + Vector3.new(0, 3, 0), b.part.Color); b.part:Destroy() end
			falling[blocks] = pos
		end
	end
end
-- only the island you are on and its neighbours exist on your device
function Cakes.near(zone: number)
	for i = 1, #Config.ZONES do
		if math.abs(i - zone) <= 1 then if not drawn[i] and heights[i] then draw(i, false) end else erase(i) end
	end
end
function Cakes.step(dt: number)
	for blocks, pos in falling do
		local moving = false
		for k, b in blocks do
			local y = (k - 0.5) * B
			if b.y > y then b.v += 170 * dt; b.y = math.max(y, b.y - b.v * dt); if b.y > y then moving = true else b.v = 0 end; b.part.CFrame = CFrame.new(pos.X, b.y, pos.Z) end
		end
		if not moving then falling[blocks] = nil end
	end
end
return Cakes
