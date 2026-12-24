// The "dislike" effects: a like-icon loads over the target, flips to a dislike and comes down with the hammer;
// a star flash turns to flame and then to violet spikes, and the big hand stays for a moment and falls apart in blocks.
// Colours in here are written for the screen (no conversion), because all of it is light.
import * as THREE from 'three';
import { shared } from './toon.js';

// ---- the hand as a distance field: red = distance to the edge, green = cuff
let HT; function handTexture() {
  if (HT) return HT; const N = 256, cv = document.createElement('canvas'); cv.width = cv.height = N; const x = cv.getContext('2d', { willReadFrequently: true }), S = N / 2.5, P = (a, b) => [N / 2 + a * S, N / 2 - b * S];
  const paint = cuff => { x.fillStyle = '#000'; x.fillRect(0, 0, N, N); x.fillStyle = '#fff'; const rr = (x0, y0, x1, y1, r) => { x.beginPath(); x.roundRect(...P(x0, y1), (x1 - x0) * S, (y1 - y0) * S, r * S); x.fill(); };
    if (cuff) { rr(-1.02, -.68, -.60, .36, .10); return; } x.beginPath(); x.moveTo(...P(-.93, .34)); x.quadraticCurveTo(...P(-.78, .345), ...P(-.60, .30)); x.quadraticCurveTo(...P(-.36, .36), ...P(-.22, .56)); x.quadraticCurveTo(...P(-.12, .80), ...P(.02, .80)); x.quadraticCurveTo(...P(.20, .80), ...P(.215, .58)); x.quadraticCurveTo(...P(.22, .40), ...P(.34, .355)); x.quadraticCurveTo(...P(.60, .355), ...P(.80, .32));
    for (const [y0, y1, b] of [[.32, .10, 1.0], [.10, -.14, 1.04], [-.14, -.38, 1.03], [-.38, -.60, .96]]) x.bezierCurveTo(...P(b + .03, y0 - .01), ...P(b + .03, y1 + .01), ...P(y1 < -.5 ? .78 : .90, y1));
    x.quadraticCurveTo(...P(.1, -.70), ...P(-.60, -.61)); x.quadraticCurveTo(...P(-.78, -.66), ...P(-.93, -.66)); x.quadraticCurveTo(...P(-1.02, -.66), ...P(-1.02, -.56)); x.quadraticCurveTo(...P(-.98, -.15), ...P(-1.02, .24)); x.quadraticCurveTo(...P(-1.02, .34), ...P(-.93, .34)); x.fill(); return; };
  const edt = f => { const d = new Float64Array(N), v = new Int32Array(N), z = new Float64Array(N + 1), one = (o, st) => { let k = 0; v[0] = 0; z[0] = -1e20; z[1] = 1e20; for (let q = 1; q < N; q++) { let s; do { const r = v[k]; s = (f[o + q * st] + q * q - f[o + r * st] - r * r) / (2 * q - 2 * r); } while (s <= z[k] && --k > -1); k++; v[k] = q; z[k] = s; z[k + 1] = 1e20; } k = 0; for (let q = 0; q < N; q++) { while (z[k + 1] < q) k++; d[q] = (q - v[k]) ** 2 + f[o + v[k] * st]; } for (let q = 0; q < N; q++) f[o + q * st] = d[q]; }; for (let i = 0; i < N; i++) one(i, N); for (let i = 0; i < N; i++) one(i * N, 1); return f; };
  const mask = c => { paint(c); const d = x.getImageData(0, 0, N, N).data; return i => d[i * 4] > 127; }, m = mask(false), inn = new Float64Array(N * N), out = new Float64Array(N * N), dt = new Uint8Array(N * N * 4); for (let i = 0; i < N * N; i++) { inn[i] = m(i) ? 1e20 : 0; out[i] = m(i) ? 0 : 1e20; } edt(inn); edt(out); const c = mask(true);
  for (let i = 0; i < N * N; i++) { dt[i * 4] = Math.max(0, Math.min(255, 128 + (Math.sqrt(inn[i]) - Math.sqrt(out[i])) / S * 320)); dt[i * 4 + 1] = c(i) ? 255 : 0; dt[i * 4 + 3] = 255; }
  HT = new THREE.DataTexture(dt, N, N); HT.magFilter = HT.minFilter = THREE.LinearFilter; HT.needsUpdate = true; return HT;
}
const LIGHT = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
const SCREEN = 'varying vec2 u; uniform float size; void main(){ u = position.xy; vec4 c = viewMatrix * modelMatrix * vec4(0., 0., 0., 1.); c.xy += position.xy * size; gl_Position = projectionMatrix * c; }';
// parts that would sink into the floor are laid on it instead, at the same place on the screen
const FLOORED = `varying vec2 u; uniform float size; void main(){ u = position.xy; vec3 r = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), t = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]), w = modelMatrix[3].xyz + (r * u.x + t * u.y) * size; vec3 d = w - cameraPosition; if (w.y < .4 && cameraPosition.y > .5) w = cameraPosition + d * (cameraPosition.y - .4) / max(.001, cameraPosition.y - w.y); gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.); }`;
const NOISE = 'float h1(float x){ return fract(sin(x * 91.73) * 4375.5); } float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5); } float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + 1.), f.x), f.y); } float fb(vec2 p){ return vn(p) * .5 + vn(p * 2.1 + 3.1) * .28 + vn(p * 4.3 + 9.2) * .15 + vn(p * 8.9 + 1.7) * .07; } vec3 hue(float x){ return clamp(abs(mod(x * 6. + vec3(0., 4., 2.), 6.) - 3.) - 1., 0., 1.); }';

