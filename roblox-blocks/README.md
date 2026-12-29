# Block set (200 original blocks)

Original designs for a dig/craft/fight sandbox game. Every block fills a 4-stud cell.

- `models/*.glb`: block meshes, one file per family, textures embedded
- `AllBlocks.blend`: everything in one editable Blender file
- `textures/tile/`: flat tileable pixel textures (16 x 16, enlarged to 256px); `_top` files are for grass, logs and the conveyor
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
Use the meshes for held items, drops, icons and nearby or player-placed blocks. For mass terrain, use merged Parts with the `textures/tile` images. Blocks average 190 triangles; the heaviest is 732.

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

# Creature set (123 original models)

20 animals, 36 enemies, 9 bosses, 12 summoned helpers and turrets, 10 pets, 8 mounts, 20 event enemies and 8 mini-bosses. Each is split into jointed parts. Mounts get a `RiderSeat`.

- `creatures/models/*.glb`: Animal, Enemy, Boss, Minion, Pet, Mount, Event and MiniBoss
- `creatures/AllCreatures.blend`: everything in one editable Blender file
- `creatures/CreatureAtlas.png`: the one texture shared by every creature
- `creatures/previews/`: labelled pictures; `Pose.jpg` and `Pose2.jpg` show the joints bent
- `CreatureData.lua`: names, areas, AI types, sizes and joints
- `CreatureRig.lua`: puts a creature together with Motor6D joints
- `CreatureMotion.lua`: basic placeholder movement
- Rebuild: `python source/build_creatures.py . build`, then `python source/build_creatures.py . render Animal Boss1`

## Import
1. Import the eight `.glb` files as Stud scale into a Folder named `Creatures` in ReplicatedStorage. Do not merge the meshes.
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

# Items (338 original models)

Tools, weapons, materials, pickups, potions, food, ammo, projectiles, boss trophies and relics, grapples and fishing gear.

- `items/models/*.glb`, `items/AllItems.blend`, `items/ItemAtlas.png`, `items/previews/`
- `ItemData.lua`: IDs, names, categories and sizes
- `ItemModel.lua`: turns an item into a Tool or a plain part
- Rebuild: `python source/build_items.py . build`, then `python source/build_items.py . render Tools:0:30`

Import the `.glb` files as Stud scale into a Folder named `Items` in ReplicatedStorage and add both `.lua` files as ModuleScripts. In a server Script:

```lua
local ItemModel = require(game.ReplicatedStorage.ItemModel)
game.Players.PlayerAdded:Connect(function(player)
	ItemModel.tool("CopperPickaxe").Parent = player:WaitForChild("Backpack")
end)
```

`ItemModel.part("Fireball")` returns a loose part for drops and projectiles.

# Wearables (105 original models)

16 armor sets of 3 pieces, 8 wings, 4 boots, 7 jump and glide items, 29 accessories and 9 boss masks, fitted to Roblox's R15 body.

- `wearables/models/*.glb`, `wearables/AllWearables.blend`, `wearables/WearableAtlas.png`, `wearables/previews/` (the body in the pictures is a stand-in)
- `WearableData.lua`: slots, sets and where each piece goes
- `Wearables.lua`: puts pieces on and takes them off
- Rebuild: `python source/build_wear.py . build`, then `python source/build_wear.py . render ArmorMetal`

Import the `.glb` files as Stud scale into a Folder named `WearableModels` in ReplicatedStorage and add both `.lua` files as ModuleScripts. In a server Script, after the character has loaded:

```lua
local Wearables = require(game.ReplicatedStorage.Wearables)
Wearables.equipSet(character, "Copper")
Wearables.equip(character, "GloombatWings")
```

Run `Wearables.flap(character)` in a LocalScript to move the wings.

# Landmarks (8 blueprints)

Sky island, crypt entrance, sunken temple, abandoned cabin, miner's hideout, underworld ruins, shipwreck and desert tomb. They are built from the block and object sets, so players can mine them.

- `LandmarkData.lua`: the blueprints
- `Landmarks.lua`: places them
- `landmarks/*.jpg`: outside view and cut-open view
- Rebuild: `python source/build_landmarks.py . build`, then `python source/build_landmarks.py . render SkyIsland`

Set up the `Blocks` and `Objects` folders first, then in a server Script:

```lua
local Landmarks = require(game.ReplicatedStorage.Landmarks)
Landmarks.build("AbandonedCabin", CFrame.new(0, 0, 0))
```

If your world has its own block grid, use `Landmarks.eachBlock(name, function(blockName, x, y, z) ... end)` instead.

## Boss attacks

`boss-attacks/` is a browser viewer that plays 27 attacks, three for each of the nine bosses, with the real models, joints and projectiles.

- `attacks.js`: each attack as a timeline (wind-up, ground warning, hit, recovery) and the safe path a player can take
- `engine.js`: arena, particles, camera and a check that lists anything that touches the player
- `models.json`: made by `python source/export_attacks.py .`
- Run it: `python -m http.server` inside `boss-attacks/`, then open the page
- These are previews of the motion. The attacks are not Roblox scripts yet; the timings and part names are ready to port.

## Automation machines

45 machines, belts, pipes and power pieces, plus 58 goods that ride the belts. Every cube is 0.25 stud, so 16 cubes make one 4-stud block and the cubes are the same size as the block texture's pixels.

- `automation/models/*.glb`: one file per group (Move, Liquid, Make, Process, Power, Finish, Goods); `automation/AutomationAtlas.png` is their one texture
- `MachineData.lua`: size in blocks, doors and sockets, moving parts, power, tiers
- `MachineMotion.lua`: moves the parts; a machine only moves while it has something to work on
- `MachinePlacement.lua`: snaps a machine to the grid, says if it fits, and finds what it connects to
- `automation/factory/`: a running demo factory for the browser

Rules every machine follows:

- It fills whole blocks. Its origin is the bottom centre of its footprint; front = -Z.
- Belts run 1.5 studs above the floor of a block. Item doors are centred on a block side and start at belt height: blue = in, orange = out.
- Pipes and yellow power sockets sit 2 studs up, in the middle of a block side.
- The `Trim` part shows the tier. Clear its `TextureID` and set `Color` from `MachineData.Tiers`.
- Only the harvester's arms (they reach over the crops) and the lift platform (it rides up the shaft) leave their own blocks.

```lua
local MachinePlacement = require(game.ReplicatedStorage.MachinePlacement)
local grid = MachinePlacement.newGrid()
local cell = MachinePlacement.snap("AutoFurnace", hit.Position, hit.Normal, turns)
local machine = grid:place("AutoFurnace", cell, turns) -- nil when something is in the way
model:PivotTo(MachinePlacement.cframe("AutoFurnace", cell, turns))
```

Rebuild from `source/`: `python build_auto.py .. build`, `python build_auto.py .. render Move Make Process`, `python export_factory.py ..`. Check with `python auto_check.py` (line-up) and `python auto_motion.py` (moving parts never cut into fixed ones).
