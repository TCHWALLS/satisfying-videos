# Game design

**Status words.** *Settled*: the owner asked for it or approved it. *Proposed*: suggested in the design chat and not objected to, or a number to start from; build it, but keep it easy to change. *Open*: ask first (list at the end). *New*: filled in for this handoff to close a gap, never seen by the owner.

## The game in one minute
A Roblox open-world crafting game with Minecraft and Terraria style building, Hypixel Skyblock style gathering and personal islands, and factories like Roblox Islands.

**Explore islands → bring back rare things → automate them at your base → sell → afford the next island.**

Exploring gives you *new* things. Your base makes *lots* of them. Combat and automation matter equally: bosses unlock machines, and machines make the gear that beats bosses.

- **Your island** (settled): the only place you can build or break. It stays in one place. Enemies never attack it. Friends can visit.
- **The open world** (settled): you can't build. Trees and ores are nodes that you harvest and that grow back.
- Every material does something special, not just bigger numbers.

## Islands (settled as a list; twists proposed)
| Island | Has | Twist |
|---|---|---|
| **Hub** | Shops, auction house, quests | Safe, social |
| **Verdant** | Oak, birch, pine, coal, copper, iron, crops | Starter |
| **Hollow** | Caves: quartz, gold, deeper down glowshard; Glowcap | Your light runs out, deeper is better |
| **Tempest** | Stormsteel, skyglass, Stormwood, Cloudwillow | Lightning |
| **Ember** | Emberite, obsidian, Ashwood | Eruptions reshape mining areas |
| **Drift** | Driftwood, random loot | New layout every week |
| **The Rift** | Voidstone, Voidwood | Endgame. Optional PvP where you drop what you gathered |

Each island can be its own place in the experience, with teleports between them. **How players travel is open.** The proposal: each island has a broken **portal** you repair with materials from the island you're on, which also gates progress, plus **launch pads** for getting around inside an island and a "go home" button.

## Materials
### Ores (settled)
| Ore | Tier | Island | Pickaxe needed | On a tool / on a weapon (proposed) |
|---|---|---|---|---|
| Stone | 0 | Everywhere | Wood | – |
| Coal | 1 | Verdant | Wood | Fuel |
| Copper | 1 | Verdant | Stone | Fast but weak / zaps wet enemies |
| Iron | 2 | Verdant | Copper | Reliable |
| Quartz | 2 | Hollow | Iron | Highlights nearby ore / more crits |
| Gold | 3 | Hollow | Iron | More rare drops / more coins |
| Glowshard | 3 | Deep Hollow | Iron | Lights caves / marks enemies |
| Stormsteel | 4 | Tempest | Steel | Chains to nearby ore / chain lightning |
| Skyglass | 4 | Tempest | Steel | Very fast / double jump attacks |
| Emberite | 5 | Ember | Thunderbrass | Smelts instantly / burns |
| Obsidian | 5 | Ember | Thunderbrass | Almost never breaks / knockback |
| Voidstone | 6 | The Rift | Hellsteel | Sends drops to storage / teleport strike |

- **Pure ore:** a rare drop from mining **out in the world only**. Used to craft deposits and the best gear, and valuable to trade.
- **Mining feel (proposed):** glowing weak spots give a bonus drop. Rich veins drop 5x. Stormsteel shocks you unless you wait for its spark to fade, emberite hardens if you're slow, voidstone blinks around.
- Gold, quartz, glowshard, skyglass, emberite, obsidian and so on are **upgrades you add to a tool** (proposed), not full tool sets.

### Alloys (settled)
| Alloy | Made from | Made at |
|---|---|---|
| Bronze | Copper + stone dust | Smeltery |
| Steel | Iron + coal | Smeltery |
| Electrum | Gold + copper | Smeltery |
| Thunderbrass | Stormsteel + bronze | Storm Forge |
| Hellsteel | Emberite + steel | Magma Foundry |
| Riftmetal | Voidstone + electrum + skyglass | Rift Forge |

