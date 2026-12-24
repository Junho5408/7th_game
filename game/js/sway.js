// Hair, cloth and tail of a kit-made character, solved live. Every chain carries its own feel (rig.chains[..].sway):
// w how stiffly it returns, rel / air how much it is damped by the body / by the air, keep how much of its rest direction stays upright, hang how far it hangs down.
import { Quaternion, Vector3 } from 'three';
const V = () => new Vector3(), b = V(), c = V(), d = V(), e = V(), tip = V(), Q = new Quaternion(), R = new Quaternion(), DOWN = new Vector3(0, -1, 0), back = V(), mid = V(), last = V(), face = V(), sideAx = V(), sideCh = V(), RI = new Quaternion();
const WAY = { back: .20, side: .16, skirt: .26 };   // how far a link may lean sideways, beyond how it hangs at rest
const SNUG = [.10, .16, .30, .46];   // the narrowest a skirt may be told to hang: how far (radians) each link may swing off its rest
const END = [1], MID = [1, .66, .33];   // where along a link it is tested: cloth is long, a knee fits between two joints
export class Sway {
  constructor(m, floor = .25) {
    this.bones = m.bones; this.root = m.scene; this.up = m.bones.root.parent; this.floor = floor; this.L = []; this.caps = (m.caps || []).map(([n, r0, r1]) => ({ b: m.bones[n], tail: this.off(m.rig.bones[n]), r0, r1, p: V(), q: V() })); this.wind = V(); this.chest = m.bones.chest; this.behind = V(); this.pull = null; this.snug = 0; this.t = 0;
    for (const [name, ch] of Object.entries(m.rig.chains)) this.L.push({ name, ...ch.sway, kind: ch.kind, deg: ch.deg, amt: 1, links: ch.bones.map((n, i) => { const B = m.rig.bones[n], o = this.off(B); return { b: m.bones[n], dir: o.clone().normalize(), len: o.length(), p: V(), v: V(), i, n: ch.bones.length }; }) });
    this.L.sort((p, q) => (p.kind === 'tail') - (q.kind === 'tail')); this.rear = this.L.filter(C => C.kind === 'skirt' && Math.abs(C.deg - 180) < 62); const cl = this.L.filter(C => C.kind === 'skirt').sort((p, q) => p.deg - q.deg); cl.forEach((C, i) => { const n = cl[i + (C.deg < 180 ? 1 : -1)]; if (n && (n.deg < 180) === (C.deg < 180)) C.next = n; }); this.hips = m.bones.hips; this.front = V(); this.frontCh = V(); this.turn = {};   // the tail comes last: it rests on the cloth
    for (const C of this.L) if (C.kind === 'back' || C.kind === 'tail') for (const k of C.links) this.behind.add(k.dir); this.mirror(m); this.behind.normalize();
    for (const C of this.L) if (C.next) C.gap = C.links.map((k, i) => { const at = X => { const B = m.rig.bones[X.links[i].b.name][1]; return new Vector3(...B).dot(this.behind); }; return .8 * Math.max(0, at(C.next) - at(C)); });   // how far the next fold lies behind this one at rest
  }
  mirror(m) { const up = this.off(m.rig.bones.chest).normalize(), b = this.behind; b.addScaledVector(up, -b.dot(up)); b.x = 0; }   // straight back, in the axes the model was built in
  off([h, t]) { return new Vector3(t[0] - h[0], t[1] - h[1], t[2] - h[2]); }
  reset() { this.fresh = true; }
  // call after the body pose is set. pull: { chain, to: [points], k } draws a chain (the tail) towards a curve in the world
  step(dt) {
    this.root.updateWorldMatrix(true, true); this.t += dt; const n = Math.min(4, Math.max(1, Math.ceil(dt * 60))), h = Math.min(dt, .066) / n; this.up.getWorldQuaternion(R); for (const k of this.caps) { k.p.setFromMatrixPosition(k.b.matrixWorld); k.q.copy(k.tail).applyMatrix4(k.b.matrixWorld); }
    this.facing('hips', this.front, sideAx, dt); this.facing('chest', this.frontCh, sideCh, dt);   // the way she faces, without the twist of each step
    for (const kind of ['back']) for (let i = 0; !this.fresh; i++) {   // the long hair moves as one mass: every strand is drawn towards the common swing
      const K = this.L.filter(C => C.kind === kind && C.links[i] && C.links[i].t).map(C => C.links[i]); if (!K.length) break; d.set(0, 0, 0); e.set(0, 0, 0); for (const k of K) { d.add(b.copy(k.p).sub(k.t)); e.add(k.v); } d.divideScalar(K.length); e.divideScalar(K.length); const q = 1 - Math.pow(.02, dt * 12); for (const k of K) { k.p.lerp(b.copy(k.t).add(d), q); k.v.lerp(e, q); }
    }
    for (const C of this.L) {
      const { w, rel, air, keep, hang, links } = C, pull = this.pull && this.pull.chain === C.name ? this.pull : null; const par = links[0].b.parent; par.getWorldQuaternion(Q); 
      for (const k of links) {
        const g = (k.i + 1) / k.n; const head = k.h ||= V(); head.copy(k.b.position); k.i ? head.applyQuaternion(Q).add(tip) : head.applyMatrix4(par.matrixWorld); // head of this link in the world
        c.copy(k.dir).applyQuaternion(Q); d.copy(k.dir).applyQuaternion(R); c.lerp(d, keep); if (hang) c.lerp(DOWN, hang * g * .8); c.normalize(); let W = w;
        if (C.kind === 'tail') { const s = Math.sin(this.t * 1.7 - k.i * .55) * .10 * g, u = Math.sin(this.t * 1.15 - k.i * .5) * .07 * g; d.set(1, 0, 0).applyQuaternion(R); c.addScaledVector(d, s).addScaledVector(DOWN, u).normalize(); }
        if (C.kind === 'skirt') { const go = Math.min(1, Math.max(k.go || 0, this.wind.length()) / 45) * g; if (go > .02) { const a = this.t * 8.5 - k.i * 1.5 + (C.deg || 0) * .05; c.y += Math.sin(a) * .20 * go; d.set(1, 0, 0).applyQuaternion(R); c.addScaledVector(d, Math.sin(a * .8 + 1) * .06 * go).normalize(); } } // cloth in the wind runs in waves
        c.multiplyScalar(k.len).add(head); if (pull) { c.lerp(pull.to[k.i], pull.k); W = w + 14 * pull.k; }
        if (this.fresh) { k.p.copy(c); k.v.set(0, 0, 0); if (k.t) k.t.copy(c); }
        k.t ||= c.clone(); for (let j = 1; j <= n; j++) { d.copy(k.t).lerp(c, j / n); b.copy(d).sub(k.p).multiplyScalar(W * W * h); e.copy(c).sub(k.t).divideScalar(Math.max(1e-4, h * n)); const kr = 2 * rel * W * .6 * h, ka = 2 * air * W * .25 * h; k.v.add(b); k.v.lerp(e, kr / (1 + kr)); k.v.lerp(this.wind, ka / (1 + ka)); e.copy(k.p); k.p.addScaledVector(k.v, h); k.p.sub(head).setLength(k.len).add(head); if (!pull || pull.k < .5) this.push(k, C, head); if (this.snug > .01 && C.kind === 'skirt') { d.copy(k.p).sub(head).normalize(); b.copy(c).sub(head).normalize(); const f = Math.acos(Math.min(1, Math.max(-1, d.dot(b)))), lim = SNUG[Math.min(3, k.i)] / this.snug; if (f > lim) k.p.copy(head).addScaledVector(d.lerp(b, 1 - lim / f).normalize(), k.len); } const bend = C.kind === 'tail' ? .90 : C.kind === 'back' || C.kind === 'side' ? .84 : 0; if (bend && k.i && !(pull && pull.k > .2)) { d.copy(k.p).sub(head).normalize(); const f = d.dot(last); if (f < bend) { d.addScaledVector(last, (bend - f) * 2.4).normalize(); k.p.copy(head).addScaledVector(d, k.len); } } k.v.lerp(e.subVectors(k.p, e).divideScalar(h), Math.min(1, h * 240)); if (k.v.lengthSq() > 4e4) k.v.setLength(200); }
        k.go = (k.go || 0) * .8 + .2 * d.copy(c).sub(k.t).length() / Math.max(dt, 1e-3); k.t.copy(c); d.copy(k.p).sub(head).normalize(); last.copy(d); b.copy(k.dir).applyQuaternion(Q); const pq = Q.clone(), sw = new Quaternion().setFromUnitVectors(b, d); Q.premultiply(sw); k.b.quaternion.copy(pq.invert().multiply(Q)); tip.copy(head); }
    }
    this.fresh = false; this.root.updateMatrixWorld(true);
  }
  facing(bone, out, ax, dt) {   // where a part of her faces, without the twist of each step; it follows a real turn at once
    const T = this.turn; face.copy(this.behind).transformDirection(this.bones[bone].matrixWorld).setY(0).normalize().applyQuaternion(RI.copy(R).invert()); const q = T[bone] ||= face.clone(); if (this.fresh) q.copy(face); q.lerp(face, 1 - Math.exp(-dt * 3)).normalize(); const g = Math.acos(Math.min(1, q.dot(face))), lag = .26; if (g > lag) q.lerp(face, 1 - lag / g).normalize();
    out.copy(q).applyQuaternion(R).setY(0).normalize(); ax.set(out.z, 0, -out.x); d.set(1, 0, 0).applyQuaternion(R); if (ax.dot(d) < 0) ax.negate();
  }
  over(k, head) {   // the tail lies outside the back of the skirt: seen from the side, each point has to be beyond the line of the cloth
    const f = this.front; for (const m of [1, .5]) { const px = head.x + (k.p.x - head.x) * m, py = head.y + (k.p.y - head.y) * m, pz = head.z + (k.p.z - head.z) * m, P = px * f.x + pz * f.z; let need = 0, nx = 0, ny = 0;
      for (const C of this.rear) { let bd = 1e9, bs = 0, bx = 0, by = 0; for (const l of C.links) { const a = l.h, q = l.p, A = a.x * f.x + a.z * f.z, ex = q.x * f.x + q.z * f.z - A, ey = q.y - a.y, n = Math.hypot(ex, ey) || 1, u = Math.min(1, Math.max(0, ((P - A) * ex + (py - a.y) * ey) / (n * n))), gx = P - A - ex * u, gy = py - a.y - ey * u, D = gx * gx + gy * gy; if (D < bd) { bd = D; bx = -ey / n; by = ex / n; bs = gx * bx + gy * by; if (u >= 1 && l.i === l.n - 1) bs = 9; } } const w = .95 - bs; if (w > need) { need = w; nx = bx; ny = by; } }
      if (need > 0) { k.p.addScaledVector(f, nx * need / m); k.p.y += ny * need / m; } }
  }
  push(k, C, head) {   // keep the link's end out of the body and above the floor
    const way = WAY[C.kind]; if (way) { const ax = C.kind === 'skirt' ? sideAx : sideCh; const x = (k.p.x - head.x) * ax.x + (k.p.z - head.z) * ax.z, o = x / k.len - k.dir.x; if (Math.abs(o) > way * .5) k.p.addScaledVector(ax, (Math.sign(o) * way * (.5 + .5 * Math.tanh((Math.abs(o) / way - .5) * 2)) - o) * k.len); }
    for (const s of this.caps) { if (C.kind === 'front' && /thigh/.test(s.b.name)) continue; const arm = s.b.name.startsWith('upper'); if (arm && C.kind !== 'side' && C.kind !== 'back') continue; if (C.kind === 'tail' && !/hips|thigh/.test(s.b.name)) continue; const x = s.q.x - s.p.x, y = s.q.y - s.p.y, z = s.q.z - s.p.z, l = x * x + y * y + z * z; for (const m of C.kind === 'skirt' ? MID : END) { const px = head.x + (k.p.x - head.x) * m, py = head.y + (k.p.y - head.y) * m, pz = head.z + (k.p.z - head.z) * m; let u = ((px - s.p.x) * x + (py - s.p.y) * y + (pz - s.p.z) * z) / l; u = Math.min(1, Math.max(0, u)); const r = s.r0 + (s.r1 - s.r0) * u + (C.kind === 'skirt' ? (/thigh/.test(s.b.name) ? .95 : .7) : .12), X = px - s.p.x - x * u, Y = py - s.p.y - y * u, Z = pz - s.p.z - z * u, D = Math.hypot(X, Y, Z); if (D < r && D > 1e-3) { const q = (r - D) / D / m; k.p.x += X * q; k.p.y += Y * q; k.p.z += Z * q; } } }
    if (C.kind === 'front') {   // the narrow front panel lies over both thighs: it has to be in front of whichever is further forward at its height
      const par = C.links[0].b.parent; back.copy(this.behind).transformDirection(par.matrixWorld).negate(); back.y = 0; back.normalize();
      for (const s of this.caps) if (/thigh/.test(s.b.name)) for (const m of MID) { const y = head.y + (k.p.y - head.y) * m, dy = s.q.y - s.p.y, lie = Math.hypot(s.q.x - s.p.x, s.q.z - s.p.z) / Math.hypot(s.q.x - s.p.x, dy, s.q.z - s.p.z); let u = Math.abs(dy) > .5 ? (y - s.r0 * .7 * lie - s.p.y) / dy : 1; if (u < 0) continue; u = Math.min(1, u); const f = s.p.x * back.x + s.p.z * back.z + ((s.q.x - s.p.x) * back.x + (s.q.z - s.p.z) * back.z) * u + s.r0 * 1.05 + (s.r1 - s.r0) * u + .55, g = (head.x + (k.p.x - head.x) * m) * back.x + (head.z + (k.p.z - head.z) * m) * back.z; if (g < f) k.p.addScaledVector(back, (f - g) / m); }
    }
    const kind = C.kind; if ((kind === 'side' || kind === 'back') && this.chest) { back.copy(this.behind).transformDirection(this.chest.matrixWorld); mid.setFromMatrixPosition(this.chest.matrixWorld); const s = (k.p.x - mid.x) * back.x + (k.p.y - mid.y) * back.y + (k.p.z - mid.z) * back.z, lim = kind === 'side' ? -.9 + k.i * .5 : .6 + k.i * .35; if (s < lim) k.p.addScaledVector(back, (lim - s) * .8); } // hair hangs down her back, not through the chest
    if ((kind === 'side' || kind === 'back')) { const top = head.y + k.len * (kind === 'side' ? -.45 : .1); if (k.p.y > top) k.p.y = top; } // hair never stands up through the hat
    if (C.next && C.next.links[k.i].t) { const q = C.next.links[k.i].p, o = (k.p.x - q.x) * this.front.x + (k.p.z - q.z) * this.front.z + C.gap[k.i]; if (o > 0) k.p.addScaledVector(this.front, -o); }   // the wind never folds the front edge back over the rest of the panel
    if (kind === 'skirt') { const top = head.y - k.len * (.30 - .06 * k.i); if (k.p.y > top) k.p.y = top; }   // however hard it flies, cloth never turns over and catches above the hip
    if (kind === 'tail') { const par = C.links[0].b.parent; back.copy(C.links[k.n - 1].dir).transformDirection(par.matrixWorld).setY(0).normalize(); mid.setFromMatrixPosition(par.matrixWorld); const s = (k.p.x - mid.x) * back.x + (k.p.z - mid.z) * back.z, lim = 1.6 + k.i * .55; if (s < lim) k.p.addScaledVector(back, lim - s); const top = mid.y - .2 + k.i * .1; if (k.p.y > top) k.p.y += (top - k.p.y) * .8; this.over(k, head); } // the tail stays behind her
    if (k.p.y < this.floor) k.p.y = this.floor; k.p.sub(head).setLength(k.len).add(head);
  }
}
