// Movement, animation blending and combat of the character.
import * as THREE from 'three';
import { PROPS } from './character.js'; import { shared } from './toon.js'; import { STAGE_R } from './world.js'; import { sfx } from './sound.js';
export const SPEED = { Walk: 16.4, Run: 48.8, Sprint: 75 }; const CARRY = [[0, 0], [16.4, 2.7], [48.8, 34], [75, 52]], SOLE = 25.5, HAND = new THREE.Vector3(0, 18.3, 0), GRIP = new THREE.Vector3(0, 9, 0);
const LOOPS = ['Idle', 'BattleIdle', 'Walk', 'Run', 'Sprint'], V = () => new THREE.Vector3();
const lerpT = (x, t) => { for (let i = 1; i < t.length; i++) if (x <= t[i][0]) { const [a, b] = [t[i - 1], t[i]]; return b[1] + (a[1] - b[1]) * (b[0] - x) / (b[0] - a[0]); } return t[t.length - 1][1]; };
const QP = new THREE.Quaternion(), QT = new THREE.Quaternion(), QY = new THREE.Quaternion(), QI = new THREE.Quaternion(), EU = new THREE.Euler(0, 0, 0, 'YXZ'), UP = new THREE.Vector3(0, 1, 0), SIDE = new THREE.Vector3(1, 0, 0);
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