### Woods (settled; specials proposed)
| Wood | Island | Special | As a handle |
|---|---|---|---|
| Oak | Verdant | All-purpose | +10% durability |
| Birch | Verdant | Paper: blueprints, maps, signs | +5% swing speed |
| Pine | Verdant hills | Resin, good fuel | Repairs cost half |
| Glowcap | Hollow | Soft light, grows without sun | Heals slowly in the dark |
| Stormwood | Tempest | Carries power inside walls | Abilities charge faster |
| Cloudwillow | Tempest | Bouncy blocks | More move speed |
| Ashwood | Ember | Fireproof | Fire resistance |
| Driftwood | Drift | Random bonus | Random bonus |
| Voidwood | The Rift | Floats, walk-through secret doors | Longer reach |

Trees break in stages: chop, it tips over, logs burst out. They sometimes drop **saplings** to plant at home. Ancient trees need a group and drop Heartwood. Special trees need the right setup at home (Glowcap darkness, Ashwood lava, Stormwood a lightning rod). Grafting two saplings into a hybrid is open.

**Wood products are on pause** by the owner's choice (planks, stairs, doors, furniture, wooden machines). The ideas are in `DESIGN_HISTORY.md`. Planks and sticks are needed by recipes anyway, so make them as items, and make a simple plank block for building.

### Other materials
Plant fiber (tall grass), slime (sticky machine parts), silk (bows, bags), bone (fertilizer), golem cores (machines), feathers (arrows), cotton and wool (cloth), leather, eggs, milk, honey. **Boss cores**, one per boss.

## Tools and weapons
### Tier one: wood → stone → copper (settled: "i like it all")
| Material | Can mine | Uses | Feel |
|---|---|---|---|
| Wood | Stone, coal | 60 | Weak but free |
| Stone | + Copper | 130 | Hits harder |
| Copper | + Iron | 200 | About 20% faster, zaps wet enemies |

| Item | Recipe | Notes |
|---|---|---|
| Pickaxe | 3 material + 2 sticks | Weak spots give +1 ore |
| Axe | 3 material + 2 sticks | A timed last chop fells the whole tree |
| Hoe | 2 material + 2 sticks | Copper tills 3 wide |
| Shovel | 1 material + 2 sticks (*new*) | Sand, dirt, clay, buried treasure |
| Mallet | 4 planks + 2 sticks | **Only rotates and picks up stations and machines.** The only way to pick them up. Never wears out. Everyone gets one free |

| Weapon | Recipe | Damage wood / stone / copper | Speed | Special |
|---|---|---|---|---|
| Sword | 2 material + 1 stick | 10 / 13 / 15 | Fast | Parry |
| War hammer | 5 material + 2 sticks | 22 / 29 / 33 | Slow | Ground slam that stuns |
| Bow | 3 sticks + 3 plant fiber | 14 / 18 / 21, set by the arrow | Medium | Full charge pierces one enemy |
| 8 arrows | 1 material + 1 stick + 1 leaf | – | – | Some can be picked up again |

Stone items also take 1 plant fiber (proposed). A basic slime has about 30 health. Normal blocks are placed and broken by hand or with the matching tool.

### Later materials (settled that they exist; models done)
Iron → Steel → Thunderbrass → Hellsteel → Riftmetal. Each has pickaxe, axe, shovel, hoe, sword, **greatsword** (charged ground slam), **dagger** (dash behind), **spear** (throw and recall), war hammer, bow, arrow. Greatsword, dagger and spear start at iron.

Stats were never discussed. *New*, as a starting point, relative to copper:

| | Damage | Speed | Uses |
|---|---|---|---|
| Iron | 1.35x | 1.0x | 350 |
| Steel | 1.8x | 1.05x | 600 |
| Thunderbrass | 2.4x | 1.2x | 900 |
| Hellsteel | 3.3x | 1.1x | 1,400 |
| Riftmetal | 4.5x | 1.25x | 2,200 |

Greatsword: 1.8x a sword's damage, slow. Dagger: 0.6x, very fast. Spear: 1.1x, long reach.

