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

| Level | Tank | Holds | Cost |
|---|---|---|---|
| 1 | Starter Tank | 3 | free |
| 2 | Bubble Box | 4 | $150 |
| 3 | Reef Tank | 5 | $70K |
| 4 | Castle Tank | 6 | $15M |
| 5 | Treasure Vault | 7 | $1.5B |
| 6 | Volcano Tank | 8 | $150B |
| 7 | Crystal Temple | 9 | $13T |
| 8 | Shipwreck Tank | 10 | $1Qa |
| 9 | Kraken's Grip | 11 | $100Qa |
| 10 | Monster Pond | 12 | $8Qi |

Setup, on top of the steps above:

1. Import every `.glb` in `roblox/base/` with the 3D Importer. Set the server size to 6 players.
2. Add `TankData`, `CastData`, `MoveData` and `Casting` as ModuleScripts in ReplicatedStorage, then run `SetupInStudio.luau`. It moves the models to `ReplicatedStorage.Models`.
3. Add `Tanks` and `Training` as ModuleScripts in ServerScriptService, `BaseDemo` as a Script beside them, and `TankFish`, `CastClient` and `TrainingAnimator` as LocalScripts in StarterPlayerScripts.
4. Press Play. You get the first free plot, three fish, $1M of test cash and an upgrade prompt on your green pad.

Players get a plot when they join and it empties when they leave. `Tanks.place(hub, slot, "station")` gives the position of a player's training circle,
`"item"` the shop pedestal, `"upgrade"` and `"collect"` the pads. To sell an item, set `OFFER_PRODUCT_ID` in `BaseDemo`; granting it needs your own `ProcessReceipt` handler.

The demo does not save anything. The $ pads do not pay out yet, and a cast ends when the bobber lands: hooking and reeling in a fish is not built. Glass and water are plain Parts made by `Tanks.luau`.
The fish loops are fitted to each tank during export, so fish do not pass through the scenery or each other. Edit the layout and tanks in `tools/base.py` and every cost in `tools/cast.py`.

## Casting further

Strength = Power x rod. Strength sets how far a cast flies, and timing the cast adds up to 15%. Five ways to push it:

- **Train**: stand in your circle to gain Power every second. Tapping doubles it (4 taps a second count).
- **Training zone level**: more Power per second and a new exercise.
- **Rod**: multiplies Power.
- **Rebirth**: resets Power only and adds +100% training for good. The first needs a cast into zone 3.
- **Timing**: stop the needle in the middle. Perfect x1.15, Great x1.05, Good x1, Weak x0.85.

| Level | Training zone | What the player does | Power/s | Cost |
|---|---|---|---|---|
| 1 | Practice Dock | Practice casts at a bobber | 1 | free |
| 2 | Bungee Post | Pulls a bungee cord over the head | 4 | $50 |
| 3 | Barrel Hoist | Hauls a barrel up on a pulley | 15 | $25K |
| 4 | Anchor Swing | Spins an anchor like a hammer throw | 60 | $10M |
| 5 | Neon Hoops | Casts a light orb through the hoops | 250 | $750M |
| 6 | Giant Reel | Cranks a giant reel | 1K | $80B |
| 7 | Lava Forge | Slams a hammer on the anvil | 4K | $8T |
| 8 | Storm Tower | Calls lightning into the rod | 15K | $600T |
| 9 | Kraken Tug | Tug of war with a kraken | 60K | $50Qa |
| 10 | Titan Shrine | Floats inside the halo and casts light | 250K | $4Qi |

| Rod | Multiplier | Cost |
|---|---|---|
| Driftwood Stick | x1 | free |
| Bamboo Rod | x1.5 | $25 |
| Fiberglass Rod | x2.5 | $15K |
| Coral Rod | x4 | $4M |
| Steel Rod | x7 | $300M |
| Neon Rod | x12 | $30B |
| Magma Rod | x20 | $3T |
| Storm Rod | x35 | $250T |
| Kraken Rod | x60 | $25Qa |
| Titan Trident | x100 | $2Qi |

`python3 tools/cast.py` simulates players and prints how long each zone takes: about 9 minutes to zone 3, an hour to zone 5 and 32 hours to zone 10.
The exercises are pose keys in `tools/moves.py`, exported for both the viewer and Roblox, so no uploaded animations are needed. They need R15 avatars.
`Training.Landed` fires on the server when a cast lands: start the catch there.
