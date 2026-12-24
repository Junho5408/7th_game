// The stage: sky, floor, floating cards, training dummies and hit effects.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { LIGHT, SHADOW_GLSL, shared } from './toon.js';
export const STAGE_R = 420;
const C = h => new THREE.Color(h);
const TAIL = '\n#include <colorspace_fragment>\n';
const HASH = `float hh(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hh(i), hh(i+vec2(1,0)), f.x), mix(hh(i+vec2(0,1)), hh(i+vec2(1,1)), f.x), f.y); }`;

export function makeSky() {
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { t: { value: 0 } },
    vertexShader: 'varying vec3 d; void main(){ d = position; vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }',
    fragmentShader: `varying vec3 d; uniform float t; ${HASH}
    void main(){ vec3 n = normalize(d); float y = n.y; float a = atan(n.z, n.x);
      vec3 c = mix(vec3(.030,.034,.115), vec3(.012,.008,.040), smoothstep(.1, .8, y));
      float neb = vn(n.xz * 3.1 + y * 4. + 9.) * .6 + vn(n.zx * 6.3 - y * 8. + 31.) * .4; c += vec3(.10,.045,.17) * smoothstep(.45, .95, neb) * smoothstep(-.05, .2, y);
      float up = smoothstep(-.012, .004, y); c += vec3(.050,.050,.26) * exp(-max(y, 0.) * 5.5) * up + vec3(.42,.36,.85) * exp(-max(y, 0.) * 38.) * up * .75; c = mix(vec3(.010,.008,.035), c, smoothstep(-.10, -.005, y));
      vec2 g = vec2(a * 60., asin(clamp(y,-1.,1.)) * 60.), id = floor(g), f = fract(g) - .5; float r = hh(id); vec2 o = (vec2(hh(id + 3.1), hh(id + 7.7)) - .5) * .6;
      c += vec3(.9,.92,1.) * step(.93, r) * smoothstep(.13 * (r - .9) * 12., 0., length(f - o)) * smoothstep(.02, .15, y) * (.6 + .4 * sin(t * 2. + r * 400.));
      gl_FragColor = vec4(c, 1.); ${TAIL} }` });
  const s = new THREE.Mesh(new THREE.SphereGeometry(100, 48, 24), m); s.frustumCulled = false; s.renderOrder = -10; return s;
}

export function makeFloor(blobs) {
  const m = new THREE.ShaderMaterial({ uniforms: { ...shared, uBlob: { value: blobs }, t: { value: 0 } }, defines: { NB: blobs.length },
    vertexShader: 'varying vec3 w; void main(){ vec4 p = modelMatrix * vec4(position, 1.); w = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
    fragmentShader: `varying vec3 w; uniform vec3 uBlob[NB]; uniform float t; ${SHADOW_GLSL} ${HASH}
    float line(float x, float hw){ float f = fwidth(x) + 1e-4; return smoothstep(hw + f, hw, abs(x)) * hw / (hw + f * .5); }
    float dia(vec2 p, vec2 s){ return abs(p.x) / s.x + abs(p.y) / s.y - 1.; }
    void main(){ float r = length(w.xz), a = atan(w.z, w.x);
      vec2 q = vec2(w.x / 40. + w.z / 64., w.x / 40. - w.z / 64.), id = floor(q), f = fract(q); float chk = mod(id.x + id.y, 2.), far = clamp(1. - fwidth(q.x) * 1.6, 0., 1.);
      vec3 c = mix(vec3(.044,.042,.108), mix(vec3(.028,.027,.076), vec3(.060,.056,.140), chk), far); c *= .94 + .10 * hh(id) * far;
      vec2 e = min(f, 1. - f); c = mix(c, vec3(.012,.011,.036), .8 * smoothstep(.012 + fwidth(q.x), .012, min(e.x, e.y)) * far);
      vec3 gold = vec3(.50,.33,.13); c = mix(c, gold, max(line(r - 96., .55), max(line(r - 91., .22), line(r - 404., 1.2))) * .9);
      float n = 28., sa = (fract(a / 6.2831853 * n) - .5) * 6.2831853 / n * 111.; float d1 = dia(vec2(sa, r - 111.), vec2(5., 9.)), fw = fwidth(r) / 5. + .01; c = mix(c, vec3(.30,.014,.034), smoothstep(fw, -fw, d1) * .9);
      float d2 = dia(w.xz, vec2(17., 27.)); fw = fwidth(d2) + .001; c = mix(c, vec3(.24,.012,.030), smoothstep(fw, -fw, d2) * .9); c = mix(c, gold, line(dia(w.xz, vec2(20., 31.8)), .012) * .9);
      c += vec3(.055,.045,.20) * smoothstep(140., 420., r) * .7; float g = exp(-abs(r - 418.) * .16); c += vec3(.55,.45,1.) * g * .7;
      float s = covered(w, 1., 400., 1.8); for (int i = 0; i < NB; i++) { vec2 o = w.xz - uBlob[i].xy - vec2(-.05, -.9) * uBlob[i].z * .35; s = max(s, uBlob[i].z > 0. ? smoothstep(1.18, .92, length(o * vec2(1., .72)) / uBlob[i].z) : 0.); }
      c = mix(c, c * vec3(.26,.24,.36), s);
      gl_FragColor = vec4(c, 1.); ${TAIL} }` });
  const f = new THREE.Mesh(new THREE.CircleGeometry(STAGE_R, 128), m); f.rotation.x = -Math.PI / 2; return f;
}

