// Opens the game in a headless browser with three.js taken from disk. WHO=rabbit|lady, THREE_DIR=folder of three 0.180, OUT=folder for pictures.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), ROOT = path.resolve(__dirname, '../..'), OUT = exports.OUT = process.env.OUT || '/tmp/check'; fs.mkdirSync(OUT, { recursive: true });
const TYPES = { js: 'text/javascript', html: 'text/html', glb: 'model/gltf-binary', css: 'text/css', webp: 'image/webp' };
exports.open = async (o = {}) => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), c = await b.newContext({ viewport: { width: 960, height: 540 }, ...o }), p = await c.newPage(); p.errs = [];
  p.on('console', m => { const t = m.text(); if (/error|warn/i.test(m.type()) && !/GPU stall|GL Driver/.test(t)) { p.errs.push(t); if (p.errs.length < 4) console.log('LOG', t.slice(0, 1500)); } }); p.on('pageerror', e => { p.errs.push(e.message); console.log('ERR', e.message, (e.stack || '').slice(0, 300)); });
  await p.route('https://cdn.jsdelivr.net/npm/three@0.180.0/**', r => r.fulfill({ path: path.join(process.env.THREE_DIR, r.request().url().split('three@0.180.0/')[1]), contentType: 'text/javascript' }));
  await p.route('http://localhost:8123/**', r => { let u = decodeURIComponent(new URL(r.request().url()).pathname); if (u.endsWith('/')) u += 'index.html'; const f = ROOT + u; if (!fs.existsSync(f)) return r.fulfill({ status: 404 }); r.fulfill({ path: f, contentType: TYPES[f.split('.').pop()] || 'application/octet-stream' }); });
  await p.goto(process.env.U || 'http://localhost:8123/game/?c=' + (process.env.WHO || 'rabbit')); if (!process.env.NOWAIT) await p.waitForFunction('window.dbg', null, { timeout: 25000 });
  p.snap = async n => { await p.evaluate(() => dbg.draw()); await p.screenshot({ path: `${OUT}/${n}.png` }); }; p.run = s => p.evaluate(s => { for (let i = 0; i < Math.round(s * 60); i++) dbg.step(1 / 60); }, s); return p;
};
