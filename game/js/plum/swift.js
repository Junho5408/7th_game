// The swift chain. A pose is struck in one picture and the stroke is there with it; between two places she is simply gone, and only what she leaves behind is seen:
// her outline in ink, a line through the air, petals. The stillness is kept for the end.
import * as THREE from 'three';
import { STAGE_R } from '../stage.js'; import { sfx } from '../sound.js'; import { V, cl, rnd, NOISE, OVER } from './magic.js';
export const FAST = ['Flit', 'Ghost', 'Storm', 'Moon', 'Pierce'];
// next: from when the next one may cut in. back: how far the lens steps away. put: when the sword goes home
export const SWIFT = { Flit: { next: .27, range: 135, put: .70 }, Ghost: { next: .31, range: 110, put: .72 }, Storm: { next: .49, range: 110, back: .16, put: .94 }, Moon: { next: .38, range: 110, back: .26, put: .85 }, Pierce: { next: .66, range: 120, back: .34, put: .87 } }; SWIFT.Star = { next: 1.12, range: 135, back: .30, put: .72 }; for (const m of Object.values(SWIFT)) m.swift = 1;
const D = Math.PI / 180, NEAR = 17;
// strokes: T the tilt of their plane, from a to b (0 = her right, 90 = before her), R how far they reach, at = forward, up, right of her
const CUTS = {
  Flit: [{ T: 30, a: 205, b: -25, R: 30, w: .55, at: [2, 14, 0] }, { T: -34, a: -30, b: 200, R: 27, w: .5, at: [3, 13, 0] }],
  Ghost: [{ T: 74, a: 215, b: -20, R: 33, w: .5, at: [2, 14, 0] }, { T: 118, a: -25, b: 190, R: 30, w: .6, at: [4, 14, 0] }],
  Storm: [[12, 0], [-38, 1], [55, 0], [-8, 1], [-62, 0], [30, 1], [-22, 0]].map(([T, m], i) => ({ T, a: m ? -30 : 210, b: m ? 210 : -30, R: 25 + (i * 7 % 9), w: .36, at: [9, 13 + (i * 5 % 7) - 3, 0], thin: 1 })),
  Moon: [{ T: 10, a: 20, b: 340, R: 27, w: .42, at: [0, 27, 0] }, { T: -24, a: 200, b: 530, R: 31, w: .36, at: [0, 27, 0] }, { T: 30, a: 90, b: 420, R: 29, w: .36, at: [0, 27, 0] }],
};
const ARC = (() => { const g = new THREE.BufferGeometry(), P = [], I = [], n = 72; for (let i = 0; i <= n; i++) { P.push(i / n, 0, 0, i / n, 1, 0); if (i) { const a = i * 2 - 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } } g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); return g; })();
const arcMat = () => new THREE.ShaderMaterial({ ...OVER, uniforms: { c: { value: V() }, X: { value: V() }, Y: { value: V() }, a: { value: V() }, R: { value: 20 }, w: { value: .5 }, t: { value: 0 }, seed: { value: 0 } },
  vertexShader: 'varying vec2 u; uniform vec3 c, X, Y, a; uniform float R, w, t; void main(){ u = position.xy; float g = mix(a.x, a.y, u.x), moon = pow(max(0., sin(3.14159 * pow(u.x, 1.5))), .8), r = R * (1. + .05 * t) * (1. - w * moon * (1. - u.y) * (1. - .55 * t)); vec4 q = viewMatrix * vec4(c + (X * cos(g) + Y * sin(g)) * r, 1.), p = projectionMatrix * q, z = projectionMatrix * vec4(q.xyz * max(.2, 1. - 8. / max(10., -q.z)), 1.); gl_Position = vec4(p.xy, z.z / z.w * p.w, p.w); }',
  fragmentShader: NOISE + `varying vec2 u; uniform float t, seed; void main(){ float s = u.x, v = u.y, n = ns(vec2(s * 5. + seed, v * 26. + seed)) * .6 + ns(vec2(s * 16. + seed, v * 70.)) * .4; float eat = mix(1.25, -.35, smoothstep(0., .75, s)) * smoothstep(.0, .35, t) + t * 1.35 - .5 * smoothstep(.55, 1., v); float body = smoothstep(eat - .06, eat + .10, n + .10) * smoothstep(0., .10, v) * smoothstep(1., .985, s);
      float edge = smoothstep(.70 + .22 * t, .97, v) * smoothstep(t * 1.15 - .10, t * 1.15 + .15, s), first = smoothstep(.16, .10, t); vec3 c = mix(vec3(.30, .01, .05), vec3(.95, .07, .17), smoothstep(.05, .60, v)); c = mix(c, vec3(1., .50, .55), smoothstep(.55, .90, v)); c = mix(c, vec3(1., .97, .95), max(first * smoothstep(.0, .45, v), edge));
      float al = max(body * (.55 + .45 * v), edge) * (1. - smoothstep(.8, 1., t)); if (al < .01) discard; gl_FragColor = vec4(c * al * 1.08, al * mix(.92, .35, max(edge, first))); }` });
