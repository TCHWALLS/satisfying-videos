--!strict
-- Turns generated MeshData and texture buffers into MeshParts at runtime, with no uploaded assets.
local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Castaway")
local MeshData = require(Shared.MeshData)

local Factory = {}
type Mesh = MeshData.MeshData
local ATTR = Enum.MeshAttribute

Factory.warnings = {} :: { string }
local function warnOnce(key: string, msg: any)
	if not table.find(Factory.warnings, key) then
		table.insert(Factory.warnings, key)
		warn(`[Castaway] {key}: {msg}`)
	end
end

local surfaces: { [string]: SurfaceAppearance } = {}
local flatTextures: { [string]: any } = {}

local function image(size: number, pixels: buffer): EditableImage?
	local img = AssetService:CreateEditableImage({ Size = Vector2.new(size, size) })
	if img then
		img:WritePixelsBuffer(Vector2.zero, Vector2.new(size, size), pixels)
	end
	return img
end
Factory.image = image

-- Baked content costs far less memory than a live editable. Falls back to the live object.
local function bake(object: any): any
	local live = Content.fromObject(object)
	local ok, result, content = pcall(function()
		return AssetService:CreateDataModelContentAsync(live)
	end)
	if ok and result == Enum.CreateContentResult.Success then
		object:Destroy()
		return content
	end
	warnOnce("bake", result)
	return live
end

function Factory.material(name: string, set: any, alpha: Enum.AlphaMode?)
	local maps = {}
	for key, buf in { ColorMap = set.color, NormalMap = set.normal, RoughnessMap = set.rough } do
		local img = image(set.size, buf)
		if img then
			maps[key] = bake(img)
		else
			warnOnce("texture memory", `no budget left for {name}.{key}`)
		end
	end
	flatTextures[name] = maps.ColorMap
	local ok, sa = pcall(function()
		return AssetService:CreateSurfaceAppearanceAsync(maps)
	end)
	if ok and sa then
		sa.AlphaMode = alpha or Enum.AlphaMode.Overlay
		sa.Name = name
		surfaces[name] = sa
	else
		warnOnce("surface " .. name, sa)
	end
end

-- For maps that keep changing (animated water normals): the caller owns the images.
function Factory.liveMaterial(name: string, maps: { [string]: any }, alpha: Enum.AlphaMode)
	local ok, sa = pcall(function()
		return AssetService:CreateSurfaceAppearanceAsync(maps)
	end)
	if ok and sa then
		sa.AlphaMode = alpha
		sa.Name = name
		surfaces[name] = sa
	else
		warnOnce("surface " .. name, sa)
	end
end

function Factory.dress(part: MeshPart, material: string, tint: Color3?): SurfaceAppearance?
	local sa = surfaces[material]
	if sa then
		local c = sa:Clone()
		if tint then
			c.Color = tint
		end
		c.Parent = part
		return c
	elseif flatTextures[material] then
		part.TextureContent = flatTextures[material]
	end
	return nil
end

export type Live = {
	part: MeshPart,
	mesh: EditableMesh,
	v: { number },
	n: { number },
	u: { number },
	c: { number },
}

local function editable(m: Mesh): (EditableMesh?, any)
	local em = AssetService:CreateEditableMesh()
	if not em then
		warnOnce("mesh memory", "editable mesh budget exhausted; some objects will be missing")
		return nil, nil
	end
	local v = em:BatchAdd(ATTR.Vertex, m.p)
	local n = em:BatchAdd(ATTR.Normal, m.n)
	local u = em:BatchAdd(ATTR.UV, m.uv)
	local c = (em :: any):BatchAdd(ATTR.Color, m.c, m.a)
	local count = #m.t
	local fv, fn, fu, fc = table.create(count), table.create(count), table.create(count), table.create(count)
	for i, t in m.t do
		local a, b, d = t[1], t[2], t[3]
		fv[i] = { v[a], v[b], v[d] }
		fn[i] = { n[a], n[b], n[d] }
		fu[i] = { u[a], u[b], u[d] }
		fc[i] = { c[a], c[b], c[d] }
	end
	local f = em:BatchAdd(ATTR.Face, fv)
	em:BatchSetFaceAttributes(f, fn)
	em:BatchSetFaceAttributes(f, fu)
	em:BatchSetFaceAttributes(f, fc)
	em:RemoveUnused()
	return em, { v = v, n = n, u = u, c = c }
end

export type Options = { hull: boolean?, double: boolean?, material: string?, tint: Color3?, precise: boolean? }

local function finish(part: MeshPart, o: Options)
	part.Anchored = true
	part.CanCollide = o.hull == true
	part.CanQuery = o.hull == true
	part.CanTouch = o.hull == true
	part.DoubleSided = o.double == true
	part.Material = Enum.Material.Sand
	part.Color = Color3.new(1, 1, 1)
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	if o.material then
		Factory.dress(part, o.material, o.tint)
	end
end

-- Static part. The mesh must be centred on its bounding box (MeshData:recenter()). Yields.
function Factory.part(m: Mesh, o: Options): MeshPart?
	local em = editable(m)
	if not em then
		return nil
	end
	local ok, part = pcall(function()
		return AssetService:CreateMeshPartAsync(bake(em), {
			CollisionFidelity = if o.hull then Enum.CollisionFidelity.Hull else Enum.CollisionFidelity.Box,
			RenderFidelity = Enum.RenderFidelity.Precise,
		})
	end)
	if not ok then
		warnOnce("mesh part", part)
		return nil
	end
	finish(part, o)
	return part
end

-- Part whose vertices we keep moving. Box collision unless hull is set. Yields.
function Factory.live(m: Mesh, o: Options): Live?
	local em, ids = editable(m)
	if not em then
		return nil
	end
	local ok, part = pcall(function()
		return AssetService:CreateMeshPartAsync(Content.fromObject(em), {
			CollisionFidelity = if o.hull then Enum.CollisionFidelity.Hull else Enum.CollisionFidelity.Box,
			RenderFidelity = Enum.RenderFidelity.Precise,
		})
	end)
	if not ok then
		warnOnce("live mesh part", part)
		return nil
	end
	finish(part, o)
	return { part = part, mesh = em, v = ids.v, n = ids.n, u = ids.u, c = ids.c }
end

-- Two invisible specks that pin the bounding box, so moving vertices never shifts or rescales the part.
function Factory.pinBounds(m: Mesh, half: Vector3)
	for _, s in { -1, 1 } do
		local p = half * s
		local a = m:vert(p, nil, nil, nil, 0)
		local b = m:vert(p - Vector3.new(0.01 * s, 0, 0), nil, nil, nil, 0)
		local c = m:vert(p - Vector3.new(0, 0.01 * s, 0), nil, nil, nil, 0)
		m:tri(a, b, c)
	end
end

return Factory