const HAND = `varying vec2 u; uniform sampler2D map; uniform float flip, white, red, rain, gone, load, pop, time, a; ${NOISE}
void main(){
  vec3 col = vec3(0.); float al = 0.; float R = length(u);
  // haze and scan lines behind the icon
  float hz = exp(-R * R * 2.2) * (1. - rain); col += vec3(.62, .05, .34) * hz * .42; al += hz * .22; float sl = step(.5, fract(u.y * 26.)) * exp(-pow((u.y - .62) * 5., 2.)) * smoothstep(1.35, .2, abs(u.x + .3 * sin(time * 9.))) * (1. - rain); col += vec3(.45, .22, .95) * sl * .55;
  // the loading ring: 32 blocks, red at the top, clockwise through yellow and green to violet
  float an = fract(atan(u.x, u.y) / 6.2831853), k = floor(an * 32.), ca = (fract(an * 32.) - .5) / 32. * 6.2831853, rr = 1.02 + pop * (.24 + .55 * h1(k)) , sz = .052 * (1. - pop * .55 * h1(k + 7.)); vec2 q = vec2(R * sin(ca), R * cos(ca) - rr); float box = max(abs(q.x), abs(q.y)) - sz, on = step(k / 32., load - .001);
  vec3 bc = mix(hue(k / 32. * .78), vec3(1.), .18 + white * .5); bc = mix(bc, h1(k + 3.) > .5 ? vec3(1., .85, .45) : vec3(1., .55, .85), min(1., pop * 3.)); float ba = on * (1. - smoothstep(.45, 1., pop)); col += bc * (smoothstep(.012, -.006, box) + exp(-max(box, 0.) * 16.) * .38) * ba; al += smoothstep(.01, -.01, box) * ba * .7;
  float cr = abs(R - 1.02 - pop * .5); col += vec3(1., .62, .5) * (smoothstep(.022, .004, cr) + exp(-cr * 14.) * .3) * step(.01, pop) * (1. - smoothstep(.10, .34, pop));
  // the hand
  float fl = sign(flip) * max(.06, abs(flip)); vec2 p = vec2(u.x, u.y / fl); p = p * mix(1.42, 1., rain); vec2 uv = vec2(p.x, -p.y) / 2.5 + .5; vec4 m = texture2D(map, uv); float d = abs(p.x) < 1.24 && abs(p.y) < 1.24 ? (m.r * 255. - 128.) / 320. : -.4, px = fwidth(p.x) * 1.2, in_ = smoothstep(-px, px, d), bow = clamp((p.y + .15) / .50, -1., 1.), edge = smoothstep(.030, .006, abs(d - .008)) * mix(1., .75, rain), cuff = smoothstep(.3, .7, m.g), seam = smoothstep(.03, .008, abs(p.x + .60 + .05 * (1. - bow * bow))) * in_;
  vec3 body = mix(vec3(.10, .58, .66), mix(vec3(.12, .55, 1.), vec3(.30, .92, 1.), smoothstep(-.6, .7, p.x + p.y * .5)), load), lin = mix(vec3(.62, 1., .45), vec3(.75, 1., 1.), load); body = mix(body, vec3(.86, 1., .55), cuff * .7 * (1. - load * .5)); body = mix(body, vec3(.35, 1., 1.), white); body = mix(body, vec3(1.), cuff * white); lin = mix(lin, vec3(1.), white);
  body = mix(body, mix(vec3(1., .20, .52), vec3(1., .34, .30), smoothstep(-.5, .8, p.x)), red); lin = mix(lin, vec3(1., .92, .42), red);
  float gx = clamp(p.x * .5 + .5, 0., 1.); vec3 rb = mix(vec3(.62, .36, 1.), vec3(1., .42, .92), smoothstep(.08, .30, gx)); rb = mix(rb, vec3(1., .50, .46), smoothstep(.28, .52, gx)); rb = mix(rb, vec3(1., .70, .34), smoothstep(.55, .85, gx)); rb = mix(rb, vec3(1., .94, .26), smoothstep(.58, .92, gx - .42 * (p.y + .2))); vec3 rl = mix(mix(vec3(.62, .72, 1.), vec3(1., .84, 1.), smoothstep(.02, .28, gx)), vec3(1., 1., .70), smoothstep(.45, .85, gx));
  // the grid is bent over a rounded shape, like lines drawn on a glove
  vec2 gv = vec2((p.x - .10 * (1. - bow * bow)) * 2.75 + .15, asin(bow * .96) * 1.0 + p.x * .10 + .5); vec2 g = abs(fract(gv) - .5), gw = fwidth(gv) * 1.1 + .012; float grid = max(smoothstep(.5 - gw.x * 1.6, .5 - gw.x * .5, g.x), smoothstep(.5 - gw.y * 1.6, .5 - gw.y * .5, g.y)) * (1. - cuff) * (.55 + .45 * smoothstep(.1, .5, gx)), dots = step(.58, fract(p.x * 23.)) * step(.58, fract(p.y * 23.)) * smoothstep(.12, -.25, p.x) * smoothstep(.35, .0, abs(p.y + .15)) * (1. - cuff);
  body = mix(body, rb + grid * vec3(.55, .60, .55) + dots * .30, rain); lin = mix(lin, rl, rain);
  vec2 cell = floor(p * 7.); float life = step(gone * 1.25, h2(cell) + .12), late = step(.02, gone) * step(h2(cell + 5.), .35); body += late * .5 * life;
  float inner = exp(-max(d, 0.) * mix(15., 13., rain)); body = mix(body, mix(lin, rl, rain), inner * inner * (.35 + .30 * rain)) * (1. + .06 * (1. - bow * bow) * rain); float solid = mix(.78, .70, rain) + white * .2; solid = mix(solid, .72, cuff * rain); solid = mix(solid, .95, inner * rain); float vis = in_ * life; col = mix(col, body * solid + col * (1. - solid), vis); al = mix(al, max(al, solid * .92), vis); col += lin * (edge * 1.0 + seam * .7) * life;
  float ex = max(-d, 0.); vec3 gc = mix(mix(vec3(.25, .8, .9), vec3(.55, .35, 1.), load), vec3(1., .22, .45), red); gc = mix(gc, mix(vec3(.72, .22, 1.), vec3(1., .72, .32), smoothstep(-.5, .6, p.x)), rain); col += gc * (max(0., exp(-ex * mix(13., 7.5, max(rain, white))) - .055) * (.55 + white * .5 + rain * .25) + exp(-ex * 30.) * rain * .5) * (1. - in_) * (1. - gone);
  gl_FragColor = vec4(col, min(al, 1.)) * a * smoothstep(1.75, 1.45, max(abs(u.x), abs(u.y)));
}`;