// what is left of her where she just was: her outline, eaten by a dry brush
const ghostMat = () => new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { t: { value: 0 }, dir: { value: V() }, red: { value: 1 } }, vertexShader: `#include <common>
    #include <skinning_pars_vertex>
    varying vec3 w, nn; void main(){
    #include <beginnormal_vertex>
    #include <skinbase_vertex>
    #include <skinnormal_vertex>
    #include <begin_vertex>
    #include <skinning_vertex>
    vec4 q = modelMatrix * vec4(transformed, 1.); w = q.xyz; nn = normalize(mat3(viewMatrix) * objectNormal); gl_Position = projectionMatrix * viewMatrix * q; }`,
  fragmentShader: NOISE + 'varying vec3 w, nn; uniform float t, red; uniform vec3 dir; void main(){ float a = dot(w, dir), n = ns(vec2(a * .10, w.y * 1.5)) * .7 + ns(vec2(a * .3, w.y * 4.)) * .3; if (n < t * 1.15 - .05) discard; float rim = pow(1. - abs(nn.z), 1.6); vec3 c = mix(mix(vec3(.05, .02, .04), vec3(.42, .01, .07), red), mix(vec3(.85, .06, .15), vec3(1., .42, .46), red), rim); c = mix(c, vec3(1., .85, .85), smoothstep(.10, .0, n - t * 1.15 + .05) * step(.02, t)); gl_FragColor = vec4(c, 1.); }' });