const paint = (g, c) => { const n = g.attributes.position.count, a = new Float32Array(n * 3), k = C(c); for (let i = 0; i < n; i++) a.set([k.r, k.g, k.b], i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); g.deleteAttribute('uv'); return g.index ? g.toNonIndexed() : g; };
const DITHER = 'uniform float fade; void ghost(){ ivec2 q = ivec2(gl_FragCoord.xy) & 3; int m = (q.x ^ q.y) & 1, k = ((q.y & 1) | (m << 1)) << 2 | ((q.y >> 1) & 1) | ((((q.x ^ q.y) >> 1) & 1) << 1); if (float(k) + .5 < fade * 16.) discard; }\n';
const propMat = () => new THREE.ShaderMaterial({ uniforms: { uLight: shared.uLight, hit: { value: 0 }, fade: { value: 0 } }, vertexShader: 'attribute vec3 color; varying vec3 c, n; void main(){ c = color; n = mat3(modelMatrix) * normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: `${DITHER}varying vec3 c, n; uniform vec3 uLight; uniform float hit; void main(){ ghost(); float l = smoothstep(-.02, .05, dot(normalize(n), uLight)); vec3 k = mix(c * vec3(.52,.44,.66) + vec3(.01,.008,.02), c, l); gl_FragColor = vec4(mix(k, vec3(1.), hit), 1.); ${TAIL} }` });
const propLine = fade => new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { fade }, vertexShader: 'void main(){ vec4 p = modelMatrix * vec4(position, 1.); p.xyz += normalize(mat3(modelMatrix) * normal) * clamp(distance(p.xyz, cameraPosition) * .0014, .08, .35); gl_Position = projectionMatrix * viewMatrix * p; }', fragmentShader: `${DITHER}void main(){ ghost(); gl_FragColor = vec4(.018,.012,.030,1.); ${TAIL} }` });

