# Handoff: get Cast for Monsters into Roblox Studio

You are Claude Code on the user's own computer. This folder holds a finished Roblox game that has **never been opened in Studio**.
Your job is to import it, find what breaks in the real engine, fix it, and leave the user with a place they can press Play on.

Read this whole file before starting. `README.md` has the full creature list, odds, prices and upgrade costs.

## 1. What the game is

A beach with a 1,500 stud ocean lane. Six players a server, each with their own plot in a ring around the lane entrance.

1. **Train** in your circle to gain Power. Tapping doubles it.
2. **Cast** from the end of the pier. Stop the needle in the middle for up to 15% extra distance. Power x rod decides how far it flies, and distance decides the zone (150 studs each, ten zones).
3. **Bite.** A random creature from that zone takes the hook with its own animation.
4. **Reel in, or let it swim?** This is the heart of the game. Swimming can make it grow, mutate or get eaten by something rarer, but the chance of losing it climbs from 10% to 60% over six rounds. The odds are on screen.
5. **Tank.** A kept fish swims in your tank and earns cash every second. Cash buys a better training zone, rod and tank. Rebirth resets Power for faster training.

What the user asked for, and wants kept:
- Big numbers, massive fish, fast progression, in the spirit of "Snipe for Animals" and "Steal an Egg". **Not like Fisch.** Players should always think twice before leaving.
- The trending **voxel stud** look: chunky cubes with studs, saturated colour, black outlines, glowing neon. No parts may float or come apart.
- Every creature has its own bite, its own break-off and its own reel-in.
- A Robux shop that makes sense and that kids can afford. Every price is under 200. Nothing is random, nothing changes catch odds, no countdown offers, every zone can be reached free. Do not add paid luck or crates without asking.
- Training zones have no "GYM" lettering. The plot ring should feel open.

## 2. What has and has not been tested

| Tested outside Studio | Not tested at all |
|---|---|
| All 297 model files: valid, no broken faces, at most 19,000 triangles a mesh | How Studio imports them (scale, facing, colour) |
| All scripts run together in a home-made imitation of the Roblox engine: join, train, cast, every catch result, all purchases, saving, rejoining, server shutdown | The real engine: physics, streaming, rendering, performance, phones |
| Every property and enum name against Roblox's published type list | How the screen really looks in Roblox |
| `SetupInStudio` and `CheckInStudio` against imitation imports built from Roblox's import docs | Those two scripts on real imports |
| `upload.py` against a fake server | `upload.py` against the real Roblox service |

Expect a few real problems. Section 7 lists the likely ones. Do not tell the user it works until you have played it in Studio.

## 3. What is in this folder

| Path | What it is |
|---|---|
| `studio/CastForMonsters.rbxl` | Place file with every script already in the right spot. **Start here** |
| `studio/default.project.json` | The same layout for Rojo, if you want live syncing |
| `studio/upload.py` | Optional: uploads models or textures through Open Cloud |
| `roblox/zones/` | 10 `.glb` files, one per zone |
| `roblox/creatures/` | 110 `.glb` files, full size and jointed, for the catch |
| `roblox/base/` | 177 `.glb` files: ground, plots, tanks, training zones, rods, shop icons, and a light `*_Mini` of each creature for tanks and the fish index |
| `roblox/textures/` | Recoloured textures for the five mutations |
| `roblox/scripts/` | Source of every script |
| `viewer/` | The game playable in a browser. **Use it as the reference for how everything should look and feel**: `python3 -m http.server` here, then open `/viewer/` |
| `tools/` | Python that generates the models and data files. Only needed to change a model or number |

`RigData`, `RigZone1-10`, `TankData`, `CastData`, `CatchData`, `CatchMoves`, `MoveData` and `ShopData` are generated. Change them in `tools/` and run
`python3 tools/export.py`, not by hand. (`studio/` does not need rebuilding unless a script changed.)

## 4. Before you start: ask the user to do these

You cannot do these for them:

1. Install the latest Roblox Studio and sign in.
2. Connect Studio to you: in Studio, **Assistant settings > MCP Servers**, turn on **Enable Studio as MCP server**, then under **Quick connect** turn on Claude Code. Restart both.
   If quick connect is missing, the server command is `/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP` on Mac, or
   `cmd.exe /c %LOCALAPPDATA%\Roblox\mcp.bat` on Windows. Add it as a stdio MCP server named `Roblox_Studio`. The old `studio-rust-mcp-server` is retired.
3. Open `studio/CastForMonsters.rbxl`, then **File > Publish to Roblox** as a new, private game. Saving and the shop need a published game.
4. In **Game Settings**: server size **6**, avatar type **R15**, and **Enable Studio Access to API Services** on.

Check the connection with `list_roblox_studios`. Tools you will use most: `execute_luau` (with `datamodel_type` Edit, Client or Server), `start_stop_play`,
`get_console_output`, `screen_capture`, `inspect_instance`, `search_game_tree`, `multi_edit`. If a tool name differs, list the tools and use the closest one.

If you work without the MCP server, the user can paste each command below into Studio's Command Bar and send you the Output.

