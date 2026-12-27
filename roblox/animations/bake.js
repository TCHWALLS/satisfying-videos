// Bakes clips.js into Clips/*.lua and renders the previews. Needs node, playwright and three (npm i playwright three esbuild).
//   npx esbuild viewer.js --bundle --outfile=viewer.bundle.js
//   node bake.js clips [animals enemies bosses]        node bake.js gif creatures|machines FRAMES_DIR FRAMES FPS
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), R = path.join(__dirname, '..') + '/';
const [mode, ...a] = process.argv.slice(2), glb = d => fs.readdirSync(R + d).filter(f => /\.glb$/.test(f) && !/^All[A-Z]/.test(f)).map(f => [path.basename(f, '.glb'), fs.readFileSync(R + d + '/' + f).toString('base64')]);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = async v => { const p = await b.newPage({ viewport: v }); p.setDefaultTimeout(0); p.on('pageerror', e => console.log(String(e))); await p.setContent('<body style="margin:0">'); await p.addScriptTag({ path: __dirname + '/viewer.bundle.js' }); await p.addScriptTag({ path: __dirname + '/clips.js' }); return p; };
  const G = ['animals', 'enemies', 'bosses'];
  if (mode == 'clips') await Promise.all((a.length ? a : G).map(async g => { const f = glb('creatures/' + g), p = await page({ width: 1680, height: 180 * f.length }); for (const [n, l] of Object.entries(await p.evaluate(f => bake(f), f))) fs.writeFileSync(`${__dirname}/Clips/${n}.lua`, l); await p.screenshot({ path: `${__dirname}/preview_poses_${g}.png` }); }));
  else {
    const [what, out, N, fps] = a, motion = JSON.parse(fs.readFileSync(__dirname + '/machine_motion.json')), f = what == 'creatures' ? G.flatMap(g => glb('creatures/' + g)) : ['machines', 'stations'].flatMap(glb).filter(([n]) => motion[n] && !/Electrum|Hellsteel/.test(n));
    const cw = what == 'creatures' ? 200 : 170, ch = what == 'creatures' ? 170 : 160, cols = 7, p = await page({ width: cw * cols, height: ch * Math.ceil(f.length / cols) }); await p.evaluate(([f, w, h, c, m]) => grid(f, w, h, c, m), [f, cw, ch, cols, motion]);
    for (let i = 0; i < N; i++) { await p.evaluate(t => frame(t), i / fps); await p.screenshot({ path: `${out}/${String(i).padStart(3, '0')}.png` }); }
  }
  await b.close();
})();