function dummyGeometry() {
  const P = [], at = (g, x, y, z, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(sx, sy, sz)));
  const curve = new THREE.SplineCurve([[0, 0], [3.4, .25], [6, 1.4], [7.6, 3.6], [8, 6.2], [7.4, 9], [6.1, 11.4], [5, 13]].map(p => new THREE.Vector2(...p))), body = curve.getPoints(40).map(p => p.setX(Math.max(0, p.x))), radius = y => { for (let i = 1; i < body.length; i++) if (y <= body[i].y) { const a = body[i - 1], b = body[i]; return a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y); } return 5; };
  // a diamond painted on the curved body
  const patch = (a, w, h, col) => { const g = new THREE.PlaneGeometry(1, 1, 8, 8), p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) { const u = p.getX(i) - p.getY(i), v = p.getX(i) + p.getY(i), y = 6.2 + v * h, r = radius(y) + .07, t = a + u * w / r; p.setXYZ(i, Math.sin(t) * r, y, Math.cos(t) * r); n.setXYZ(i, Math.sin(t), (6.2 - y) * .12, Math.cos(t)); } return paint(g, col); };
  P.push(paint(new THREE.LatheGeometry(body, 56), '#c8202c'));
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2 + .39; P.push(patch(a, 1.5, 2.8, i % 2 ? '#f6f1f4' : '#1d1a22')); }
  P.push(paint(at(new THREE.TorusGeometry(5.1, .75, 10, 40), 0, 12.9, 0, Math.PI / 2), '#f6f1f4'));
  P.push(paint(at(new THREE.SphereGeometry(5.7, 36, 24), 0, 17.4, 0, 0, 0, 0, 1, .93, .96), '#f3eef2'));
  for (const s of [-1, 1]) { P.push(paint(at(new THREE.CapsuleGeometry(1.35, 6.2, 6, 16), s * 2.7, 25.6, -.3, -.08, 0, -s * .2, 1, 1, .6), s < 0 ? '#2a2630' : '#f3eef2')); P.push(paint(at(new THREE.CapsuleGeometry(.68, 4.8, 6, 12), s * 2.72, 25.5, .42, -.08, 0, -s * .2, 1, 1, .4), '#ef9aa4')); P.push(paint(at(new THREE.SphereGeometry(.72, 16, 12), s * 2.1, 18, 5.02, 0, 0, 0, 1, 1.35, .5), '#1d1a22')); P.push(paint(at(new THREE.SphereGeometry(1.05, 16, 12), s * 3.3, 16.1, 4.45, 0, s * .6, 0, 1, .6, .3), '#f3a9b0')); P.push(paint(at(new THREE.ConeGeometry(1.5, 3, 4), s * 1.6, 12.7, 5.7, 0, 0, s * Math.PI / 2, 1, 1, .5), '#3aa9d0')); }
  P.push(paint(at(new THREE.SphereGeometry(.42, 12, 8), 0, 16.9, 5.5), '#c8202c')); P.push(paint(at(new THREE.SphereGeometry(.85, 16, 12), 0, 12.7, 6.1), '#d8ad55'));
  return mergeGeometries(P.map(g => { for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(k)) g.deleteAttribute(k); return g; }));
}
let DG;
export class Dummy {
  constructor(scene, x, z, blob) {
    DG ||= dummyGeometry(); this.g = new THREE.Group(); this.mat = propMat(); this.g.add(new THREE.Mesh(DG, this.mat), new THREE.Mesh(DG, propLine(this.mat.uniforms.fade))); scene.add(this.g); this.blob = blob; this.home = new THREE.Vector3(x, 0, z); this.radius = 8; this.maxHp = 6000;
    this.bar = new THREE.Mesh(new THREE.PlaneGeometry(13, 1), new THREE.ShaderMaterial({ transparent: true, depthTest: false, uniforms: { v: { value: 1 }, o: { value: 0 } }, vertexShader: 'varying vec2 u; void main(){ u = uv; vec4 c = viewMatrix * modelMatrix * vec4(0.,0.,0.,1.); c.xy += position.xy; gl_Position = projectionMatrix * c; }', fragmentShader: `varying vec2 u; uniform float v, o; void main(){ vec3 c = u.x < v ? vec3(.83,.06,.09) : vec3(.03,.025,.05); float e = step(.02, u.x) * step(u.x, .98) * step(.22, u.y) * step(u.y, .78); gl_FragColor = vec4(mix(vec3(.01), c, e), o * .92); ${TAIL} }` })); this.bar.renderOrder = 20; scene.add(this.bar); this.reset(true);
  }
  reset(first) { this.hp = this.maxHp; this.pos = this.home.clone(); this.vel = new THREE.Vector3(); this.tilt = new THREE.Vector2(); this.om = new THREE.Vector2(); this.dead = 0; this.pop = first ? 1 : 0; this.flash = 0; this.seen = 0; this.g.visible = true; this.spin = Math.atan2(-this.home.x, -this.home.z); }
  hit(dir, power, dmg) { if (this.dead) return false; this.hp -= dmg; this.flash = 1; this.seen = 4; this.vel.addScaledVector(dir, power * 32); this.om.x += dir.z * power * 5.5; this.om.y += -dir.x * power * 5.5; if (this.hp <= 0) { this.dead = .001; this.vel.addScaledVector(dir, 90); this.vel.y = 85; } return true; }
  // see-through while it stands between the camera and the character
  veil(cam, target, dt) { const a = target.clone().sub(cam), l = a.length(), o = this.pos.clone().setY(this.pos.y + 15).sub(cam), u = o.dot(a) / l, off = o.addScaledVector(a, -u / l).length(), f = this.mat.uniforms.fade; f.value += ((u > -8 && u < l - 4 && off < 14 ? .78 : 0) - f.value) * (1 - Math.exp(-10 * dt)); if (f.value < .01) f.value = 0; }
  update(dt) {
    this.flash = Math.max(0, this.flash - dt * 7); this.seen = Math.max(0, this.seen - dt); this.pop = Math.min(1, this.pop + dt * 3);
    let gone = false;
    if (this.dead) { this.dead += dt; this.vel.y -= 190 * dt; this.pos.addScaledVector(this.vel, dt); this.spin += dt * 14; this.tilt.x += dt * 7; if (this.pos.y < 0 && this.vel.y < 0 && this.g.visible) { this.pos.y = 0; this.g.visible = false; gone = true; } if (this.dead > 3.2) this.reset(); }
    else { this.pos.addScaledVector(this.vel, dt); this.vel.multiplyScalar(Math.exp(-6 * dt)); this.vel.addScaledVector(this.home.clone().sub(this.pos), dt * .8);
      this.om.addScaledVector(this.tilt, -62 * dt).multiplyScalar(Math.exp(-1.9 * dt)); this.tilt.addScaledVector(this.om, dt).clampLength(0, 1.15); }
    const p = 1 - Math.pow(1 - this.pop, 3) * Math.cos(this.pop * 9); this.g.position.copy(this.pos); this.g.rotation.set(this.tilt.x, 0, this.tilt.y); this.g.rotateY(this.spin); this.g.scale.set(p, p * (1 + this.flash * .06), p); this.mat.uniforms.hit.value = this.flash * .42;
    this.blob.set(this.pos.x, this.pos.z, this.g.visible ? 7.4 * p / (1 + this.pos.y * .02) : 0); this.bar.position.set(this.pos.x, this.pos.y + 34, this.pos.z); this.bar.material.uniforms.v.value = Math.max(0, this.hp / this.maxHp); this.bar.material.uniforms.o.value = this.dead ? 0 : Math.min(1, this.seen * 2); this.bar.visible = this.seen > 0; return gone;
  }
}

