# Quarry Drop

A 3D rock crushing game. Open `index.html` in a browser; there is no build step and it runs offline.

| File | What it does |
| --- | --- |
| `physics.js` | Rock physics: stacking, friction, belts, moving plates |
| `plant.js` | The plant: crushers, splitting, interlocks, trucks, rock types (`TIERS`) |
| `econ.js` | Prices, upgrades (`UP`) and building jobs (`JOBS`); edit here to rebalance |
| `view.js` | three.js scene, camera, dust, job sites |
| `audio.js` | Synthesised sound |
| `game.js` | Input, HUD, shop, saving |

Keys: Space breaks rock, B blasts, 1-8 change camera. Drag turns the view, shift-drag moves it, wheel or pinch zooms.
`lib/three.min.js` is three.js r160 (MIT).