const BURST = `varying vec2 u; uniform float t, seed, a, warm, hand; ${NOISE}
float spike(float an, float r, float at, float len, float w){ float d = mod(an - at + 3.14159265, 6.2831853) - 3.14159265; float al = r * cos(d), pe = r * abs(sin(d)); return al < 0. ? -r : al > len ? -length(vec2(al - len, pe)) : w * pow(1. - al / len, 1.25) - pe; }
void main(){
  float r = length(u), an = atan(u.y, u.x); vec3 col = vec3(0.); float al = 0.;
  // 1: a crooked four-pointed star
  float s = -1.; for (int i = 0; i < 4; i++) { float f = float(i), at = (i == 0 ? .72 : i == 1 ? 2.45 : i == 2 ? 3.62 : 5.55) + (h1(seed + f) - .5) * .35; s = max(s, spike(an, r, at, (i < 2 ? .98 : .66) * (.85 + .3 * h1(seed + f + 9.)), .155)); } for (int i = 0; i < 3; i++) { float f = float(i); s = max(s, spike(an, r, h1(seed + f + 20.) * 6.28, .42, .13)); }
  float A = smoothstep(.085, .045, t) * warm, inn = smoothstep(-.002, .006, s); vec3 sc = mix(vec3(1., .88, .30), vec3(1., 1., .84), smoothstep(.004, .035, s)); col += (sc * inn + vec3(1., .42, .40) * exp(min(s, 0.) * 26.) * (1. - inn) * .95) * A; al += inn * A * .9;
  // how far from the big hand: the light wraps round it
  if (r > 1.) discard; vec2 hb = max(abs(u + vec2(0., .02)) - vec2(.24, .10) * hand, 0.); float hd = length(hb); vec2 di = u / max(r, .001);
  // 2: the star tears into flame, cream inside and salmon at the ragged edge
  float B = smoothstep(.03, .05, t) * smoothstep(.30, .16, t) * warm, open = .42 + (1. - exp(-t * 10.)) * .40; vec2 fw = di * 1.25 + u * 1.1 + seed; vec2 wp = vec2(fb(fw * 1.3 + t * 1.5), fb(fw * 1.3 + 7.7 - t * 1.5)) - .5; float n = fb(fw + wp * 1.5 - di * t * 2.2), ra = r + (n - .5) * .62 + wp.x * .30, lobes = smoothstep(.36, .43, vn(di * 1.9 + seed * 1.7) + .5 * (n - .5));
  float fl = lobes * smoothstep(open + .02, open - .05, ra) * smoothstep(open - .50, open - .34, ra), fs = lobes * smoothstep(open + .22, open - .10, ra) * smoothstep(open - .5, open - .1, ra), cool = smoothstep(.07, .20, t) * 1.1 + smoothstep(open - .22, open + .10, ra) * .8; vec3 fc = mix(mix(vec3(1., .98, .74), vec3(1., .80, .50), clamp(cool, 0., 1.)), vec3(1., .42, .42), clamp(cool * .9 - .45, 0., 1.)); float fa = max(fl * .95, fs * .45) * B; col = mix(col, fc, fa); al = max(al, fa * .92);
  // 3: smoke behind, violet above and blue at the sides
  float sg = smoothstep(.06, .16, t) * smoothstep(.62, .28, t), sn = fb(fw * 1.7 + wp * 1.2 + vec2(0., -t * 1.4)), sm = smoothstep(.42, .74, sn) * smoothstep(.86, .30, r) * sg; vec3 mc = mix(vec3(.52, .10, .62), vec3(.20, .22, .85), smoothstep(-.1, .55, abs(u.x) - u.y * .6 + (sn - .5))); col = mix(col, mc, sm * .55); al = max(al, sm * .5);
  // 4: shards of dark violet glass, each with one bright and one shaded side and an inked edge
  float grow = 1. - exp(-max(0., t - .045) * 24.), C = step(.045, t) * smoothstep(.60, .34, t), best = -1., tp = 0., sd = 0.;
  for (int k = 0; k < 2; k++) { float N = k == 0 ? 19. : 38., x = (an / 6.2831853 + .5) * N, c0 = floor(x), kk = float(k) * 100.; for (float o = -1.; o < 2.; o++) { float j = mod(c0 + o, N) + kk, L = (k == 0 ? .46 + .46 * pow(h1(j + seed + 40.), 1.6) : .36 + .18 * h1(j + seed)) * (.55 + .45 * grow), at = ((c0 + o + .5 + (h1(j + seed) - .5) * .9) / N - .5) * 6.2831853, w = k == 0 ? .030 + .030 * h1(j + 60.) : .016 + .012 * h1(j + 61.), dd = mod(an - at + 3.14159265, 6.2831853) - 3.14159265, le = r * cos(dd) / L, pe = r * sin(dd), v = le > 1. || le < 0. ? -1. : w * 1.25 * pow(1. - le, .8) * smoothstep(.0, .35, le) - abs(pe); if (h1(j + seed + 3.) < (k == 0 ? .26 : .42) + .75 * smoothstep(.20, .52, t)) v = -1.; else v -= .05 * smoothstep(.0, .22, smoothstep(.20, .52, t) * .75 + (k == 0 ? .26 : .42) - h1(j + seed + 3.) + .22) * step(.2, t) * .3; if (v > best) { best = v; tp = le; sd = sign(pe); } } }
  float vi = smoothstep(-.002, .003, best); vec3 vc = mix(vec3(1., .66, 1.), vec3(.66, .22, 1.), smoothstep(.36, .60, tp)); vc = mix(vc, vec3(.30, .14, .92), smoothstep(.55, .80, tp)); vc *= 1. + sd * .20; vc = mix(vc, vec3(.13, .03, .36), smoothstep(.0055, .0015, best) * smoothstep(.40, .62, tp)); float va = vi * C * mix(1., .94, smoothstep(.4, .6, tp)); col = mix(col, vc, va); al = max(al, va);
  // 5: light round the hand: white, pink, then violet
  float gl = smoothstep(.02, .05, t) * smoothstep(.55, .18, t), rays = .55 + .75 * vn(vec2(an * 13. + seed, t * 9.)); col += (vec3(1., .86, 1.) * exp(-hd * 30.) * .8 + vec3(1., .38, .95) * exp(-hd * 14. / rays) * .62 + vec3(.55, .16, .95) * max(0., exp(-hd * 5.) - .06) * .30) * gl; al = max(al, exp(-hd * 18.) * gl * .5); col += vec3(1., .62, 1.) * exp(-hd * 9.) * gl * .45 * (1. - hand);
  // 6: a thin broken ring
  float ro = .36 + .10 * smoothstep(.04, .3, t), ri = smoothstep(.0055, .0015, abs(r - ro)) * smoothstep(.42, .55, vn(di * 1.8 + seed)) * smoothstep(.04, .07, t) * smoothstep(.40, .22, t); col += vec3(1., .88, .62) * ri * .9;
  gl_FragColor = vec4(col, min(al, 1.)) * a * smoothstep(1., .72, r);
}`;

