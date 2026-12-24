// two loose locks of hair for the close shot in the duel: they fall from her temples, past the jaw and curl on the shoulder.
// Built in the hair's own format (rest pose, tied to the head bone), so shading and ink lines are the same as on the rest of her hair.
import * as THREE from 'three';
import { shared } from './toon.js';
const N = 26, K = 10;
// points as seen in the shot, measured from the head joint: x right, y up, z towards the lens; then the width along the way
const LOCKS = [
  // the locks by her near cheek, traced from the picture and kept in the head's own rest pose: centre line and half width, ending in points
  { r: [[1.628, -0.56, -0.03, 0.196], [1.789, -1.049, -0.591, 0.278], [1.896, -1.457, -1.111, 0.289], [1.96, -1.731, -1.481, 0.223], [1.905, -1.91, -1.756, 0.165], [1.832, -2.046, -1.98, 0.128], [1.837, -2.081, -2.183, 0.098], [1.962, -1.993, -2.331, 0.065], [2.09, -1.879, -2.496, 0.036], [2.165, -1.779, -2.711, 0.003]], u: 40.3 },
  { r: [[1.546, -1.017, -0.583, 0.083], [1.656, -1.485, -1.067, 0.093], [1.705, -1.879, -1.482, 0.085], [1.645, -2.093, -1.781, 0.066], [1.596, -2.181, -2.002, 0.045], [1.6, -2.216, -2.208, 0.024], [1.621, -2.184, -2.405, 0.003]], u: 60.0 },
  { r: [[1.961, -0.477, -0.079, 0.146], [2.11, -0.984, -0.535, 0.132], [2.218, -1.408, -0.894, 0.089], [2.189, -1.633, -1.134, 0.042], [2.072, -1.743, -1.291, 0.003]], u: 79.7 },
  { r: [[1.395, 0.23, 0.005, 0.205], [1.644, -0.154, -0.514, 0.232], [1.955, -0.564, -0.99, 0.199], [2.035, -0.712, -1.369, 0.137], [1.967, -0.784, -1.623, 0.063], [1.825, -0.847, -1.815, 0.003]], u: 99.4 },
  { p: [[-1.90, 1.10, .40], [-2.06, .25, .95], [-1.90, -.40, 1.45], [-1.60, -.92, 1.80], [-1.10, -1.15, 2.0]], w: .15, u: 113.6 },
  // her fringe for this shot, each point with its half width: blunt strips over the brow, then long strands sweeping round the full cheek
  // FRINGE
  { q: [[-1.363,3.42,0.674,0.045], [-1.468,2.938,1.032,0.197], [-1.493,2.468,1.306,0.294], [-1.512,2.036,1.315,0.334], [-1.42,1.701,1.295,0.343], [-1.368,1.456,1.309,0.33]], u: 12.3, blunt: 1 },
  { q: [[-0.965,3.407,0.904,0.022], [-0.901,2.927,1.343,0.112], [-0.804,2.464,1.649,0.17], [-0.733,2.038,1.676,0.191], [-0.658,1.694,1.662,0.179]], u: 15.1, blunt: 1 },
  { q: [[-0.629,3.308,1.109,0.022], [-0.542,2.876,1.424,0.073], [-0.436,2.455,1.667,0.11], [-0.356,2.072,1.686,0.127], [-0.292,1.797,1.683,0.115]], u: 18.7, blunt: 1 },
  { q: [[-0.573,3.525,1.035,0.031], [-0.221,2.996,1.419,0.15], [0.107,2.521,1.548,0.222], [0.41,2.007,1.665,0.238], [0.645,1.489,1.666,0.204], [0.773,1.014,1.674,0.141], [0.779,0.661,1.616,0.073], [0.677,0.355,1.581,0.009]], u: 22.4 },
  { q: [[0.075,3.203,1.07,0.031], [0.383,2.634,1.305,0.156], [0.701,2.076,1.524,0.223], [0.952,1.467,1.521,0.198], [1.09,0.895,1.476,0.138], [1.116,0.55,1.512,0.069], [1.037,0.245,1.604,0.009]], u: 27.9 },
  // END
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
const SETS = [LOCKS, BLADES, VEIL], FACE = [[0.501, -0.861, -0.086], [0.357, -0.932, 0.066], [0.263, -0.952, 0.158]]; // which way the lens was, seen from the head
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