## 5. Import, step by step

### Step 1: one creature first
Import only `roblox/creatures/Shrimp.glb` (**File > Import**) with these settings:

| Setting | Value |
|---|---|
| Import Only As Model | on |
| Add to Workspace | on |
| Scale Unit | Studs |
| Merge Meshes | **off** (the joints need separate meshes) |
| Ignore Vertex Colors | off |
| World Forward / World Up | leave at Front / Top |

The model must be named `Shrimp` and sit directly in Workspace. Then run in edit mode:

```lua
require(game.ServerStorage.SetupInStudio:Clone())
print(require(game.ServerStorage.CheckInStudio:Clone()))
```

`:Clone()` matters: without it Studio reuses the first result and the script does nothing the second time.

The check will list everything not imported yet. That is fine. What matters is that nothing is said about `Shrimp` having the wrong size, a missing mesh, or
**"parts facing the wrong way"**. If it is facing wrong, delete `ReplicatedStorage.Creatures.Shrimp`, import again with World Forward set to **Back**, and use that for everything.

Take a screenshot of a copy in Workspace: it should be an orange, studded shrimp about 9 studs long, coloured by its texture, not grey.

### Step 2: the rest
**Route A, the Importer (recommended, the user clicks).** Select many files at once. They go into the import queue: set the settings on one, right-click
**Apply settings to all**, then **Import all**. Do `base`, then `creatures` in groups of about 25, then `zones`. Run the setup line after each group; it files models away as it goes, so Workspace stays light.

**Route B, Open Cloud (no clicking, less certain).** Needs an API key with the assets permission, made by the user at create.roblox.com under Credentials.
The user should set it as `ROBLOX_API_KEY` in their own terminal. Never ask for it in chat, print it or save it to a file.

```
python3 studio/upload.py test --user <their numeric user id>
```

Run the `studio/InsertUploaded.luau` it writes in Studio, then setup and check. Roblox's docs do not promise that an uploaded `.glb` keeps its mesh names,
so **only go on to `models` if Shrimp passes the check**. Uploading creates 297 assets on the user's account, so tell them before you run it.

### Step 3: setup and check
Run both lines from step 1 again, until the check says **0 problems** and **110 of 110 creatures ready**. Save the place.

After setup you should have: ten zones in Workspace end to end toward -Z, `ReplicatedStorage.Creatures` (110 models) and `ReplicatedStorage.Models` (177 models).

### Step 4: play it
Press Play and go through this list, with a screenshot of each and an eye on the console:

- [ ] You appear on your own plot and stand on solid ground. The training zone is on it, with an empty tank behind
- [ ] The screen shows cash, Power, Shop / Fish / Rebirth, three upgrades and Cast
- [ ] Standing in the training circle raises Power and plays the exercise
- [ ] Walk to the pier (around 0, 4, 3) and cast. The bobber flies out and the camera follows
- [ ] A creature bites. Nothing is folded, floating or inside out, and it faces the player
- [ ] The card shows name, value and odds. **Let it swim** a few times, then **Reel in**
- [ ] The fish appears in your tank, swims without hitting anything, and cash goes up
- [ ] Losing one plays the break-off and gives Cast back
- [ ] Shop, fish index and rebirth windows open, and each icon shows a model
- [ ] Items in the shop are free in Studio until ids are set: try each one
- [ ] Stop, play again: progress is still there
- [ ] A two-player test (**Test > Clients and Servers**): you can see each other's catches

To look at later zones quickly, run this on the **Server** while playing:

```lua
local p = game.Players:GetPlayers()[1]
local profile = require(game.ServerScriptService.Profiles).get(p)
profile.power = 1e12 -- try 1e3 up to 1e16 for further zones
profile.cash = 1e15
```

If `execute_luau` gives you a separate copy of the module (profile is nil), put those lines in a temporary Script in ServerScriptService and delete it after.

### Step 5: optional, mutation colours
Without this, Golden, Neon, Frozen, Radioactive and Prismatic fish only change their glowing parts. `python3 studio/upload.py textures --user <id>` uploads 1,100 images and fills in
`roblox/scripts/TextureIds.luau`. Then copy that file's text into `ReplicatedStorage.TextureIds` in Studio. Ask the user first: it is a lot of assets, and Roblox reviews each one.

### Step 6: the shop
The 8 passes and 6 products are listed in `README.md` with exact prices. Until their ids are in `ReplicatedStorage.ShopIds`, they are free in Studio and cannot be bought in the live game.
Create them in the Creator Dashboard, or with the MCP server's `open_cloud_invoke` if the user turns on that permission. These are real items for sale, so **show the user the list and get a yes first**.
Paste the ids into `ShopIds` both in Studio and in `roblox/scripts/`.

## 6. How the code fits together

The server decides everything. The client sends only: tap, cast (how far the needle was off), reel or swim, and which button was pressed.

**ServerScriptService**

