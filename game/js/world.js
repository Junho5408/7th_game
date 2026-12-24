// Training dummies and hit effects.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { shared } from './toon.js';
const C = h => new THREE.Color(h);
const TAIL = '\n#include <colorspace_fragment>\n';
const paint = (g, c) => { const n = g.attributes.position.count, a = new Float32Array(n * 3), k = C(c); for (let i = 0; i < n; i++) a.set([k.r, k.g, k.b], i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); g.deleteAttribute('uv'); return g.index ? g.toNonIndexed() : g; };
const propMat = () => new THREE.ShaderMaterial({ uniforms: { uLight: shared.uLight, hit: { value: 0 }, fade: { value: 0 } }, vertexShader: 'attribute vec3 color; varying vec3 c, n; void main(){ c = color; n = mat3(modelMatrix) * normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: `uniform float fade; varying vec3 c, n; uniform vec3 uLight; uniform float hit; void main(){ float l = smoothstep(-.02, .05, dot(normalize(n), uLight)); vec3 k = mix(c * vec3(.52,.44,.66) + vec3(.01,.008,.02), c, l); gl_FragColor = vec4(mix(k, vec3(1.), hit), 1. - fade); ${TAIL} }` });
const propLine = fade => new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { fade }, vertexShader: 'void main(){ vec4 p = modelMatrix * vec4(position, 1.); p.xyz += normalize(mat3(modelMatrix) * normal) * clamp(distance(p.xyz, cameraPosition) * .0014, .08, .35); gl_Position = projectionMatrix * viewMatrix * p; }', fragmentShader: `uniform float fade; void main(){ gl_FragColor = vec4(.018,.012,.030,1. - fade); ${TAIL} }` });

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
let DG, SG;
// the plain set's stand-in: just a body and a head, one colour
const plainGeometry = () => mergeGeometries([new THREE.CapsuleGeometry(6.4, 8, 10, 32).translate(0, 10.6, 0), new THREE.SphereGeometry(4.6, 28, 20).translate(0, 25.4, 0)].map(g => { g.deleteAttribute('uv'); return paint(g, '#9aa1b5'); }));
export class Dummy {
  constructor(scene, x, z, blob) {
    DG ||= dummyGeometry(); this.g = new THREE.Group(); this.mat = propMat(); this.g.add(new THREE.Mesh(DG, this.mat), new THREE.Mesh(DG, propLine(this.mat.uniforms.fade))); scene.add(this.g); this.blob = blob; this.home = new THREE.Vector3(x, 0, z); this.radius = 8; this.maxHp = 6000;
    this.bar = new THREE.Mesh(new THREE.PlaneGeometry(13, 1), new THREE.ShaderMaterial({ transparent: true, depthTest: false, uniforms: { v: { value: 1 }, o: { value: 0 } }, vertexShader: 'varying vec2 u; void main(){ u = uv; vec4 c = viewMatrix * modelMatrix * vec4(0.,0.,0.,1.); c.xy += position.xy; gl_Position = projectionMatrix * c; }', fragmentShader: `varying vec2 u; uniform float v, o; void main(){ vec3 c = u.x < v ? vec3(.83,.06,.09) : vec3(.03,.025,.05); float e = step(.02, u.x) * step(u.x, .98) * step(.22, u.y) * step(u.y, .78); gl_FragColor = vec4(mix(vec3(.01), c, e), o * .92); ${TAIL} }` })); this.bar.renderOrder = 20; scene.add(this.bar); this.reset(true);
  }
  look(plain) { SG ||= plainGeometry(); for (const m of this.g.children) m.geometry = plain ? SG : DG; }
  reset(first) { this.hp = this.maxHp; this.pos = this.home.clone(); this.vel = new THREE.Vector3(); this.tilt = new THREE.Vector2(); this.om = new THREE.Vector2(); this.dead = 0; this.pop = first ? 1 : 0; this.flash = 0; this.seen = 0; this.g.visible = true; this.spin = Math.atan2(-this.home.x, -this.home.z); }
  hit(dir, power, dmg) { if (this.dead) return false; this.hp -= dmg; this.flash = 1; this.seen = 4; this.vel.addScaledVector(dir, power * 32); this.om.x += dir.z * power * 5.5; this.om.y += -dir.x * power * 5.5; if (this.hp <= 0) { this.dead = .001; this.vel.addScaledVector(dir, 90); this.vel.y = 85; } return true; }
  // see-through while it stands between the camera and the character
  veil(cam, target, dt) { const a = target.clone().sub(cam), l = a.length(), o = this.pos.clone().setY(this.pos.y + 15).sub(cam), u = o.dot(a) / l, off = o.addScaledVector(a, -u / l).length(), f = this.mat.uniforms.fade; f.value += ((u > -8 && u < l - 4 && off < 14 ? .80 : 0) - f.value) * (1 - Math.exp(-10 * dt)); if (f.value < .01) f.value = 0; for (const m of this.g.children) { m.material.transparent = f.value > 0; m.renderOrder = f.value > 0 ? 3 : 0; } }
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
