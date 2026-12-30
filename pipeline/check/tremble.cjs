// Hair must not tremble: she stands (at ease, then on guard) while the frames come a little unevenly, as on a real screen. Measures how far each drawn link's end
// strays from the line between its neighbours in time, in units (she is 30 tall). Even frames hide the fault this looks for.
process.env.WHO = process.argv[2] || process.env.WHO || 'plum'; const { open } = require('./play.cjs'); (async () => {
  const p = await open({ viewport: { width: 200, height: 150 } }), r = await p.evaluate(() => {
    dbg.hold(true); const P = dbg.player, W = P.sway, out = {}, V3 = P.pos.constructor, Q4 = P.ch.root.quaternion.constructor; if (!W) return out; let sd = 7; const rnd = () => (sd = sd * 16807 % 2147483647) / 2147483647, B = P.ch.bones;
    for (const hz of [60, 144]) for (const guard of [0, 6]) {
      const go = () => { const dt = 1 / hz * (1 + (rnd() - .5) * .12); P.battle = guard; dbg.step(dt); return dt; }; P.pos.set(0, 0, -60); W.reset(); for (let t = 0; t < 1.5;) t += go(); let t = 0; const H = [];
      while (t < 3) { t += go(); const o = { t }, h = B.head.getWorldPosition(new V3()); for (const C of W.L) if (/^(lock|tail|back|side)$/.test(C.kind)) { const k = C.links[C.links.length - 1], a = P.ch.rig.bones[k.b.name][0]; o[C.name] = new V3().fromArray(k.end).sub(new V3().fromArray(a)).applyQuaternion(k.b.getWorldQuaternion(new Q4())).add(k.b.getWorldPosition(new V3())).sub(h).toArray(); } H.push(o); }
      for (const n in H[0]) if (n !== 't') { let s = 0; for (let i = 1; i < H.length - 1; i++) { const A = H[i - 1], M = H[i], Z = H[i + 1], u = (M.t - A.t) / (Z.t - A.t); for (const j of [0, 1, 2]) s += (M[n][j] - A[n][j] - (Z[n][j] - A[n][j]) * u) ** 2; } out[`${hz} Hz ${guard ? 'on guard' : 'at ease'} ${n}`] = Math.sqrt(s / H.length); }
    } return out; });
  const L = Object.entries(r).sort((a, b) => b[1] - a[1]), bad = L.filter(q => q[1] > .04); console.log(L.length ? `worst: ${L.slice(0, 3).map(q => q[0] + ' ' + q[1].toFixed(4)).join(', ')}` : 'no live hair'); console.log(bad.length ? 'FAIL hair trembles while she stands' : 'OK   hair is still while she stands'); await p.context().browser().close(); process.exit(bad.length ? 1 : 0); })();
