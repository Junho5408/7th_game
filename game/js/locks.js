// two loose locks of hair for the close shot in the duel: they fall from her temples, past the jaw and curl on the shoulder.
// Built in the hair's own format (rest pose, tied to the head bone), so shading and ink lines are the same as on the rest of her hair.
import * as THREE from 'three';
const N = 26, K = 10;
// points as seen in the shot, measured from the head joint: x right, y up, z towards the lens; then the width along the way
const LOCKS = [
  { p: [[1.05, 1.75, .30], [1.02, .95, 1.45], [.80, .15, 2.05], [.72, -.50, 2.45], [1.05, -1.00, 2.70], [1.62, -1.12, 2.72], [1.90, -1.02, 2.65]], w: .19, u: 40.3 },
  { p: [[1.35, 1.65, .25], [1.38, .80, 1.35], [1.16, .05, 1.85], [1.06, -.45, 2.25], [1.28, -.82, 2.45], [1.62, -.90, 2.45]], w: .12, u: 77.1 },
  { p: [[-1.90, 1.10, .40], [-2.06, .25, .95], [-1.90, -.40, 1.45], [-1.60, -.92, 1.80], [-1.10, -1.15, 2.0]], w: .15, u: 113.6 },
];
export class Locks {
  constructor(ch, aim) {
    const hair = ch.parts.Hair, m = hair.mesh, bi = m.skeleton.bones.indexOf(ch.bones.head), n = LOCKS.length * (N + 1) * K; this.ch = ch; this.k = -1; this.x = this.v = 0;
    const g = this.g = new THREE.BufferGeometry(), at = (name, s, A, norm) => { const a = new THREE.BufferAttribute(new A(n * s), s, norm); g.setAttribute(name, a); return a; };
    this.pos = at('position', 3, Float32Array); this.nor = at('normal', 3, Float32Array); this.uv = at('uv', 2, Float32Array); this.ol = at('_ol', 4, Float32Array); const si = at('skinIndex', 4, Uint8Array), sw = at('skinWeight', 4, Float32Array), mt = at('_mat', 4, Uint8Array);
    const src = m.geometry.attributes._mat; for (let i = 0; i < n; i++) { si.setXYZW(i, bi, 0, 0, 0); sw.setXYZW(i, 1, 0, 0, 0); mt.setXYZW(i, src.getX(0), src.getY(0), 0, 0); }
    const ix = []; for (let l = 0; l < LOCKS.length; l++) for (let i = 0; i < N; i++) for (let j = 0; j < K; j++) { const o = l * (N + 1) * K, a = o + i * K + j, b = o + i * K + (j + 1) % K; ix.push(a, b, a + K, b, b + K, a + K); } g.setIndex(ix);
    this.meshes = [hair.twins[0].material, hair.twins[1].material].map(mat => { const t = new THREE.SkinnedMesh(g, mat); t.bind(m.skeleton, m.bindMatrix); t.frustumCulled = false; t.visible = false; t.position.copy(m.position); t.quaternion.copy(m.quaternion); m.parent.add(t); return t; }); this.shape(aim);
  }
  shape(aim) { // from the picture back into the head's rest pose
    const R = new THREE.Quaternion().setFromEuler(new THREE.Euler(aim.rx, aim.ry, aim.rz, 'ZXY')).invert(), h = this.ch.springs.head.head, bl = v => new THREE.Vector3(v[0], -v[2], v[1]).applyQuaternion(R), lens = bl([0, 0, 1]), T = new THREE.Vector3(), W = new THREE.Vector3(), D = new THREE.Vector3(), P = new THREE.Vector3(); this.right = bl([1, 0, 0]); this.base = new Float32Array(this.pos.array.length); this.root = []; let q = 0;
    for (const L of LOCKS) { const c = new THREE.CatmullRomCurve3(L.p.map(v => bl(v).add(h)), false, 'centripetal'); this.root.push(c.getPoint(0));
      for (let i = 0; i <= N; i++) { const s = i / N, w = L.w * Math.min(1, .55 + s * 3) * Math.pow(1 - s, .62) + .004; c.getPoint(s, P); c.getTangent(s, T); W.crossVectors(T, lens).normalize(); D.crossVectors(W, T).normalize();
        for (let j = 0; j < K; j++, q++) { const a = j / K * Math.PI * 2, x = Math.cos(a), y = Math.sin(a), nx = W.clone().multiplyScalar(x * .55).addScaledVector(D, y).normalize(); this.base.set([P.x + W.x * x * w + D.x * y * w * .42, P.y + W.y * x * w + D.y * y * w * .42, P.z + W.z * x * w + D.z * y * w * .42], q * 3); this.nor.setXYZ(q, nx.x, nx.y, nx.z); this.ol.setXYZW(q, nx.x, nx.y, nx.z, .20 * Math.min(1, w * 9)); this.uv.setXY(q, L.u + x * w * .42, s * 3); } } }
    this.nor.needsUpdate = this.ol.needsUpdate = this.uv.needsUpdate = true; this.k = -1;
  }
  // k: 0 tucked away in the hair .. 1 hanging down; push: how hard the head was just knocked
  update(k, dt, push = 0) {
    for (const m of this.meshes) m.visible = k > .01; if (k <= .01) { this.k = -1; return; } this.v += (push * 26 - this.x * 90 - this.v * 7) * dt; this.x += this.v * dt; const p = this.pos.array, b = this.base, r = this.right; let q = 0; this.k = k;
    for (const o of this.root) for (let i = 0; i <= N; i++) { const s = i / N, e = this.x * s * s; for (let j = 0; j < K; j++, q += 3) { p[q] = o.x + (b[q] - o.x) * k + r.x * e; p[q + 1] = o.y + (b[q + 1] - o.y) * k + r.y * e; p[q + 2] = o.z + (b[q + 2] - o.z) * k + r.z * e; } } this.pos.needsUpdate = true;
  }
}
