# Models and animations

## Conventions
- **1 unit = 1 stud, 1 block = 4 studs.** The file axes are +X left, +Y up, **+Z front**. Roblox characters face -Z, so watch this.
- After `PrepareModels`, every model's **pivot is its own origin with these same axes**, however the importer turned it. Place models with `PivotTo`. To make a model's front face direction `d`, use a CFrame whose `LookVector` is `-d`.
- Every model with several parts names them `Model_Part`, such as `Drill_Bronze_Bit`. Find them by searching descendants, not by a fixed path.
- All 277 names are unique. Colours are in the textures, so leave `Color` white.
- The largest model has about 9,600 triangles. Roblox's limit is 20,000 per mesh.

| Category | Count | Origin | Notes |
|---|---|---|---|
| ores | 12 | **centre of the block** | Exactly 4x4x4. Turn each randomly so walls don't repeat |
| wood | 18 | **centre of the block** | 9 logs, 8 leaves, 1 mushroom cap. Logs and caps stay upright |
| deposits | 11 | bottom centre | 4x4x4. A drill stands on top |
| machines | 44 | bottom centre | `blocks` in the manifest is width x depth |
| stations | 20 | bottom centre | Same. The Assembler is under machines |
| tools | 86 | the grip, where the hand holds it | Handle along Y, working side towards +X |
| armor | 28 | the wearer's feet, centre | Modelled as worn |
| accessories | 30 | the wearer's feet, centre | Modelled as worn. 17, plus 13 `_OverArmor` fits |
| creatures | 28 | between the feet; flyers are modelled in the air | Skinned, with bones |

Ores and wood are the only ones centred on themselves. Raise them 2 studs above the floor, or they sit half in the ground.

## Weight
543,000 triangles in total, but it is the number of copies that costs. Ore blocks are 800 to 1,900 triangles and logs and leaves 1,400 to 4,200. A few hundred are fine; a base of thousands is not. So:
- **Trees in the world:** make one combined mesh per tree with the hidden inside faces removed, instead of stacking blocks.
- **Big player builds:** make lighter versions of the building blocks, and don't draw blocks that are fully covered.
- Turn on streaming. Clones of one model share a mesh, so repeat models instead of making variants.

## Conveyors and machine openings
`ports` in the manifest and in `ModelData` lists every opening: `kind` is in or out, `cell` is where it is on the machine's edge, `facing` is which way it points. The belt surface is 2 studs above the block's floor.

- **Two machines connect** when an out and an in are at the same world position and face opposite ways. `cell` heights are whole blocks (0, 4, -4).
- **Conveyor:** in at the back, out at the front. **Corner:** a left turn for the items, out at +X. **CornerRight:** a right turn, out at -X. (Seen along the travel direction +Z, left is +X.) **Ramp and Lift:** out one block higher.
- **Drill:** stands on the deposit. Its chute drops onto the belt directly in front of the deposit, one block lower than the drill, so its out is at height -4. Coal goes in at the back.
- **Splitter, Filter, Overflow Gate:** in at the back, out at the front and sides. **Merger:** three in, one out.
- **Two-wide machines** have their belt lane at x = -2, not in the middle.
- **Tunnel:** use a pair, the second turned around.

## Machine motion
`MachineAnimator` reads `MachineMotion` and moves the parts on each client. Belts, gears, drill bits, presses, saws and so on run by themselves. The clock is shared, so arrows line up between belts. Set `running = false` on an idle machine.

Three things move when your code says so, from 0 to 1: `Chest` `Lid`, `OverflowGate` `Gate`, and anything of kind `hinge` or `gate`.

Not included: bow `String` (pull it back while charging), `MinersCompass` `Needle` (turn it towards ore), `FishingRod` `Line`, and flicker on `StormForge` `Lightning`. The wooden bow's string is part of the bow.

## Holding tools
The origin is the grip, the handle runs along Y and the working side is +X. Weld the tool's pivot to the hand and turn it until it looks right, once per type, then reuse that offset for every material. `previews/tools_preview_held.jpg` shows how it should look.

## Wearing armor and accessories
They are modelled on a blocky character 4 wide, 5 tall, 1 deep, feet at y = 0, front +Z. `weldTo` says which body part each piece follows. Work the offset out once, on a character standing straight in the default pose:

```lua
-- feet = CFrame at the bottom centre of the standing character, same rotation as the HumanoidRootPart
local frame = feet * CFrame.Angles(0, math.pi, 0)          -- the models face +Z, characters face -Z
local inModel = model:GetPivot():ToObjectSpace(piece.CFrame) -- before moving the model
weld.C0 = bodyPart.CFrame:ToObjectSpace(frame * inModel)
```
Then unanchor the piece and set `Massless`. Give every player the same blocky R15 body and scale, or the armor won't fit. Hide hair and hats with a helmet.

Use an accessory's `_OverArmor` file when that body part is armored. `QuartzEye` only needs it with Iron, Steel, Hellsteel and Riftmetal helmets. Rings have one fit. Tall horns and crystals can poke through some combinations.

