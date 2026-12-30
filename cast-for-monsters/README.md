# Cast for Monsters: zones 1-5

Stud-voxel models for the Roblox game: five zones and ten creatures (one common and one
headliner per zone), generated from code so any of them can be changed and rebuilt.

| Zone | Common | Headliner |
|---|---|---|
| 1 Shallows | Shrimp | Buff Crab (Legendary) |
| 2 Coral Reef | Clownfish | Hammerhead (Legendary) |
| 3 Kelp Forest | Kelp Bass | Kelp Dragon (Secret) |
| 4 Deep Blue | Tuna | Megalodon (Secret) |
| 5 Shipwreck Graveyard | Rusty Piranha | Ghost Kraken (Legendary) |

## Put them in Roblox Studio
Tested outside Studio only (file validity, mesh limits, animation maths). Import one creature first.

1. **Import** with Avatar/Home tab > Import 3D. Pick a `.glb` from `roblox/creatures` or `roblox/zones`.
   Set the scale unit to **Stud**, and keep meshes separate (do not merge). Shrimp should be about 5 studs long.
   Leave the models named as they are, directly in Workspace.
2. **Add scripts** from `roblox/scripts`: `RigData`, `CreatureAnimator` and `Mutations` as ModuleScripts in
   ReplicatedStorage, `PlayCreatures` and `ZoneMood` as LocalScripts in StarterPlayerScripts.
3. **Run setup**: paste `SetupInStudio.luau` into the Command Bar once. It anchors parts, turns glow blocks Neon,
   lines the zones up, adds water, the black outline (Highlight), bloom and saturated lighting, and tags the creatures. Press Play and they move.
4. **Mutations**: upload `roblox/textures/*.png`, then put the asset ids in `Mutations.luau`.

To move a creature, move its PrimaryPart. The animator makes every other part follow on each client.

## Style rules
- Every model is one grid of cubes, one stud per face. `tools/vox.py` refuses to build a model unless all its
  blocks form a single connected piece and every animated part touches its parent. Joints overlap inside the body
  so bending never opens a gap.
- Corner shading is stored as vertex colour. If Studio drops it on import, the models still look right, just flatter.

## Performance
Creatures are 13K-76K triangles and zones 159K-221K. That suits display pens, not hundreds on screen at once.
Leave RenderFidelity on Automatic, and turn on StreamingEnabled for the zones. Roblox also limits how many Highlights
show at once, so only outline creatures near the player once pens fill up.

## Change a model
`tools/vox.py` is the sculpting kit, `tools/creatures.py` and `tools/zones.py` are the models.
Needs Python with numpy and Pillow: `python3 tools/export.py` rebuilds everything in about 25 seconds.
To see the viewer locally, serve this folder (`python3 -m http.server`) and open `/viewer/`.
