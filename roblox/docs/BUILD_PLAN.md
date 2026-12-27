# Build plan

Seven phases. Each ends with something the owner can play. Don't start one before the last one works.

## Architecture
- **Files:** Rojo (community tool, recommended by Roblox for teams) or Studio's Script Sync, so scripts live in Git and models stay in Studio. Use one, not both. Put the project in its own Git repository.
- **Layout**
  - `ReplicatedStorage`: `Assets` (prepared models), `CreatureClips`, `Config` (Items, Recipes, Nodes, Machines, Creatures, Gear, Prices), `Shared`, and the animation modules
  - `ServerScriptService`: one service per system: Data, Inventory, Crafting, Nodes, Island, Machines, Combat, Creatures, Economy, Travel
  - `StarterPlayerScripts`: controllers for input, building preview, UI, animation
- **One item list.** Every item has an ID, name, kind, stack size, icon, model name, tradeable flag. Recipes, drops and prices refer to IDs. A startup check fails loudly if a recipe names an unknown item or a missing station.
- **Server decides everything that matters.** Clients send requests such as "craft recipe X" or "swing". The server checks distance, cooldown, tool, cost and ownership. Rate-limit every remote.
- **Saves:** session locking so two servers can't hold the same player, versioned data, autosave, save on leave and on shutdown. Use a maintained library such as ProfileStore after checking its current docs. Give valuable items unique IDs.
- **Trades and auctions** need an operation ID and must be safe to repeat after a crash. Take the item out and save before offering it to anyone.
- **Islands:** store blocks as grid cell, item ID and rotation, not as instances. A player's island is 4-stud cells. Start at 16x16 and expand. Set block limits early.
- **Machines:** a server simulation works on data: elapsed time, rates, buffers, where each output leads. Clients draw moving items themselves. The same maths gives capped offline production.

## Phase 0: Studio ready
Do `IMPORT.md`. Set up the repository, config modules, and a test place.
**Done when:** all 277 models are prepared with no problems reported, and a creature and a belt move in Play.

## Phase 1: gather, craft, build
- Verdant: terrain, spawn, a small forest, rocks, a cave with a little quartz. Trees assembled from log and leaf blocks (see `MODELS.md` about the cost).
- Nodes that regrow, with a per-player or shared timer, tool checks, weak spots.
- Inventory, hotbar, pickup, the 23 tier-one tools and weapons.
- Hand crafting, Workbench, Furnace, Chest.
- Personal island: place, break, rotate, mallet pickup. Building anywhere else is refused by the server.
- Saving.

**Done when:** a new player goes from punching a tree to a copper pickaxe, builds a hut, leaves, and finds everything still there. Test: two players, a player with a full inventory, leaving in the middle of crafting, trying to build in the open world.

## Phase 2: fight
- Health, damage, the sword, hammer and bow with their specials, and player swing animations (**not made yet**).
- Slime, Thorn Spitter, Mossback, then Old Mosshorn.
- Drops, own loot for each helper, the Verdant core.
- Bark, Copper and Iron armor.

**Done when:** a group can beat Mosshorn by making it charge into trees, and each gets their own loot.

## Phase 3: factory
- Loom, Sawmill, Grinder, Smeltery, Anvil, Machinist's Bench.
- Deposits and the first eight machines, bronze tier only. Then the rest of the movers.
- NPC shop with moving prices, Auto-Seller, first money sinks.

**Done when:** coal drill → belt → copper drill → smelter → chest → seller runs on its own for an hour, still produces the right amount after leaving and coming back, and total items in equal items out. Test a full chest, no fuel, a cut belt, and a large island for lag.

**This is the first real version.** Let people play it before building more. If gathering, automating and selling isn't fun at this size, more content won't fix it.

## Phase 4: farm and animals
Crops, Planter, Harvester, Water Pump, Cooking Pot, the five Verdant animals, net, feeding, breeding, mob farms.

## Phase 5: Hollow and accessories
Travel (ask first), Hub, Hollow with light and darkness, its enemies and the Glowmother, Enchanting Altar, Alchemy Table, accessories and fusing, electrum tier, steel gear.

## Phase 6: player economy, then Tempest and Ember
Direct trade, player shops, buy and sell orders, auction house: do these one at a time, each with its own duplication tests. Then Tempest, Ember, power (ask first), Assembler, Golem Workshop, thunderbrass and hellsteel.

## Phase 7: The Rift and Drift
Voidstone, the Unmaker, Rift Forge, Void Gate, Worldbench, riftmetal, weekly Drift.

## Art still missing
Make these in the same style (flat-shaded, low-poly, real meshes; see `source/`):
- Phase 1: grass, dirt, sand and plank blocks, tall grass, stick, plank, plant fiber, ingots, dropped-item models, item icons (render the models with a `ViewportFrame`), Workbench-ready UI
- Phase 2: player swing, bow and slam animations, hit effects, sounds
- Phase 3: gears, plates, circuits, belts' item models
- Phase 4: crops
- Later: islands' terrain and props, portals, power machines, boss cores, Rift Crown, pets, lighter armor sets, building shapes