**Special tools:** fishing rod (also hooks mobs), bug net (catches animals and mobs), wrench (links machines, copies settings), staffs: Glow, Storm, Ember, Void. **Grappling hook** is modelled but open.

**Gear ideas (proposed):** handle wood gives the bonus in the table above. Gear levels up with use. Broken gear is repaired, not lost. Crafted gear shows its maker.

### First 15 minutes (settled)
Punch a tree → wooden axe and pickaxe → stone tools → fight slimes → copper and coal → furnace, first ingot → copper pickaxe, which unlocks iron.

## Crafting stations
**The rule (settled):** each tier has a gate station that needs parts only the previous tier can make, so nobody can skip ahead. Recipes are proposed and were not objected to.

**Workbench → Furnace → Smeltery → Anvil → Machinist's Bench → Enchanting Altar → Storm Forge → Magma Foundry → Titan Anvil → Rift Forge**

| Tier | Station (gate = 🔒) | Does | Recipe | Built at |
|---|---|---|---|---|
| 1 | Workbench 🔒 | Basic tools, blocks | 4 planks | By hand |
| 1 | Furnace 🔒 | Smelts, glass, charcoal | 12 stone | Workbench |
| 1 | Chest | Storage | 8 planks | Workbench |
| 1 | Cooking Pot | Food buffs | 3 copper ingots, 4 stone, 2 logs | Workbench |
| 1 | Loom | String, cloth, bags | 8 planks, 4 sticks, 6 plant fiber | Workbench |
| 1 | Sawmill | More planks per log | 10 planks, 4 wooden gears, 2 copper blades | Workbench |
| 1 | Grinder | Stone dust, flour, bonus ore | 10 stone, 4 wooden gears, 3 copper ingots | Workbench |
| 2 | Smeltery 🔒 | Bronze, steel, electrum | 20 stone bricks, 6 iron ingots, 8 stone dust | Workbench |
| 2 | Anvil 🔒 | Plates, gears, armor, repairs | 8 iron ingots, 4 bronze ingots | Smeltery |
| 2 | Machinist's Bench 🔒 | Conveyors, machines, deposits | 8 bronze gears, 4 steel plates, 6 quartz, **Verdant core** | Anvil |
| 3 | Enchanting Altar 🔒 | Enchants, charged lenses, accessories, fusing | 6 gold plates, 8 glowshards, 10 cloth, **Hollow core** | Anvil |
| 3 | Alchemy Table | Potions, fertilizer, coolant | 6 glass bottles, 4 gold plates, 8 Glowcap planks | Anvil |
| 3 | Golem Workshop | Mob workers | 4 golem cores, 6 circuits, 10 steel plates | Machinist's Bench |
| 4 | Storm Forge 🔒 | Stormsteel, skyglass, thunderbrass | 10 raw stormsteel, 8 circuits, 4 charged lenses, **Tempest core** | Machinist's Bench |
| 4 | Assembler | Crafts any recipe automatically | 6 thunderbrass gears, 8 circuits, 1 Workbench | Machinist's Bench |
| 5 | Magma Foundry 🔒 | Emberite, hellsteel | 20 obsidian, 8 thunderbrass pipes, 4 coolant, **Ember core** | Storm Forge |
| 5 | Titan Anvil 🔒 | Top gear, heavy plates | 10 hellsteel ingots, 12 obsidian, 1 Anvil | Magma Foundry |
| 5 | Summoning Altar | Harder boss rematches | 16 obsidian, 6 charged lenses, 4 hellsteel plates | Titan Anvil |
| 6 | Rift Forge 🔒 | Riftmetal, endgame gear | 12 raw voidstone, 8 hellsteel plates, 6 storm batteries, 8 charged lenses | Titan Anvil |
| 6 | Void Gate | Wireless storage, teleporters | 6 riftmetal, 10 Voidwood planks, 12 circuits | Rift Forge |
| 6 | Worldbench | Every crafting station in one | 10 riftmetal, **Rift core**, 1 each of Workbench, Loom, Anvil, Alchemy Table | Rift Forge |