## Creatures
Each is one skinned mesh with bones. `ObsidianKnight` also has a separate `ObsidianKnight_Sword` and `ObsidianKnight_Shield`: hide the shield when it breaks.

- `PrepareModels` anchors the meshes and turns collision off. Bones don't move collision, so give each creature a simple invisible hitbox part and hit-test against that.
- Suggested setup: the server moves the hitbox and decides attacks and damage; clients place the model on it smoothly and animate it. Keep the front (+Z) pointing the way it walks.
- Roblox's own Animator isn't used, so no animation has to be uploaded.

### Playing clips
Tag the model `Creature`. From the server, set attributes:
- `Loop`: a looping clip. Leave it empty to get Idle or Walk from its speed.
- `Action`: `"Attack#7"`, a clip and a rising number.

`hit` in a clip is when the blow lands, in seconds. Apply damage on the server at that moment. Hurt is short, so use it on normal hits but not on every hit to a boss. Death holds its last frame.

If feet slide, change the walking speed or pass a speed to `SetLoop`. Flyers' Walk is flying. ThornSpitter is rooted, so its Walk is just idling.

| Creature | Clips besides Idle, Walk, Hurt, Death | Size (w x h x d) |
|---|---|---|
| AshImp | Attack | 4.0 x 4.0 x 2.7 |
| CaveCrawler | Attack | 7.0 x 3.2 x 6.2 |
| CrystalGolem | Attack | 5.5 x 5.5 x 3.1 |
| MagmaSlime | Attack | 4.2 x 3.4 x 4.3 |
| Mimic | Attack, Closed (loop) | 4.0 x 3.1 x 2.4 |
| Mossback | Attack, Dormant (loop) | 4.4 x 4.0 x 5.2 |
| ObsidianKnight | Attack, Block (loop) | 4.5 x 6.0 x 4.5 |
| Riftling | Attack | 2.9 x 4.2 x 3.8 |
| Slime | Attack | 3.9 x 3.1 x 4.3 |
| SparkWisp | Attack | 4.1 x 4.8 x 1.8 |
| SporeShroom | Attack | 3.7 x 3.8 x 3.7 |
| StormHarpy | Attack | 8.9 x 5.3 x 2.9 |
| ThornSpitter | Attack | 2.9 x 5.0 x 3.2 |
| ThunderRam | Attack, Charge (loop), Stunned (loop) | 3.0 x 4.7 x 5.4 |
| VoidEye | Attack | 4.5 x 5.5 x 3.0 |
| ForgeTitan | Attack, Sweep, Stunned (loop) | 16.9 x 16.6 x 6.5 |
| Glowmother | Attack, Web | 20.9 x 11.8 x 18.4 |
| OldMosshorn | Attack, Stomp, Charge (loop), Stunned (loop) | 16.0 x 21.2 x 15.1 |
| StormcallerRoc | Attack, Screech, Stunned (loop) | 31.4 x 16.2 x 16.6 |
| TheUnmaker | Attack, Cast | 19.0 x 20.2 x 8.2 |
| Bee | Pollinate | 2.7 x 2.3 x 2.5 |
| CloudRay | Roll | 7.4 x 1.6 x 6.2 |
| Cluckle | Eat | 1.9 x 2.7 x 2.5 |
| EmberFox | Flare | 1.8 x 4.0 x 6.0 |
| Glowsnail | Hide | 1.5 x 2.9 x 4.6 |
| MossyCow | Eat | 2.9 x 4.3 x 5.3 |
| Mudsnout | Dig | 2.3 x 2.6 x 4.1 |
| Puffsheep | Eat | 3.1 x 3.5 x 4.1 |

What the special ones are for: Mossback `Dormant` until someone mines near it. Mimic `Closed` until opened. ThunderRam and OldMosshorn `Charge`, then `Stunned` if they hit a wall or tree. ObsidianKnight `Block` while it has its shield. OldMosshorn `Stomp`, Glowmother `Web`, ForgeTitan `Sweep`, StormcallerRoc `Screech` and TheUnmaker `Cast` are second attacks. Roc and Titan `Stunned` are their weak moments.

**Not animated:** the Roc's cape of feathers and the steel cape are stiff. There are no spawn, turn or swim clips.

## Changing a model or clip
`source/` has the generators. They need Python with numpy and Pillow; creatures also need scipy, scikit-image, libigl and fast-simplification. Run, for example, `python3 machines/generate_machines.py`. `check_floating.py` finds loose pieces, so run it after any change. Clips are in `source/animations/clips.js`, and `bake.js` explains how to rebuild them. New files land next to the generator, so copy them over the ones in `models/`. A changed model has to be uploaded again.

## Checked and not checked
- Checked: 0 loose pieces in machines, stations, deposits, iron-and-up tools, armor, accessories and creatures. Ores, wood and tier-one tools were looked at by eye. All clips were rendered in a viewer.
- Not checked: anything in Roblox Studio.
