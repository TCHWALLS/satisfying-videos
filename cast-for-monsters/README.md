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

## Player plots: six players, one tank each, ten levels

Each server has one hub: six player plots on a wide ring around the lane entrance, open in the middle.
Every plot has its own tank at the back, a shop pedestal for a paid item front left, a training circle front right, and upgrade and collect pads between them.
`roblox/base/` holds the ground (`Hub1` to `4`), the plots (`Plot1` to `6`), the tanks (`Tank1` to `10`), and a light `*_Mini` version of each creature.
A tank holds level + 2 fish: 3 at level 1, 12 at level 10 (72 fish on a fully maxed server).

| Level | Tank | Holds | Cost (placeholder) |
|---|---|---|---|
| 1 | Starter Tank | 3 | free |
| 2 | Bubble Box | 4 | $500 |
| 3 | Reef Tank | 5 | $5K |
| 4 | Castle Tank | 6 | $60K |
| 5 | Treasure Vault | 7 | $750K |
| 6 | Volcano Tank | 8 | $10M |
| 7 | Crystal Temple | 9 | $150M |
| 8 | Shipwreck Tank | 10 | $2.5B |
| 9 | Kraken's Grip | 11 | $40B |
| 10 | Monster Pond | 12 | $750B |

Setup, on top of the steps above:

1. Import every `.glb` in `roblox/base/` with the 3D Importer. Set the server size to 6 players.
2. Add `TankData.luau` as a ModuleScript named `TankData` in ReplicatedStorage, then run `SetupInStudio.luau`. It moves the models to `ReplicatedStorage.Models`.
3. Add `Tanks.luau` as a ModuleScript named `Tanks` in ServerScriptService, `BaseDemo.server.luau` as a Script beside it, and `TankFish.client.luau` as a LocalScript in StarterPlayerScripts.
4. Press Play. You get the first free plot, three fish, $1M of test cash and an upgrade prompt on your green pad.

Players get a plot when they join and it empties when they leave. `Tanks.place(hub, slot, "station")` gives the position of a player's training circle,
`"item"` the shop pedestal, `"upgrade"` and `"collect"` the pads. To sell an item, set `OFFER_PRODUCT_ID` in `BaseDemo`; granting it needs your own `ProcessReceipt` handler.

The demo does not save anything. The $ pads do not pay out and the training circles do nothing yet. Glass and water are plain Parts made by `Tanks.luau`.
The fish loops are fitted to each tank during export, so fish do not pass through the scenery or each other. Edit the layout, tanks and costs in `tools/base.py`.
