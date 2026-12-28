# Block set (200 original blocks)

Original designs for a dig/craft/fight sandbox game. Every block fills a 4-stud cell.

- `models/*.glb`: block meshes, one file per family, textures embedded
- `AllBlocks.blend`: everything in one editable Blender file
- `textures/tile/`: flat tileable 256px textures; `_top` files are for grass, logs and the conveyor
- `textures/atlas/`: the textures the meshes use
- `BlockData.lua`: ModuleScript with IDs, hardness, pickaxe power, drops and flags
- `source/`: generator. `pip install bpy pillow numpy`, then `python source/build.py .`

## Import into Roblox Studio
1. Import each `.glb` with the 3D Importer. Set the scale unit to **Stud**; a stone brick should measure 4 x 4 x 4.
2. Put the imported models in a Folder named `Blocks` in ReplicatedStorage.
3. Paste `BlockData.lua` into a ModuleScript named `BlockData` in ReplicatedStorage.
4. Run this in the Command Bar:

```lua
local data = require(game.ReplicatedStorage.BlockData)
local n = 0
for _, p in game.ReplicatedStorage.Blocks:GetDescendants() do
	local b = p:IsA("MeshPart") and data.ByName[p.Name]
	if b then
		p.Anchored = true
		p.CollisionFidelity = Enum.CollisionFidelity.Box
		p.Transparency = b.transparent and 0.4 or 0
		p:SetAttribute("BlockId", b.id)
		n += 1
	end
end
print(n, "of 200 blocks ready")
```

## Performance
Use the meshes for held items, drops, icons and nearby or player-placed blocks. For mass terrain, use merged Parts with the `textures/tile` images. Gravel is the heaviest mesh at 1,772 triangles.

# Object set (279 original objects)

Everything that is not a full block: furniture, stations, lighting, trees, plants, cave objects, liquids, machines, decor, loot and progression objects.

- `objects/models/*.glb`: one file per category
- `objects/AllObjects.blend`: everything in one editable Blender file
- `objects/ObjectAtlas.png`: the one texture shared by every object except the seven building shapes
- `objects/previews/`: labelled pictures of every object
- `ObjectData.lua`: IDs, sizes, placement (floor, wall, ceiling), light colours and pivots for moving parts
- Rebuild: `python source/build_objects.py . build`, then `python source/build_objects.py . render Furniture Decor`

Each object is a Model whose parts are named `<Object>_<Part>`. `_Body` is fixed, `_Glow` should be Neon, `_Glass` should be see-through, and any other name (`_Lid`, `_Panel`, `_Blade`...) is a moving part.
The building shapes use normal block mapping, so any `textures/tile` image can be used on them.

## Import
Import the `.glb` files as Stud scale into a Folder named `Objects` in ReplicatedStorage, add `ObjectData.lua` as a ModuleScript named `ObjectData`, then run in the Command Bar:

```lua
local data = require(game.ReplicatedStorage.ObjectData)
local found, n = {}, 0
for _, p in game.ReplicatedStorage.Objects:GetDescendants() do
	if not p:IsA("MeshPart") then continue end
	local name, part = p.Name:match("^(.-)_(.+)$")
	local o = name and data.ByName[name]
	if not o then continue end
	p.Anchored = true
	p:SetAttribute("ObjectId", o.id)
	if o.category == "Plants" or o.category == "Liquids" then p.CanCollide = false end
	if part == "Glass" then p.Transparency = 0.6 end
	if part == "Glow" then
		p.TextureID = ""
		local surface = p:FindFirstChildOfClass("SurfaceAppearance")
		if surface then surface:Destroy() end
		p.Material = Enum.Material.Neon
		p.Color = o.light or Color3.new(1, 1, 1)
		if not p:FindFirstChildOfClass("PointLight") then
			local light = Instance.new("PointLight")
			light.Color = p.Color
			light.Range = 16
			light.Parent = p
		end
	end
	local pivot = o.moving and o.moving[part]
	if pivot and p.Parent:IsA("Model") then p:SetAttribute("Hinge", pivot) end
	if not found[name] then found[name] = true; n += 1 end
end
print(n, "of 279 objects ready")
```

`Hinge` is the point a moving part turns around, measured from the object's origin. Check one door first: if the importer moved the model's pivot, set it back before animating.

# Creature set (65 original models)

20 animals, 36 enemies and 9 bosses. Each is split into jointed parts.

- `creatures/models/*.glb`: Animal, Enemy and Boss
- `creatures/AllCreatures.blend`: everything in one editable Blender file
- `creatures/CreatureAtlas.png`: the one texture shared by every creature
- `creatures/previews/`: labelled pictures; `Pose.jpg` shows the joints bent
- `CreatureData.lua`: names, areas, AI types, sizes and joints
- `CreatureRig.lua`: puts a creature together with Motor6D joints
- `CreatureMotion.lua`: basic placeholder movement
- Rebuild: `python source/build_creatures.py . build`, then `python source/build_creatures.py . render Animal Boss1`

## Import
1. Import the three `.glb` files as Stud scale into a Folder named `Creatures` in ReplicatedStorage. Do not merge the meshes.
2. Add the three `.lua` files as ModuleScripts with the same names in ReplicatedStorage.
3. Put this in a LocalScript in StarterPlayerScripts to see one:

```lua
local RS = game:GetService("ReplicatedStorage")
local Rig = require(RS:WaitForChild("CreatureRig"))
local Motion = require(RS:WaitForChild("CreatureMotion"))
local fox = Rig.new("Fox", CFrame.new(0, 0, -20))
fox.Parent = workspace
fox:SetAttribute("Moving", true)
Motion.play(fox)
```

The CFrame is the point on the ground under the creature. For the real game, build creatures on the server and run `Motion.play` on each client. The root part is anchored, so move it with `model:PivotTo()`, or unanchor it once you add your own movement.

# Townsfolk (15 outfits for Roblox's own R15 character)

The body is Roblox's, so only hair, clothes and props are modelled. Body colours are set by the script.

- `townsfolk/Townsfolk.glb`, `Townsfolk.blend`, `TownsfolkAtlas.png`: the outfits
- `townsfolk/preview.jpg`: the outfits on a stand-in body made for the picture. It is not the exact Roblox body.
- `TownsfolkData.lua`: names, body colours and where each piece goes
- `Townsfolk.lua`: dresses the rig and plays Roblox's idle and walk animations
- Rebuild: `python source/build_townsfolk.py . build`

## Import
1. In Studio, open Rig Builder, insert the **R15** body you want, rename it `TownsfolkRig` and move it to ReplicatedStorage.
2. Import `Townsfolk.glb` as Stud scale into a Folder named `TownsfolkOutfits` in ReplicatedStorage. Do not merge the meshes.
3. Add `Townsfolk.lua` and `TownsfolkData.lua` as ModuleScripts with the same names in ReplicatedStorage.
4. Put this in a Script in ServerScriptService to see all 15 in a row:

```lua
local RS = game:GetService("ReplicatedStorage")
local Townsfolk = require(RS:WaitForChild("Townsfolk"))
local Data = require(RS:WaitForChild("TownsfolkData"))
for id, person in Data.ById do
	Townsfolk.new(person.name, CFrame.new(id * 7 - 56, 0, -20))
end
```

The CFrame is the point on the ground under the person. Walk them around with `Humanoid:MoveTo()`.
