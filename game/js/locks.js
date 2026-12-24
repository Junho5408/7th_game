// two loose locks of hair for the close shot in the duel: they fall from her temples, past the jaw and curl on the shoulder.
// Built in the hair's own format (rest pose, tied to the head bone), so shading and ink lines are the same as on the rest of her hair.
import * as THREE from 'three';
import { shared } from './toon.js';
const N = 26, K = 10;
// points as seen in the shot, measured from the head joint: x right, y up, z towards the lens; then the width along the way
const LOCKS = [
  // the locks by her near cheek, traced from the picture and kept in the head's own rest pose: centre line and half width, ending in points
  { r: [[1.322, -0.38, 0.102, 0.198], [1.64, -0.865, -0.398, 0.281], [1.887, -1.277, -0.87, 0.293], [2.048, -1.557, -1.21, 0.226], [2.063, -1.759, -1.477, 0.167], [2.046, -1.92, -1.7, 0.129], [2.085, -1.965, -1.9, 0.099], [2.215, -1.864, -2.039, 0.066], [2.346, -1.737, -2.197, 0.036], [2.434, -1.637, -2.41, 0.003]], u: 40.3 },
  { r: [[1.395, -0.877, -0.424, 0.084], [1.65, -1.347, -0.856, 0.094], [1.822, -1.751, -1.233, 0.086], [1.841, -1.99, -1.522, 0.067], [1.839, -2.098, -1.743, 0.045], [1.878, -2.144, -1.946, 0.024], [1.922, -2.12, -2.142, 0.003]], u: 60.0 },
  { r: [[1.643, -0.239, 0.09, 0.148], [1.937, -0.738, -0.304, 0.134], [2.164, -1.156, -0.614, 0.09], [2.207, -1.398, -0.84, 0.043], [2.133, -1.537, -1.004, 0.003]], u: 79.7 },
  { r: [[0.959, 0.359, 0.041, 0.207], [1.341, -0.003, -0.413, 0.235], [1.782, -0.378, -0.814, 0.202], [1.94, -0.53, -1.17, 0.138], [1.921, -0.629, -1.427, 0.064], [1.819, -0.729, -1.634, 0.003]], u: 99.4 },
  { p: [[-1.90, 1.10, .40], [-2.06, .25, .95], [-1.90, -.40, 1.45], [-1.60, -.92, 1.80], [-1.10, -1.15, 2.0]], w: .15, u: 113.6 },
  // her fringe for this shot, each point with its half width: blunt strips over the brow, then long strands sweeping round the full cheek
  // FRINGE
  // END
  { r: [[-0.834, -1.293, 2.031, 0.136], [-0.394, -1.687, 1.339, 0.119], [-0.151, -1.915, 0.748, 0.091], [-0.013, -2.028, 0.238, 0.026]], u: 9.7 },
  { r: [[-0.104, -1.397, 2.016, 0.265], [0.222, -1.762, 1.254, 0.271], [0.369, -1.909, 0.72, 0.211], [0.451, -2, 0.263, 0.14]], u: 32.8, blunt: 1 },
  { r: [[0.4, -1.306, 1.893, 0.117], [0.6, -1.562, 1.414, 0.128], [0.735, -1.751, 0.785, 0.152], [0.776, -1.827, 0.309, 0.114]], u: 55.9, blunt: 1 },
  { r: [[0.644, -1.169, 1.823, 0.078], [0.831, -1.436, 1.35, 0.083], [0.945, -1.614, 0.764, 0.082], [0.967, -1.719, 0.284, 0.057]], u: 79.0, blunt: 1 },
  { r: [[0.517, -1.196, 2.055, 0.144], [0.811, -1.374, 1.544, 0.167], [1.082, -1.461, 1.132, 0.152], [1.282, -1.442, 0.83, 0.138], [1.453, -1.354, 0.565, 0.138], [1.574, -1.202, 0.313, 0.101]], u: 102.1 },
  { r: [[1.205, -0.974, 1.544, 0.18], [1.461, -1.187, 0.993, 0.177], [1.679, -1.37, 0.398, 0.162], [1.77, -1.48, -0.046, 0.13], [1.805, -1.578, -0.401, 0.092], [1.742, -1.676, -0.664, 0.049], [1.654, -1.759, -0.799, 0.006]], u: 125.2 },
];
// and the ones that hang there while she sulks: four blades, the longest down over the shoulder
const BLADES = [
  { r: [[1.672, -0.382, 0.852, 0.17], [1.984, -0.897, 0.23, 0.24], [2.258, -1.322, -0.443, 0.26], [2.46, -1.666, -1.089, 0.224], [2.539, -1.887, -1.598, 0.166], [2.498, -2.039, -2.019, 0.11], [2.352, -2.177, -2.412, 0.051], [2.152, -2.273, -2.688, 0.004]], u: 33.1 },
  { r: [[1.549, -0.67, 0.48, 0.126], [1.864, -1.186, -0.169, 0.123], [2.168, -1.593, -0.75, 0.113], [2.312, -1.84, -1.228, 0.087], [2.333, -2.019, -1.595, 0.059], [2.222, -2.135, -1.875, 0.028], [2.053, -2.212, -2.057, 0.004]], u: 52.8 },
  { r: [[1.511, -0.873, 0.857, 0.092], [1.741, -1.194, 0.376, 0.099], [1.863, -1.389, -0.002, 0.085], [1.856, -1.52, -0.303, 0.061], [1.777, -1.62, -0.525, 0.032], [1.625, -1.688, -0.673, 0.004]], u: 72.5 },
  { r: [[1.482, 0.157, 0.405, 0.174], [1.92, -0.364, -0.232, 0.195], [2.225, -0.713, -0.751, 0.163], [2.37, -0.848, -1.172, 0.108], [2.406, -0.91, -1.481, 0.05], [2.323, -0.957, -1.709, 0.004]], u: 92.2 },
];
// the long blunt fringe that hides one eye while she grumbles
const VEIL = [
  { r: [[-0.472, -0.741, 1.997, 0.17], [-0.558, -1.225, 1.439, 0.201], [-0.671, -1.616, 0.729, 0.199], [-0.748, -1.805, 0.224, 0.165], [-0.794, -1.92, -0.141, 0.14]], u: 12.3, blunt: 1 },
  { r: [[-0.082, -0.849, 1.964, 0.337], [-0.095, -1.32, 1.364, 0.432], [-0.161, -1.667, 0.65, 0.461], [-0.229, -1.83, 0.094, 0.443], [-0.258, -1.956, -0.302, 0.418]], u: 32.0, blunt: 1 },
  { r: [[0.402, -0.829, 1.911, 0.168], [0.487, -1.312, 1.263, 0.198], [0.451, -1.62, 0.545, 0.197], [0.393, -1.767, 0.072, 0.18], [0.342, -1.857, -0.258, 0.155]], u: 51.7, blunt: 1 },
  { r: [[0.675, -0.762, 1.86, 0.134], [0.762, -1.224, 1.211, 0.165], [0.721, -1.488, 0.572, 0.148], [0.654, -1.63, 0.149, 0.098], [0.577, -1.734, -0.16, 0.033]], u: 71.4 },
];
const SETS = [LOCKS, BLADES, VEIL], FACE = [[0.646, -0.762, 0.05], [0.357, -0.932, 0.066], [0.263, -0.952, 0.158]]; // which way the lens was, seen from the head
// the playing card that swings from her other ear: it hangs out past her hair on a silver strap. Origin: where the strap leaves the hair
const CARD = [-2.10, 1.24, .55];
const earring = () => {
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#e9dde2'; x.fillRect(0, 0, 256, 256); x.fillStyle = '#a3142c';
  for (const [a, b] of [[34, 34], [222, 222]]) { x.beginPath(); x.moveTo(a, b - 20); x.lineTo(a + 14, b); x.lineTo(a, b + 20); x.lineTo(a - 14, b); x.fill(); }
  x.save(); x.translate(128, 128); x.rotate(-.62); x.scale(1.12, 1.12); x.beginPath(); x.moveTo(-58, -50); x.quadraticCurveTo(-28, -30, 0, -38); x.quadraticCurveTo(28, -30, 58, -50); x.quadraticCurveTo(62, 26, 0, 66); x.quadraticCurveTo(-62, 26, -58, -50); x.fill();
  x.strokeStyle = '#e9dde2'; x.lineWidth = 8; x.lineCap = 'round'; for (const s of [-1, 1]) { x.beginPath(); x.moveTo(s * 40, -20); x.quadraticCurveTo(s * 26, -16, s * 14, 2); x.stroke(); } x.beginPath(); x.moveTo(-18, 38); x.quadraticCurveTo(0, 14, 18, 38); x.stroke(); x.restore();
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 4; const g = new THREE.Group(), geo = new THREE.PlaneGeometry(1, 1, 10, 10), p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const u = p.getX(i) + p.getY(i); p.setZ(i, -.16 * u * u); }
  const ink = new THREE.MeshBasicMaterial({ color: 0x33222c, side: THREE.DoubleSide }), leaf = new THREE.Group(); leaf.add(new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map, side: THREE.DoubleSide }))); const rim = new THREE.Mesh(geo, ink); rim.scale.set(1.045, 1.045, 1); rim.position.z = -.012; leaf.add(rim); leaf.position.set(-.76, -.98, 0); leaf.rotation.z = -.72; leaf.scale.set(.82, .94, 1); g.add(leaf);
  const path = new THREE.CatmullRomCurve3([[.30, .10, -.45], [-.10, .13, 0], [-.50, -.02, .02], [-.84, -.38, 0]].map(v => new THREE.Vector3(...v))), strap = (r, m, z) => { const t = new THREE.Mesh(new THREE.TubeGeometry(path, 20, r, 6), m); t.scale.z = .3; t.position.z = z; g.add(t); }; strap(.062, new THREE.MeshBasicMaterial({ color: 0xb9adb4 }), .01); strap(.085, ink, -.05); g.visible = false; return g;
};
const wide = (q, s) => { const f = s * (q.length - 1), i = Math.min(q.length - 2, Math.floor(f)), u = f - i; return q[i][3] + (q[i + 1][3] - q[i][3]) * u * u * (3 - 2 * u); };
export class Locks {
  constructor(ch, aim, scene, set = 0) { this.list = SETS[set]; const sulk = this.sulk = set;
    const hair = ch.parts.Hair, m = hair.mesh, bi = m.skeleton.bones.indexOf(ch.bones.head), n = this.list.length * (N + 1) * K; this.ch = ch; this.k = -1; this.x = this.v = 0;
    const g = this.g = new THREE.BufferGeometry(), at = (name, s, A, norm) => { const a = new THREE.BufferAttribute(new A(n * s), s, norm); g.setAttribute(name, a); return a; };
    this.pos = at('position', 3, Float32Array); this.nor = at('normal', 3, Float32Array); this.uv = at('uv', 2, Float32Array); this.ol = at('_ol', 4, Float32Array); const si = at('skinIndex', 4, Uint8Array), sw = at('skinWeight', 4, Float32Array), mt = at('_mat', 4, Uint8Array);
    const src = m.geometry.attributes._mat; for (let i = 0; i < n; i++) { si.setXYZW(i, bi, 0, 0, 0); sw.setXYZW(i, 1, 0, 0, 0); mt.setXYZW(i, src.getX(0), src.getY(0), 0, 0); }
    const ix = []; for (let l = 0; l < this.list.length; l++) for (let i = 0; i < N; i++) for (let j = 0; j < K; j++) { const o = l * (N + 1) * K, a = o + i * K + j, b = o + i * K + (j + 1) % K; ix.push(a, b, a + K, b, b + K, a + K); } g.setIndex(ix);
    this.meshes = [hair.twins[0].material, hair.twins[1].material].map(mat => { const t = new THREE.SkinnedMesh(g, mat); t.bind(m.skeleton, m.bindMatrix); t.frustumCulled = false; t.visible = false; t.position.copy(m.position); t.quaternion.copy(m.quaternion); m.parent.add(t); return t; }); this.shape(aim); if (!sulk) { this.card = earring(); scene.add(this.card); }
  }
  shape(aim) { // from the picture back into the head's rest pose
    const R = new THREE.Quaternion().setFromEuler(new THREE.Euler(aim.rx, aim.ry, aim.rz, 'ZXY')).invert(), h = this.ch.springs.head.head, bl = v => new THREE.Vector3(v[0], -v[2], v[1]).applyQuaternion(R), lens = bl([0, 0, 1]), T = new THREE.Vector3(), W = new THREE.Vector3(), D = new THREE.Vector3(), P = new THREE.Vector3(); this.right = bl([1, 0, 0]); this.base = new Float32Array(this.pos.array.length); this.root = []; let q = 0;
    const away = lens.clone(); for (const L of this.list) { L.q ||= L.r; lens.copy(L.r ? new THREE.Vector3(...FACE[this.sulk]) : away); const c = new THREE.CatmullRomCurve3((L.p || L.q).map(v => L.r ? new THREE.Vector3(...v) : bl(v).add(h)), false, 'centripetal'); this.root.push(c.getPoint(0));
      for (let i = 0; i <= N; i++) { const s = L.blunt ? Math.min(1, i / (N - 1)) : i / N, w = L.q ? (L.blunt && i === N ? .004 : wide(L.q, s) * (L.r ? .03 + .97 * Math.min(1, s / .30) ** .8 : 1)) : L.w * Math.min(1, .55 + s * 3) * Math.pow(1 - s, .62) + .004, flat = L.q ? .16 : .42; c.getPoint(s, P); c.getTangent(s, T); W.crossVectors(T, lens).normalize(); D.crossVectors(W, T).normalize();
        for (let j = 0; j < K; j++, q++) { const a = j / K * Math.PI * 2, x = Math.cos(a), y = Math.sin(a), nx = W.clone().multiplyScalar(x * (L.q ? .30 : .55)).addScaledVector(D, y).normalize(); this.base.set([P.x + W.x * x * w + D.x * y * w * flat, P.y + W.y * x * w + D.y * y * w * flat, P.z + W.z * x * w + D.z * y * w * flat], q * 3); this.nor.setXYZ(q, nx.x, nx.y, nx.z); this.ol.setXYZW(q, nx.x, nx.y, nx.z, .20 * Math.min(1, w * 9)); this.uv.setXY(q, L.u + x * w * .42, s * 3); } } }
    this.nor.needsUpdate = this.ol.needsUpdate = this.uv.needsUpdate = true; this.k = -1;
  }
  // k: 0 tucked away in the hair .. 1 hanging down; push: how hard the head was just knocked
  update(k, dt, push = 0) {
    for (const m of this.meshes) m.visible = k > .01; if (!this.sulk) { shared.uHush.value = k > .01 ? k : 0; this.card.visible = k > .01; } if (k <= .01) { this.k = -1; return; } this.v += (push * 26 - this.x * 90 - this.v * 7) * dt; this.x += this.v * dt; const p = this.pos.array, b = this.base, r = this.right; let q = 0; this.k = k;
    if (this.card) { const h = this.ch.bones.head.matrixWorld.elements; const o = 1 - k; this.card.position.set(h[12] + CARD[0] + o * 2.1, h[13] + CARD[1] + o * .3, h[14] + CARD[2] - o * 2.6); this.card.rotation.set(0, this.x * .5, this.x * .55 - o * .9); /* swings out from behind her head */ }
    for (const o of this.root) for (let i = 0; i <= N; i++) { const s = i / N, e = this.x * s * s; for (let j = 0; j < K; j++, q += 3) { p[q] = o.x + (b[q] - o.x) * k + r.x * e; p[q + 1] = o.y + (b[q + 1] - o.y) * k + r.y * e; p[q + 2] = o.z + (b[q + 2] - o.z) * k + r.z * e; } } this.pos.needsUpdate = true;
  }
}
