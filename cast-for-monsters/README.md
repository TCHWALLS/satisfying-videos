# Cast for Monsters

A Roblox game: train your cast, fly the bobber down a 1,500 stud lane, hook something, then choose:
**reel it in, or let it swim** and risk losing it for something bigger. Ten zones, 110 creatures, six players a server.
Everything (models, animations, numbers, screen, shop) is generated from code, so all of it can be changed and rebuilt.

**Not yet run in Roblox Studio.** The scripts have been run together in a simulated Roblox engine, and the models checked as files.
Import one creature first to check size and colours before importing the rest.

## Creatures

| Zone | Common | Uncommon | Rare | Epic | Legendary | Secret |
|---|---|---|---|---|---|---|
| 1 Shallows | Shrimp, Sardine, Hermit Crab | Pufferfish, Seagull | Stingray, Sea Turtle | Barracuda, Sand Shark | Buff Crab | Sandcastle King |
| 2 Coral Reef | Clownfish, Seahorse, Starfish | Parrotfish, Lionfish | Moray Eel, Octopus | Reef Shark, Giant Clam | Hammerhead | Living Reef |
| 3 Kelp Forest | Kelp Bass, Sea Snail, Urchin | Otter, Garibaldi | Leopard Shark, Seal | Sea Lion, Giant Sea Bass | Great White | Kelp Dragon |
| 4 Deep Blue | Tuna, Squid, Mackerel | Swordfish, Dolphin | Marlin, Manta Ray | Orca, Giant Squid | Blue Whale | Megalodon |
| 5 Shipwreck Graveyard | Rusty Piranha, Bonefish, Barnacle Crab | Anchor Eel, Cannon Crab | Treasure Mimic, Ghost Shark | Skeleton Whale, Pirate Octopus | Ghost Kraken | The Living Ship |
| 6 Frozen Sea | Ice Cod, Penguin, Snow Crab | Narwhal, Walrus | Polar Bear, Icicle Shark | Yeti Crab, Frost Orca | Mammoth Whale | Iceberg Titan |
| 7 Toxic Tide | Three-Eyed Fish, Sludge Eel, Barrel Crab | Glow Jelly, Mutant Frog | Two-Headed Shark, Acid Ray | Slime Whale, Reactor Turtle | Hydra Shark | Patient Zero |
| 8 Lava Ocean | Ember Fish, Coal Crab, Ash Eel | Lava Jelly, Magma Ray | Obsidian Turtle, Flame Shark | Volcano Crab, Inferno Whale | Magma Leviathan | Core Eater |
| 9 Sunken Atlantis | Marble Fish, Coin Crab, Temple Eel | Trident Fish, Royal Seahorse | Statue Shark, Golden Turtle | Siren, Minotaur Crab | Temple Colossus | The Drowned God |
| 10 Space Tide | Star Fry, Moon Crab, Comet Eel | UFO Jelly, Astro Seal | Nebula Ray, Meteor Shark | Saturn Whale, Black Hole Angler | Galaxy Kraken | Planet Eater |

Rarity chances: Common 60%, Uncommon 25%, Rare 10%, Epic 4%, Legendary 0.9%, Secret 0.1%.
Every creature has its own bite, its own way of breaking the line and its own reel-in.

## The catch

Each round of "let it swim" shows the real odds before the player chooses. The server rolls exactly those odds (`CatchRules.luau`).

- Chance of losing it, round 1 to 6: 10%, 20%, 30%, 40%, 50%, 60%. After that it has to be reeled in.
- If it stays, it can grow (16%), mutate (4%) or be eaten by a fish one rarity higher (2.5%). Signs in the water change these.
- No answer in 12 seconds reels it in, so looking away never loses a fish. Leaving the game keeps it too.
- A full tank swaps out its weakest fish if the new one earns more.

## Shop

Every price is under 200 Robux. Nothing is random, nothing changes the odds of a catch, there are no countdown offers, and every zone can be reached without paying.

