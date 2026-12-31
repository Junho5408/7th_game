// The daughter of the Tang clan: she is never where she was. Knives come from every side, each one a dose; at the snap of her fingers all of it bursts.
import * as THREE from 'three';
import { Sway } from '../sway.js'; import { shared } from '../toon.js'; import { STAGE_R } from '../stage.js'; import { sfx } from '../sound.js'; import { Shades } from '../shades.js'; import { Magic, BURST, V, cl, sm, rnd } from './magic.js'; import { warm } from './air.js';
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), SPEED = { Walk: 17.2, Run: 86, Sprint: 110 }, STRIDE = { Walk: 17.2 * 1.12, Run: 86 * .64, Sprint: 110 * .50 }, LOOPS = ['Idle', 'BattleIdle', 'Walk', 'Run', 'Sprint'], SHORT = ['Land', 'Stop'], SOLE = 31, GRAV = 178, HALT = 9, D = Math.PI / 180, DOSE = 6.5;
// next: from when the next one may cut in. back: how far the lens steps away. hurt: one throw
const MOVE = { Swallow: { next: .30, hurt: 160 }, Veil: { next: .33, hurt: 170, back: .06 }, Swarm: { next: .53, hurt: 90, back: .14 }, Tumble: { next: .50, hurt: 130, back: .16 }, Snap: { next: 1.04, hurt: 95, back: .12 }, Net: { next: 1.10, hurt: 130, back: .16 } }, CHAIN = ['Swallow', 'Veil', 'Swarm', 'Tumble', 'Snap'], RANGE = 175;
// where she stands for each throw: degrees round the foe from the side of the lens, and how far off. The first number: when she steps there
const HOPS = { Swallow: [[.15, 84, 50]], Veil: [[0, -80, 46]], Swarm: [[.055, 112, 50], [.105, -30, 47], [.155, 150, 54], [.205, -104, 50], [.255, 40, 46], [.305, -148, 54], [.35, 48, 50]], Tumble: [[0, 126, 38]], Snap: [[0, -44, 54]] };
const BODY = ['Face', 'Skull', 'Bun', 'BackM', 'BackN', 'Comb', 'Plait', 'BodF', 'BodB', 'Sash', 'Apron', 'SleeveL', 'SleeveR', 'SkirtF', 'SkirtB', 'Boot', 'Leg', 'Glove', 'Hand'];
export class DangPlayer {
  constructor(ch, scene, fx, game) {
    Object.assign(this, { ch, fx, game, scene, pos: V(), eye: V(0, 20, 60), yaw: 0, yawTo: 0, y: 0, vy: 0, speed: 0, phase: 0, energy: 1, cool: 0, stamina: 1, tired: false, act: null, combo: 0, comboT: 0, battle: 0, queue: null, t: 0, blinkT: 2, blink: 0, follow: false, lagT: 0 }); scene.add(ch.root);
    this.mix = new THREE.AnimationMixer(ch.scene); this.A = {}; for (const [n, c] of Object.entries(ch.clips)) { const a = this.A[n] = this.mix.clipAction(c.clip); a.play(); a.setEffectiveWeight(0); } this.w = Object.fromEntries(Object.keys(this.A).map(n => [n, 0])); this.w.Idle = 1;
    this.sway = new Sway(ch, ch.extras.floor); this.sway.reset(); this.magic = new Magic(scene); this.shadeG = new THREE.Group(); scene.add(this.shadeG); this.shades = new Shades(ch, this.shadeG, BODY, 8, [[.035, .02, .09], [.17, .04, .42], [.10, .62, .44], [.72, .42, 1], [.95, .88, 1]], .55, true);
    this.aura = { draw: r => { if (!this.warm) this.warm = warm(r); if (this.magic.lively && this.fx.cam) this.magic.lens.draw(r, this.magic.g, this.fx.cam, .5); } }; this.wait = new Set(); shared.uFarLine.value.set(.036, .040, .046); this.pets(); this.pose(0);
  }
  // two of them never leave her
  pets() { for (let i = 0; i < 2; i++) { const b = this.magic.flies.add(this.pos.clone().setY(20), V(), { size: 1.15 }); Object.assign(b, { pet: this, life: 1e9, R: 7 + 2.5 * i, h: 19 + 5 * i, f: i * 2.6, turn: i ? -.75 : .95 }); } }
  get busy() { return !!this.act; } get air() { return this.y > 0 || this.vy > 0; } get front() { return V(Math.sin(this.yaw), 0, Math.cos(this.yaw)); }
  start(name, o = {}) { this.act = { name, t: o.from || 0, rate: 1, fade: .10, done: {}, dur: this.ch.clips[name].duration, ...o }; }
  along(a, t) { const G = this.ch.clips[a.name].marks.go, x = cl(t * 60, 0, G.length - 1), i = Math.min(G.length - 2, Math.floor(x)); return G[i][1] + (G[i + 1][1] - G[i][1]) * (x - i); }
  free() { const a = this.act; return !a || SHORT.includes(a.name); }
  attack() { if (this.air) return; if (!this.free()) { this.queue = 'attack'; this.queueT = .6; return; } this.call(this.comboT > 0 ? this.combo : 0); }
  begin(n) { this.battle = 6; this.queue = null; this.speed = 0; this.aim(RANGE); this.yaw = this.yawTo; this.start(n, { fade: .001, move: MOVE[n], prey: this.target }); this.act.L = this.foes(); }
  call(i) {
    const n = CHAIN[i]; if (this.act && this.act.name === 'Snap') this.reap(); this.combo = (i + 1) % 5; this.comboT = 1.5; this.begin(n); const t = this.target; sfx.swing(0);
    if (i === 0 && t) { const d = t.pos.distanceTo(this.pos); if (d > 78 || d < 32) { const g = Math.atan2(this.pos.x - t.pos.x, this.pos.z - t.pos.z); this.hop(t.pos.clone().setY(0).add(V(Math.sin(g), 0, Math.cos(g)).multiplyScalar(d > 78 ? 56 : 44))); } }
  }
  skill() {
    if (this.cool > 0 || this.air) return; if (!this.free() && !(this.act.move && this.act.t > this.act.move.next)) { this.queue = 'skill'; this.queueT = .6; return; }
    if (this.act && this.act.name === 'Snap') this.reap(); this.begin('Net'); this.combo = 0; this.comboT = 0; this.cool = 6; const a = this.act; a.c = a.prey ? a.prey.pos.clone().setY(0) : this.pos.clone().addScaledVector(this.front, 44); a.home = Math.atan2(this.eye.x - a.c.x, this.eye.z - a.c.z) + 24 * D; a.th = []; sfx.gather();
  }
  jump() { if (this.air || !this.free() && !(this.act.move && this.act.t > this.act.move.next)) return; this.start('Jump', { from: .10, fade: .06, rate: 1.1 }); this.vy = 66; this.y = .01; sfx.jump(); }
  ult() { if (this.energy < 1 || this.air || !this.game.film) return; this.energy = 0; this.act = null; this.queue = null; this.clear(); this.game.film(); }
  clear() { this.reap(); this.shades.drop(); this.unhold(); this.net = false; this.focus = null; }
  unhold() { for (const d of this.game.dummies) if (d.held) { d.held = d.solid = false; } }
  ultEnd() {      // back on the stage: every foe carries the rain, and it opens on all of them at once
    this.battle = 6; this.cool = 0; this.act = null; this.magic.clear(); if (!this.magic.flies.L.length) this.pets(); this.start('Snap', { from: 1.02, fade: .001 }); this.pose(0); this.sway.reset(); let n = 0; const M = this.magic;
    for (const d of this.game.dummies) if (!d.dead && d.pos.distanceTo(this.pos) < 230) { n++; M.dose(d, 8); M.bloom(d, 1.5); M.later.push({ t: BURST, f: () => this.blow(d, 2.4, 7600 + rnd(2600), { crit: true, big: true, lift: 78 }) }); } M.flies.burst(this.pos.clone().setY(16), 60, 80, { size: 1.5, life: 2.6, r: 10 }); this.after = 1.4; sfx.blossom(5); this.game.impact({ dir: V(0, 1, 0), kick: 1, shake: 1.2, zoom: 2, stop: 0 }); return n;
  }
  nearest(range) { let b = null, bd = range; for (const d of this.game.dummies) { if (d.dead) continue; const q = d.pos.distanceTo(this.pos); if (q < bd) { bd = q; b = d; } } return b; }
  aim(range) { const o = this.target, t = o && !o.dead && this.comboT > 0 && o.pos.distanceTo(this.pos) < 110 ? o : this.nearest(range);      // she stays with the one she has begun on
    this.target = t; if (t) this.yawTo = Math.atan2(t.pos.x - this.pos.x, t.pos.z - this.pos.z); else if (this.input && this.input.len > .1) this.yawTo = this.input.yaw; else this.yawTo = this.yaw; }
  // the one she aims at and those who stand by
  foes() { const t = this.target; return t ? [t, ...this.game.dummies.filter(d => d !== t && !d.dead && d.pos.distanceTo(t.pos) < 34)] : []; }
  blow(d, power, dmg, { crit = false, big = false, lift = 0, from = this.pos } = {}) { const dir = d.pos.clone().sub(from).setY(0); if (dir.lengthSq() < 1) dir.copy(this.front); dir.normalize(); const at = d.pos.clone().setY(d.pos.y + 21), ko = d.hit(dir, power, dmg, { lift }) && d.hp <= 0; this.game.damage(at, Math.round(dmg), crit, big); if (ko) this.game.ko(); return ko; }
  fence(q) { const r = Math.hypot(q.x, q.z), R = STAGE_R - 6; if (r > R) { q.x *= R / r; q.z *= R / r; } return q; }
  // out of sight here, there the next moment; what is left of her fades
  hop(to, shade = {}) { const a = this.pos.clone(), M = this.magic; this.shades.add(this, { life: .30, red: Math.random() < .5 ? 1 : .35, ...shade }); this.pos.copy(this.fence(to)); M.gone(a, this.pos); const t = this.act.prey || null, c = this.act.c || t && t.pos; if (c) this.yaw = this.yawTo = Math.atan2(c.x - this.pos.x, c.z - this.pos.z); this.lagT = .3; }
  spot(c, g, R) { const h = Math.atan2(this.eye.x - c.x, this.eye.z - c.z) + g * D; return V(c.x + Math.sin(h) * R, 0, c.z + Math.cos(h) * R); }
  hand(S, o = V()) { return this.bone('hand_' + S, ...this.ch.extras.fan[S], o); }
  // three knives leave a hand; the first to arrive carries the blow
  toss(a, S, o = {}) {
    const M = this.magic, from = o.from || this.hand(S), f = this.front, L = a.L.filter(d => !d.dead), foes = L.length ? L : [null], first = o.first ?? true; for (const [n, d] of foes.entries()) for (let k = 0; k < (n ? 1 : 3); k++) {
      const K = { off: V(rnd(-2.6, 2.6), rnd(9, 20), rnd(-2.6, 2.6)), wide: .46 }; if (d) K.foe = d; else { K.to = from.clone().addScaledVector(f, 120).add(V((k - 1) * 14 * f.z, 0, -(k - 1) * 14 * f.x)).setY(.6); K.stay = 1; } K.sp = 470 + 25 * k; if (k === (n ? 0 : 1)) K.f = q => { if (d) this.land(a, d, q, o); }; const q = M.knives.fly(from, K); if (o.thread && k === 0) a.th.push(M.streaks.add(from, from, .13, .16, { kind: 1, live: 1, q })); }
    // the way of the arm through the air
    if (!o.from) { const Q = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2 + rnd(-.7, .7), this.yaw - Math.PI / 2, rnd(-.6, .6), 'YXZ')); M.arc(this.pos.clone().addScaledVector(f, 2).setY(this.y + 15), 17, Q); }
  }
  land(a, d, k, o) {
    if (d.dead) return; const M = this.magic, crit = Math.random() < .22, n = a.name, lift = n === 'Veil' ? 26 : n === 'Swarm' ? d.pos.y > .5 ? 22 : 12 : 0; M.spark(k.p, k.v, crit ? 1.5 : 1); if (o.quiet) { M.dose(d); d.flash = .8; return; }
    const ko = this.blow(d, n === 'Swarm' || n === 'Net' ? .16 : .32, a.move.hurt * rnd(.9, 1.12) * (crit ? 1.5 : 1), { crit, lift, from: k.from }); if (!d.dead) { M.dose(d); d.sick = DOSE; this.wait.add(d); if (n === 'Net') { d.vel.set(0, 0, 0); d.still = Math.max(d.still || 0, .05); } } sfx.dart(); this.energy = Math.min(1, this.energy + .012); this.game.impact({ dir: k.v.clone().setY(0), kick: .16, shake: .10, zoom: .1, stop: n === 'Swarm' || n === 'Net' ? 0 : .018, ko, brisk: true });
  }
  strike(a, i, S) {
    sfx.flick(i % 3); for (const s of S === 'B' ? 'RL' : S) this.toss(a, s, { thread: a.name === 'Net' });
    if (a.name === 'Snap') {      // and from four other places as well, where nobody was a moment ago
      const c = a.prey ? a.prey.pos : this.pos.clone().addScaledVector(this.front, 46); for (const [j, g] of [58, 122, 178, -112].entries()) { const to = this.spot(c, g, 52), turn = Math.atan2(c.x - to.x, c.z - to.z) - this.yaw; this.shades.add(this, { to, turn, life: .42, red: j % 2 ? 1 : .4 }); this.magic.flies.burst(to.clone().setY(14), 3, 24, { size: 1.1, life: .8 }); for (const s of [-1, 1]) this.toss(a, 'R', { from: to.clone().add(V(s * 3, 17, 0)), quiet: j > 1 }); }
      this.game.impact({ dir: this.front, kick: .7, shake: .4, zoom: 1, brisk: true });
    }
  }
  // the fingers snap, or she is already on her way: either way it bursts
  reap(big = 1) { const L = [...this.wait].filter(d => !d.dead && (d.venom || []).length); this.wait.clear(); for (const d of L) this.burst(d, big); if (L.length) { sfx.venom(); this.energy = Math.min(1, this.energy + .06 + .03 * L.length); } return L.length; }
  burst(d, k = 1) { const n = this.magic.bloom(d, Math.min(1.15, k)); if (!n) return; d.sick = 0; d.still = 0; this.magic.later.push({ t: BURST, f: () => { const ko = !d.dead && this.blow(d, 1.1 + .1 * n, 400 * n * k * rnd(.95, 1.1), { crit: true, big: true, lift: 34 + 5 * n }); this.game.impact({ dir: V(0, 1, 0), kick: .9, shake: 1, zoom: 1.7, stop: .06, ko, brisk: true }); } }); }
  once(a, t, k, f) { if (a.t >= t && !a.done[k]) { a.done[k] = 1; f(); } }
  fight(a, K) {
    const foe = a.prey && !a.prey.dead ? a.prey : null; if (a.name === 'Net') this.web(a, K); else if (foe) for (const [i, [t, g, R]] of (HOPS[a.name] || []).entries()) this.once(a, t, 'hop' + i, () => this.hop(this.spot(foe.pos, g, R)));
    for (const [i, h] of K.hits.entries()) this.once(a, h, 'h' + i, () => this.strike(a, i, K.hands[i])); if (a.name === 'Snap') this.once(a, K.click, 'click', () => { sfx.snap(); this.reap(); });
    if (a.name === 'Tumble') { this.once(a, .04, 'up', () => this.fx.dust(this.pos, 6)); this.once(a, .52, 'down', () => { this.fx.dust(this.pos, 8); sfx.land(); }); }
  }
  // five places round him; a thread runs from every one of them to every knife. She pulls, and they all close
  web(a, K) {
    const M = this.magic, c = a.c, R = 50; this.once(a, .02, 'set', () => { this.net = true; M.night.update(0, true, c); for (let i = 0; i < 9; i++) { const g = rnd(6.28), r = rnd(12, 62); M.wisp.add(V(c.x + Math.sin(g) * r, 4, c.z + Math.cos(g) * r), 7, { to: 12, life: rnd(1, 1.5), a: .4, core: .25, flat: .34, rot: 0, spin: 0, v: V(Math.cos(g) * 9, 0, -Math.sin(g) * 9), drag: .6, wait: rnd(0, .2) }); } M.flies.burst(this.pos.clone().setY(13), 8, 36, { size: 1.2 }); }); for (const d of a.L) if (!d.dead && a.t < K.click) d.still = Math.max(d.still || 0, .05);
    [.005, .125, .195, .265, .335].forEach((t, i) => this.once(a, t, 'st' + i, () => { const g = a.home + (i + 1) * 144 * D, to = V(c.x + Math.sin(g) * R, 0, c.z + Math.cos(g) * R); this.hop(to, i ? { held: true, life: .34, red: i % 2 ? .4 : 1 } : {}); })); this.once(a, .42, 'st5', () => this.hop(V(c.x + Math.sin(a.home) * R, 0, c.z + Math.cos(a.home) * R), { held: true, life: .34, red: 1 }));
    const pull = a.t > K.click - .12; for (const s of a.th) if (s.live) { s.b.copy(s.q.p); if (a.t < K.click) { s.w = pull ? .30 : .19; } } if (a.t > .46 && a.t < K.click) { const hs = [this.hand('L'), this.hand('R')]; a.own ||= hs.flatMap(h => [-1, 0, 1].map(k => M.streaks.add(h, h, .13, .16, { kind: 1, live: 1, tint: k ? 0 : 1, k }))); a.own.forEach((s, i) => { s.a.copy(hs[i < 3 ? 0 : 1]); s.b.set(c.x + s.k * 2.4, 12 + 3 * s.k + (i % 2) * 3, c.z + (i % 3 - 1) * 2); if (a.L[0]) s.b.y += a.L[0].pos.y; s.b.lerpVectors(s.a, s.b, 1 - (1 - cl((a.t - .46 - i * .012) / .11)) ** 2.4); }); }
    M.night.f.material.uniforms.pull.value = sm(K.click - .10, K.click, a.t);
    this.once(a, K.click, 'pull', () => {
      sfx.steel(); sfx.snap(); for (const s of [...a.th, ...(a.own || [])]) { s.live = 0; s.w = .5; s.kind = 2; } for (const m of this.shades.L) if (m.held) { m.held = false; M.flies.burst(m.at.clone().setY(14), 9, 60, { size: 1.4, life: 1.5, r: 6 }); } this.net = false; for (const d of a.L) if (!d.dead) { d.still = 0; M.dose(d, 8); this.wait.add(d); } this.reap(1.3); M.ring(c, 46, { n: 12 }); this.game.impact({ dir: V(0, 1, 0), kick: .4, shake: .3, zoom: .8, brisk: true });
    });
  }
  update(dt, input) {
    this.input = input; this.t += dt; const a = this.act; this.cool = Math.max(0, this.cool - dt); this.battle = Math.max(0, this.battle - dt); this.comboT = Math.max(0, this.comboT - dt); this.energy = Math.min(1, this.energy + dt * .02); if (this.queue && (this.queueT -= dt) < 0) this.queue = null;
    let want = 0; const moving = input.len > .12;
    if (a) {
      const t0 = a.t; a.t += dt * a.rate; const K = this.ch.clips[a.name].marks || {}, m = a.move; if (m) this.fight(a, K); if (K.go) this.pos.addScaledVector(this.front, this.along(a, a.t) - this.along(a, t0));
      if (m && this.act === a && a.t > m.next) { if (this.queue === 'attack') this.call(this.combo); else if (this.queue === 'skill' && this.cool <= 0) { this.queue = null; this.skill(); } else if (moving && a.t > m.next + .06) this.act = null; } else if (a.name === 'Snap' && !m && a.t > 1.25 && (moving || this.queue)) { const q = this.queue; this.act = null; this.queue = null; if (q === 'attack') this.attack(); }
      if (a.name === 'Land' && (moving || a.t > .5)) this.act = null; if (a.name === 'Stop' && a.t > .28 && moving) this.act = null; if (a.name !== 'Jump' && this.act === a && a.t >= a.dur) this.act = null;
    }
    if (this.net && !(this.act && this.act.name === 'Net')) { this.net = false; this.shades.drop(false); for (const s of this.magic.streaks.L) if (s.kind === 1) s.live = 0; } if (this.wait.size && !(this.act && this.act.move) && this.comboT <= .75) this.reap();      // she has walked off: it bursts all the same
    const free = !this.act || ['Jump', 'Land'].includes(this.act.name); if (free && moving) { const sp = input.sprint && !this.tired; want = input.walk ? SPEED.Walk : sp ? SPEED.Sprint : Math.max(SPEED.Walk, SPEED.Run * Math.min(1, input.len * 1.05)); this.yawTo = input.yaw; } if (want >= SPEED.Sprint) { this.stamina -= dt * .13; if (this.stamina <= 0) { this.stamina = 0; this.tired = true; } this.ran = (this.ran || 0) + dt; this.lapse = 0; } else { this.stamina = Math.min(1, this.stamina + dt * .22); if ((this.lapse = (this.lapse || 0) + dt) > .22) this.ran = 0; }
    if (!moving && !this.act && this.ran > .35 && this.speed > 44) { this.start('Stop', { from: dt, fade: .06, v: this.speed }); this.ran = 0; this.fx.dust(this.pos, 7); sfx.land(); } if (this.tired && this.stamina > .3) this.tired = false;
    if (this.act && this.act.name === 'Stop' && dt > 0) { const h = this.act, q = h.v / HALT, g = h.gone || 0; h.gone = HALT * (1 - Math.exp(-q * h.t)); this.speed = (h.gone - g) / dt; } else this.speed += (want - this.speed) * (1 - Math.exp(-(want > this.speed ? 8 : 9.5) * dt)); if (this.speed < .05) this.speed = 0; this.yaw += wrap(this.yawTo - this.yaw) * (1 - Math.exp(-(free ? 11 : 30) * dt)); this.pos.addScaledVector(this.front, this.speed * dt); this.fence(this.pos);
    for (const d of this.game.dummies) { if (d.dead) continue; const x = this.pos.x - d.pos.x, z = this.pos.z - d.pos.z, q = Math.hypot(x, z); if (q < 9 && q > .01 && this.y < 8) { this.pos.x = d.pos.x + x / q * 9; this.pos.z = d.pos.z + z / q * 9; } }
    if (this.air) { this.vy -= GRAV * dt; this.y += this.vy * dt; if (this.y <= 0) { this.y = this.vy = 0; this.start('Land', { fade: .06 }); sfx.land(); this.fx.dust(this.pos, 5); } }
    this.pose(dt); this.effects(dt);
  }
  weights(dt) {
    const T = Object.fromEntries(Object.keys(this.A).map(n => [n, 0])), s = this.speed; let fade = .13; if (this.act) { const n = this.act.name === 'Jump' && this.act.t >= this.act.dur ? 'Fall' : this.act.name; T[n] = 1; fade = n === 'Fall' ? .16 : this.act.fade; }
    else if (s < SPEED.Walk) { const u = sm(0, 1, s / SPEED.Walk); T[this.battle > 0 ? 'BattleIdle' : 'Idle'] = 1 - u; T.Walk = u; fade = this.battle > 0 ? .10 : .30; } else if (s < SPEED.Run) { const u = (s - SPEED.Walk) / (SPEED.Run - SPEED.Walk); T.Walk = 1 - u; T.Run = u; } else { const u = cl((s - SPEED.Run) / (SPEED.Sprint - SPEED.Run)); T.Run = 1 - u; T.Sprint = u; }
    const k = dt ? 1 - Math.exp(-dt / Math.max(.0008, fade * .55)) : 1; let sum = 0; for (const n in T) { this.w[n] += (T[n] - this.w[n]) * k; if (this.w[n] < .002) this.w[n] = 0; sum += this.w[n]; } return sum || 1;
  }
  pose(dt) {
    const sum = this.weights(dt), s = this.speed, W = this.sway, a = this.act, L = s < SPEED.Walk ? STRIDE.Walk : s < SPEED.Run ? THREE.MathUtils.lerp(STRIDE.Walk, STRIDE.Run, (s - SPEED.Walk) / (SPEED.Run - SPEED.Walk)) : THREE.MathUtils.lerp(STRIDE.Run, STRIDE.Sprint, cl((s - SPEED.Run) / (SPEED.Sprint - SPEED.Run))), p0 = this.phase; this.phase = (this.phase + dt * Math.max(s, s > .5 ? 7 : 0) / L) % 1; if (!a && s > 10 && Math.floor(p0 * 2) !== Math.floor(this.phase * 2)) { sfx.step(s > 30 ? 1 : .5); if (s > 40) this.fx.dust(this.pos, 1); }
    for (const n in this.A) { const c = this.A[n], d = this.ch.clips[n].duration; c.setEffectiveWeight(this.w[n] / sum); if (n === 'Idle' || n === 'BattleIdle' || n === 'Fall') c.time = this.t % d; else if (LOOPS.includes(n)) c.time = this.phase * d; else if (a && a.name === n) c.time = Math.min(d - 1e-3, a.t); } this.mix.update(0);
    const root = this.ch.root; root.position.set(this.pos.x, SOLE + this.y, this.pos.z); root.rotation.y = this.yaw; const to = (k, v, r) => { W[k] += (v - W[k]) * (1 - Math.exp(-r * dt)); }; to('stroll', a ? 0 : sm(.5, .95, this.w.Walk), 7); to('race', a ? 0 : sm(.5, .95, this.w.Run + this.w.Sprint), 8); to('dash', a ? 0 : this.w.Sprint, 8); W.beat = this.phase * 2 * Math.PI; W.stride = Math.cos((this.phase - .06) * 2 * Math.PI);
    this.back = (this.back || 0) + ((a && a.move && a.t < a.move.next + .2 ? a.move.back || 0 : 0) - (this.back || 0)) * (1 - Math.exp(-10 * dt)); to('flow', this.breeze || (!a && s > 3 ? Math.max(cl((s - 16) / (SPEED.Run - 16)), .135 * cl(s / SPEED.Walk)) : 0), 6); if (dt || this.first === undefined) { this.first = 0; W.step(Math.max(dt, 1e-4)); }
    this.blinkT -= dt; if (this.blinkT < 0) { this.blinkT = 2.4 + Math.random() * 3; this.blink = .16; } this.blink = Math.max(0, this.blink - dt); const b = this.blink > 0 ? Math.sin(Math.PI * (1 - this.blink / .16)) : 0, fight = a && a.move && a.t < .8 ? 1 : 0; this.grit = (this.grit || 0) + ((fight ? .7 : this.battle > 0 ? .22 : 0) - (this.grit || 0)) * (1 - Math.exp(-dt * 14)); this.ch.face(this.mood || { blink: b, angry: this.grit }); shared.uClock.value = this.t; shared.uDim.value = this.magic.night.k * .26; shared.uDimRim.value.setRGB(.50, .24, 1); root.updateMatrixWorld(true);
  }
  bone(n, x, y, z, o = V()) { const B = this.ch.rig.bones[n]; return o.set(x - B[0][0], y - B[0][1], z - B[0][2]).applyMatrix4(this.ch.bones[n].matrixWorld); }
  joint(n, o = V()) { return this.ch.bones[n].getWorldPosition(o); }
  effects(dt) {
    const a = this.act, M = this.magic, foe = a && a.move && (a.c ? { pos: a.c } : a.prey); this.shades.update(dt); M.night.update(dt, !!this.net, a && a.c || this.pos);
    // the lens looks at the ground between her and the foe, not after her
    if (foe && a.t < a.move.next + .35) { (this.focus ||= this.pos.clone()).copy(foe.dead || foe.pos.y > 14 ? this.mid || foe.pos : (this.mid ||= V()).copy(foe.pos)).setY(0).lerp(this.pos, .34); this.lag = 5.5; this.focusT = .3; if (a.prey) { a.prey.held = a.prey.solid = true; } } else if ((this.focusT = (this.focusT || 0) - dt) < 0) { this.focus = this.mid = null; this.lag = this.focusT > -.6 ? 4.5 : 0; this.unhold(); }
    for (const d of this.game.dummies) { if (d.dead) { d.venom = (d.venom || []).filter(b => { b.gone = 1; return false; }); d.sick = 0; this.wait.delete(d); continue; } if (!d.sick) continue; const s = d.sick; d.sick = Math.max(0, s - dt); const n = (d.venom || []).length; if (d.sick <= 0) { for (const b of d.venom || []) { b.foe = null; b.life = b.l + .8; b.v.set(rnd(-9, 9), 14, rnd(-9, 9)); b.drag = 1; b.wander = 40; b.up = 10; } d.venom = []; continue; }
      if (Math.floor(s / .5) !== Math.floor(d.sick / .5) && d.hp > 400) { const v = 14 * n; d.hp -= v; d.flash = Math.max(d.flash, .35); d.seen = 4; this.game.damage(d.pos.clone().setY(d.pos.y + 21), v); M.steam(d, n); } }      // the poison works
    if (this.speed > 60 && Math.random() < dt * 3) M.flies.add(this.pos.clone().add(V(rnd(-4, 4), rnd(6, 18), rnd(-4, 4))), V(0, 5, 0), { size: 1, life: .9 });
    this.shot = this.after > 0 ? cam => { const q = this.game.at ? this.game.at() : this.pos, k = 1 - sm(.2, 1, 1 - this.after); cam.position.sub(q).multiplyScalar(1 + .75 * k).add(q); cam.position.y += 9 * k; cam.lookAt(q.setY(q.y + 3 * k)); } : null; if (this.after > 0) this.after -= dt; if (this.fx.cam) M.update(dt, this.fx.cam);
  }
}