const SUITS = ['♥', '♦', '♠', '♣'];
export class Cards {   // big playing cards drifting beyond the rim
  constructor(scene) {
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 176; const x = cv.getContext('2d');
    SUITS.forEach((s, i) => { const X = i * 128, red = i < 2; x.fillStyle = i === 2 ? '#26222e' : '#f7f3f6'; x.fillRect(X, 0, 128, 176); x.strokeStyle = red ? '#c2212d' : i === 2 ? '#c9a45a' : '#26222e'; x.lineWidth = 3; x.strokeRect(X + 9, 9, 110, 158); x.fillStyle = red ? '#c2212d' : i === 2 ? '#f7f3f6' : '#26222e'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = '78px serif'; x.fillText(s, X + 64, 92); x.font = 'bold 20px serif'; x.fillText('AKQJ'[i], X + 24, 28); });
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; this.n = 34; const g = new THREE.PlaneGeometry(26, 36); g.setAttribute('kind', new THREE.InstancedBufferAttribute(new Float32Array(this.n).map((_, i) => i % 4), 1));
    this.m = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { map: { value: t } }, vertexShader: 'attribute float kind; varying vec2 u; void main(){ u = vec2((uv.x + kind) / 4., uv.y); gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.); }', fragmentShader: `varying vec2 u; uniform sampler2D map; void main(){ vec3 c = texture2D(map, u).rgb; if (!gl_FrontFacing) { vec2 q = vec2(fract(u.x * 4.), u.y), e = min(q, 1. - q) * vec2(26., 36.); vec2 d = vec2(q.x * 5. + q.y * 7., q.x * 5. - q.y * 7.), f = abs(fract(d) - .5); float w = fwidth(d.x), b = min(e.x, e.y), z = fwidth(b); c = mix(vec3(.26,.014,.034), vec3(.42,.035,.06), smoothstep(.0, w, .26 - max(f.x, f.y))); c = mix(c, vec3(.62,.42,.16), smoothstep(.30 + z, .30, abs(b - 2.2))); c = mix(vec3(.88,.84,.86), c, smoothstep(1.2 - z, 1.2 + z, b)); } gl_FragColor = vec4(mix(c * vec3(.62,.58,.78), vec3(.10,.08,.24), .28), 1.); ${TAIL} }` }), this.n); this.m.frustumCulled = false; scene.add(this.m);
    this.o = Array.from({ length: this.n }, (_, i) => { const r = Math.sin(i * 91.7) * .5 + .5, q = Math.sin(i * 37.1) * .5 + .5; return { a: i / this.n * Math.PI * 2 + r * .2, d: 470 + r * 190, h: 20 + q * 210, s: .8 + r * 1.3, p: r * 9, w: .15 + q * .35 }; }); this.d = new THREE.Object3D();
  }
  update(t) { this.o.forEach((o, i) => { const a = o.a + t * .006; this.d.position.set(Math.cos(a) * o.d, o.h + Math.sin(t * .5 + o.p) * 6, Math.sin(a) * o.d); this.d.rotation.set(Math.sin(t * .3 + o.p) * .35, t * o.w + o.p, .3 * Math.sin(o.p)); this.d.scale.setScalar(o.s); this.d.updateMatrix(); this.m.setMatrixAt(i, this.d.matrix); }); this.m.instanceMatrix.needsUpdate = true; }
}

