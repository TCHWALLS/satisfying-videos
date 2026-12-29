# Crumb Goblins: from file to live game

You need a Windows PC or Mac with Roblox Studio. Studio does not run on phones, but the finished game does.

## 1. Try it
1. Open `CrumbGoblins.rbxlx` in Roblox Studio and press Play.
2. To test with several players, use the Test tab and start a local server with 2 or more players.
3. To see phone layout, use the device emulator in the Test tab.

## 2. Put it on Roblox
1. File > Publish to Roblox. Keep it private for now.
2. In game settings, set the avatar type to R15 (the belly growth needs it).
3. In Security, turn on Studio Access to API Services so saving works in Studio.
4. In Creator Hub, fill in the Maturity & Compliance Questionnaire. Say that pets are random and bought with coins earned in play, that Robux buys coin multipliers but never coins or pets directly, and let Roblox decide the label.

## 3. Turn on the shop
1. In Creator Hub, open the game's Monetization section.
2. Create 4 game passes and 3 developer products with the names below.
3. Copy each id into `ReplicatedStorage > Shared > Config`, replacing the `0`.
4. Publish again. Items left at `0` stay hidden from players.

| Item | Type | Starting price idea |
|---|---|---|
| Double Coins | Pass | 299 |
| Bottomless Belly | Pass | 199 |
| Burp Anywhere | Pass | 249 |
| Pet Pack Leader | Pass | 349 |
| Sugar Rush | Product | 39 |
| Cake Storm | Product | 79 |
| Mega Burp | Product | 25 |

Prices are guesses to start from. Change them in Creator Hub at any time; the game shows the live price.

## 4. Before going public
- Play on a real phone with a friend. Check saving by leaving and rejoining.
- Buy one item in Studio (test purchases there are free) and check that it works.
- Make an icon and thumbnails from your own screenshots.

## Changing things
- Prices, zones, pets, codes, sounds: `src/shared/Config.luau`
- Rebuild the file: `rojo build -o CrumbGoblins.rbxlx`
- Run the checks: `lune run tests/run`

Edit either in Studio or in `src`, not both: rebuilding overwrites Studio edits.
