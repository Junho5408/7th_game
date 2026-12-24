// Carrying the hammer on the move. The arm is solved to hold a heavy thing: over the shoulder when she walks or runs,
// trailing low behind her when she sprints. The head of the hammer is a mass on a spring, so it lags in starts, turns and steps.
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), REACH = 14;
// hand: from the shoulder joint, dir: along the shaft, pole: where the elbow points. x is her left, z is forward
const HOLD = {
  walk: { hand: V(2.7, -1.5, 1.7), dir: V(.34, .66, -.67), pole: V(.55, -1, -.25), twist: .2, open: 0 },
  run: { hand: V(2.9, -1.5, 1.5), dir: V(.42, .44, -.80), pole: V(.6, -1, -.3), twist: .5, open: .05 },
  low: { hand: V(4.0, -5.0, -2.3), dir: V(.30, -.30, -.90), pole: V(.5, .25, -1), twist: .4, open: .16 } };
const ARM = /^(clavicle|upperarm|forearm|hand|finger\w+|thumb\w)\.L$/, a = V(), b = V(), c = V(), S = V(), H = V(), E = V(), T = V(), D = V(), P = V(), q = Q(), qp = Q(), yaw = Q(), inv = Q(), UP = V(0, 1, 0);

// the forearm always turns the same way round, whatever the frame before: the same angle, on the turn nearest to y
const near = (x, y) => x + Math.PI * 2 * Math.round((y - x) / (Math.PI * 2));

export class Carry {
  constructor(ch) { const B = this.B = ch.bones; this.root = ch.root; this.pose = Object.keys(B).filter(n => ARM.test(n)).map(n => ({ b: B[n], held: B[n].quaternion.clone(), clip: Q() })); this.tip = V(); this.vel = V(); this.old = V(); this.live = false; this.low = 0; this.k = { hand: V(), dir: V(), pole: V() }; }
  turn(bone, world) { bone.parent.updateWorldMatrix(true, false); bone.parent.getWorldQuaternion(qp); bone.quaternion.premultiply(q.copy(qp).invert().multiply(world).multiply(qp)); bone.updateWorldMatrix(false, true); }
  aim(bone, from, to) { this.turn(bone, new THREE.Quaternion().setFromUnitVectors(from.normalize(), to.normalize())); }
  at(name, out) { return out.setFromMatrixPosition(this.B[name].matrixWorld); }
  // w: how much of the arm is ours, run: 0 walk .. 1 run, low: 0 shoulder .. 1 trailing
  apply(dt, w, run, low, heading, phase) {
    const { B, k } = this; this.low += (low - this.low) * (1 - Math.exp(-6.5 * dt)); if (w < .01) { this.live = false; return; }
    const l = this.low * this.low * (3 - 2 * this.low), mix = n => HOLD.walk[n] * (1 - run) * (1 - l) + HOLD.run[n] * run * (1 - l) + HOLD.low[n] * l; for (const n in k) k[n].copy(HOLD.walk[n]).lerp(HOLD.run[n], run).lerp(HOLD.low[n], l);
    yaw.setFromAxisAngle(UP, heading); inv.copy(yaw).invert(); this.root.updateMatrixWorld(true);
    // a load on one side calms the twist of the shoulders and opens them a little towards the hammer; the head keeps looking ahead
    a.copy(this.at('upperarm.L', a)).sub(this.at('upperarm.R', b)).applyQuaternion(inv); const th = Math.atan2(-a.z, a.x), fix = w * (mix('open') - mix('twist') * th); this.turn(B.spine, new THREE.Quaternion().setFromAxisAngle(UP, fix)); this.turn(B.neck, new THREE.Quaternion().setFromAxisAngle(UP, -fix));
    for (const p of this.pose) { p.clip.copy(p.b.quaternion); p.b.quaternion.copy(p.held); } B['clavicle.L'].updateWorldMatrix(true, true);
    // where the hand should be; it gives a little under the weight at each step
    this.at('upperarm.L', S); const step = Math.sin((phase * 2 + .05) * Math.PI * 2), swing = Math.sin(phase * Math.PI * 2 + .6), amp = .35 + .65 * run; H.copy(k.hand); H.y += step * amp * (.34 + .2 * l); H.z += swing * amp * (.35 + .75 * l); H.x += swing * amp * .2; H.applyQuaternion(yaw).add(S);
    const l1 = this.at('forearm.L', a).distanceTo(S), l2 = this.at('hand.L', b).distanceTo(a), max = (l1 + l2) * .975; b.copy(H).sub(S); const d = Math.min(max, Math.max(Math.abs(l1 - l2) + .3, b.length())); b.normalize(); H.copy(S).addScaledVector(b, d);
    const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)); P.copy(k.pole).applyQuaternion(yaw); P.addScaledVector(b, -P.dot(b)).normalize(); E.copy(S).addScaledVector(b, x).addScaledVector(P, h);
    this.aim(B['upperarm.L'], this.at('forearm.L', a).sub(S), b.copy(E).sub(S)); this.at('forearm.L', a); this.aim(B['forearm.L'], this.at('hand.L', b).sub(a), c.copy(H).sub(a));
    // the hammer's head
    D.copy(k.dir).normalize().applyQuaternion(yaw); T.copy(H).addScaledVector(D, REACH); if (!this.live || this.tip.distanceTo(T) > 24) { this.tip.copy(T); this.vel.set(0, 0, 0); this.old.copy(T); this.live = true; }
    if (dt > 1e-5) { const n = Math.ceil(dt * 120), e = dt / n; a.copy(T).sub(this.old).divideScalar(dt); for (let i = 1; i <= n; i++) { b.copy(this.old).lerp(T, i / n).sub(this.tip).multiplyScalar(170).addScaledVector(c.copy(a).sub(this.vel), 15); this.vel.addScaledVector(b, e); this.tip.addScaledVector(this.vel, e); } this.old.copy(T); }
    b.copy(this.tip).sub(H).normalize(); const off = b.angleTo(D); if (off > .5) b.lerp(D, 1 - .5 / off).normalize(); if (H.y + b.y * 20 < 3.6) { b.y = (3.6 - H.y) / 20; b.normalize(); }
    // turn the forearm so that the wrist does not have to twist, then lay the shaft along the line
    const W = B['weapon.L'], f = P.copy(H).sub(this.at('forearm.L', a)).normalize(), shaft = c.set(0, 1, 0).applyQuaternion(W.getWorldQuaternion(q)), u = shaft.clone().addScaledVector(f, -shaft.dot(f)), v = b.clone().addScaledVector(f, -b.dot(f)); if (u.length() > .2 && v.length() > .2) { u.normalize(); v.normalize(); const t = near(Math.atan2(u.clone().cross(v).dot(f), u.dot(v)), -2.4); this.turn(B['forearm.L'], new THREE.Quaternion().setFromAxisAngle(f, t * .55)); this.turn(B['hand.L'], new THREE.Quaternion().setFromAxisAngle(f, t * .45)); }
    this.aim(B['hand.L'], shaft.set(0, 1, 0).applyQuaternion(W.getWorldQuaternion(q)), b); this.bend = Math.acos(Math.min(1, Math.max(-1, f.dot(b))));
    if (w < .999) for (const p of this.pose) p.b.quaternion.copy(q.copy(p.clip).slerp(p.b.quaternion, w));
  }
}