// ---- strips of writing that run round her
function wordTexture() {
  const w = 2048, h = 64, cv = document.createElement('canvas'); cv.width = w; cv.height = h; const x = cv.getContext('2d'); x.fillStyle = '#fff'; x.textBaseline = 'middle'; let sd = 11; const R = () => (sd = sd * 16807 % 2147483647) / 2147483647; let p = 10;
  const glyph = () => { const c = 8, g = 34; x.fillRect(p, 12, g * .82, c - 1); if (R() > .4) x.fillRect(p, 12, c, 40); if (R() > .4) x.fillRect(p + g * .82 - c, 12, c, 40); if (R() > .5) x.fillRect(p, 28, g * .82, c - 1); if (R() > .4) x.fillRect(p, 45, g * .82, c - 1); p += g; };
  while (p < w - 420) { x.font = '900 48px "Arial Rounded MT Bold","Helvetica Neue",Arial,sans-serif'; const s = '(★ω★)/'; x.fillText(s, p, 34); p += x.measureText(s).width + 6; const n = 4 + Math.floor(R() * 3); for (let i = 0; i < n; i++) glyph(); for (let i = 0; i < 3; i++) { x.fillRect(p, 10, 8, 28); x.fillRect(p, 44, 8, 8); p += 14; } p += 46 + R() * 60; }
  const t = new THREE.CanvasTexture(cv); t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t;
}

