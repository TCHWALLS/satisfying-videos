# Start here

This folder is everything for your game: 277 models, 28 sets of creature animations, the scripts that play them, and the full design. You only need this folder. The old chat isn't required.

## 1. Set up (about 10 minutes, once)
1. Unzip this folder somewhere easy, like your Desktop.
2. Open **Roblox Studio**, make a new **Baseplate**, and **publish it** (File > Publish to Roblox). Keep it private. Uploading models only works in a published game.
3. In Studio, open **Assistant**, click **...**, then **Manage MCP Servers**, and turn on **Enable Studio as MCP server**. Under **Quick connect**, choose **Claude Code**.
4. On the same screen, under **MCP Permissions**, turn on `asset:read` and `asset:write`, and approve this folder as an upload folder.
5. Open Claude Code **inside this folder**. Leave Studio open while it works.

Studio's menus change now and then. If something isn't where this says, ask Claude Code to look it up at https://create.roblox.com/docs/studio/mcp.

## 2. Paste this into Claude Code

> Read CLAUDE.md and every file in docs/ before doing anything. Then check that you can reach Roblox Studio, and do the 4-model import test in docs/IMPORT.md. Show me a screenshot of the result before you import the rest. After that, follow docs/BUILD_PLAN.md one phase at a time, play-test each phase yourself, and tell me when it's my turn to try it.

## 3. What to expect
- **The import test comes first on purpose.** None of these models have been in Studio yet. Uploads can't easily be deleted, so four models get checked before the other 273.
- **It's a big game.** It gets built in phases, and phase 1 alone is playable: gather, craft, build, automate, and sell on the first island.
- **You'll be asked some questions.** The list is at the end of `docs/GAME_DESIGN.md`. The main ones are how players travel between islands, and whether to keep the grappling hook.

## What's in here
| Folder | What it is |
|---|---|
| `docs/` | Game design, import steps, build plan, model notes, and the full brainstorm |
| `models/` | All 277 models, one file each |
| `studio/` | Scripts for Studio, including the animations |
| `previews/` | Pictures and GIFs of everything |
| `data/` | A list of every model with its size, parts, and openings |
| `source/` | The code that made the models, in case you want one changed |
