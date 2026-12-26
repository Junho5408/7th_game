// Movement, animation blending and combat of the character.
import * as THREE from 'three';
import { PROPS } from './character.js'; import { shared } from './toon.js'; import { STAGE_R } from './stage.js'; import { sfx } from './sound.js'; import { Carry } from './carry.js';
export const SPEED = { Walk: 16.4, Run: 48.8, Sprint: 75 }; const CARRY = [[0, 0], [16.4, 2.7], [48.8, 34], [75, 52]], SOLE = 25.5, HAND = new THREE.Vector3(0, 18.3, 0), GRIP = new THREE.Vector3(0, 9, 0);
const HITS = ['Sweep', 'Spin', 'Attack', 'Skill'], CHAIN = ['Sweep', 'Spin', 'Attack'];
// rate of the clip, time of the blow, reach of the lunge, when the next swing may take over and where in its clip it starts
const MOVE = { Sweep: { rate: 1.2, fade: .09, hit: .36, gap: 20, next: .52, go: .84, sfx: .22 }, Spin: { rate: 1.12, fade: .10, hit: .42, gap: 20, next: .58, go: .86, sfx: .16 }, Attack: { rate: 1.3, fade: .11, hit: .93, gap: 25, next: 1.25, go: 1.3, sfx: .72 } }, FROM = { Sweep: 0, Spin: .02, Attack: .27 };
// weight of each blow: hit-stop (s), camera kick, shake and zoom, size of the flash, sound; the later in the chain the heavier
const BLOW = { Sweep: { stop: .065, kick: .55, shake: .25, zoom: .5, big: 1, snd: 0 }, Spin: { stop: .085, kick: .85, shake: .4, zoom: .9, big: 1.25, snd: 1 }, Whirl: { stop: .045, kick: .5, shake: .2, zoom: 0, big: .9, snd: 0 }, Attack: { stop: .135, kick: 1.5, shake: 1, zoom: 2, big: 1.55, snd: 2, down: true, lift: 52 }, Skill: { stop: .10, kick: .9, shake: .8, zoom: -1.4, big: 1.4, snd: 1, lift: 62 } }, DOWN = new THREE.Vector3(0, -1, 0), VIOLET = new THREE.Color(.32, .10, 1), PINK = new THREE.Color(1, .03, .16), GOLD = new THREE.Color(2.2, 1.15, .12);
const LOOPS = ['Idle', 'BattleIdle', 'Walk', 'Run', 'Sprint'], V = () => new THREE.Vector3();
const lerpT = (x, t) => { for (let i = 1; i < t.length; i++) if (x <= t[i][0]) { const [a, b] = [t[i - 1], t[i]]; return b[1] + (a[1] - b[1]) * (b[0] - x) / (b[0] - a[0]); } return t[t.length - 1][1]; };
const QP = new THREE.Quaternion(), QT = new THREE.Quaternion(), QY = new THREE.Quaternion(), QI = new THREE.Quaternion(), EU = new THREE.Euler(0, 0, 0, 'YXZ'), UP = new THREE.Vector3(0, 1, 0), SIDE = new THREE.Vector3(1, 0, 0);
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

