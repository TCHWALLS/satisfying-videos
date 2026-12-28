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