| Forever (game pass) | Robux | What it does |
|---|---|---|
| Starter Pack (`Starter`) | 49 | A Big Golden Clownfish and $5K to begin with |
| Auto Train (`AutoTrain`) | 79 | Gain Power anywhere, not only in your training zone |
| Bigger Tank (`TankSpace`) | 99 | Room for 3 more fish at every tank level |
| Double Power (`DoublePower`) | 149 | Training gives twice the Power, forever |
| Double Cash (`DoubleCash`) | 149 | Your fish earn twice the cash, forever |
| VIP (`VIP`) | 199 | 25% more cash, a gold name tag and a gold bobber |
| Rainbow Shrimp (`RainbowShrimp`) | 99 | Always earns as much as your best fish. Takes no tank space |
| Golden Kelp Dragon (`GoldenDragon`) | 199 | Always earns as much as your best fish. Takes no tank space |

| Boost (developer product) | Robux | What it does |
|---|---|---|
| Stack of Cash (`Cash1`) | 25 | 1 hour of what your tank earns |
| Pile of Cash (`Cash2`) | 75 | 4 hours of what your tank earns |
| Mountain of Cash (`Cash3`) | 149 | 10 hours of what your tank earns |
| Power Snack (`Power1`) | 25 | 1 hour of training, right away |
| Power Feast (`Power2`) | 75 | 4 hours of training, right away |
| Beach Party (`Party`) | 49 | Double Power for everyone on the server for 15 minutes |

## Put it in Roblox Studio

1. **Import** every `.glb` in `roblox/zones`, `roblox/creatures` and `roblox/base` with the 3D Importer. Scale unit **Stud**, meshes kept
   separate (do not merge), names unchanged, directly in Workspace. A Shrimp should be about 9 studs long.
2. **ReplicatedStorage**, as ModuleScripts: `RigData`, `RigZone1` to `RigZone10`, `CreatureAnimator`, `CatchMoves`, `CatchData`, `CatchRules`,
   `CatchAnimator`, `Mutations`, `TankData`, `CastData`, `MoveData`, `Casting`, `ShopData`, `ShopIds`, `GameUI`.
3. **ServerScriptService**: `Tanks`, `Training`, `Catch`, `Profiles`, `Shop` as ModuleScripts, and `Game` as a Script.
4. **StarterPlayerScripts**, as LocalScripts: `CastClient`, `TankFish`, `TrainingAnimator`, `ZoneMood`.
5. **Run setup**: paste `SetupInStudio.luau` into the Command Bar once. It sizes and places the zones, adds water, glow, outlines and lighting,
   and moves creatures to `ReplicatedStorage.Creatures` and everything else to `ReplicatedStorage.Models`.
6. **Game settings**: server size 6, avatar type R15, StreamingEnabled on, and "Enable Studio Access to API Services" on so saving works in Studio.
7. **Shop ids**: create the passes and products above in the Creator Dashboard at the prices shown, then paste their ids into `ShopIds`.
   Until an id is filled in, buying that item in Studio gives it for free so it can be tested, and does nothing in the live game.
8. **Mutation colours** (optional): upload `roblox/textures/*.png` and put the asset ids in `Mutations.luau` (big creatures) and `Tanks.Textures` (tank fish).
   Without them only the glowing parts change colour.

Progress is saved every 90 seconds, on leaving and after each purchase. A save is locked to one server at a time.

## Player plots

One hub per server: six plots on a wide ring around the lane entrance. Each has its tank at the back, a pedestal for the Golden Kelp Dragon front left,
and its own training zone front right. A tank holds level + 2 fish.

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

## Style and performance

- Every model is one grid of cubes. The build fails unless all blocks form a single connected piece, and joints overlap so bending never opens a gap.
- No mesh is over 20,000 triangles. Zones are up to 221K in total, so keep StreamingEnabled on and RenderFidelity on Automatic.

## Change something

Needs Python with numpy and Pillow. `python3 tools/export.py` rebuilds everything in about a minute; `python3 tools/export.py data` rebuilds only numbers and lists.

| File in `tools/` | What it holds |
|---|---|
| `kit.py`, `vox.py` | sculpting tools |
| `creatures.py`, `fish1.py`, `fish2.py`, `roster.py` | creatures, and which zone and rarity each has |
| `zones.py`, `zones2.py` | zones 1 to 5 and 6 to 10 |
| `bites.py` | every bite, break-off and reel-in |
| `catch.py`, `cast.py`, `shop.py` | odds, costs and prices |
| `base.py`, `moves.py`, `icons.py` | plots and tanks, exercises, shop icons |

To play it in a browser, run `python3 -m http.server` in this folder and open `/viewer/`.