const V = new THREE.Vector3();
export class Holo {
  constructor(scene, fx) {
    this.fx = fx; const quad = new THREE.PlaneGeometry(3.5, 3.5), fine = new THREE.PlaneGeometry(2, 2, 14, 14), U = o => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, { value: v }]));
    const hand = () => { const m = new THREE.Mesh(quad, new THREE.ShaderMaterial({ ...LIGHT, depthTest: false, uniforms: U({ map: handTexture(), size: 5, flip: 1, white: 0, red: 0, rain: 0, gone: 0, load: 0, pop: 0, time: 0, a: 1 }), vertexShader: SCREEN, fragmentShader: HAND })); m.frustumCulled = false; m.visible = false; m.renderOrder = 9; scene.add(m); return m; };
    this.icon = hand(); this.bigs = [0, 1, 2].map(() => ({ m: hand(), t: 9 }));
    this.bursts = Array.from({ length: 4 }, () => { const m = new THREE.Mesh(fine, new THREE.ShaderMaterial({ ...LIGHT, uniforms: U({ size: 24, t: 0, seed: 0, a: 1, warm: 1, hand: 0 }), vertexShader: FLOORED, fragmentShader: BURST })); m.frustumCulled = false; m.visible = false; m.renderOrder = 7; scene.add(m); return { m, t: 9 }; });
    const tx = wordTexture(); this.words = new THREE.Group(); [[34, 9, 4.2, 1], [46, 25, 5.4, -1], [58, 15, 5, 1], [70, 38, 7, -1], [84, 24, 7, 1], [96, 50, 9, -1]].forEach(([r, y, h, d], i) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 72, 1, true), new THREE.ShaderMaterial({ ...LIGHT, side: THREE.DoubleSide, uniforms: U({ map: tx, rep: Math.max(1, Math.round(2 * Math.PI * r / h / 32)), off: i * .37, a: 0, d, i }), vertexShader: 'varying vec2 u; varying float dz; void main(){ u = uv; vec4 v = modelViewMatrix * vec4(position, 1.); dz = (viewMatrix * vec4(modelMatrix[3].xyz, 1.)).z - v.z; gl_Position = projectionMatrix * v; }', fragmentShader: `varying vec2 u; varying float dz; uniform sampler2D map; uniform float rep, off, a, i; ${NOISE} void main(){ float x = gl_FrontFacing ? u.x : 1. - u.x; vec2 p = vec2(x * rep + off, u.y); float s = texture2D(map, p).a, r = texture2D(map, p + vec2(.0022, -.03)).a, c = h1(floor(u.x * 9.) + i * 13.), v = step(c, a * .86 - .10) * (.45 + .55 * c); vec3 k = vec3(.93, .95, 1.) * s + vec3(.95, .05, .28) * r * (1. - s); gl_FragColor = vec4(k, max(s, r * .8)) * v * smoothstep(0., .25, a) * smoothstep(-2., 22., dz); }` })); m.position.y = y; m.renderOrder = 6; this.words.add(m); });
    this.words.visible = false; scene.add(this.words); this.wt = 9; this.clock = 0; this.aura = 0;
  }
  // u: 0 the like pops up, .62 the ring is full, .70 it flips over, 1 the blow lands
  charge(p, u, size = 4.8) {
    const m = this.icon, U = m.material.uniforms, S = THREE.MathUtils.smoothstep; if (!m.visible) { m.visible = true; this.warned = 0; } const k = S(u, 0, .12), fall = Math.max(0, (u - .86) / .14); m.position.copy(p); const cam = this.fx.cam; if (cam) for (let i = 0; i < 12 && m.position.y > 20; i++) { V.copy(m.position).applyMatrix4(cam.matrixWorldInverse); const top = V.y + size * 1.75, lim = -V.z * Math.tan(cam.fov * Math.PI / 360) / (cam.zoom || 1); if (top < lim) break; m.position.y -= Math.min(4, top - lim + .1); } // never above the edge of the picture
    m.position.y -= fall * fall * (m.position.y - 17); const turn = (u - .62) / .10;
    U.load.value = Math.min(1, u / .60); U.white.value = S(u, .55, .64) * (1 - S(u, .70, .75)); U.flip.value = turn <= 0 ? 1 : turn >= 1 ? -1 : Math.cos(turn * Math.PI) || .01; U.red.value = S(u, .71, .75); U.rain.value = S(u, .77, .85); U.pop.value = u < .68 ? 0 : (u - .68) / .32; U.size.value = size * (.35 + .65 * k * (1 + .25 * Math.sin(Math.min(1, k) * Math.PI))) * (1 + .22 * S(u, .62, .72) + fall * 1.4); U.a.value = Math.min(1, k * 1.4); U.gone.value = 0;
    if (u > .70 && !this.warned) { this.warned = 1; this.fx.glint(m.position, size * 2.2, 7); }
  }
  cancel() { this.icon.visible = false; }
  slam(d, y = 13.5, size = 11.2) { this.cancel(); const b = this.bigs.find(b => b.t > 1) || this.bigs[0]; b.t = 0; b.d = d; b.y = y; b.s = size; b.at = d.pos.clone(); b.m.visible = true; }
  burst(p, size = 24, warm = 1, d = null) { const b = this.bursts.reduce((a, c) => c.t > a.t ? c : a); b.t = 0; b.d = d; b.m.position.copy(p); const U = b.m.material.uniforms; U.size.value = size; U.seed.value = Math.random() * 50; U.warm.value = warm; U.hand.value = d ? 1 : 0; b.m.visible = true; }
  show(p) { this.wt = 0; this.words.position.set(p.x, 0, p.z); this.words.visible = true; }
  update(dt) {
    this.clock += dt; this.icon.material.uniforms.time.value = this.clock; const S = THREE.MathUtils.smoothstep;
    for (const b of this.bigs) { if (!b.m.visible) continue; b.t += dt; const U = b.m.material.uniforms; if (b.d.g.visible && !b.d.dead) b.at.copy(b.d.pos); b.m.position.set(b.at.x, b.at.y + b.y, b.at.z); U.time.value = this.clock; U.flip.value = -1; U.load.value = 0; U.white.value = .5 * (1 - S(b.t, 0, .08)); U.rain.value = 1; U.size.value = b.s * (1.12 - .12 * S(b.t, 0, .07) + .12 * S(b.t, .1, .5)); U.gone.value = S(b.t, .40, .66); U.a.value = 1; if (b.t > .68) b.m.visible = false; }
    for (const b of this.bursts) { if (!b.m.visible) continue; b.t += dt; if (b.d && b.d.g.visible && !b.d.dead) b.m.position.set(b.d.pos.x, Math.max(b.m.position.y, b.d.pos.y + 13), b.d.pos.z); b.m.material.uniforms.t.value = b.t; if (b.t > .64) b.m.visible = false; }
    if (this.words.visible) { this.wt += dt; const a = S(this.wt, 0, .28) * (1 - S(this.wt, 1.25, 1.75)); this.aura = Math.max(this.aura, a); for (const m of this.words.children) { const U = m.material.uniforms; U.a.value = a; U.off.value += U.d.value * dt * .06 * U.rep.value; } if (this.wt > 1.75) this.words.visible = false; } else this.aura = 0;
    shared.uAura.value = this.words.visible ? this.aura * (1 - S(this.wt, 1.25, 1.75)) : 0;
  }
}
