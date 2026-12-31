# Castaway

A solo island survival game for Roblox. The island, water, rocks, trees, hands and textures are all made by code. It uses no Terrain, and the only uploaded asset ids it could need are for sounds.

**Status: not yet run in Roblox Studio.** It passes an offline test suite against a mock engine. See "What is unproven".

## Open it

1. Open `Castaway.rbxlx` in Roblox Studio and press Play. The island takes a while to generate.
2. Before publishing, turn on **Allow Mesh / Image APIs** (Experience Settings > Security). Published games can't build the island without it.
3. Set max players to 1. Everything is simulated on the player's own machine, so two players would not see each other's changes.

To edit the code outside Studio, use [Rojo](https://rojo.space): `rojo serve`, or `rojo build default.project.json -o Castaway.rbxlx`.

## Controls (mouse and keyboard)

| Input | Action |
| --- | --- |
| WASD, Shift, C or Ctrl, Space | Move, run, crouch, jump |
| Left / right mouse | Right / left hand: click to pick up, hold and move the mouse to swing |
| E / Q | Pick up or drop with the right / left hand |
| R, scroll, G | Rotate, change reach, throw |
| F | Drink or eat |
| Click sand with an empty hand | Dig |

Smash rocks together to make a sharp shard. Chop a palm with it, split the log, then strike rocks over tinder to start a fire.

## Tuning

Everything is in `src/shared/Config.luau`.

- **Sounds:** most ids are blank, so most actions are silent. Paste your own ids into `Sounds`.
- **Bumps look inside out:** set `FlipNormalGreen` to true.
- **Slow:** lower `WaterRenderHz`, `Counts` or `TextureSize` first.

## What is unproven

- How it looks, how fast it runs and how long it loads in real Roblox.
- Whether vertex colours tint textured meshes as expected. The water, foam and wet sand depend on it.
- Whether a live client's memory limit for editable meshes is enough. Studio does not enforce that limit, so test a published copy.

Not built yet: saving, touch controls.

## Tests

`tests/run.sh` runs everything in about a minute (needs [Lune](https://lune-org.github.io/docs)). `physics.luau` checks the water, sand and erosion. `play.luau` boots the real game code in a mock engine and plays it. The images in `previews/` come from the game's own meshes and textures drawn in a web browser (three.js), not from Roblox.

## Making a film

`tests/film` records a scripted player running the real game code in the mock engine, then draws every frame with three.js. It is not Roblox footage: a small physics stand-in replaces Roblox's, and the lighting is three.js. Needs Lune, Node with Playwright, a copy of three.js, Python with numpy and scipy, and ffmpeg.

```sh
lune run tests/film/textures.luau work/tex sand foam rock fiber skin leaf ripples   # make work/tex first
lune run tests/film/fire.luau work/film                                             # the script: what the player does
THREE=path/to/three node tests/film/render.js work/film 1 1241 1080 1920 1 aa=4     # frames, into work/film/jpg
python3 tests/film/sound.py work/film work/film.wav                                 # synthesised sound
ffmpeg -framerate 30 -i work/film/jpg/%05d.jpg -i work/film.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -shortest fire.mp4
```