- Stations **can't be traded**. Materials can.
- Stations pull from nearby chests.
- The Machinist's Bench makes **everything used with conveyors** (settled).

### Parts the recipes use (*new*, none were discussed)
| Item | Suggested recipe | At |
|---|---|---|
| Plank / stick | 1 log → 4 planks; 2 planks → 4 sticks | Hand |
| Wooden gear | 4 planks → 1 | Workbench |
| Copper blade | 2 copper ingots → 1 | Workbench |
| Stone brick | 2 stone → 1 | Furnace |
| Stone dust | 1 stone → 2 | Grinder |
| Metal plate / gear | 2 ingots → 1 | Anvil |
| Alloy ingot | 3 + 1 of its materials → 3 | Its station |
| Cloth | 3 plant fiber, cotton or wool → 1 | Loom |
| Glass, glass bottle | Sand → glass; 3 glass → 3 bottles | Furnace |
| Lens, charged lens | 2 quartz + 1 glass → lens; lens + glowshard → charged | Anvil, Enchanting Altar |
| Circuit | 1 quartz + 1 electrum → 1 | Machinist's Bench |
| Coolant | Bottle of water + quartz → 1 | Alchemy Table |
| Thunderbrass pipe | 2 ingots → 1 | Storm Forge |
| Storm battery | 4 stormsteel + 2 circuits + 1 skyglass → 1 | Storm Forge |

**A gap to know about:** the Machinist's Bench needs quartz, which is on Hollow, but the first release is Verdant only. Add a few quartz nodes in a small Verdant cave (*new*). Iron can be mined with a copper pickaxe, and an iron pickaxe mines the quartz.

## Factories
### Deposits and drills (settled)
1. Craft an ore **deposit** at the Machinist's Bench. It is one block, never runs out, and shows its needed drill by cage colour.
2. Place it anywhere on your island and put a drill on top.
3. Ore comes down the chute onto a conveyor in front.
4. The mallet moves both. You never lose a deposit.

**Drills never give Pure ore. There is no Voidstone deposit.** Deposits can be traded. Each island has a deposit limit that rises with island level, 4 at first and up to 40 (proposed).

**Recipe (proposed):** 1 Pure ore + 32 regular ore + 4 bars of the cage metal. Stone: 64 stone, so new players get a cheap first one.

| Deposit | Cage and drill | Seconds per ore at bronze speed |
|---|---|---|
| Stone / Coal / Copper | Bronze | 3 / 4 / 5 |
| Iron / Quartz | Bronze | 8 / 12 |
| Glowshard / Gold | Electrum | 30 / 45 |
| Stormsteel, Skyglass | Electrum | 60 |
| Emberite, Obsidian | Hellsteel | 90 |

### Three tiers (settled)
| Tier | Drill and belt speed | Drill power (proposed) |
|---|---|---|
| Bronze | 1x | Coal, about 2 minutes each |
| Electrum | 2x | Power |
| Hellsteel | 4x | Power |

Divide the seconds in the table by the drill's speed. (Older messages list five drill tiers. That was replaced by these three.) Belts: 4, 8 and 16 studs per second (*new*).

**Power is not designed and has no models**: coal generator, water wheel, windmill, wires, battery. Until it exists, let electrum and hellsteel drills burn coal too, at a higher rate (*new*).

### Machines
Items go in the back and come out the front. Blue openings are inputs, orange are outputs.

| Group | Machine: what it does |
|---|---|
| Gather | **Drill** · **Auto-Chopper**: saplings → logs, leaves, saplings · **Planter**: seeds → a row of crops · **Harvester**: ripe crops · **Mob Grinder**: mob drops · **Water Pump** |
| Move | **Conveyor**, left and right corners, ramp (3 tiers) · **Lift** · **Splitter**: one line into up to three · **Merger** · **Filter**: chosen items leave to the side · **Tunnel** (use two, facing opposite) · **Overflow Gate**: extras leave to the side when the line backs up |
| Process | **Auto-Smelter**: ore + fuel → ingots · **Auto-Sawmill**: logs → planks · **Auto-Grinder** · **Alloy Mixer**: two inputs → alloy · **Plate Press** · **Auto-Cooker** · **Auto-Loom** |
| Craft | **Gear Cutter** · **Circuit Maker** · **Assembler**: any recipe you pick |
| Store | **Loader** (belt → chest), **Unloader** (chest → belt) · **Silo**: lots of one item · **Packer**: boxes of 100 that sell for a bonus |
| Sell | **Auto-Seller**: slightly less than by hand · **Shop Stand**: stocks your player shop · **Contract Crate**: fills NPC orders · **Incinerator** |

