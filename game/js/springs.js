// Hair, sleeves and skirt: the spring-bone solver used for the Blender clips, running live so that turning and stopping swing them too.
// Everything here is in Blender axes: x = her left, -y = the way she faces, z = up.
import { Matrix4, Quaternion, Vector3 } from 'three';
const HANG = { tail: [.05, .15, .30, .42, .50, .55], braid: [.05, .15, .30, .42, .50, .55], sleeve: [.45, .65, .75] }, DRAG = { tail: 1.7, braid: 1.6, sleeve: 3.6, skirt: .8 };
const KIND = { tail: [.045, .22, .35], braid: [.055, .24, .35], sleeve: [.09, .26, .60], skirt: [.22, .42, 0] };
const CAPS = [['thigh.L', 1.28], ['thigh.R', 1.28], ['shin.L', .85], ['shin.R', .85], ['spine', 1.45], ['hips', 1.7], ['chest', 1.5]];
const SZ = [7, 8.7, 10.4, 12.1], EH = [1.8, 2.45, 3.1, 3.8], ED = [1.46, 2.03, 2.58, 3.06], DEG = 180 / Math.PI;
const lerpT = (x, xs, ys) => { if (x <= xs[0]) return ys[0]; for (let i = 1; i < xs.length; i++) if (x <= xs[i]) return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1]); return ys[ys.length - 1]; };
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const cone = l => { const z = -l.z; if (z < 6.2 || z > 13.2) return [false, 9]; return [true, Math.hypot(l.x / lerpT(z, SZ, EH), (l.y - .12) / lerpT(z, SZ, ED))]; };
const V = () => new Vector3(), rotOnly = (v, m) => { const { x, y, z } = v, e = m.elements; return v.set(e[0] * x + e[4] * y + e[8] * z, e[1] * x + e[5] * y + e[9] * z, e[2] * x + e[6] * y + e[10] * z); };
const Q = new Quaternion(), ONE = new Vector3(1, 1, 1), UP = new Vector3(0, 0, 1);