export class Player {
  constructor(ch, scene, fx, game) {
    this.ch = ch; this.fx = fx; this.game = game; this.pos = V(); this.vel = V(); this.yaw = 0; this.speed = 0; this.phase = 0; this.w = { Idle: 1 }; this.time = {}; this.act = null; this.battle = 0; this.idleT = 0; this.queue = null; this.cool = 0; this.stamina = 1; this.tired = false; this.acc = 0; this.props = {}; this.armed = false; this.combo = 0; this.sprintT = 0;
    ch.root.rotation.order = 'YXZ'; this.arm = 0; this.look = 0; this.lookX = 0; this.bank = 0; this.pitch = 0; this.eye = V();
    this.mixer = new THREE.AnimationMixer(ch.scene); this.actions = {}; for (const n in ch.clips) { const a = this.mixer.clipAction(ch.clips[n].live); a.play(); a.setEffectiveWeight(0); this.actions[n] = a; this.time[n] = 0; }
    scene.add(ch.root); { this.w = { BattleIdle: 1 }; this.pose(); this.armPose = Object.keys(ch.bones).filter(n => /^(clavicle|upperarm|forearm|hand|finger\w+|thumb\w)\.L$/.test(n)).map(n => [ch.bones[n], ch.bones[n].quaternion.clone()]); this.armProps = ch.propsAt('BattleIdle', 0); this.w = { Idle: 1 }; } this.head = V(); this.grip = V(); this.wind = V(); this.pose(); for (let i = 0; i < 60; i++) ch.springs.update(1, 1 / 30, 0, this.wind); ch.springs.show(1);
  }
  get busy() { return this.act && !this.act.free; }
  start(name, o = {}) { this.act = { name, t: o.from || 0, rate: o.rate || 1, fade: o.fade || .1, free: false, done: {}, ...o }; this.time[name] = this.act.t; this.idleT = 0; }
  attack() { if (!this.act || this.act.name === 'IdlePose' || this.act.name === 'Stop') return this.swing(this.combo % 2 ? 'Attack' : 'Sweep'); if (this.act.name === 'Jump' && this.act.t > 1.0) return this.swing('Sweep'); this.queue = 'attack'; this.queueT = .6; }
  skill() { if (this.cool > 0) return; if (this.busy && this.act.name === 'Jump' && this.act.t < .95) return; if (this.busy && !['IdlePose', 'Stop', 'Jump'].includes(this.act.name) && !this.act.landed) { this.queue = 'skill'; this.queueT = .6; return; } this.aim(80); this.cool = 6; this.battle = 6; this.queue = null; this.start('Skill', { fade: .1, rate: 1.15 }); sfx.swing(); }
  jump() { if (this.act && this.act.name === 'Jump') return; if (this.busy && !['IdlePose', 'Stop'].includes(this.act.name) && !this.act.landed) return; this.start('Jump', { from: this.speed > 20 ? .15 : .04, fade: .07, rate: 1.1, air: true }); sfx.jump(); }
  swing(name) { this.combo = name === 'Sweep' ? 1 : 0; this.comboT = 1.6; this.battle = 6; this.queue = null; this.aim(name === 'Attack' ? 75 : 62); this.start(name, name === 'Sweep' ? { rate: 1.2, fade: .09, lunge: .36 } : { rate: 1.3, fade: .11, lunge: .9 }); this.act.swing = false; }
  nearest(range) { let b = null, bd = range; for (const d of this.game.dummies) { if (d.dead) continue; const q = d.pos.distanceTo(this.pos); if (q < bd) { bd = q; b = d; } } return b; }
  aim(range) { const t = this.nearest(range); this.target = t; if (t) this.yawTo = Math.atan2(t.pos.x - this.pos.x, t.pos.z - this.pos.z); else if (this.input && this.input.len > .1) this.yawTo = this.input.yaw; else this.yawTo = this.yaw; }
  strike(name) {
    const at = this.head.clone(), fwd = new THREE.Vector3(Math.sin(this.yaw), 0, Math.cos(this.yaw)), S = { Sweep: { r: 30, arc: -.15, p: 1, d: [420, 620], c: this.pos }, Attack: { r: 24, arc: -2, p: 2.1, d: [980, 1380], c: at.clone().setY(0) }, Skill: { r: 82, arc: -2, p: 1.7, d: [1500, 2100], c: this.pos } }[name]; let any = false;
    for (const d of this.game.dummies) {
      if (d.dead) continue; const to = d.pos.clone().sub(this.pos).setY(0), dist = to.length(); to.normalize(); if (d.pos.distanceTo(S.c) > S.r + d.radius || to.dot(fwd) < S.arc) continue;
      const crit = Math.random() < .3, dmg = Math.round((S.d[0] + Math.random() * (S.d[1] - S.d[0])) * (crit ? 1.8 : 1)); let dir = to; if (name === 'Sweep') dir = to.clone().multiplyScalar(.5).add(new THREE.Vector3(fwd.z, 0, -fwd.x)).normalize(); const p = d.pos.clone().addScaledVector(to, -6).setY(13);
      if (d.hit(dir, S.p, dmg)) { any = true; this.fx.burst(p, name === 'Sweep' ? 1 : 1.5); this.game.damage(d.pos.clone().setY(27), dmg, crit); if (d.dead) this.game.ko(); }
    }
    if (name === 'Attack') { this.fx.ring(at, 34, '#ff5b7d'); this.fx.dust(at.clone().setY(0), 12); sfx.smash(); this.game.shake(any ? 1.5 : 1); }
    if (name === 'Skill') { this.fx.ring(this.pos, 95, '#ff62a8', .6); this.fx.ring(this.pos, 60, '#ffd27a', .45); this.fx.confetti(this.pos.clone().setY(20), 44); this.fx.sparkle(this.head, 14, 26); sfx.skill(); this.game.shake(1); }
    if (any) { sfx.hit(name !== 'Sweep'); this.game.freeze(name === 'Sweep' ? .055 : .085); if (name === 'Sweep') this.game.shake(.7); }
  }
  update(dt, input) {
    this.input = input; const A = this.act, ch = this.ch; this.cool = Math.max(0, this.cool - dt); if (this.queueT > 0 && (this.queueT -= dt) <= 0) this.queue = null; if (this.comboT > 0 && (this.comboT -= dt) <= 0) this.combo = 0; this.battle = Math.max(0, this.battle - dt);
    const moving = input.len > .12; let want = 0;
    if (A) {
      const o = A.t; A.t += dt * A.rate; const past = (k, t) => A.t >= t && !A.done[k] && (A.done[k] = 1), n = A.name, end = ch.clips[n].duration;
      if (n === 'Sweep') { if (past('sw', .16)) sfx.swing(); if (past('hit', .36)) { this.strike(n); A.landed = true; } if (A.t > .62 && this.queue === 'attack') this.swing('Attack'); else if (A.t > .8 && moving) A.free = true; }
      if (n === 'Attack') { if (past('sw', .72)) sfx.swing(); if (past('hit', .93)) { this.strike(n); A.landed = true; } if (A.t > 1.25 && this.queue === 'attack') this.swing('Sweep'); else if (A.t > 1.3 && moving) A.free = true; shared.uFlash.value = Math.max(shared.uFlash.value, A.t > .55 && A.t < 1.1 ? 1 : 0); }
      if (n === 'Skill') { if (past('hit', .60)) { this.strike(n); A.landed = true; } if (A.t > 1.25 && moving) A.free = true; if (A.t > 1.1 && this.queue === 'attack') this.swing('Sweep'); shared.uFlash.value = Math.max(shared.uFlash.value, A.t > .4 && A.t < 1.3 ? .8 : 0); }
      if (n === 'Jump') { if (past('land', .9)) { this.fx.dust(this.pos, 7); sfx.step(); } if (A.t > (moving ? .98 : 1.12) && this.queue) { const q = this.queue; this.act = null; this[q](); } else if (A.t > 1.0 && moving) A.free = true; }
      if (n === 'Stop' && A.t > .3 && moving) A.free = true; if (n === 'IdlePose' && moving) A.free = true;
      if (this.queue === 'skill' && A.landed && this.act === A) { this.act = null; this.skill(); }
      if (this.act === A && (A.free || A.t >= end - .02)) { if (n === 'Sweep' || n === 'Attack' || n === 'Skill') { this.battle = 6; } this.act = null; this.idleT = 0; }
    }
    const act = this.act, air = act && act.name === 'Jump' && act.t < .9, locked = act && !['Jump'].includes(act.name);
    // speed
    if (moving && !locked) { const sprint = input.sprint && !this.tired; want = input.walk || input.len < .55 ? SPEED.Walk : sprint ? SPEED.Sprint : SPEED.Run; if (act && act.name === 'Jump' && !air) want *= .5; this.sprintT = want > 60 ? this.sprintT + dt : 0; }
    if (want > 60) { this.stamina -= dt / 9; if (this.stamina <= 0) { this.stamina = 0; this.tired = true; } } else { this.stamina = Math.min(1, this.stamina + dt / 4); if (this.stamina > .3) this.tired = false; }
    if (!moving && !act && this.speed > 62 && this.sprintT > .35) { this.start('Stop', { fade: .1, rate: 1.05 }); this.sprintT = 0; this.fx.dust(this.pos, 8); }
    if (!(air && !moving)) { const rate = act && act.name === 'Stop' ? 4.2 : want > this.speed ? 9 : locked ? 14 : 11; this.speed += (want - this.speed) * (1 - Math.exp(-rate * dt)); } if (this.speed < .15) this.speed = 0;
    // heading
    let goal = null; if (moving && !locked) goal = input.yaw; else if (locked && this.yawTo !== undefined && ['Sweep', 'Attack', 'Skill'].includes(act.name)) goal = this.yawTo; if (goal !== null) this.yaw += wrap(goal - this.yaw) * (1 - Math.exp(-(locked ? 18 : air ? 5 : 12) * dt));
    const f = new THREE.Vector3(Math.sin(this.yaw), 0, Math.cos(this.yaw)), old = this.pos.clone(); this.pos.addScaledVector(f, this.speed * dt);
    if (act && act.lunge && act.t < act.lunge) { const t = this.target, gap = t && !t.dead ? t.pos.distanceTo(this.pos) - (act.name === 'Attack' ? 25 : 20) : 7, left = Math.max(.03, (act.lunge - act.t) / act.rate); if (gap > 0) this.pos.addScaledVector(f, Math.min(gap, 60 * left) / left * dt); }
    for (const d of this.game.dummies) { if (d.dead) continue; const v = this.pos.clone().sub(d.pos).setY(0), l = v.length(), m = d.radius + 3.5; if (l < m) { this.pos.addScaledVector(l > .01 ? v.divideScalar(l) : f.clone().negate(), m - l); if (this.speed > 30) { d.om.x += f.z * dt * 22; d.om.y -= f.x * dt * 22; d.vel.addScaledVector(f, dt * 140); } } }
    const r = Math.hypot(this.pos.x, this.pos.z); if (r > STAGE_R - 24) this.pos.multiplyScalar((STAGE_R - 24) / r); this.vel.copy(this.pos).sub(old).divideScalar(Math.max(dt, 1e-4));
    // body language: lean into turns and starts, look at the camera when idle and towards the turn when moving
    const ease = (k, v, q) => { this[k] += (v - this[k]) * (1 - Math.exp(-q * dt)); }, turn = goal === null ? 0 : wrap(goal - this.yaw), fast = Math.min(1, this.speed / 60);
    ease('bank', locked || air ? 0 : THREE.MathUtils.clamp(-turn * .5, -.17, .17) * fast, 9); ease('pitch', locked ? 0 : THREE.MathUtils.clamp((want - this.speed) * .0022, -.07, .10), 8);
    let ly = 0, lx = 0; if (!locked && !air) { if (this.speed > 4) ly = THREE.MathUtils.clamp(turn * .6, -.5, .5); else if (!(this.battle > 0)) { const e = this.eye, dx = e.x - this.pos.x, dz = e.z - this.pos.z, a = wrap(Math.atan2(dx, dz) - this.yaw); if (Math.abs(a) < 1.75) { ly = THREE.MathUtils.clamp(a * .75, -.62, .62); lx = THREE.MathUtils.clamp(-Math.atan2(e.y - 24, Math.hypot(dx, dz)) * .6, -.28, .16); } } } ease('look', ly, this.speed > 4 ? 9 : 3.2); ease('lookX', lx, 3.2);
    ease('arm', this.battle > 0 && (!act || act.name === 'Stop' || act.name === 'Jump') ? 1 : 0, act && !['Stop', 'Jump'].includes(act.name) ? 16 : 11);
    // blend weights
    const s = this.speed, T = { Idle: 0, BattleIdle: 0, Walk: 0, Run: 0, Sprint: 0 }, idle = this.battle > 0 ? 'BattleIdle' : 'Idle';
    if (act) for (const k in T) T[k] = 0; else if (s < SPEED.Walk) { const u = s / SPEED.Walk; T[idle] = 1 - u; T.Walk = u; } else if (s < SPEED.Run) { const u = (s - SPEED.Walk) / (SPEED.Run - SPEED.Walk); T.Walk = 1 - u; T.Run = u; } else { const u = Math.min(1, (s - SPEED.Run) / (SPEED.Sprint - SPEED.Run)); T.Run = 1 - u; T.Sprint = u; } if (act) T[act.name] = 1;
    if (act) this.fade = act.fade; const k = 1 - Math.exp(-dt * 2.6 / (act ? act.fade : s > 20 ? .10 : .16)); let sum = 0; for (const n in this.actions) { let w = this.w[n] || 0; w += ((T[n] || 0) - w) * k; if (w < .002) w = 0; this.w[n] = w; sum += w; } for (const n in this.w) this.w[n] /= sum;
    // clocks: walk, run and sprint share one stride so that the feet stay in step while blending
    let sp = 0, sw = 0; for (const n of ['Walk', 'Run', 'Sprint']) { sp += this.w[n] * SPEED[n] * ch.clips[n].duration; sw += this.w[n]; } const pre = this.phase; if (sw > .001) this.phase += dt * Math.max(s, 6) / (sp / sw); if (!act && s > 8 && Math.floor(pre * 2 + .3) !== Math.floor(this.phase * 2 + .3)) { sfx.step(); if (s > 60) this.fx.dust(this.pos, 2); } this.phase %= 1;
    for (const n of LOOPS) { const d = ch.clips[n].duration; this.time[n] = SPEED[n] ? this.phase * d : (this.time[n] + dt) % d; } if (act) this.time[act.name] = Math.min(act.t, ch.clips[act.name].duration); else for (const n of ['Jump', 'Attack', 'Sweep', 'Skill', 'Stop', 'IdlePose']) if (this.w[n]) this.time[n] = Math.min(this.time[n] + dt, ch.clips[n].duration);
    if (!act && !s && !this.battle) { this.idleT += dt; if (this.idleT > 9) { this.start('IdlePose', { fade: .3 }); this.idleT = 0; } } else if (!act) this.idleT = 0;
    this.pose(); shared.uFlash.value = Math.max(0, shared.uFlash.value - dt * 3.5);
    // hair, sleeves, skirt
    this.acc = Math.min(this.acc + dt * 30, 4); const n = Math.floor(this.acc); this.acc -= n; const hv = Math.hypot(this.vel.x, this.vel.z), dr = hv > .5 ? lerpT(Math.min(hv, 75), CARRY) / hv : 0; this.wind.set(-this.vel.x * dr, this.vel.z * dr, 0); if (n) ch.springs.update(n, 1 / 30, this.yaw, this.wind); ch.springs.show(this.acc);
    ch.root.updateMatrixWorld(true); const wb = ch.bones['weapon.L']; this.head.copy(HAND).applyMatrix4(wb.matrixWorld); this.grip.copy(GRIP).applyMatrix4(wb.matrixWorld);
    if (act && ((act.name === 'Sweep' && act.t > .12 && act.t < .55) || (act.name === 'Attack' && act.t > .62 && act.t < 1.02))) this.fx.addTrail(this.grip, this.head.clone().add(this.head.clone().sub(this.grip).multiplyScalar(.45)));
    const armed = this.props.weapon > .5; if (armed !== this.armed) { this.armed = armed; this.fx.sparkle(this.head, 9, 14); this.fx.sparkle(this.grip, 7, 8); if (armed) sfx.ui(); }
  }
  pose() {
    const { ch, props } = this; for (const k of PROPS) props[k] = 0; const q = {};
    for (const n in this.actions) { const w = this.w[n] || 0, a = this.actions[n]; a.enabled = true; a.setEffectiveWeight(w); a.time = this.time[n]; if (w) { ch.propsAt(n, this.time[n], q); for (const k of PROPS) props[k] += q[k] * w; } }
    this.mixer.update(0); if (this.act && ['Sweep', 'Attack', 'Skill'].includes(this.act.name)) props.weapon = 1; 
    if (this.arm > .01 && this.armPose) { for (const [b, q] of this.armPose) b.quaternion.slerp(q, this.arm); if (this.arm > .5) for (const k of ['weapon', 'fist', 'short']) props[k] = this.armProps[k]; } // the hammer stays on her shoulder while she moves
    if (this.arm > .01 && this.armPose) { // she leans when running; bend the wrist so that the shaft keeps lying back over the shoulder instead of tipping over her hat
      const h = ch.bones['hand.L'], m = Object.entries({ Walk: .15, Run: .64, Sprint: .8, Stop: .8, Jump: .35 }).reduce((s, [n, k]) => s + k * (this.w[n] || 0), 0); h.updateWorldMatrix(true, false); QT.setFromAxisAngle(SIDE, -this.arm * m); h.parent.getWorldQuaternion(QP); QY.setFromAxisAngle(UP, ch.root.rotation.y); QT.premultiply(QY).multiply(QI.copy(QY).invert()); h.quaternion.premultiply(QT.premultiply(QI.copy(QP).invert()).multiply(QP)); }
    ch.face(props); ch.root.rotation.set(this.pitch, this.yaw, this.bank); ch.root.position.set(0, SOLE, 0).applyEuler(ch.root.rotation); ch.root.position.x += this.pos.x; ch.root.position.z += this.pos.z;
    if (Math.abs(this.look) + Math.abs(this.lookX) > .004) for (const [n, k] of [['neck', .4], ['head', .6]]) { const b = ch.bones[n], P = b.parent; P.updateWorldMatrix(true, false); P.getWorldQuaternion(QP); QT.setFromEuler(EU.set(this.lookX * k, this.look * k, 0)); QT.premultiply(QY.setFromAxisAngle(UP, this.yaw)).multiply(QY.invert()); b.quaternion.premultiply(QT.premultiply(QI.copy(QP).invert()).multiply(QP)); }
  }
}