**First eight (proposed):** Drill, Conveyor, Splitter, Filter, Auto-Smelter, Auto-Sawmill, Loader, Auto-Seller.

Machine recipes were never set. *New*, bronze tier: 4 conveyors = 2 bronze ingots + 1 leather or cloth; corner or ramp = 1 conveyor each; Drill = 6 bronze gears + 4 steel plates + 1 Furnace; Splitter or Filter = 2 bronze gears + 2 steel plates + 1 quartz; Auto-Smelter = 1 Furnace + 4 bronze gears + 4 steel plates; Auto-Sawmill = 1 Sawmill + 4 bronze gears; Loader = 1 Chest + 2 bronze gears; Auto-Seller = 6 steel plates + 4 bronze gears + 2 quartz.

**Production is math, not physics (settled as the approach).** Compute output from elapsed time. Items on belts are mostly visual. Offline production has a cap.

## Armor (settled)
Helmet, chestplate (includes arms), leggings, boots. Two matching pieces give a small bonus, four give the big one. **Armor decides how tough you are, accessories decide how you play.**

| Set | 2 pieces | Full set |
|---|---|---|
| Bark | Slowly heal near trees | Take less damage standing still |
| Copper | Move a little faster | Attackers get zapped |
| Iron | More health | No knockback |
| Steel | Stronger parry | A perfect parry powers your next hit |
| Thunderbrass | Faster attacks | Every 5th hit fires chain lightning |
| Hellsteel | Fire immunity | Low health burns everything nearby |
| Riftmetal | Dodge farther | Dodging teleports you through enemies |

Later (not modelled): Ranger, Glowcap robes, Miner's gear, Farmer's outfit. Everyone uses the same blocky body so armor fits and fights are fair (proposed). Hide hair and hats under helmets.

## Accessories (settled)
**3 slots**, any accessory in any slot, no two the same. **Visible on the character**, with an option to hide. **Two can be fused into one** at the Enchanting Altar.

| Accessory | Effect | | Accessory | Effect |
|---|---|---|---|---|
| Ember Ring | Hits burn | | Magnet Ring | Pulls in drops |
| Vampire Fang | Heal a little on kills | | Lucky Coin | More rare drops |
| Quartz Eye | More crits | | Miner's Compass | Points to rare ore |
| Obsidian Heart | Survive a deadly hit every 3 min | | Merchant's Badge | Better NPC prices |
| Thorn Band | Reflects damage | | Engineer's Goggles | See machine speed and problems |
| Cloud Boots Charm | Double jump | | Storm Anklet | Dash |
| Feather Pendant | No fall damage | | | |

| Fusion | From | Effect |
|---|---|---|
| Skywalker Charm | Cloud Boots Charm + Feather Pendant | Double jump, no fall damage. Its wings are only for looks: no gliding |
| Bloodfire Ring | Ember Ring + Vampire Fang | Burning enemies heal you |
| Treasure Magnet | Magnet Ring + Lucky Coin | Pulls in drops, more rare ones |
| Spiked Heart | Obsidian Heart + Thorn Band | Survive a deadly hit and blast enemies back |

Sources: crafted at the Enchanting Altar, boss drops, hidden (chests, fishing, puzzles), traded. Pets come later.