| Script | Job |
|---|---|
| `Game` (Script) | Ties it together: joining, plots, income every second, upgrades, keeping fish, prompts, saving |
| `Tanks` | Builds the hub, swaps tank and training zone models by level, puts fish in tanks |
| `Training` | Power, circle check, rod and training upgrades, rebirth, casting |
| `Catch` | Runs one catch per player: rolls the fish, waits for the choice, times out after 12 seconds |
| `Profiles` | Loads and saves with a lock, so two servers can never overwrite each other |
| `Shop` | Passes, products, receipts |

**ReplicatedStorage**

| Module | Job |
|---|---|
| `CatchRules` | The odds. Shared, so the client shows exactly what the server rolls |
| `Casting` | Power to distance, needle timing, number shortening |
| `GameUI` | Builds the whole screen in code |
| `CatchAnimator` | Plays a creature's bite, struggle, break-off and reel-in |
| `CreatureAnimator` | Moves the joints. Every mesh is anchored and placed by CFrame each frame; there are no bones or uploaded animations |
| `Mutations`, `TextureIds` | Recolouring |
| `*Data`, `CatchMoves`, `RigZone*` | Generated numbers |

**StarterPlayerScripts**: `CastClient` (input, camera, every catch you can see), `TankFish` (swims tank fish), `TrainingAnimator` (exercises), `ZoneMood` (sky and fog per zone).

**One catch, start to finish**
1. Client fires `CastRemotes.Cast` with the needle offset. `Training.cast` checks position and cooldown, works out the distance, and fires `CastRemotes.Landed` to everyone.
2. `Training.Landed` calls `Catch.begin`: it picks the fish, moves the player's streaming focus to the hook, and fires `CatchRemotes.Update` with `"bite"`.
3. `CastClient` flies the bobber, plays the bite and shows the card.
4. The player's choice goes through `CatchRemotes.Choice`. The server rolls and replies `"nothing"`, `"grow"`, `"mutate"`, `"eaten"`, `"lost"` or `"land"`.
5. On `"land"`, `Catch.caught` calls `keep` in `Game`: the fish goes in the tank, or replaces the weakest one if the tank is full.

Timing in `Catch` (`flight`, `REVEAL`, the bite length) must match `CastClient`. If one changes, change both, or the server will refuse a choice made the moment the card appears.

**Rules not to break**
- Size and mutation are positions in the `CatchData` lists: 1 is normal size and no mutation.
- A purchase is only confirmed to Roblox after it is saved. Keep that order in `Shop.receipt`.
- A fish on the line is kept when a player leaves. `Game.leave` must finish `Catch.leave` before `Profiles.save`.
- Mesh names carry meaning: `Body_1`, `Tail1_1` and so on are joints in `RigData`; `Ground*` gets collision; `*_Glow_RRGGBB` becomes Neon in that colour.
- Design space: Y up, creatures face -Z, the lane runs toward -Z from z = 0, water is at y = 0, plots stand at y = 4.

## 7. If something looks wrong

| You see | Likely cause |
|---|---|
| Creature folded, or limbs in odd places | Import facing. See step 1, World Forward |
| `mesh missing` for everything | Merge Meshes was on, or Studio named the parts in a way `tidy` in `SetupInStudio` does not expect. Look at one import in Explorer and adjust `tidy` |
| Models 100 times too big or small | Setup rescales, so check `fixScale` found the mesh. Otherwise the Scale Unit |
| Grey models | Texture did not come through. See if the part has `TextureID` or a `SurfaceAppearance`; `tidy` turns the second into the first. A new upload can also be grey until Roblox approves it |
| Colours right but flat | Vertex colours were dropped. Harmless |
| Player falls through the ground | `Ground*` meshes should have CanCollide on and PreciseConvexDecomposition |
| Cannot walk to the pier, or blocked by nothing visible | Collision shape of a `Ground*` mesh, or an invisible helper part |
| Far zones empty during a cast | Streaming. `follow` in `Catch` moves `ReplicationFocus`; also try a larger StreamingTargetRadius |
| "infinite yield" on Creatures or Models | Setup has not run in this place, or a model is missing. Run the check |
| Black outlines missing on some fish | Roblox only draws a limited number of Highlights at once |
| Too dark, or neon too bright | Bloom and lighting at the end of `SetupInStudio`, and `ZoneMood` |
| Screen too big, small or overlapping | `resize` near the top of `GameUI.new` |
| Slow on phones | Zones are the heaviest part, up to 221K triangles each. Check RenderFidelity is Automatic and streaming is on |
| "Saving is off in this Studio session" | API Services is off or the place is not published. The game still runs |

## 8. Known gaps

- The gold $ pad on each plot does nothing. Cash is added automatically.
- No earnings while offline. It was offered to the user and not decided.
- No sound or music, tutorial, game icon or thumbnail.
- The progression was tuned with a simulation (about 9 minutes to zone 3, an hour to zone 5, 32 hours to zone 10), not with real players.

## 9. When you finish

- Keep `roblox/scripts/` in step with any script you change in Studio, so the fixes are not lost.
- Tell the user plainly what you played through, what you fixed, and what still looks wrong, with screenshots.
- Do not make the game public or put items on sale without a clear yes.