export class Springs {
  constructor(rig, bones) {   // bones: name -> THREE.Bone, still in the rest pose
    this.rig = rig; this.bones = bones; this.state = null; this.lim = {}; this.M = {}; this.rest = {}; this.restI = {}; this.relP = {}; this.relQ = {}; this.par = {};
    const sec = new Set(Object.values(rig.chains).flat()); this.main = Object.keys(rig.bones).filter(n => !sec.has(n));
    for (const n of Object.keys(rig.bones)) {
      const b = bones[n], p = rig.bones[n][2]; this.par[n] = p; this.relP[n] = b.position.clone(); this.relQ[n] = b.quaternion.clone();
      const m = new Matrix4().compose(b.position, b.quaternion, ONE); this.rest[n] = p ? this.rest[p].clone().multiply(m) : m; this.restI[n] = this.rest[n].clone().invert(); this.M[n] = new Matrix4();
    }
    this.head = {}; this.tail = {}; this.len = {}; this.restDir = {}; for (const n in rig.bones) { this.head[n] = V().fromArray(rig.bones[n][0]); this.tail[n] = V().fromArray(rig.bones[n][1]); this.len[n] = this.head[n].distanceTo(this.tail[n]); this.restDir[n] = rotOnly(new Vector3(0, 1, 0), this.rest[n]).normalize(); }
    this.chains = Object.entries(rig.chains).map(([name, list]) => { const kind = name.split('.')[0].replace(/\d/g, ''); return { name, list, kind, side: name.slice(-1), sk: kind === 'skirt' ? +name.slice(5) : null, stiff: ['skirt0', 'skirt1', 'skirt2', 'skirt8', 'skirt9'].includes(name) }; });
    this.capLim = {}; for (const { list } of this.chains) for (const b of list) for (const [n, r] of CAPS) { const x = this.tail[n].clone().sub(this.head[n]), pr = this.tail[b], w = Math.max(0, Math.min(1, pr.clone().sub(this.head[n]).dot(x) / x.dot(x))); this.capLim[b + n] = Math.min(r + (b.startsWith('sk') ? .12 : .05), pr.distanceTo(this.head[n].clone().addScaledVector(x, w)) * .99); }
    this.coneLim = {}; for (const { list } of this.chains) for (const b of list) this.coneLim[b] = Math.min(1.5, cone(this.tail[b])[1] * .99);
    this.cur = {}; this.prev = {}; for (const b of sec) { this.cur[b] = bones[b].quaternion.clone(); this.prev[b] = this.cur[b].clone(); }
    this.yawM = new Matrix4(); this.lastZ = null;
  }
  reset() { this.state = null; }
  // yaw: heading of the character (about z), wind: how hard the air pulls (world, per second)
  update(steps, dt, yaw, wind) {
    const { M, par, relP, relQ, bones } = this, t = new Matrix4(); this.yawM.makeRotationZ(yaw);
    for (const n of this.main) { const b = bones[n]; t.compose(b.position, b.quaternion, ONE); M[n].multiplyMatrices(par[n] ? M[par[n]] : this.yawM, t); }
    const z = bones.root.position.z; const dz = this.lastZ === null ? 0 : z - this.lastZ; this.lastZ = z;
    const first = !this.state; if (first) { this.state = {}; steps = Math.max(steps, 1); }
    const carry = wind.clone().multiplyScalar(dt); carry.z += dz * .72 / Math.max(1, steps);
    for (let s = 0; s < steps; s++) { for (const b in this.cur) this.prev[b].copy(this.cur[b]); this.solve(carry, first && s === 0); if (first && !s) for (const b in this.cur) this.prev[b].copy(this.cur[b]); }
  }
  // the solver ticks at 30 Hz like the clips; the drawn pose glides between its last two results
  show(alpha) { for (const b in this.cur) this.bones[b].quaternion.slerpQuaternions(this.prev[b], this.cur[b], alpha); }
  solve(carry, first) {
    const { M, rest, restI, par, relP, relQ, bones, len, state } = this, tmp = new Matrix4(), rm = new Matrix4();
    const seg = CAPS.map(([n]) => { const h = V().setFromMatrixPosition(M[n]); return [n, h, new Vector3(0, len[n], 0).applyMatrix4(M[n]), rotOnly(new Vector3(0, 1, 0), M[n])]; });
    const H = M.hips.clone().multiply(restI.hips), Hi = H.clone().invert(), HX = rotOnly(new Vector3(1, 0, 0), H), TH = {};
    for (const S of ['L', 'R']) { const q = rotOnly(rotOnly(new Vector3(0, 1, 0), M['thigh.' + S]), Hi); TH[S] = Math.atan2(-q.y, -q.z) * DEG; }
    const lf = (x, a, k) => k * Math.log1p(Math.exp((x - a) / 6)) * 6, F = { L: lf(TH.L, 20, .85), R: lf(TH.R, 20, .85) }, B = { L: lf(-TH.L, 30, .6), R: lf(-TH.R, 30, .6) }, top = Math.max(F.L, F.R), bt = Math.max(B.L, B.R);
    const LIFT = [.92 * top, Math.max(F.L, .45 * top), .6 * F.L, -.5 * B.L, -B.L, -.9 * bt, -B.R, -.5 * B.R, .6 * F.R, Math.max(F.R, .45 * top)];
    for (const ch of this.chains) {
      let [k, dr, wd] = KIND[ch.kind]; if (ch.stiff) k = dr = .55; else if (this.settle) { k += this.settle * (ch.kind === 'sleeve' ? .05 : .11); dr += this.settle * .20; } /* a held pose calms the hair */ if (this.flow && HANG[ch.kind]) { k = Math.max(k, .42); dr = Math.max(dr, .5); } const drag = DRAG[ch.kind], hang = HANG[ch.kind];
      let up = 0; if (ch.kind === 'sleeve') { up = smooth(-.35, .55, rotOnly(new Vector3(0, 1, 0), M['forearm.' + ch.side]).z); wd = wd * (1 - up) + up; }
      const an = this.rig.bones[ch.list[0]][2]; tmp.multiplyMatrices(M[an], restI[an]);
      ch.list.forEach((b, i) => {
        const pm = M[par[b]]; rm.compose(relP[b], relQ[b], ONE).premultiply(pm); const h = V().setFromMatrixPosition(rm), ln = len[b], d = rotOnly(new Vector3(0, 1, 0), rm).normalize(), dw = this.restDir[b].clone();
        if (ch.sk !== null) dw.applyAxisAngle(new Vector3(1, 0, 0), -LIFT[ch.sk] / DEG);
        if (hang) { const g = hang[Math.min(i, hang.length - 1)]; dw.multiplyScalar(1 - g).add(new Vector3(0, .12, -1).multiplyScalar(g)).normalize(); }
        if (up > 0) dw.multiplyScalar(1 - .85 * up).add(new Vector3(ch.side === 'L' ? .1 : -.1, .12, -1).multiplyScalar(.85 * up)).normalize();
        const tg = rotOnly(dw.clone(), tmp).normalize().multiplyScalar(1 - wd).add(rotOnly(dw, this.yawM).multiplyScalar(wd)).normalize(); if (this.flow && this.flow.wing && ch.kind === 'sleeve') { const w = this.flow.wing; tg.lerp(rotOnly(new Vector3((ch.side === 'L' ? 1 : -1) * w[0], w[1], w[2] - i * .12), this.yawM).normalize(), w[3]).normalize(); } else if (this.flow && hang) { const f = this.flow, a = f.a[Math.min(i, f.a.length - 1)] / DEG, g = f.s || (ch.side === 'L' ? 1 : -1); tg.lerp(rotOnly(new Vector3(g * Math.cos(a), f.y || 0, Math.sin(a)), this.yawM).normalize(), f.k).normalize(); } const goal = h.clone().addScaledVector(tg, ln);
        let st = state[b], p; if (first || !st) { p = goal; st = state[b] = { p: p.clone(), v: p.clone() }; }
        else { const p0 = st.p.clone().addScaledVector(carry, drag), v0 = st.v.addScaledVector(carry, drag), soft = 1 / (1 + .1 * i); p = p0.clone().add(p0.clone().sub(v0).multiplyScalar(1 - dr)).add(goal.sub(p0).multiplyScalar(k * soft)); st.v = p0; }
        const pull = () => p.sub(h).setLength(ln).add(h); pull();
        for (const [n, a0, a1, ay] of seg) {
          if (ch.kind === 'sleeve' && (n === 'chest' || i === 0)) continue;
          const ax = a1.clone().sub(a0), u = Math.max(0, Math.min(1, p.clone().sub(a0).dot(ax) / ax.dot(ax))), c = a0.clone().addScaledVector(ax, u); let q = p.clone().sub(c);
          if (ch.stiff && n[0] === 't') { const nf = ax.clone().cross(HX).normalize(), ql = q.length(); if (q.dot(nf) < .35 * ql) q.addScaledVector(nf, .35 * ql - q.dot(nf) + .3).setLength(ql); }
          const lim = this.capLim[b + n]; if (q.length() < lim) { p = c.add(q.setLength(lim)); pull(); }
        }
        if (ch.kind !== 'skirt') for (let r = 0; r < 3; r++) { const l = p.clone().applyMatrix4(Hi), [inside, e] = cone(l); if (inside && e < this.coneLim[b]) { const f = this.coneLim[b] / Math.max(e, .2); p = new Vector3(l.x * f, .12 + (l.y - .12) * f, l.z).applyMatrix4(H); pull(); } }
        st.p.copy(p); const nd = p.clone().sub(h).normalize(), rq = new Quaternion().setFromRotationMatrix(rm), R3 = Q.setFromUnitVectors(d, nd).clone().multiply(rq), pq = new Quaternion().setFromRotationMatrix(pm);
        this.cur[b].copy(pq.invert().multiply(R3)); M[b].compose(h, R3, ONE);
      });
    }
  }
}