const Z = new THREE.Vector3(0, 0, 1), Y1 = new THREE.Vector3(0, 1, 0);
const QN = new THREE.Quaternion(), VX = new THREE.Vector3();
export class Player {
  constructor(ch, scene, fx, game) {
    this.ch = ch; this.fx = fx; this.game = game; this.pos = V(); this.vel = V(); this.yaw = 0; this.speed = 0; this.phase = 0; this.w = { Idle: 1 }; this.time = {}; this.act = null; this.battle = 0; this.idleT = 0; this.queue = null; this.cool = 0; this.stamina = 1; this.tired = false; this.acc = 0; this.props = {}; this.armed = false; this.combo = 0; this.sprintT = 0; this.energy = 1;
    ch.root.rotation.order = 'YXZ'; this.arm = 0; this.look = 0; this.lookX = 0; this.bank = 0; this.pitch = 0; this.eye = V();
    this.mixer = new THREE.AnimationMixer(ch.scene); this.actions = {}; for (const n in ch.clips) { const a = this.mixer.clipAction(ch.clips[n].live); a.play(); a.setEffectiveWeight(0); this.actions[n] = a; this.time[n] = 0; }
    scene.add(ch.root); { this.w = { BattleIdle: 1 }; this.pose(); this.carry = new Carry(ch); this.armProps = ch.propsAt('BattleIdle', 0); this.w = { Idle: 1 }; } this.head = V(); this.grip = V(); this.wind = V(); this.pose(); for (let i = 0; i < 60; i++) ch.springs.update(1, 1 / 30, 0, this.wind); ch.springs.show(1);
  }
  get busy() { return this.act && !this.act.free; }
  start(name, o = {}) { this.act = { name, t: o.from || 0, rate: o.rate || 1, fade: o.fade || .1, free: false, done: {}, ...o }; this.time[name] = this.act.t; this.idleT = 0; }
  attack() { if (!this.act || this.act.name === 'IdlePose' || this.act.name === 'Stop') return this.swing(this.combo === 2 ? 'Attack' : 'Sweep'); if (this.act.name === 'Jump' && this.act.t > 1.0) return this.swing('Sweep'); this.queue = 'attack'; this.queueT = .6; }
  skill() { if (this.cool > 0) return; if (this.busy && this.act.name === 'Jump' && this.act.t < .95) return; if (this.busy && !['IdlePose', 'Stop', 'Jump'].includes(this.act.name) && !this.act.landed) { this.queue = 'skill'; this.queueT = .6; return; } this.aim(80); this.cool = 6; this.battle = 6; this.queue = null; this.start('Skill', { fade: .1, rate: 1.15 }); sfx.swing(); }
  // the ultimate: main.js plays the film, then hands back here for the blow itself
  ult() { if (this.energy < 1 || (this.act && this.act.name === 'Jump' && this.act.t < .95) || !this.game.film) return; this.energy = 0; this.fx.holo.cancel(); this.game.film(); }
  ultEnd(power = 0) { // how far the duel was won adds up to 60% to the blow
    this.battle = 6; this.start('Skill', { from: 1.0, fade: .02, rate: 1.05 }); Object.assign(this.act.done, { new: 1, love: 1, m1: 1, whirl: 1, hit: 1 }); this.act.landed = true; this.act.age = 9; this.w = { Skill: 1 }; this.arm = 0; this.ch.springs.reset(); this.pose(); for (let i = 0; i < 20; i++) this.ch.springs.update(1, 1 / 30, this.yaw, this.wind.set(0, 0, 0)); this.ch.springs.show(1);
    let any = 0, kos = 0; for (const d of this.game.dummies) { if (d.dead) continue; const to = d.pos.clone().sub(this.pos).setY(0); if (to.length() > 260) continue; to.normalize(); const crit = Math.random() < .5, dmg = Math.round((4200 + Math.random() * 1400) * (1 + power * .6) * (crit ? 1.8 : 1)); if (d.hit(to, 2.4, dmg, { lift: 78 })) { any++; this.fx.holo.burst(d.pos.clone().setY(13), 34, 0, null); this.fx.hit(d.pos.clone().setY(14), to, 1.6, crit); this.game.damage(d.pos.clone().setY(27), dmg, crit, true); if (d.dead) { kos++; this.game.ko(); } } }
    this.fx.ring(this.pos, 120, '#ff5a9a', .7); this.fx.hearts(this.pos.clone().setY(24), 26); this.fx.motes(this.pos, 12); sfx.smash(); this.game.impact({ dir: UP, kick: 1.1, shake: 1.4, zoom: -1.6, stop: any ? .06 : 0, ko: kos > 0 });
  }
  jump() { if (this.act && this.act.name === 'Jump') return; if (this.busy && !['IdlePose', 'Stop'].includes(this.act.name) && !this.act.landed) return; this.start('Jump', { from: this.speed > 20 ? .15 : .04, fade: .07, rate: 1.1, air: true }); sfx.jump(); }
  swing(name) { const m = MOVE[name], on = this.act && HITS.includes(this.act.name); this.combo = (CHAIN.indexOf(name) + 1) % 3; this.comboT = 1.8; this.battle = 6; this.queue = null; this.aim(name === 'Attack' ? 75 : 62); this.start(name, { rate: m.rate, fade: m.fade, lunge: m.hit, from: on ? FROM[name] : 0 }); this.act.swing = false; }
  nearest(range) { let b = null, bd = range; for (const d of this.game.dummies) { if (d.dead) continue; const q = d.pos.distanceTo(this.pos); if (q < bd) { bd = q; b = d; } } return b; }
  aim(range) { const t = this.nearest(range); this.target = t; if (t) this.yawTo = Math.atan2(t.pos.x - this.pos.x, t.pos.z - this.pos.z); else if (this.input && this.input.len > .1) this.yawTo = this.input.yaw; else this.yawTo = this.yaw; }
  strike(name) {
    const at = this.head.clone(), fwd = new THREE.Vector3(Math.sin(this.yaw), 0, Math.cos(this.yaw)), S = { Sweep: { r: 30, arc: -.15, p: 1, d: [420, 620], c: this.pos }, Spin: { r: 32, arc: -2, p: 1.35, d: [560, 800], c: this.pos }, Whirl: { r: 40, arc: -2, p: .9, d: [380, 560], c: this.pos }, Attack: { r: 24, arc: -2, p: 2.1, d: [980, 1380], c: at.clone().setY(0) }, Skill: { r: 82, arc: -2, p: 1.7, d: [1500, 2100], c: this.pos } }[name]; let any = 0, crits = 0, kos = 0; const B = BLOW[name];
    for (const d of this.game.dummies) {
      if (d.dead) continue; const to = d.pos.clone().sub(this.pos).setY(0), dist = to.length(); to.normalize(); if (d.pos.distanceTo(S.c) > S.r + d.radius || to.dot(fwd) < S.arc) continue;
      const crit = Math.random() < .3, dmg = Math.round((S.d[0] + Math.random() * (S.d[1] - S.d[0])) * (crit ? 1.8 : 1)); let dir = to; if (name === 'Sweep' || name === 'Spin' || name === 'Whirl') dir = to.clone().multiplyScalar(.5).add(new THREE.Vector3(fwd.z, 0, -fwd.x)).normalize(); const p = d.pos.clone().addScaledVector(to, -6.5).setY(THREE.MathUtils.clamp(at.y, 9, 18));
      if (d.hit(dir, S.p, dmg, B)) { any++; if (crit) crits++; if (B.down) this.fx.holo.slam(d); this.fx.holo.burst(d.pos.clone().setY(13), { Sweep: 13, Whirl: 12, Spin: 17, Attack: 39, Skill: 27 }[name], name === 'Skill' ? 0 : 1, B.down ? d : null); this.fx.hit(B.down ? d.pos.clone().setY(14) : p, B.down ? to.clone().setY(1.1).normalize() : dir, B.big, crit); this.game.damage(d.pos.clone().setY(27), dmg, crit, B.big > 1.3); if (d.dead) { kos++; this.game.ko(); } }
    }
    if (name === 'Attack') { this.fx.slam(at.clone().setY(0), any ? 1 : .8); this.fx.sparkle(at.clone().setY(3), 10, 12); sfx.smash(); if (!any) this.game.impact({ dir: DOWN, kick: .6, shake: .5, stop: .045 }); }
    if (name === 'Skill') { this.fx.ring(this.pos, 70, '#d0409a', .5); this.fx.holo.show(this.pos); this.fx.glint(this.head, 16, 10); sfx.skill(); if (!any) this.game.impact({ dir: UP, kick: .3, shake: .4, stop: 0 }); }
    if (any) { this.energy = Math.min(1, this.energy + (name === 'Skill' ? .16 : .09) + any * .02); const dir = B.down ? DOWN : name === 'Skill' ? UP : new THREE.Vector3(fwd.z, 0, -fwd.x).addScaledVector(fwd, .6).normalize(); sfx.hit(B.snd, crits > 0); this.game.impact({ dir, kick: B.kick, shake: B.shake, zoom: B.zoom, stop: B.stop + (crits ? .025 : 0), ko: kos > 0 }); }
  }
  update(dt, input) {
    this.input = input; const A = this.act, ch = this.ch; this.cool = Math.max(0, this.cool - dt); this.energy = Math.min(1, this.energy + dt / 40); if (this.queueT > 0 && (this.queueT -= dt) <= 0) this.queue = null; if (this.comboT > 0 && (this.comboT -= dt) <= 0) this.combo = 0; this.battle = Math.max(0, this.battle - dt);
    const moving = input.len > .12; let want = 0;
    if (A) {
      const o = A.t; A.t += dt * A.rate; const past = (k, t) => A.t >= t && !A.done[k] && (A.done[k] = 1), n = A.name, end = ch.clips[n].duration;
      if (MOVE[n]) { const m = MOVE[n]; if (past('sw', m.sfx)) sfx.swing(CHAIN.indexOf(n)); if (past('hit', m.hit)) { this.strike(n); A.landed = true; } if (A.t > m.next && this.queue === 'attack') this.swing(CHAIN[(CHAIN.indexOf(n) + 1) % 3]); else if (A.t > m.go && moving) A.free = true; if (n === 'Attack' && A.t > .25 && A.t < 1.25) { const f = A.t < .32 ? (A.t - .25) / .07 : A.t > 1.1 ? (1.25 - A.t) / .15 : 1; shared.uFlash.value = Math.max(shared.uFlash.value, f); shared.uFlashColor.value.copy(VIOLET).lerp(PINK, THREE.MathUtils.smoothstep(A.t, .54, .70)); if (past('spark', .40)) this.fx.glint(this.pos.clone().setY(14), 38, 16); } }
      const T = this.target, ready = n === 'Attack' && !A.landed && A.t > .27; if (ready) { if (T) T.marked = 1; const p = T && !T.dead ? T.pos.clone() : this.pos.clone().add(new THREE.Vector3(Math.sin(this.yaw), 0, Math.cos(this.yaw)).multiplyScalar(26)); this.fx.holo.charge(p.setY(p.y + 41), (A.t - .27) / .66); } else this.fx.holo.cancel();
      if (n === 'Skill') { if (A.t < .20) { shared.uFlashColor.value.copy(GOLD); shared.uFlash.value = 1.25; this.fx.add({ p: this.head.clone(), s: 3.4, s1: 2, life: .05, k: 1, c: '#ffc24a', a: .32 }); } if (past('new', .2)) this.fx.glint(this.head, 9, 9); if (A.t > .30 && A.t < 1.75) this.fx.holo.aura = THREE.MathUtils.smoothstep(A.t, .30, .62) * 1.05; if (past('love', .58)) { this.fx.hearts(this.pos.clone().setY(24), 20); this.fx.glint(this.pos.clone().setY(24), 26, 12); } for (const [k, t] of [['m1', .95], ['m2', 1.15], ['m3', 1.35], ['m4', 1.55]]) if (past(k, t)) this.fx.motes(this.pos, 7); if (past('whirl', .40)) { this.strike('Whirl'); sfx.swing(); this.fx.dust(this.pos, 8); } if (past('hit', .72)) { this.strike(n); A.landed = true; } if (A.t > 1.30 && moving) A.free = true; if (A.t > 1.15 && this.queue === 'attack') this.swing('Sweep'); if (A.t > .2 && A.t < 1.6) { shared.uFlashColor.value.copy(VIOLET).lerp(PINK, THREE.MathUtils.smoothstep(A.t, .5, .75)); shared.uFlash.value = Math.max(shared.uFlash.value, .85); } }
      if (n === 'Jump') { if (past('land', .9)) { this.fx.dust(this.pos, 7); sfx.step(); } if (A.t > (moving ? .98 : 1.12) && this.queue) { const q = this.queue; this.act = null; this[q](); } else if (A.t > 1.0 && moving) A.free = true; }
      if (n === 'Stop' && A.t > .3 && moving) A.free = true; if (n === 'IdlePose' && moving) A.free = true;
      if (this.queue === 'skill' && A.landed && this.act === A) { this.act = null; this.skill(); }
      if (this.act === A && (A.free || A.t >= end - .02)) { if (HITS.includes(n)) this.battle = 6; this.act = null; this.idleT = 0; }
    }
    const act = this.act, air = act && act.name === 'Jump' && act.t < .9, locked = act && !['Jump'].includes(act.name);
    // speed
    if (moving && !locked) { const sprint = input.sprint && !this.tired; want = input.walk || input.len < .55 ? SPEED.Walk : sprint ? SPEED.Sprint : SPEED.Run; if (act && act.name === 'Jump' && !air) want *= .5; if (want > 60) { this.sprintT += dt; this.lapse = 0; } }
    if (!(want > 60) && (this.lapse = (this.lapse || 0) + dt) > .22) this.sprintT = 0; // fingers never leave both keys at once: a sprint still counts for a moment after its key is let go
    if (want > 60) { this.stamina -= dt / 9; if (this.stamina <= 0) { this.stamina = 0; this.tired = true; } } else { this.stamina = Math.min(1, this.stamina + dt / 4); if (this.stamina > .3) this.tired = false; }
    if (!moving && !act && this.speed > 50 && this.sprintT > .35) { this.start('Stop', { fade: .1, rate: 1.05 }); this.sprintT = 0; this.fx.dust(this.pos, 8); }
    if (!(air && !moving)) { const rate = act && act.name === 'Stop' ? 4.2 : want > this.speed ? 9 : locked ? 14 : 11; this.speed += (want - this.speed) * (1 - Math.exp(-rate * dt)); } if (this.speed < .15) this.speed = 0;
    // heading
    let goal = null; if (moving && !locked) goal = input.yaw; else if (locked && this.yawTo !== undefined && HITS.includes(act.name)) goal = this.yawTo; if (goal !== null) this.yaw += wrap(goal - this.yaw) * (1 - Math.exp(-(locked ? 18 : air ? 5 : 12) * dt));
    if (act && act.name === 'Skill' && act.t > .36 && this.eye) { // the whirl carries on until she faces whoever is watching
      if (act.y0 === undefined) { act.y0 = this.yaw; let d = wrap(Math.atan2(this.eye.x - this.pos.x, this.eye.z - this.pos.z) + .24 - this.yaw); if (d < -.9) d += Math.PI * 2; act.y1 = d; } this.yaw = act.y0 + act.y1 * THREE.MathUtils.smootherstep(act.t, .36, .80); this.yawTo = this.yaw; }
    const f = new THREE.Vector3(Math.sin(this.yaw), 0, Math.cos(this.yaw)), old = this.pos.clone(); this.pos.addScaledVector(f, this.speed * dt);
    if (act && act.lunge && act.t < act.lunge) { const t = this.target, gap = t && !t.dead ? t.pos.distanceTo(this.pos) - MOVE[act.name].gap : 7, left = Math.max(.03, (act.lunge - act.t) / act.rate); if (gap > 0) this.pos.addScaledVector(f, Math.min(gap, 60 * left) / left * dt); }
    for (const d of this.game.dummies) { if (d.dead) continue; const v = this.pos.clone().sub(d.pos).setY(0), l = v.length(), m = d.radius + 3.5; if (l < m) { this.pos.addScaledVector(l > .01 ? v.divideScalar(l) : f.clone().negate(), m - l); if (this.speed > 30) { d.om.x += f.z * dt * 22; d.om.y -= f.x * dt * 22; d.vel.addScaledVector(f, dt * 140); } } }
    const r = Math.hypot(this.pos.x, this.pos.z); if (r > STAGE_R - 30) this.pos.multiplyScalar((STAGE_R - 30) / r); this.vel.copy(this.pos).sub(old).divideScalar(Math.max(dt, 1e-4));
    // body language: lean into turns and starts, look at the camera when idle and towards the turn when moving
    const ease = (k, v, q) => { this[k] += (v - this[k]) * (1 - Math.exp(-q * dt)); }, turn = goal === null ? 0 : wrap(goal - this.yaw), fast = Math.min(1, this.speed / 60);
    ease('bank', locked || air ? 0 : THREE.MathUtils.clamp(-turn * .5, -.17, .17) * fast, 9); ease('pitch', locked ? 0 : THREE.MathUtils.clamp((want - this.speed) * .0022, -.07, .10), 8);
    let ly = 0, lx = 0; if (!locked && !air) { if (this.speed > 4) ly = THREE.MathUtils.clamp(turn * .6, -.5, .5); else if (!(this.battle > 0)) { const e = this.eye, dx = e.x - this.pos.x, dz = e.z - this.pos.z, a = wrap(Math.atan2(dx, dz) - this.yaw); if (Math.abs(a) < 1.75) { ly = THREE.MathUtils.clamp(a * .75, -.62, .62); lx = THREE.MathUtils.clamp(-Math.atan2(e.y - 24, Math.hypot(dx, dz)) * .6, -.28, .16); } } } ease('look', ly, this.speed > 4 ? 9 : 3.2); ease('lookX', lx, 3.2);
    ease('arm', this.battle > 0 && (!act || act.name === 'Stop' || act.name === 'Jump') ? 1 : 0, act && !['Stop', 'Jump'].includes(act.name) ? 16 : 11);
    // blend weights
    const s = this.speed, T = { Idle: 0, BattleIdle: 0, Walk: 0, Run: 0, Sprint: 0 }, idle = this.battle > 0 ? 'BattleIdle' : 'Idle';
    if (act) for (const k in T) T[k] = 0; else if (s < SPEED.Walk) { const u = s / SPEED.Walk; T[idle] = 1 - u; T.Walk = u; } else if (s < SPEED.Run) { const u = (s - SPEED.Walk) / (SPEED.Run - SPEED.Walk); T.Walk = 1 - u; T.Run = u; } else { const u = Math.min(1, (s - SPEED.Run) / (SPEED.Sprint - SPEED.Run)); T.Run = 1 - u; T.Sprint = u; } if (act) T[act.name] = 1;
    if (act) this.fade = act.fade; let k = 1 - Math.exp(-dt * 2.6 / (act ? act.fade : s > 20 ? .10 : .16)); if (act && HITS.includes(act.name)) { const E = x => THREE.MathUtils.smoothstep(x, 0, act.fade * 2), a = act.age || 0; act.age = a + dt; k = a < act.fade * 2 ? (E(a + dt) - E(a)) / Math.max(1e-4, 1 - E(a)) : 1; } // hits ease in as well as out, so the heavy head never jumps
    let sum = 0; for (const n in this.actions) { let w = this.w[n] || 0; w += ((T[n] || 0) - w) * k; if (w < .002) w = 0; this.w[n] = w; sum += w; } for (const n in this.w) this.w[n] /= sum;
    // clocks: walk, run and sprint share one stride so that the feet stay in step while blending
    let sp = 0, sw = 0; for (const n of ['Walk', 'Run', 'Sprint']) { sp += this.w[n] * SPEED[n] * ch.clips[n].duration; sw += this.w[n]; } const pre = this.phase; if (sw > .001) this.phase += dt * Math.max(s, 6) / (sp / sw); if (!act && s > 8 && Math.floor(pre * 2 + .3) !== Math.floor(this.phase * 2 + .3)) { sfx.step(); if (s > 60) this.fx.dust(this.pos, 2); } this.phase %= 1;
    for (const n of LOOPS) { const d = ch.clips[n].duration; this.time[n] = SPEED[n] ? this.phase * d : (this.time[n] + dt) % d; } if (act) this.time[act.name] = Math.min(act.t, ch.clips[act.name].duration); else for (const n of ['Jump', ...HITS, 'Stop', 'IdlePose']) if (this.w[n]) this.time[n] = Math.min(this.time[n] + dt, ch.clips[n].duration);
    if (!act && !s && !this.battle) { this.idleT += dt; if (this.idleT > 9) { this.start('IdlePose', { fade: .3 }); this.idleT = 0; } } else if (!act) this.idleT = 0;
    this.dt = dt; this.release(); this.pose(); this.plant(dt); shared.uFlash.value = Math.max(0, shared.uFlash.value - dt * 3.5);
    // hair, sleeves, skirt
    { const k = this.act && this.act.name === 'Skill' ? THREE.MathUtils.smoothstep(this.act.t, .60, .82) * (1 - THREE.MathUtils.smoothstep(this.act.t, 1.35, 1.65)) : 0; ch.springs.settle = k; ch.springs.flow = null; } this.acc = Math.min(this.acc + dt * 30, 4); const n = Math.floor(this.acc); this.acc -= n; const hv = Math.hypot(this.vel.x, this.vel.z), dr = hv > .5 ? lerpT(Math.min(hv, 75), CARRY) / hv : 0; this.wind.set(-this.vel.x * dr, this.vel.z * dr, 0); if (n) ch.springs.update(n, 1 / 30, this.yaw, this.wind); ch.springs.show(this.acc);
    ch.root.updateMatrixWorld(true); const wb = ch.bones['weapon.L']; this.head.copy(HAND).applyMatrix4(wb.matrixWorld); this.grip.copy(GRIP).applyMatrix4(wb.matrixWorld);
    const swing = act && { Sweep: [.18, .56], Spin: [.04, .60], Attack: [.64, .98], Skill: [.20, .80] }[act.name]; if (swing && act.t > swing[0] && act.t < swing[1]) { const flat = act.name === 'Attack' ? 0 : 1, d = this.head.clone().sub(this.grip), e = this.head.clone().addScaledVector(d, .42); e.y += flat * 2.6; this.fx.addTrail(this.head.clone().addScaledVector(d, -.8 + flat * .35).setY(Math.max(1, this.head.y - d.y * (.8 - flat * .35) - flat * 3.6)), e); } // tilted, so that a level swing still shows from eye height
    const armed = this.props.weapon > .5; if (armed !== this.armed) { this.armed = armed; if (armed) { this.fx.add({ p: this.head.clone(), s: 7, s1: 2, life: .16, k: 1, c: '#ffc93a', a: .9 }); this.fx.glint(this.head, 9, 8); } else this.fx.scatter(this.grip, this.head); if (armed) sfx.ui(); }
  }
  // a shot of the ultimate: one clip, placed by hand; `cut` starts the hair and cloth afresh
  cine(name, t, at, yaw, dt, o = {}) {
    this.w = { [name]: 1 }; this.time[name] = Math.min(t, this.ch.clips[name].duration); this.pos.set(at.x, 0, at.z); this.yaw = yaw; this.pose(); if (o.hammer === false) { this.props.weapon = 0; this.props.fist = 0; } if (o.hammer === false || o.face) this.ch.face({ ...this.props, ...o.face }); this.ch.root.position.y += at.y; if (o.aim) this.aimHead(yaw, o.aim); else this.freeHead(); this.reach(o.arm);
    const s = this.ch.springs; s.settle = o.settle || 0; s.flow = o.flow || null; this.wind.set(o.wx || 0, o.wy || 0, 0); if (o.cut) { s.reset(); for (let i = 0; i < 24; i++) s.update(1, 1 / 30, yaw, this.wind); this.acc = 0; }
    this.acc = Math.min(this.acc + dt * 30, 4); const n = Math.floor(this.acc); this.acc -= n; if (n) s.update(n, 1 / 30, yaw, this.wind); s.show(this.acc);
    this.ch.root.updateMatrixWorld(true); const wb = this.ch.bones['weapon.L']; this.head.copy(HAND).applyMatrix4(wb.matrixWorld); this.grip.copy(GRIP).applyMatrix4(wb.matrixWorld);
  }
  // turn the face to exact angles against the lens (Blender axes, radians) whatever the body does; drop sinks the head into the shoulders
  aimHead(yaw, { ry, rx, rz, k, drop = 0, dx = 0 }) {
    const s = this.ch.springs, b = this.ch.bones.head, A = this.aimed ||= { q: new THREE.Quaternion(), out: new THREE.Quaternion(), p: b.position.clone(), w: new THREE.Quaternion(), e: new THREE.Euler(0, 0, 0, 'ZXY'), t: new THREE.Quaternion(), on: false };
    if (!A.on || !b.quaternion.equals(A.out)) A.q.copy(b.quaternion); A.on = true; const up = []; for (let n = s.par.head; n; n = s.par[n]) up.unshift(n); A.w.setFromAxisAngle(Z, yaw); for (const n of up) A.w.multiply(s.bones[n].quaternion);
    A.t.setFromEuler(A.e.set(rx, ry, rz)).multiply(A.r ||= new THREE.Quaternion().setFromRotationMatrix(s.rest.head)).premultiply(A.w.invert()); b.quaternion.copy(A.q).slerp(A.t, k); A.out.copy(b.quaternion); b.position.copy(A.p).addScaledVector(Y1, -drop * k); if (dx) { A.w.identity(); for (const n of up) A.w.multiply(s.bones[n].quaternion); A.w.premultiply(QN.setFromAxisAngle(Z, yaw)).invert(); b.position.add(VX.set(dx * k, 0, 0).applyQuaternion(A.w)); }
  }
  // the right hand goes to a spot (world), elbow towards the pole; f and n: where fingers and palm point (x right, y up, z to the lens)
  reach(o) {
    const B = this.ch.bones, S = this.ch.springs, N = ['upperarm.R', 'forearm.R', 'hand.R'], M = this.arms ||= N.map(n => ({ b: S.bones[n], q: new THREE.Quaternion(), out: new THREE.Quaternion(), on: false }));
    for (const m of M) { if (m.on && m.b.quaternion.equals(m.out)) m.b.quaternion.copy(m.q); m.on = false; } if (!o || o.k <= 0) return; for (const m of M) { m.q.copy(m.b.quaternion); m.on = true; }
    this.ch.root.updateMatrixWorld(true); const W = b => b.getWorldPosition(V()), wq = b => b.getWorldQuaternion(new THREE.Quaternion()), turn = (b, q) => { b.quaternion.copy(wq(b.parent).invert().multiply(q)); b.updateMatrixWorld(true); }, [u, f, h] = M.map(m => m.b), s = W(u), e = W(f), w = W(h), a = s.distanceTo(e), c = e.distanceTo(w), t = V().fromArray(o.at), d = t.clone().sub(s), L = Math.min(d.length(), (a + c) * .995); d.normalize(); t.copy(s).addScaledVector(d, L);
    const x = (a * a - c * c + L * L) / (2 * L), y = Math.sqrt(Math.max(0, a * a - x * x)), p = V().fromArray(o.pole).sub(s); p.addScaledVector(d, -p.dot(d)).normalize(); const el = s.clone().addScaledVector(d, x).addScaledVector(p, y), R = new THREE.Quaternion();
    turn(u, R.setFromUnitVectors(e.clone().sub(s).normalize(), el.clone().sub(s).normalize()).multiply(wq(u))); { const e2 = W(f), w2 = W(h); turn(f, R.setFromUnitVectors(w2.sub(e2).normalize(), t.clone().sub(e2).normalize()).multiply(wq(f))); }
    const frame = (i, j) => { i.normalize(); j.addScaledVector(i, -j.dot(i)).normalize(); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(i, j, i.clone().cross(j))); }, d0 = new THREE.Vector3(-.6, -.04, -.8).normalize(), y0 = new THREE.Vector3(0, -1, 0); y0.addScaledVector(d0, -y0.dot(d0)).normalize(); const n0 = d0.clone().cross(y0); if (n0.x < 0) n0.negate();
    const bl = v => new THREE.Vector3(v[0], -v[2], v[1]), hq = frame(bl(o.f), bl(o.n)).multiply(frame(d0, n0).invert()).multiply(new THREE.Quaternion().setFromRotationMatrix(S.rest['hand.R'])), top = new THREE.Quaternion(-Math.SQRT1_2, 0, 0, Math.SQRT1_2);
    // half of the hand's roll is taken by the forearm, or the wrist would look wrung
    { const goal = top.multiply(hq), ax = t.clone().sub(W(f)).normalize(), r = goal.clone().multiply(wq(h).invert()); if (r.w < 0) r.set(-r.x, -r.y, -r.z, -r.w); const an = 2 * Math.atan2(r.x * ax.x + r.y * ax.y + r.z * ax.z, r.w); turn(f, new THREE.Quaternion().setFromAxisAngle(ax, an * .45).multiply(wq(f))); turn(h, goal); }
    for (const m of M) { m.out.copy(m.q).slerp(m.b.quaternion, o.k); m.b.quaternion.copy(m.out); }
  }
  // back from the film: whatever a shot did to the head or the arm by hand is undone before the clips take over
  release() { this.freeHead(); this.reach(null); if (this.legs) for (const g of this.legs) for (const m of g.m) if (m.on) { if (m.b.quaternion.equals(m.out)) m.b.quaternion.copy(m.q); m.on = false; } }
  // a foot that stands on the floor stays where it was set down: the leg gives way at hip and knee, and the difference fades while the foot is in the air
  plant(dt) {
    const B = this.ch.bones, w = this.act ? 0 : THREE.MathUtils.smoothstep(this.w.Walk || 0, .35, .8); this.legs ||= ['L', 'R'].map(s => ({ m: ['thigh.', 'shin.', 'foot.'].map(n => ({ b: B[n + s], q: new THREE.Quaternion(), out: new THREE.Quaternion(), on: false })), toe: B['toe.' + s], was: V(), at: V(), off: V(), down: false }));
    if (!(dt > 0) || (!w && this.legs.every(g => g.off.lengthSq() < 1e-4))) { for (const g of this.legs) { g.down = false; g.off.set(0, 0, 0); g.toe.getWorldPosition(g.was); } return; } this.ch.root.updateMatrixWorld(true);
    const W = b => b.getWorldPosition(V()), wq = b => b.getWorldQuaternion(new THREE.Quaternion()), turn = (b, q) => { b.quaternion.copy(wq(b.parent).invert().multiply(q)); b.updateMatrixWorld(true); };
    for (const g of this.legs) {
      const p = W(g.toe), slow = Math.hypot(p.x - g.was.x, p.z - g.was.z) < 14 * dt, on = w > 0 && p.y < .48 && slow; g.was.copy(p);
      if (on && !g.down) g.at.copy(p).add(g.off); g.down = on; if (on) { g.off.set(g.at.x - p.x, 0, g.at.z - p.z); if (g.off.length() > 3.2) { g.off.setLength(3.2); g.at.copy(p).add(g.off); } } else g.off.multiplyScalar(Math.exp(-11 * dt)); if (g.off.lengthSq() < 1e-5) continue;
      const [h, k, f] = g.m.map(m => { m.q.copy(m.b.quaternion); m.on = true; return m.b; }), a = W(h), b = W(k), c = W(f), sole = wq(f), t = c.clone().add(g.off), l1 = a.distanceTo(b), l2 = b.distanceTo(c), d = t.clone().sub(a), L = Math.min(d.length(), (l1 + l2) * .9995); d.normalize();
      const x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), y = Math.sqrt(Math.max(0, l1 * l1 - x * x)), pole = b.clone().sub(a).add(new THREE.Vector3(Math.sin(this.yaw), 0, Math.cos(this.yaw)).multiplyScalar(.3)); pole.addScaledVector(d, -pole.dot(d)).normalize(); const knee = a.clone().addScaledVector(d, x).addScaledVector(pole, y), R = new THREE.Quaternion();
      turn(h, R.setFromUnitVectors(b.sub(a).normalize(), knee.clone().sub(a).normalize()).multiply(wq(h))); const k2 = W(k); turn(k, R.setFromUnitVectors(W(f).sub(k2).normalize(), a.clone().addScaledVector(d, L).sub(k2).normalize()).multiply(wq(k))); turn(f, sole); for (const m of g.m) m.out.copy(m.b.quaternion);
    }
  }
  freeHead() { const A = this.aimed; if (A?.on) { A.on = false; const b = this.ch.bones.head; if (b.quaternion.equals(A.out)) b.quaternion.copy(A.q); b.position.copy(A.p); } }
  pose() {
    const { ch, props } = this; for (const k of PROPS) props[k] = 0; const q = {};
    for (const n in this.actions) { const w = this.w[n] || 0, a = this.actions[n]; a.enabled = true; a.setEffectiveWeight(w); a.time = this.time[n]; if (w) { ch.propsAt(n, this.time[n], q); for (const k of PROPS) props[k] += q[k] * w; } }
    this.mixer.update(0); if (this.act && HITS.includes(this.act.name)) props.weapon = 1; 
    if (this.arm > .5 && this.armProps) for (const k of ['weapon', 'fist', 'short']) props[k] = this.armProps[k];
    ch.face(props); ch.root.rotation.set(this.pitch, this.yaw, this.bank); ch.root.position.set(0, SOLE, 0).applyEuler(ch.root.rotation); ch.root.position.x += this.pos.x; ch.root.position.z += this.pos.z;
    if (this.carry) { const m = ['Walk', 'Run', 'Sprint', 'Stop', 'Jump'].reduce((s, n) => s + (this.w[n] || 0), 0), c = (x, a, b) => THREE.MathUtils.smoothstep(x, a, b), air = this.act && this.act.name === 'Jump'; this.carry.apply(this.dt || 0, this.arm * m, c(this.speed, SPEED.Walk, SPEED.Run), this.act && !air ? 0 : air ? this.carry.low : c(this.speed, 52, 70), this.yaw, this.phase); } // the hammer comes along
    if (Math.abs(this.look) + Math.abs(this.lookX) > .004) for (const [n, k] of [['neck', .4], ['head', .6]]) { const b = ch.bones[n], P = b.parent; P.updateWorldMatrix(true, false); P.getWorldQuaternion(QP); QT.setFromEuler(EU.set(this.lookX * k, this.look * k, 0)); QT.premultiply(QY.setFromAxisAngle(UP, this.yaw)).multiply(QY.invert()); b.quaternion.premultiply(QT.premultiply(QI.copy(QP).invert()).multiply(QP)); }
  }
}