export class Fx {
  constructor(scene) {
    const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 128; const x = cv.getContext('2d'); x.fillStyle = '#fff'; x.strokeStyle = '#fff';
    const cell = (i, f) => { x.save(); x.translate(i * 128 + 64, 64); f(); x.restore(); };
    cell(0, () => { x.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, r = i % 2 ? 9 : 58; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.fill(); });
    cell(1, () => { const g = x.createRadialGradient(0, 0, 0, 0, 0, 60); g.addColorStop(0, '#fff'); g.addColorStop(.35, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(-64, -64, 128, 128); });
    SUITS.forEach((s, i) => cell(2 + i, () => { x.font = '116px serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(s, 0, 6); }));
    cell(6, () => { x.lineWidth = 5; x.beginPath(); x.arc(0, 0, 52, 0, 7); x.stroke(); });
    cell(7, () => { x.beginPath(); x.roundRect(-46, 2, 22, 48, 5); x.fill(); x.beginPath(); x.roundRect(-18, -6, 58, 56, 14); x.fill(); x.beginPath(); x.roundRect(-14, -54, 24, 66, 11); x.fill(); });
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.NoColorSpace; const N = this.N = 420, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.a = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4); this.b = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4); this.c = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4); g.setAttribute('pa', this.a); g.setAttribute('pb', this.b); g.setAttribute('pc', this.c); g.instanceCount = 0;
    const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { map: { value: tex } }, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      vertexShader: 'attribute vec4 pa, pb, pc; varying vec2 u; varying vec4 k; varying float ad; void main(){ u = vec2((uv0().x + pb.y) / 8., uv0().y); k = pc; ad = pb.z; float s = sin(pb.x), c = cos(pb.x); vec4 p = viewMatrix * vec4(pa.xyz, 1.); p.xy += mat2(c, s, -s, c) * position.xy * pa.w; gl_Position = projectionMatrix * p; }'.replace('void main', 'vec2 uv0(){ return position.xy * .5 + .5; }\nvoid main'),
      fragmentShader: 'varying vec2 u; varying vec4 k; varying float ad; uniform sampler2D map; void main(){ float a = texture2D(map, u).a * k.a; gl_FragColor = vec4(k.rgb * a, a * (1. - ad)); }' });
    this.m = new THREE.Mesh(g, mat); this.m.frustumCulled = false; this.m.renderOrder = 10; scene.add(this.m); this.list = [];
    this.rings = Array.from({ length: 5 }, () => { const r = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { k: { value: 1 }, col: { value: new THREE.Color() } }, vertexShader: 'varying vec2 u; void main(){ u = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 u; uniform float k; uniform vec3 col; void main(){ float r = length(u), e = 1. - k, w = .05 + .20 * e; float a = smoothstep(k - w, k, r) * smoothstep(k + .02, k - .005, r); float s = .5 + .5 * smoothstep(.35, .65, abs(fract(atan(u.y, u.x) * 3.8197) - .5) * 2.); gl_FragColor = vec4(col * a * e * s * 1.6, a * e); }' })); r.rotation.x = -Math.PI / 2; r.visible = false; r.renderOrder = 5; scene.add(r); return { m: r, t: 9 }; });
    const T = this.T = 26, tg = new THREE.BufferGeometry(); this.tp = new THREE.BufferAttribute(new Float32Array(T * 6), 3); this.ta = new THREE.BufferAttribute(new Float32Array(T * 4), 2); tg.setAttribute('position', this.tp); tg.setAttribute('k', this.ta); const ix = []; for (let i = 0; i < T - 1; i++) ix.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); tg.setIndex(ix);
    this.trail = new THREE.Mesh(tg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'attribute vec2 k; varying vec2 u; void main(){ u = k; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 u; void main(){ float e = smoothstep(0., .5, u.y) * smoothstep(1., .9, u.y); vec3 c = mix(vec3(.75,.05,.35), vec3(1.,.55,.42), pow(u.x, 2.)); gl_FragColor = vec4(c * u.x * e * .85, 1.); }' })); this.trail.frustumCulled = false; this.trail.renderOrder = 6; scene.add(this.trail); this.pts = [];
  }
  add(o) { if (this.list.length < this.N) this.list.push({ p: o.p.clone(), v: o.v || new THREE.Vector3(), s: o.s || 1, s1: o.s1 ?? 0, life: o.life || .5, t: 0, r: o.r || 0, w: o.w || 0, k: o.k || 0, c: C(o.c || '#fff'), ad: o.ad ?? 1, g: o.g || 0, drag: o.drag || 0, a: o.a ?? 1 }); }
  ring(p, size, col, dur = .45) { const r = this.rings.find(r => r.t > r.d) || this.rings[0]; r.t = 0; r.d = dur; r.s = size; r.m.position.copy(p).setY(.15); r.m.material.uniforms.col.value.set(col); r.m.visible = true; }
  burst(p, big = 1) {
    const R = Math.random, v = () => new THREE.Vector3(R() - .5, R() - .3, R() - .5).normalize(); this.add({ p, s: 10 * big, s1: 3, life: .15, k: 1, c: '#ff9ec4', a: .6 }); this.add({ p, s: 8.5 * big, s1: 1, life: .2, k: 0, r: R() * 3, c: '#ffffff' }); this.add({ p, s: 3, s1: 10 * big, life: .22, k: 6, c: '#ff5c9d', a: .5 });
    for (let i = 0; i < 12 * big; i++) this.add({ p, v: v().multiplyScalar(45 + R() * 75 * big), s: .9 + R() * 1.4, life: .35 + R() * .35, k: 0, r: R() * 3, c: ['#ffd24a', '#ff4f9a', '#a96bff', '#59d4ff'][i % 4], drag: 3.5 });
    for (let i = 0; i < 6 * big; i++) this.add({ p, v: v().multiplyScalar(40 + R() * 45 * big), s: 1.3 + R() * 1.1, s1: .8, life: .7 + R() * .5, k: [7, 2, 3, 4, 5][i % 5], r: (R() - .5) * 1.4, w: (R() - .5) * 8, c: ['#ffd21f', '#ff3354', '#ff5aa8', '#8f5bff', '#35c7f0'][i % 5], ad: .15, g: 110, drag: 1.4 });
  }
  confetti(p, n) { const R = Math.random; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, q = 50 + R() * 95; this.add({ p: p.clone().add(new THREE.Vector3(Math.cos(a) * 9, R() * 8 - 4, Math.sin(a) * 9)), v: new THREE.Vector3(Math.cos(a) * q, 30 + R() * 65, Math.sin(a) * q), s: 1.2 + R() * 1.3, s1: 1, life: .8 + R() * .6, k: i % 6 ? 2 + i % 4 : 7, r: (R() - .5) * 2, w: (R() - .5) * 9, c: ['#ff3354', '#ffd21f', '#ffffff', '#ff5aa8', '#8f5bff', '#35c7f0'][i % 6], ad: .1, g: 120, drag: 1.2 }); } }
  sparkle(p, r = 5, n = 10) { const R = Math.random; for (let i = 0; i < n; i++) this.add({ p: p.clone().add(new THREE.Vector3((R() - .5) * r, (R() - .5) * r, (R() - .5) * r)), v: new THREE.Vector3((R() - .5) * 12, 8 + R() * 14, (R() - .5) * 12), s: .5 + R() * 1.1, life: .3 + R() * .4, k: i % 4 ? 0 : 2 + i % 3, c: ['#ff6b8b', '#ffe3a6', '#ffffff'][i % 3], drag: 2 }); }
  dust(p, n = 4, c = '#b9b2dd') { const R = Math.random; for (let i = 0; i < n; i++) this.add({ p: p.clone().add(new THREE.Vector3((R() - .5) * 4, .8, (R() - .5) * 4)), v: new THREE.Vector3((R() - .5) * 22, 3 + R() * 6, (R() - .5) * 22), s: 1.2 + R(), s1: 3.6, life: .4 + R() * .25, k: 1, c, ad: .3, a: .16, drag: 3 }); }
  addTrail(a, b) { this.pts.unshift([a.clone(), b.clone(), 0]); if (this.pts.length > this.T) this.pts.pop(); }
  update(dt) {
    let n = 0; this.list = this.list.filter(o => (o.t += dt) < o.life); for (const o of this.list) { o.v.y -= o.g * dt; o.v.multiplyScalar(Math.exp(-o.drag * dt)); o.p.addScaledVector(o.v, dt); if (o.g && o.p.y < .6) { o.p.y = .6; o.v.y *= -.35; } o.r += o.w * dt; const u = o.t / o.life; this.a.setXYZW(n, o.p.x, o.p.y, o.p.z, o.s + (o.s1 - o.s) * (o.s1 > o.s ? 1 - (1 - u) ** 3 : u * u)); this.b.setXYZW(n, o.r, o.k, o.ad, 0); this.c.setXYZW(n, o.c.r ** .4545, o.c.g ** .4545, o.c.b ** .4545, o.a * Math.min(1, (1 - u) * 2.5)); n++; }
    this.m.geometry.instanceCount = n; this.a.needsUpdate = this.b.needsUpdate = this.c.needsUpdate = true;
    for (const r of this.rings) { r.t += dt; if (r.t > r.d) { r.m.visible = false; continue; } const k = 1 - (1 - r.t / r.d) ** 3; r.m.material.uniforms.k.value = .15 + .83 * k; r.m.scale.setScalar(r.s); }
    this.pts = this.pts.filter(p => (p[2] += dt) < .2); this.trail.visible = this.pts.length > 2; if (this.trail.visible) { for (let i = 0; i < this.T; i++) { const p = this.pts[Math.min(i, this.pts.length - 1)], k = Math.max(0, 1 - p[2] / .2) * (i < this.pts.length ? 1 : 0); this.tp.setXYZ(i * 2, p[0].x, p[0].y, p[0].z); this.tp.setXYZ(i * 2 + 1, p[1].x, p[1].y, p[1].z); this.ta.setXY(i * 2, k, 0); this.ta.setXY(i * 2 + 1, k, 1); } this.tp.needsUpdate = this.ta.needsUpdate = true; }
  }
}
