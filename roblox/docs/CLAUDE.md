# Roblox island crafting game

You are building this game in Roblox Studio for its owner. The design and all art were made in an earlier chat you can't see; everything that matters from it is in this folder.

## Read first
1. `docs/GAME_DESIGN.md`: what the game is. Marks what is **settled**, **proposed** and **rejected**.
2. `docs/IMPORT.md`: getting the models into Studio, starting with a 4-model test.
3. `docs/BUILD_PLAN.md`: phases, architecture and how to check each phase.
4. `docs/MODELS.md`: conventions of the models and the animation system.
5. `docs/DESIGN_HISTORY.md`: the full brainstorm, for the reasoning behind a decision. Later messages override earlier ones, and `GAME_DESIGN.md` overrides both.

`data/MANIFEST.json` lists every model: file, size, parts, bones, clips, openings, body part to weld to. It is long, so query it with a script instead of reading it whole.

## State
- Done: 277 models, animation clips for 28 creatures, motion data for 50 machine, station and gear models, and five Studio scripts (`studio/`).
- **Not done: the game.** No gameplay script, map, UI, sound or save system exists.
- **Nothing has been opened in Roblox Studio.** The models were checked in a three.js viewer. `PrepareModels`, `CreatureAnimator` and `MachineAnimator` passed a test with mocked Roblox classes in the plain Luau runtime (a simulated import turned 180 degrees, bones at random orientations). `CreatureAnimClient` has only been compiled. Treat all of it as unproven in the engine until the import test passes.

## Rules from the owner
- Players build and destroy **only on their own island**. In the open world they harvest nodes that grow back, Hypixel Skyblock style.
- Islands stay put. **Never add** moving or creature-back bases, gliders, airships, a Skydock, or totems.
- Models must be real meshes, never assembled from Parts. No loose or floating pieces, nothing that leads nowhere, no "balls stuck together".
- Ore on a player's island comes from **drills on top of craftable deposits**.
- The mallet only rotates and picks up stations and machines.
- The owner likes working on one thing at a time and approving it. Finish and test a phase, show a screenshot, then ask about the next.
- Explain things in plain words. The owner designs; you write the code.

## Working rules
- Import the four test models and get them right before the rest. Uploads are permanent and go through moderation.
- Trading, inventory, crafting, machine output, damage and saves are decided on the **server**. Never trust a client for amounts, prices, positions or cooldowns. One duplication bug ruins the economy.
- Numbers marked proposed are starting points. Keep every number in config modules, not in code.
- When the design has a gap, choose something sensible, put it in config, and tell the owner. Ask only when it changes how the game feels.
- Play-test each phase with the Studio tools (play, read the console, take screenshots) before saying it works.
- Studio, its MCP server and Open Cloud change often. Check https://create.roblox.com/docs before relying on a menu name or API described here.
