# Getting the models into Studio

Facts below come from the Roblox docs as of December 2026, not from trying it. Points marked (unconfirmed) are what the test is for.

## Before starting
- The place must be **published** and open in Studio, or uploads fail.
- Studio's built-in MCP server is on and connected. Enable it in Assistant > ... > Manage MCP Servers. If quick connect fails, the commands are `cmd.exe /c %LOCALAPPDATA%\Roblox\mcp.bat` (Windows) and `/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP` (macOS). The older `studio-rust-mcp-server` repo is no longer the one to use.
- `asset:read` and `asset:write` are on under MCP Permissions, and this folder is an approved upload folder.
- Docs: [Studio MCP](https://create.roblox.com/docs/studio/mcp), [uploads through it](https://create.roblox.com/docs/studio/mcp-open-cloud), [Importer](https://create.roblox.com/docs/studio/importer).

## Two ways to import
**A. Through the MCP server (try this first).** It can upload local `.glb` files without an API key and has an asset import skill that uploads, waits for moderation and inserts. The upload guide shows no import settings, so whether bones, textures and scale survive is (unconfirmed).

**B. Studio's own Importer.** The owner clicks File > Import, selects many files at once, and applies one preset to all. Use it if A loses bones or textures. Scripts can't drive this window.

| Setting | Use | Why |
|---|---|---|
| Scale Unit | **Studs** | 1 unit in the files is 1 stud |
| World Forward / Up | Front / Top (default) | `PrepareModels` detects the turn, but it must be the same for every file |
| Merge Meshes | **Off** | Moving parts must stay separate |
| Keep Zero Influence Bones | **On** | Off by default, and it deletes bones the clips use, such as Root |
| Set Pivot to Scene Origin | On | Also corrected by `PrepareModels` |
| Insert Using Scene Position | Off | |

If B is only needed for creatures, use B for those 28 files and A for the rest.

## Step 1: put the scripts in
| File | Becomes | Where |
|---|---|---|
| `studio/ModelData.lua`, `MachineMotion.lua`, `CreatureAnimator.lua`, `MachineAnimator.lua`, `PrepareModels.lua` | ModuleScript | ReplicatedStorage |
| `studio/CreatureClips/*.lua` | 28 ModuleScripts in a Folder named `CreatureClips` | ReplicatedStorage |
| `studio/CreatureAnimClient.client.lua` | LocalScript | StarterPlayerScripts |

Make a Folder named `Assets` in ReplicatedStorage, with a subfolder per category.

## Step 2: test with four models
| File | What it proves |
|---|---|
| `models/ores/Coal.glb` | Colours, size (exactly 4x4x4) |
| `models/machines/Conveyor_Bronze.glb` | Separate parts and their names |
| `models/armor/Copper_Chestplate.glb` | Metal look, five parts |
| `models/creatures/enemies/Slime.glb` | Bones, skinning |

Slime's bones sit in one vertical line, so also import `models/creatures/animals/Cluckle.glb` if you want a check of left and right.

Put them under `Assets` and run in Edit mode:
```lua
require(game.ReplicatedStorage.PrepareModels)(game.ReplicatedStorage.Assets)
```
It prints how the importer turned the models and every size, part or bone that is off. Check these too:
1. **Colours and glow.** Each MeshPart should have a `SurfaceAppearance`. If everything is black, the metalness and roughness map was probably not split correctly. If glowing parts look flat, set `EmissiveStrength`, or add a `PointLight` for lamps, lava and crystals.
2. **Too dark metal.** Copper is the one to watch. Better scene lighting or an environment map usually fixes it. Don't recolour the models first.
3. **Slime moves.** Clone it into Workspace, tag it `Creature` with CollectionService, press Play, and it should breathe. Set the attribute `Action` to `"Attack#1"` on the server and it should jump and squash.
4. **Belt moves.** Clone the conveyor into Workspace and call `MachineAnimator.new(model)` from a LocalScript. The arrows should slide towards the open front without jumping.

Take a screenshot, show the owner, and only then import the rest.

### If something fails
| Problem | Do |
|---|---|
| Bones missing | Use the Importer (B) with Keep Zero Influence Bones on |
| Creature twists into a mess | Print one bone's `WorldCFrame` and compare with `bones` in the manifest. The animator already allows for turned bones, so first check that PrepareModels ran and reported no problem |
| Part names changed | The importer adds `_Node` on name clashes, which PrepareModels accepts. Otherwise rename to match the manifest |
| Wrong size | Scale Unit is not Studs. Reimport instead of scaling |
| `CollisionFidelity` won't change from a script | Set it by hand on all selected parts in Properties |

## Step 3: import everything
Go folder by folder and run `PrepareModels` after each. It is safe to repeat and lists what is still missing. Keep a file that maps model name to asset ID as you go, so an interrupted import can continue without uploading twice. No rate limit is documented, so upload a few at a time and back off on errors.

`PrepareModels` also makes all models of one texture set share a single `SurfaceAppearance`. There are only **8** texture sets for 277 models, so this saves a lot of memory. Let it do this before cloning models into the world.

## Step 4: save
Save the place, then publish. Loose copies left in Workspace should be removed.