## Creatures (settled)
### Enemies
| Island | Basic | Ranged | Tough |
|---|---|---|---|
| Verdant | **Slime**: splits in two when hit | **Thorn Spitter**: rooted plant that shoots seeds | **Mossback**: a boulder that wakes when you mine near it |
| Hollow | **Cave Crawler**: spider that drops from the ceiling | **Spore Shroom**: blinding clouds | **Crystal Golem**: only its glowing back takes damage |
| Tempest | **Spark Wisp**: zaps harder when you're wet | **Storm Harpy**: swoops in and steals a dropped item | **Thunder Ram**: its charge stuns it if it hits a wall |
| Ember | **Magma Slime**: leaves burning puddles | **Ash Imp**: fireballs you can hit back | **Obsidian Knight**: blocks everything until its shield breaks |
| The Rift | **Riftling**: teleports behind you | **Void Eye**: a beam that follows you | **Mimic**: looks like a chest |

Drops: slimes give slime; spiders silk; golems golem cores; harpies feathers; others bone or island materials.

### Bosses
| Boss | Fight | Drops |
|---|---|---|
| **Old Mosshorn** (Verdant) | Tree-stag. Dodge its charge so it gets stuck in trees | Verdant core, Thorn Band |
| **The Glowmother** (Hollow) | Spider in the dark. Light lamps to reveal it | Hollow core, Vampire Fang |
| **Stormcaller Roc** (Tempest) | Lure its lightning onto metal rods to knock it down | Tempest core, Storm Anklet |
| **The Forge Titan** (Ember) | Cool its arms with water, then smash them | Ember core, Ember Ring |
| **The Unmaker** (The Rift) | Copies the attacks of every boss you've beaten | Rift core, Rift Crown (**not modelled**, effect undecided) |

Everyone who helps gets their own loot. Harder rematches at the Summoning Altar.

### Animals
| Animal | Island | Gives |
|---|---|---|
| Puffsheep | Verdant | Wool |
| Cluckle | Verdant | Eggs, feathers |
| Mudsnout | Verdant | Digs up buried items |
| Mossy Cow | Verdant | Milk, leather from shed hide |
| Bee | Near flowers | Honey, faster crops |
| Glowsnail | Hollow | Glowing slime for lamps |
| Cloud Ray | Tempest | Cloud fluff |
| Ember Fox | Ember | Rare. Keeps furnaces hot |

Catch with the net, bring home. Happy, fed animals produce more. Breeding can give rare colours worth trading. **No killing animals for meat.**

**Mob farms at home are in** (settled): captured spawners + Mob Grinder. Farm mobs stay in their farm and never raid the island.

## Economy (player and NPC economy settled; details proposed)
**NPC:** prices drop when everyone sells the same thing and slowly recover. Daily contracts. A travelling merchant with rare limited stock. Towns that level up when the server donates.

**Players:** auction house for rare gear, buy and sell orders for bulk materials, shops on personal islands.

**Money sinks from day one**, because farms print money: auction tax, island expansions, machine upkeep, repairs, travel cost, cosmetics.

**Safety:** all trading and saving is decided by the server. One duplication bug can ruin it.

## What makes it stand out (proposed, later updates)
Best first: **farm blueprints** players design and sell; mobs with **jobs** (golems haul, fire slimes heat furnaces, bees pollinate); **ancient nodes** that take 20 players; secret recipes with the finder's name on them; rival NPC factions; showcases for the best farm; sky events; overharvested islands that decay.

## Rejected. Don't bring back
Moving or creature-back bases · gliders, airships, Skydock · totems · ready-made resource islands for ore · models built from Parts · killing animals for meat · enemies attacking the home island. Gauntlets were left out.

## Open questions for the owner
Ask when the phase that needs it starts, one or two at a time.
1. **Travel** (phase 5): portals plus launch pads as proposed, or something else?
2. **Grappling hook:** keep, or is it too close to gliding?
3. **Power** (phase 6): generators, wires and batteries, or keep fuel only?
4. **Wood products:** which building shapes and furniture come first?
5. **Tool handles:** choose any wood with a bonus, as proposed? Models show one handle per tool.
6. **Grafting** saplings: in or out?
7. **PvP** in The Rift: in or out?
8. **Rift Crown:** what should it do?
9. The game's **name**.