const BODY = ['Face', 'Cap', 'Bun', 'Tail', 'TailI', 'Robe', 'SleeveT', 'Bracer', 'Sash', 'Dress', 'Panel', 'Trouser', 'Boot', 'Lacquer', 'Blade', 'CapSteel', 'Wrap'];
export class Swift {
  constructor(p, scene) {
    this.p = p; this.g = new THREE.Group(); scene.add(this.g); this.arcs = Array.from({ length: 14 }, () => { const m = new THREE.Mesh(ARC, arcMat()); m.frustumCulled = false; m.visible = false; m.renderOrder = 8; this.g.add(m); return m; }); this.flash = 0;
    const L = BODY.map(n => p.ch.parts[n]).filter(Boolean), src = this.src = L[0], g = new THREE.BufferGeometry(), N = L.reduce((s, m) => s + m.geometry.attributes.position.count, 0), at = { position: [Float32Array, 3], normal: [Float32Array, 3], skinIndex: [Uint16Array, 4], skinWeight: [Float32Array, 4] };
    for (const k in at) { const [T, n] = at[k], A = new T(N * n); let o = 0; for (const m of L) { const b = m.geometry.attributes[k], c = b.count; for (let i = 0; i < c; i++) for (let j = 0; j < n; j++) A[(o + i) * n + j] = b.getComponent(i, j); o += c; } g.setAttribute(k, new THREE.BufferAttribute(A, n)); }
    // an outline needs few faces: points of one small cell on one bone become one
    { const I = [], P = g.attributes.position, S = g.attributes.skinIndex, W = g.attributes.skinWeight, cell = new Map(), to = new Uint32Array(N), seen = new Set(), q = .55; for (let i = 0; i < N; i++) { let b = 0; for (let j = 1; j < 4; j++) if (W.getComponent(i, j) > W.getComponent(i, b)) b = j; const k = `${Math.round(P.getX(i) / q)},${Math.round(P.getY(i) / q)},${Math.round(P.getZ(i) / q)},${S.getComponent(i, b)}`; if (!cell.has(k)) cell.set(k, i); to[i] = cell.get(k); }
      let o = 0; for (const m of L) { const x = m.geometry.index; for (let i = 0; i < x.count; i += 3) { const a = to[x.getX(i) + o], b = to[x.getX(i + 1) + o], c = to[x.getX(i + 2) + o]; if (a === b || b === c || a === c) continue; const k = [a, b, c].sort((u, v) => u - v).join(); if (seen.has(k)) continue; seen.add(k); I.push(a, b, c); } o += m.geometry.attributes.position.count; } g.setIndex(I); this.faces = I.length / 3; }
    this.ghosts = Array.from({ length: 6 }, () => { const m = new THREE.SkinnedMesh(g, ghostMat()), k = new THREE.Skeleton(src.skeleton.bones, src.skeleton.boneInverses); k.update = () => {}; m.bindMode = 'detached'; m.bind(k, src.bindMatrix);      /* frozen bones: her place then, moved by `off` */ m.frustumCulled = false; m.visible = false; m.life = 0; this.g.add(m); return m; });
  }
  // her outline stays at `off` from where she is now
  ghost(off = V(), life = .26, red = 1, age = 0, held = false) {
    const m = this.ghosts.reduce((a, b) => b.life < a.life ? b : a), s = this.src.skeleton, k = m.skeleton; s.update(); if (!k.boneTexture) k.computeBoneTexture(); k.boneMatrices.set(s.boneMatrices.subarray(0, s.bones.length * 16)); k.boneTexture.needsUpdate = true; m.position.copy(off); m.updateMatrixWorld(true); const u = m.material.uniforms; u.t.value = age; u.red.value = red; const y = this.p.yaw; u.dir.value.set(Math.sin(y), 0, Math.cos(y)); m.len = life; m.life = life * (1 - age); m.held = held; m.at = this.p.pos.clone().add(off); m.visible = true;
  }
  arc(o, len = .20) {
    const p = this.p, m = this.arcs.find(q => !q.visible) || this.arcs.reduce((a, b) => a.t > b.t ? a : b), u = m.material.uniforms, f = V(Math.sin(p.yaw), 0, Math.cos(p.yaw)), s = V(-f.z, 0, f.x), T = o.T * D; u.X.value.copy(s).multiplyScalar(Math.cos(T)).add(V(0, Math.sin(T), 0)); u.Y.value.copy(f); u.c.value.copy(p.pos).addScaledVector(f, o.at[0]).addScaledVector(s, o.at[2]).add(V(0, o.at[1], 0)); u.a.value.set(o.a * D, o.b * D, 0); u.R.value = o.R; u.w.value = o.w; u.seed.value = rnd(60); u.t.value = 0; m.t = 0; m.len = len; m.visible = true;
    const M = p.magic, n = o.thin ? 3 : 7; for (let i = 0; i < n; i++) { const g = o.a * D + (o.b - o.a) * D * rnd(.45, 1), d = u.X.value.clone().multiplyScalar(Math.cos(g)).addScaledVector(f, Math.sin(g)), q = u.X.value.clone().multiplyScalar(-Math.sin(g)).addScaledVector(f, Math.cos(g)).multiplyScalar(Math.sign(o.b - o.a) * rnd(25, 60)); M.petals.add(u.c.value.clone().addScaledVector(d, o.R * .95), q, { life: .9, drag: 4, size: .6 }); }
  }
  hide(on) { this.p.ch.root.visible = !on; this.gone = on; }
  fence() { const q = this.p.pos, r = Math.hypot(q.x, q.z), R = STAGE_R - 6; if (r > R) { q.x *= R / r; q.z *= R / r; } }
  // out of sight here, there the next moment
  blink(to, yaw) { const p = this.p, a = p.pos.clone().setY(12), b = to.clone().setY(12); if (a.distanceTo(b) > 6) { p.magic.line(a, b, .012, .16); p.magic.line(a.clone().setY(19), b.clone().setY(17), .005, .13); } p.pos.copy(to); if (yaw !== undefined) p.yaw = p.yawTo = yaw; this.fence(); p.lag = 6; this.lagT = .22; }
  call(i) {
    const p = this.p, n = FAST[i], m = SWIFT[n], from = p.act && p.act.name; this.hide(false); p.combo = (i + 1) % 5; p.comboT = 1.5; p.battle = 6; p.queue = null; p.speed = 0; p.aim(m.range); p.yaw = p.yawTo; const t = p.target, d = t ? t.pos.distanceTo(p.pos) : 0; let k = 1;
    if (n === 'Flit') k = t ? cl((d - NEAR) / 24, .02, 5) : 1.4; else if (n !== 'Pierce' && t && Math.abs(d - NEAR) > 6) { this.ghost(V(), .2); const f = V(Math.sin(p.yaw), 0, Math.cos(p.yaw)); this.blink(t.pos.clone().setY(0).addScaledVector(f, -NEAR)); }
    if (from === 'Pierce') this.reap(); p.start(n, { fade: .001, move: m, k, prey: t }); if (n === 'Flit') sfx.draw(); else sfx.swing(0);
  }
  // five places round him, as a blossom has petals; her outline waits in each until the sword is home
  skill() {
    const p = this.p; this.hide(false); this.clearHeld(); p.aim(SWIFT.Star.range); p.yaw = p.yawTo; p.battle = 6; p.queue = null; p.speed = 0; p.combo = 0; p.comboT = 0; p.cool = 6; const t = p.target, f = V(Math.sin(p.yaw), 0, Math.cos(p.yaw)), c = t ? t.pos.clone().setY(0) : p.pos.clone().addScaledVector(f, 30); p.start('Star', { fade: .001, move: SWIFT.Star, k: 0, prey: t, c, way: [p.pos.clone()], L: [] }); sfx.draw();
  }
  clearHeld() { for (const m of this.ghosts) if (m.held) { m.held = false; m.life = 0; m.visible = false; } this.night = false; }
  star(a) {
    const p = this.p, M = p.magic, c = a.c, home = Math.atan2(p.eye.x - c.x, p.eye.z - c.z) - .50, spot = i => home + (i - 5) * 144 * D, R = 27;
    this.once(a, .02, 'set', () => { a.L = p.game.dummies.filter(d => !d.dead && d.pos.clone().sub(c).setY(0).length() < 36); this.night = true; M.petals.burst(p.pos.clone().setY(13), 14, 34, { size: .7 }); }); for (const d of a.L) if (!d.dead && a.t < .90) d.still = Math.max(d.still || 0, .05);
    [.066, .136, .206, .276, .346].forEach((t, i) => this.once(a, t, 'st' + i, () => {
      this.ghost(V(), .32, i % 2 ? .35 : 1, 0, true); const g = spot(i + 1), to = c.clone().add(V(Math.sin(g), 0, Math.cos(g)).multiplyScalar(R)), from = p.pos.clone(), w = to.clone().sub(from).normalize(); this.blink(to, i < 4 ? Math.atan2(c.x - to.x, c.z - to.z) : g); a.way.push(p.pos.clone());
      M.line(from.setY(12 + i), p.pos.clone().setY(16 - i), .030, .30); this.arc({ T: [24, -40, 58, -14, 36][i], a: i % 2 ? -30 : 210, b: i % 2 ? 210 : -30, R: 29, w: .42, at: [i < 4 ? 4 : -4, 14, 0] }, .24); sfx.edge(i % 3); p.fx.dust(p.pos, 3);
      let hit = 0; for (const d of a.L) if (!d.dead) { hit++; for (let j = 0; j < 2; j++) M.cut(d.pos.clone().setY(d.pos.y + 14 + rnd(-3, 3)), w.clone().add(V(0, rnd(-.9, .9), 0)).normalize(), 46, .018, .22); this.hurt(a, d, 190, w, .02); d.vel.set(0, 0, 0); M.mark(d); } if (hit) sfx.hit(0, false); p.game.impact({ dir: w, kick: .4, shake: .2, zoom: .3, brisk: true });
    }));
    this.once(a, .90, 'home', () => {
      this.night = false; sfx.clack(); let n = 0, ko = false; for (const m of this.ghosts) if (m.held) { m.held = false; M.petals.burst(m.at.clone().setY(13), 14, 46, { size: .8 }); } for (let i = 1; i < a.way.length; i++) M.line(a.way[i - 1].clone().setY(12 + i), a.way[i].clone().setY(16 - i), .044, .34);
      for (const d of a.L) if (!d.dead) { d.still = 0; M.mark(d, 5); n++; ko = p.bloom(d, 1.35) || ko; } M.ring(c, 40); p.game.impact({ dir: V(0, 1, 0), kick: .8, shake: .7, zoom: 1.6, stop: .05, ko, brisk: true }); if (n) p.energy = Math.min(1, p.energy + .10 + .05 * n);
    });
  }
  once(a, t, k, f) { if (a.t >= t && !a.done[k]) { a.done[k] = 1; f(); } }
  act(dt) {      // where she is and whether she is seen
    const p = this.p, a = p.act; if ((this.lagT = (this.lagT || 0) - dt) < 0) p.lag = 0; if (this.night && !(a && a.name === 'Star')) this.clearHeld(); if (this.gone && !(a && a.move && a.move.swift)) this.hide(false); if (!a || !a.move || !a.move.swift) return; if (a.name === 'Star') return this.star(a); const M = p.magic, f = V(Math.sin(p.yaw), 0, Math.cos(p.yaw)), foe = a.prey && !a.prey.dead ? a.prey : null;
    if (a.name === 'Flit') { this.once(a, .05, 'go', () => { const L = p.own('Flit') * a.k, z = p.along(a, a.t); p.lag = 7; this.lagT = .25; this.ghost(f.clone().multiplyScalar(-z), .26); if (L > 26) { this.ghost(f.clone().multiplyScalar(L * .36 - z), .26, .5, .12); this.ghost(f.clone().multiplyScalar(L * .70 - z), .24, 0, .22); } const b = p.pos.clone().addScaledVector(f, -z); M.line(b.clone().setY(11), b.clone().addScaledVector(f, L).setY(11), .010, .16); p.fx.dust(b, 6); }); }
    if (a.name === 'Ghost') {
      this.once(a, .034, 'go', () => { this.ghost(V(), .30); this.hide(true); M.petals.burst(p.pos.clone().setY(13), 16, 34, { size: .7 }); });
      this.once(a, .075, 'mid', () => { if (foe) { const e = p.eye, g0 = Math.atan2(f.x, f.z), c = Math.atan2(foe.pos.x - e.x, foe.pos.z - e.z), side = x => Math.abs(Math.sin(g0 + x - c)), g = g0 + (side(.85) > side(-.85) ? .85 : -.85);      /* behind him, on the side where the lens can see her */ this.blink(foe.pos.clone().setY(0).add(V(Math.sin(g), 0, Math.cos(g)).multiplyScalar(NEAR)), g + Math.PI); } else this.blink(p.pos.clone().addScaledVector(f, 34), p.yaw + Math.PI); }); this.once(a, .10, 'in', () => { this.hide(false); p.fx.dust(p.pos, 5); });
    }
    if (a.name === 'Storm' && foe) [[.098, 1.35], [.183, -1.75], [.268, 1.15], [.343, -1.45]].forEach(([t, g], i) => this.once(a, t, 'hop' + i, () => { this.ghost(V(), .17, i % 2); const e = p.eye, h = Math.atan2(foe.pos.x - e.x, foe.pos.z - e.z) + g * (a.flip ||= Math.sin(p.yaw - Math.atan2(foe.pos.x - e.x, foe.pos.z - e.z)) > 0 ? -1 : 1);      /* now on this side of him, now on that */ this.blink(foe.pos.clone().setY(0).add(V(Math.sin(h), 0, Math.cos(h)).multiplyScalar(-NEAR)), h); }));
    if (a.name === 'Moon') this.once(a, .034, 'go', () => { this.ghost(V(), .22, 0); p.fx.dust(p.pos, 8); });
    if (a.name === 'Pierce') {
      this.once(a, .034, 'go', () => { this.ghost(V(), .30); this.hide(true); M.petals.burst(p.pos.clone().setY(26), 14, 30, { size: .7 }); a.p0 = p.pos.clone(); a.mid = foe ? foe.pos.clone().setY(foe.pos.y + 13) : p.pos.clone().addScaledVector(f, 26).setY(15); });
      [[.2, .5], [2.3, -.35], [-1.0, .15], [1.3, .75], [3.0, -.6]].forEach(([g, y], i) => this.once(a, .05 + i * .028, 'ln' + i, () => { const d = V(Math.sin(p.yaw + g), y, Math.cos(p.yaw + g)).normalize(); M.cut(a.mid.clone().add(V(rnd(-2, 2), rnd(-2, 2), rnd(-2, 2))), d, 92, .017, .30); if (foe) { foe.flash = .7; foe.jolt = 1; if (a.t < .2) foe.vel.y = Math.max(foe.vel.y, 9); } sfx.edge(i % 3); this.hurt(a, foe, 130, d, .03); }));
      this.once(a, .185, 'in', () => { const to = a.mid.clone().setY(0).addScaledVector(f, foe ? 6 : 0); this.blink(to); this.lagT = .5; p.lag = 5; this.hide(false); p.fx.dust(p.pos, 9); });
      if (a.t > .2 && a.t < .5 && Math.random() < dt * 60) p.fx.dust(p.pos, 1);
      this.once(a, 1.06, 'reap', () => this.reap());
    }
  }
  hurt(a, d, dmg, dir, power, o = {}) { if (!d || d.dead) return false; const c = Math.random() < .22; return this.p.blow(d, power, dmg * rnd(.88, 1.14) * (c ? 1.5 : 1), { crit: c, ...o }); }
  strike(a, i) {
    const p = this.p, n = a.name, M = p.magic, f = V(Math.sin(p.yaw), 0, Math.cos(p.yaw)), s = V(-f.z, 0, f.x), c = (CUTS[n] || [])[i], up = V(0, 1, 0); let hit = 0, ko = false; if (c) { this.arc(c, c.thin ? .17 : .22); sfx.edge(i % 3); }
    const T = c ? c.T * D : 0, w = s.clone().multiplyScalar(Math.cos(T) * (c && c.b < c.a ? 1 : -1)).add(V(0, Math.sin(T) * (c && c.b < c.a ? 1 : -1), 0)).normalize(), end = n === 'Storm' && i === 7;
    for (const d of p.game.dummies) {
      if (d.dead) continue; const q = d.pos.clone().sub(p.pos).setY(0), L = q.length(), at = d.pos.clone().setY(d.pos.y + 14); if (n === 'Pierce' ? q.dot(f) > 12 || L > 62 || Math.abs(q.dot(s)) > 18 : L > (n === 'Moon' ? 36 : 32) || n !== 'Moon' && q.dot(f) < L * .1 && L > 9) continue; hit++;
      const big = n === 'Pierce', lift = n === 'Ghost' && !i ? 34 : end ? 74 : n === 'Moon' ? 20 : 0; if (n === 'Moon' || n === 'Storm' && !end && d.pos.y > .5) d.vel.y = 0;
      ko = this.hurt(a, d, big ? 1100 : n === 'Storm' ? end ? 260 : 85 : n === 'Moon' ? 170 : 240, w, big ? .5 : end ? .10 : .07, { lift, push: big ? f.clone().multiplyScalar(1.4) : null, big, crit: big || undefined, spin: n === 'Moon' ? 14 : 0 }) || ko; if (n !== 'Storm' || !i || end) M.mark(d, big ? 5 : 1);
      if (big) { d.vel.y = -60; (a.reap ||= []).push(d); M.cut(at, f, 150, .046, .34); M.cut(at, up, 60, .012, .26); M.spark(at, f, 2); M.petals.burst(at, 40, 60, { up: .5 }); p.fx.crack(d.pos, [1, .16, .22]); } else { M.cut(at, w, n === 'Storm' ? 34 : 54, n === 'Storm' ? .013 : .024, .14); if (n !== 'Storm' || end) M.spark(at, w, end ? 1.5 : 1); M.petals.burst(at, n === 'Storm' ? 4 : 10, 38, { size: .7 }); d.flash = 1; }
    }
    if (end) { const a0 = p.pos.clone().setY(14); for (const [r, y, W] of [[0, 0, .034], [2.5, 3, .010], [-2.5, -3, .010]]) M.line(a0.clone().addScaledVector(s, r).setY(14 + y), a0.clone().addScaledVector(f, 62).addScaledVector(s, r * .4).setY(16 + y * .4), W, .20); M.ring(p.pos.clone().addScaledVector(f, NEAR), 20, 14); sfx.swing(2); }
    if (n === 'Pierce') { this.flash = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : .075; sfx.smash(); M.ring(p.pos.clone().addScaledVector(f, -12), 34); if (!hit) M.line(a.mid.clone().addScaledVector(f, -60), a.mid.clone().addScaledVector(f, 60), .04, .3); } if (n === 'Moon' && hit) M.ring(p.pos, 26, 26); if (hit && (n !== 'Storm' || i % 2 === 0)) sfx.hit(0, false);
    p.game.impact({ dir: n === 'Pierce' ? f : w, kick: n === 'Pierce' ? 1.3 : end ? .8 : n === 'Storm' ? .16 : .42, shake: n === 'Pierce' ? 1.2 : end ? .5 : .16, zoom: n === 'Pierce' ? 2 : end ? 1.1 : n === 'Storm' ? .1 : .45, stop: hit ? n === 'Pierce' ? .12 : end ? .06 : n === 'Storm' ? 0 : n === 'Moon' ? .012 : .024 : 0, ko, brisk: true }); if (hit) p.energy = Math.min(1, p.energy + .012 + .01 * hit); if (n === 'Pierce') { this.wait = a.reap; }
  }
  // the guard meets the sheath, or she is already on her way: either way they bloom
  reap() { const L = this.wait; this.wait = null; if (!L) return; for (const d of L) if (!d.dead) this.p.bloom(d); this.p.energy = Math.min(1, this.p.energy + .08); }
  update(dt) {
    const p = this.p; if (this.wait && !(p.act && p.act.name === 'Pierce')) this.reap();
    for (const m of this.arcs) if (m.visible) { m.t += dt; const u = m.t / m.len; m.material.uniforms.t.value = u; if (u >= 1) m.visible = false; } for (const m of this.ghosts) if (m.life > 0 && !m.held) { m.life -= dt; m.material.uniforms.t.value = 1 - Math.max(0, m.life) / m.len; if (m.life <= 0) m.visible = false; }
    if (this.flash > 0) { this.flash -= dt; p.magic.dusk = 1; p.magic.night.position.copy(p.pos).setY(12); }
  }
  clear() { this.hide(false); this.wait = null; for (const m of [...this.arcs, ...this.ghosts]) { m.visible = false; m.life = 0; m.held = false; } this.night = false; }
}
