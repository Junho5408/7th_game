// The Blender toon look, rebuilt for WebGL2: stepped light, short contact shadows, painted hair strands, inverted-hull outlines.
import * as THREE from 'three';

// Blender (x right, y back, z up) -> three (x right, y up, z towards the viewer)
export const fromBlender = (x, y, z) => new THREE.Vector3(x, z, -y);
const L0 = new THREE.Vector3(-0.402879, -0.767388, 0.498802).normalize();
export const LIGHT = fromBlender(L0.x, L0.y, L0.z);
const FILL = fromBlender(0.45, 0.75, 0.55).normalize();

const opening = () => { // white where the eye is open; the picture spans x .15..1.30, z -.60..+.35 of the rest pose
  const c = document.createElement('canvas'); c.width = 552; c.height = 456; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, 552, 456); x.scale(.5, .5); x.filter = 'blur(.8px)'; x.fillStyle = '#fff'; x.beginPath(); x.moveTo(257, 387);
  x.bezierCurveTo(290, 320, 325, 270, 372, 237); x.bezierCurveTo(430, 195, 510, 167, 600, 167); x.bezierCurveTo(690, 167, 760, 185, 808, 210); x.bezierCurveTo(870, 245, 915, 300, 944, 352); x.bezierCurveTo(940, 400, 930, 445, 918, 480); x.bezierCurveTo(870, 522, 830, 538, 775, 540); x.lineTo(398, 546); x.bezierCurveTo(360, 545, 340, 535, 330, 525); x.bezierCurveTo(300, 480, 275, 440, 257, 387); x.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; return t; };
export const shared = {
  uCheek: { value: 0 }, uWink: { value: 0 }, uSquint: { value: 0 }, uGrin: { value: 0 }, uSulk: { value: 0 }, uAsh: { value: 0 }, uLips: { value: new THREE.Vector3() }, uGaze: { value: new THREE.Vector4(0, 0, 1, 0) }, uEye: { value: opening() }, uPress: { value: new THREE.Vector4(426, 393, 31, 38) }, uPressed: { value: new THREE.Vector3() }, uHush: { value: 0 }, uMute: { value: 0 }, uWarm: { value: 0 }, uFar: { value: 0 },
  uLight: { value: LIGHT }, uFill: { value: FILL }, uFaceLight: { value: L0 },
  uPal: { value: null }, uLines: { value: [] },
  uShadowMap: { value: null }, uShadowMat: { value: new THREE.Matrix4() }, uShadowRange: { value: 1 }, uShadowTexel: { value: 1 / 2048 }, uShadowBias: { value: .02 },
  uLineMin: { value: 0 }, uFarLine: { value: new THREE.Vector3(.58, .48, .56) }, uFistOpen: { value: 0 }, uFlash: { value: 0 }, uAura: { value: 0 }, uClock: { value: 0 }, uDim: { value: 0 }, uLit: { value: 0 }, uBurn: { value: 0 }, uTip: { value: 0 }, uDimRim: { value: new THREE.Color(.10, .32, 1.) }, uRim: { value: 0 }, uRimTail: { value: 1 }, uRimSide: { value: 0 }, uGraze: { value: .1 }, uFlashColor: { value: new THREE.Color(1, 0.05, 0.12) },
};

// one row of eight texels per material
export function makePalette(pal, lines) {
  const W = 8, d = new Float32Array(W * pal.length * 4), put = (r, i, a, w = 0) => d.set([...(a || [0, 0, 0]), w], (r * W + i) * 4);
  pal.forEach((m, r) => {
    if (m.type === 'steps') {
      const cols = [m.steps[0][1]], thr = [];
      for (let i = 1; i + 1 < m.steps.length; i += 2) { thr.push((m.steps[i][0] + m.steps[i + 1][0]) / 2); cols.push(m.steps[i + 1][1]); }
      while (thr.length < 3) { thr.push(9); cols.push(cols[cols.length - 1]); }
      put(r, 0, cols[0], m.tip ? 3 : 1); put(r, 1, cols[1]); put(r, 2, cols[2]); put(r, 3, cols[3]); put(r, 4, thr, 0);
      if (m.tip) { put(r, 6, m.tip[0][1]); put(r, 7, m.tip[1][1]); }
    } else if (m.type === 'hair') { put(r, 0, null, 2); put(r, 4, null, m.cast); put(r, 5, [1, 0, 0]); }
    else { put(r, 0, m.base, 0); put(r, 1, m.shade, m.lo); put(r, 2, m.spec ? m.spec[0] : null, m.hi); put(r, 3, null, m.spec ? m.spec[1] : 9); put(r, 4, null, m.cast); put(r, 5, [m.fill ? 1 : 0, m.proxy ? 1 : 0, m.name === 'Pearl' ? 1 : m.name === 'BrimLine' ? 2 : m.name === 'BrimLip' ? 4 : /^Tip(Blue|Sky|Gold)$/.test(m.name) ? 3 : /^LockC?$/.test(m.name) ? -1 : /^(Tail(Navy|Star)|Shorts)$/.test(m.name) ? -2 : 0]); }
  });
  const t = new THREE.DataTexture(d, W, pal.length, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true;
  shared.uPal.value = t; shared.uLines.value = Array.from({ length: 8 }, (_, i) => new THREE.Vector3(...(lines[i] || lines[0])));
}

// Drawn faces cheat in the turned views: the far eye and cheek come forward to meet the outline. Only the side turned away moves, so front and profile keep their shape. (Rest pose: x to her left, -y forwards, z up.)
const FAR_PARS = /* glsl */`uniform float uFar;
#ifndef NEAR_EYE
#define NEAR_EYE step(.6, abs(_mat.y - 2.5))
#endif
`;
const FAR = /* glsl */`
#ifdef USE_SKINNING
  if (uFar > 0.) {
    float ax = abs(position.x), m = smoothstep(-.42, -.06, position.z) * (1. - smoothstep(.5, 1., position.z)) * (1. - smoothstep(1.22, 1.47, ax)) * step(.25, ax) * smoothstep(.1, .5, -position.y) * step(-position.y, 3.);
    if (m > 0.) {
      mat4 B = modelMatrix * bindMatrixInverse * (boneMatX * skinWeight.x + boneMatY * skinWeight.y + boneMatZ * skinWeight.z + boneMatW * skinWeight.w) * bindMatrix;
      vec3 v = cameraPosition - (B * vec4(0., -.2, .3, 1.)).xyz; v = v * mat3(B); float yaw = -sign(position.x) * atan(v.x, -v.y);
      transformed.y -= uFar * m * smoothstep(.15, .60, yaw) * (1. - smoothstep(1.35, 1.6, yaw)) * .235 * (ax < .55 ? (ax - .25) * (ax - .25) / .6 : ax - .40);
      transformed.y += uFar * m * NEAR_EYE * smoothstep(.95, 1.45, -yaw) * .34 * max(0., ax - .56);      // and beside the nose the near eye opens a little towards the viewer; the hair before it stays
    }
  }
#endif`;
const VERT = /* glsl */`
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
attribute vec4 _mat; ${FAR_PARS}
varying vec3 vN, vRaw, vRest, vW; varying vec2 vUv2; flat varying int vMat;
void main(){
  vUv2 = uv; vMat = int(_mat.x + .5); vRest = position;
  #include <beginnormal_vertex>
  vRaw = objectNormal;
  #include <morphnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <morphtarget_vertex>
  ${FAR}
  #include <skinning_vertex>
  vN = mat3(modelMatrix) * objectNormal;
  vec4 w = modelMatrix * vec4(transformed, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w;
}`;

export const SHADOW_GLSL = /* glsl */`
uniform sampler2D uShadowMap; uniform mat4 uShadowMat; uniform float uShadowRange, uShadowTexel, uShadowBias;
// how much of a small area is covered by something no further than maxd away, looking towards the light
float covered(vec3 p, float mind, float maxd, float rad){
  vec3 s = (uShadowMat * vec4(p, 1.)).xyz * .5 + .5; if (any(lessThan(s.xy, vec2(.002))) || any(greaterThan(s.xy, vec2(.998)))) return 0.;
  float h = 0.; for (int i = 0; i < 9; i++) { vec2 o = vec2(float(i % 3) - 1., float(i / 3) - 1.) * uShadowTexel * rad; float z = texture2D(uShadowMap, s.xy + o).r, d = (s.z - z) * uShadowRange; h += step(mind, d) * step(d, maxd) * step(z, .9999); }
  return h / 9.;
}`;

// Blender's own Perlin noise, so that the painted strands land in the same places
const NOISE = /* glsl */`
uint rotl(uint x, int k){ return (x << k) | (x >> (32 - k)); }
uint fin(uint a, uint b, uint c){ c^=b; c-=rotl(b,14); a^=c; a-=rotl(c,11); b^=a; b-=rotl(a,25); c^=b; c-=rotl(b,16); a^=c; a-=rotl(c,4); b^=a; b-=rotl(a,14); c^=b; c-=rotl(b,24); return c; }
uint h1(int x){ uint s = 0xdeadbeefu + 4u + 13u; return fin(s + uint(x), s, s); }
uint h2(int x, int y){ uint s = 0xdeadbeefu + 8u + 13u; return fin(s + uint(x), s + uint(y), s); }
float fade5(float t){ return t*t*t*(t*(t*6.-15.)+10.); }
float g1(uint h, float x){ uint k = h & 15u; float g = 1. + float(k & 7u); return ((k & 8u) != 0u ? -g : g) * x; }
float g2(uint h, float x, float y){ uint k = h & 7u; float u = k < 4u ? x : y, v = 2. * (k < 4u ? y : x); return ((k & 1u) != 0u ? -u : u) + ((k & 2u) != 0u ? -v : v); }
float sn1(float p){ float f = floor(p); int i = int(f); f = p - f; return mix(g1(h1(i), f), g1(h1(i+1), f - 1.), fade5(f)) * .25; }
float sn2(vec2 p){ vec2 f = floor(p); ivec2 i = ivec2(f); f = p - f; float u = fade5(f.x), v = fade5(f.y);
  return mix(mix(g2(h2(i.x,i.y),f.x,f.y), g2(h2(i.x+1,i.y),f.x-1.,f.y), u), mix(g2(h2(i.x,i.y+1),f.x,f.y-1.), g2(h2(i.x+1,i.y+1),f.x-1.,f.y-1.), u), v) * .6616; }
float n1(float x){ return .5 * sn1(x) + .5; }
float n1d(float x){ return .5 * (sn1(x) + .5 * sn1(x * 2.)) / 1.5 + .5; }
float n2(vec2 p){ return .5 * sn2(p) + .5; }
`;

const FRAG = /* glsl */`
#include <common>
precision highp int;
uniform vec3 uLight, uFill, uFaceLight, uFlashColor; uniform sampler2D uPal, uMap; uniform vec3 uLips; uniform vec4 uGaze, uPress; uniform vec3 uPressed; uniform sampler2D uEye; uniform float uRimSide, uFistOpen, uFlash, uTip, uCheek, uWink, uSquint, uGrin, uSulk, uHush, uMute, uAsh, uGraze, uRim, uRimTail, uAura, uClock, uDim, uLit, uBurn, uWarm; uniform vec3 uDimRim;
varying vec3 vN, vRaw, vRest, vW; varying vec2 vUv2; flat varying int vMat;
${SHADOW_GLSL}
#ifdef HAIR
${NOISE}
#endif
vec4 P(int i){ return texelFetch(uPal, ivec2(i, vMat), 0); }
vec3 lin(float r, float g, float b){ vec3 c = vec3(r, g, b) / 255.; return pow((c + .055) / 1.055, vec3(2.4)); }
float ramp(float x, float a, float b){ return smoothstep(a, b, x); }
void crossLine(inout vec3 c, float x, float z, vec3 q, vec2 span, float on, float px){
  float t = (x - span.x) / (span.y - span.x), d = (z - (q.x * x * x + q.y * x + q.z)) / sqrt(1. + pow(2. * q.x * x + q.y, 2.)), in_ = step(0., t) * step(t, 1.) * on;
  c = mix(c, lin(206., 184., 197.), in_ * smoothstep(-.34, 0., d) * step(d, 0.) * t * .75); c = mix(c, lin(150., 124., 138.), in_ * smoothstep(.006 + .014 * t + px, .003, abs(d)) * (.18 + .50 * t));
}
vec3 viewRest() { // how far the camera stands to the side of the model: the direction to it, brought back into the model's own frame
  vec3 wx = dFdx(vW), wy = dFdy(vW), rx = dFdx(vRest), ry = dFdy(vRest), V = normalize(cameraPosition - vW); float a = dot(wx, wx), b = dot(wx, wy), d = dot(wy, wy), k = max(a * d - b * b, 1e-20), u = dot(V, wx), v = dot(V, wy);
  vec3 r = (rx * (u * d - v * b) + ry * (v * a - u * b)) / k + normalize(cross(rx, ry)) * dot(V, normalize(cross(wx, wy))); return r / max(length(r), 1e-6);
}
float sideways() { return viewRest().x; }
float profile() { return smoothstep(.72, .88, abs(sideways())); }
void main(){
  vec4 p0 = P(0), p4 = P(4), p5 = P(5); int type = int(p0.a + .5);
  #ifdef FRONTINK
  if (1. - vUv2.y > smoothstep(.84, .96, dot(normalize(vN), normalize(cameraPosition - vW)))) discard; // the broad ink under the jaw is only for the front
  #endif
  vec3 n = normalize(vN) * (gl_FrontFacing ? 1. : -1.), geo = normalize(cross(dFdx(vW), dFdy(vW))); if (dot(geo, cameraPosition - vW) < 0.) geo = -geo;
#ifdef LADY
  if (abs(vRest.x) < .0004 && vRest.y < -1.4 && vRest.z < -.1 && vRest.z > -.68 && abs(dot(n, normalize(cameraPosition - vW))) < .41 + abs(vRest.z + .375) * 1.6) discard; if (vUv2.x > 30. && abs(vRest.x) > .12 && dot(normalize(vN), normalize(cameraPosition - vW)) > .42) discard; // the ink beside the nose grows from the tip as the head turns
#endif
  if (p5.z > 1.5 && p5.z < 3.5 && (p5.z < 2.5 ? max(1. - vUv2.y, .001) > smoothstep(0., .06, -dot(normalize(vN), normalize(cameraPosition - vW))) : sideways() > -.955)) discard; // the ink over the brim shows only from below, the ink under it only from above; the lit edge of the blue petal turns up only from her right
#ifdef PLATE
  if (sideways() < -.42) discard; // the wing of the bow hides the lattice from her right
#endif
  float key = dot(n, uLight), nl = p5.y > .5 ? dot(normalize(vRaw), uFaceLight) : key; if (p5.x > .5) nl = max(nl, dot(n, uFill) - .12);
  float open = p4.a > 0. && dot(geo, uLight) > uGraze ? 1. - covered(vW + geo * .06, uShadowBias, p4.a, .8) : 1.;
  vec3 c;
  if (type == 1 || type == 3) {
    float s = .024; c = mix(mix(mix(p0.rgb, P(1).rgb, smoothstep(p4.x-s, p4.x+s, key)), P(2).rgb, smoothstep(p4.y-s, p4.y+s, key)), P(3).rgb, smoothstep(p4.z-s, p4.z+s, key));
    if (type == 3) c = mix(c, mix(P(6).rgb, P(7).rgb, smoothstep(-.08, 0., key)), clamp(vUv2.x * uFistOpen, 0., 1.));
  }
#ifdef HAIR
  else if (type == 2) {
    float U = vUv2.x, V = vUv2.y, Z = vRest.z, lit = smoothstep(-.015, .055, nl) * open, g = 1. - smoothstep(-11.5, -2.5, Z);
    float swing = step(abs(abs(U - 9.) - 17.), .22) * step(Z, -4.), outer = (1. - swing) * smoothstep(1.7, 2.4, abs(vRest.x)); g = mix(g, 1. - smoothstep(-11.6, -7.8, Z), outer * .85); g = max(g, swing * .9); // the loose lock is mauve, the ones over it stay white far down
    vec3 A = mix(lin(241.,238.,240.), lin(190.,157.,170.), g * g * .35 + g * .65), B = mix(lin(208.,194.,205.), lin(160.,126.,141.), g);
    A = mix(A, B, .26 * (1. - smoothstep(0., .75, nl))); c = mix(B, A, lit);
    float w = fwidth(U) * 9. * .55, ln = (1. - ramp(abs(n1d(U * 9.) - .5), max(0., .003 - w), .016 + w)) * (.0095 / (.0095 + w)) * ramp(n2(vec2(U * 5., V * .55)), .44, .60); c = mix(c, lin(158.,136.,154.), ln * .42);
    float sh = ramp(n2(vec2(U * 4.2, V * .10)), .54, .66) * lit; c = mix(c, lin(250.,246.,249.), sh * .45);
    float lo = .62 + .95 * n1d(U * 4.6), hi = 1.22 + .5 * n1(U * 3.1), ring = ramp(Z, lo, lo + .16) * (1. - ramp(Z, hi - .16, hi));
    float inhead = (1. - ramp(abs(vRest.x), 1.62, 1.80)) * (1. - ramp(vRest.y, 1.72, 1.90)); ring *= inhead * ramp(n1(U * 2.3), .40, .50) * (1. - ramp(vRest.y, .2, .6));
    // the hair under the crossed locks at the back: one flat mauve band with a scalloped upper edge
    float e1_ = -.13 + .26 * vRest.x * vRest.x, e2_ = .22 - 1.4 * (.98 - vRest.y), edge = -log(exp(-7. * e1_) + exp(-7. * e2_)) / 7.; // one smooth sweep, two loose locks running down to it
    edge -= .09 * exp(-pow((vRest.x + .10) / .13, 2.));
    float px_ = fwidth(Z), nape = step(.36, vRest.y) * inhead * step(abs(vRest.x), 1.33) * step(-2.2, Z);
    float back = ramp(vRest.y, .45, .9) * inhead * step(edge, Z), tail = 1. - inhead; c = mix(c, mix(lin(208.,186.,195.), lin(176.,142.,156.), g), tail * step(-50., U) * ramp(n1(U * 3.3 + 3.) - .10 * ramp(-Z, 6., 1.), .60, .635) * ramp(-Z, .6, 2.6) * .95); { float f = 3.78 - .594 * (vRest.z + 5.24) - .10 * (n1(U * 2.) - .5); c = mix(c, lin(207., 174., 186.), tail * profile() * step(-50., U) * ramp(f - vRest.y, -.04, .10) * ramp(-vRest.z, 4.4, 5.3) * (1. - ramp(-vRest.z, 8.4, 9.6)) * .9); } if (U < -50.) c *= vec3(1.01, .955, .975); c = mix(c, A, back * .7); // locks combed across each other from tie to tie
    { // a few long pen lines run down through the fringe
      float fr = step(vRest.y, -.7) * step(abs(vRest.x), 1.3), t_ = clamp((1.9 - Z) / 1.66, 0., 1.), g_ = 9., b_ = .08 * sin(t_ * 3.1); // each line runs down from the crown into a gap between two locks
      g_ = min(g_, abs(vRest.x - mix(-.72, -.84, pow(t_, .7)))); g_ = min(g_, abs(vRest.x - mix(-.36, -.39, t_) + b_)); g_ = min(g_, abs(vRest.x - mix(-.06, .33, pow(t_, .6)))); g_ = min(g_, abs(vRest.x - mix(.30, .66, pow(t_, .8)) - .4 * b_)); g_ = min(g_, abs(vRest.x - mix(.52, .80, pow(t_, .7)))); float fw_ = fwidth(vRest.x);
      c = mix(c, lin(176., 160., 172.), fr * smoothstep(.004 + .012 * t_ + fw_, .003, g_) * step(.02, t_) * step(t_, .99) * (.75 * smoothstep(.0, .45, t_))); }
    crossLine(c, vRest.x, Z, vec3(-0.190, 0.768, 1.629), vec2(1.240, -0.450), back, px_);
    crossLine(c, vRest.x, Z, vec3(-0.260, -1.320, 0.665), vec2(-1.560, -0.450), back, px_);
    crossLine(c, vRest.x, Z, vec3(-0.430, 1.096, 0.688), vec2(1.110, -0.190), back, px_);
    crossLine(c, vRest.x, Z, vec3(-0.054, -0.883, 0.281), vec2(-1.620, -0.060), back, px_);
    crossLine(c, vRest.x, Z, vec3(-0.007, 0.737, 0.054), vec2(1.370, -0.060), back, px_);
    crossLine(c, vRest.x, Z, vec3(-0.580, -1.986, -0.844), vec2(-1.690, -0.580), back, px_);
    c = mix(c, c * vec3(.93, .83, .87), nape * smoothstep(edge + .42, edge, Z)); // the white fades to mauve before it ends
    c = mix(c, mix(lin(196.,166.,180.), lin(180.,146.,160.), ramp(Z, edge - .15, -1.5)), nape * smoothstep(edge + px_, edge - px_, Z)); c = mix(c, lin(146.,116.,130.), nape * smoothstep(.022 + px_, .012, abs(Z - edge)) * .8);
    c = mix(c, vec3(1., .991, 1.), ring * ramp(dot(n, normalize(cameraPosition - vW)), .45, .72) * lit * .62 * (1. - .72 * max(uHush, uAsh)));
    c *= mix(vec3(1.), vec3(.87, .84, .86), max(uHush, uAsh)); // the close shot on air: soft grey silver instead of white
  }
#endif
  else {
    vec4 p1 = P(1), p2 = P(2); vec3 A = p0.rgb;
#ifdef TEX
    A = texture2D(uMap, vUv2).rgb;
#ifdef BLUSH
    if (uMute > .5 && vRest.y < -.5 && abs(vRest.x) < .56 && abs(vRest.z + .735) < .085) A = texture2D(uMap, vUv2 + vec2(0., .055)).rgb;      // an open mouth takes the place of the drawn one
#endif
#endif
#ifndef LADY
    { float side = profile(); // seen in profile
#ifdef FACE
      A = mix(A, max(A, lin(253., 236., 231.)), side * smoothstep(-1.27, -1.33, vRest.z) * step(abs(vRest.x), .55)); // the pen line under the chin is only for the front
#endif
      if (vRest.y < -1. && vRest.z < -6. && vRest.z > -9. && min(length(A - lin(150., 143., 164.)), length(A - lin(240., 238., 247.))) < .008 && side > .5) discard; if (vRest.y < -1. && vRest.z < -6. && vRest.z > -9. && side < .5 && min(length(A - lin(178., 174., 192.)), min(length(A - lin(244., 241., 250.)), length(A - lin(158., 150., 174.)))) < .008) discard; if (vRest.z > -5. && length(A - lin(238., 150., 150.)) < .008 && side < .5) discard; // small trims drawn for one side only: the lace under the bow from the front, the piping of the collar from the side
      if (vRest.y < .10 && vRest.z < -2.0 && vRest.z > -4.80 && vRest.y > -1.56 && abs(vRest.x) < 2.2) { float wh = step(.62, min(A.g, A.b)) * step(A.r - A.b, .07); A = mix(A, lin(122., 27., 33.), wh * side * step(vRest.y, -.10)); } // the lace in front is edge-on there, only the dark red facing and its piping are left
      if (vRest.y > -.10 && vRest.y < 1. && vRest.z < -1.95 && vRest.z > -2.5 && abs(vRest.x) < 2.2) A = mix(A, lin(122., 27., 33.), step(.62, min(A.g, A.b)) * step(A.r - A.b, .07) * side);
      if (abs(vRest.x) > 4.4 && vRest.z < -9.6 && vRest.z > -13.) { float ed = 1. - vUv2.y; A = mix(A, lin(202., 194., 212.), side * step(.75, min(A.r, A.b)) * smoothstep(.04, .10, vUv2.y) * smoothstep(.80, .74, vUv2.y) * .9); } // the lace of the sleeve is lilac inside its white edge
      if (vRest.y < -.30 && vRest.z < -2.4 && vRest.z > -4.6 && length(A - lin(112., 24., 30.)) < .01) A = mix(A, lin(196., 30., 42.), side); }
#endif
#if defined(SHEER) && defined(LADY)
    A = mix(A, lin(224., 220., 236.), .85 * smoothstep(.50, .80, -geo.x) * step(vRest.x, 1.45)); A = mix(A, lin(174., 162., 209.), .85 * smoothstep(-.04, -.42, geo.z) * smoothstep(-.4, .5, vRest.x) * step(vRest.x, 1.45)); // seen from the side the stitching sinks into the fold
#endif
#ifdef PETAL
    if (gl_FrontFacing) A = mix(lin(70., 67., 90.), lin(27., 26., 34.), smoothstep(-.10, 1.05, 1. - vUv2.y + 1.3 * (vUv2.x - .5) * (vUv2.x - .5) + .05 * cos(vUv2.x * 22.)));      // the bright side of a petal never shows from behind
    A = mix(A, lin(16., 14., 20.), max(smoothstep(.955, .980, 1. - vUv2.y), smoothstep(.93, .97, abs(vUv2.x * 2. - 1.))));      // every petal keeps a thin black rim
#endif
#ifdef FACE
    if (uGaze.w > .001 && vRest.y < -.2) { // the eye redrawn inside its own lids so that the iris can roll and shrink. uGaze: across, up, size, on
      float sd = sign(vRest.x); vec2 e = vec2(abs(vRest.x), vRest.z), E = (e - vec2(.15, -.60)) / vec2(1.15, .95); if (E.x > 0. && E.x < 1. && E.y > 0. && E.y < 1.) { float hole = texture2D(uEye, E).r;
        vec2 o = vec2(.76, -.0146), q = (e - o - vec2(uGaze.x * sd, uGaze.y)) / uGaze.z; float d = length(q / vec2(.262, .297)), w = fwidth(d); vec2 g = vec2(o.x + q.x, clamp(o.y + q.y, -.200, .160)); vec3 iris = textureGrad(uMap, vec2(.5 + sd * g.x * .3125, .5 - g.y * .3125), dFdx(vUv2), dFdy(vUv2)).rgb;
        vec3 white = mix(lin(253., 247., 251.), lin(168., 146., 172.), smoothstep(.02, .17, e.y + .10 * abs(e.x - .75))); A = mix(A, mix(white, iris, smoothstep(1. + w, 1. - w, d)), hole * uGaze.w); } }
    if (uCheek + uSulk > .001 && vRest.y < -.2) { float sulk = min(1., max(uCheek, uSulk)); // the blown-up cheek: a flushed disc with its fold beside the mouth, and a sulky little mouth in place of the smile
      vec2 m = vec2(vRest.x + .03, vRest.z + .86); float px = length(fwidth(vRest.xz)) * .7, gone = smoothstep(1.25, .85, length(m / vec2(.36, .14)));
      A = mix(A, texture2D(uMap, vUv2 + vec2(0., .045)).rgb, gone * sulk);
      A = mix(A, lin(254., 238., 236.), (vRest.x > 0. ? uWink : uSquint) * smoothstep(.22, .30, abs(vRest.x)) * smoothstep(-.62, -.52, vRest.z) * smoothstep(.20, .10, vRest.z)); // nothing of the open eye shows below the shut lid
      A = mix(A, lin(254., 240., 238.), smoothstep(1.15, .80, length(vec2(vRest.x, vRest.z + .80) / vec2(.40, .125))) * sulk); // the smile she wears underneath
      // the full cheek: one soft pale-pink round beside the mouth, crisp towards the nose and melting into the jaw, with a wet little shine on top; the other side only warms
      for (int i = 0; i < 2; i++) { float sd = i == 0 ? 1. : -1.; vec3 d = vRest * vec3(sd, 1., 1.) - vec3(.80, -1.18, -.82); vec2 q = vec2(dot(d.xy, vec2(.85, .53)) / .92, d.z / 1.06); float R = dot(d.xy, vec2(.53, -.85)) < -.62 ? 9. : length(q), ang = dot(normalize(q), vec2(-.96, .28)), soft = mix(.20, .015, smoothstep(-.4, .6, ang)), disc = smoothstep(.500 + px, .495 - soft - px, R);
        A = mix(A, A * vec3(1., .835, .845), disc * uCheek * (1. - uPressed.x) * (i == 0 ? 1. : .30));
        if (i == 0) { float dirc = dot(normalize(q), vec2(-1., -.02)), fold = smoothstep(.010 + px, .002, abs(R - .497)) * smoothstep(.86, .97, dirc); A = mix(A, vec3(.42, .14, .13), fold * uCheek * (1. - uPressed.x) * .85); vec2 h = (q - vec2(-.02, .27)) * mat2(.94, .34, -.34, .94); A = mix(A, vec3(1., .985, .97), smoothstep(1., .55, length(h / vec2(.11, .034))) * uCheek * (1. - uPressed.x) * .35); } }
      // a tiny flat mouth: level along the top, its far corner turned down, a sliver of teeth underneath
      float shutm = sulk * (1. - smoothstep(.02, .10, uLips.x)) * (1. - uLips.z) * (1. - uPressed.x); float w = .235, x = (m.x - .055) / w, top = .030 + .016 * sin(x * 2.2) - .095 * pow(smoothstep(-.55, -1.05, x), 1.4), in_ = step(abs(x), 1.), ln = smoothstep(.0135 + px, .004, abs(m.y - top)) * smoothstep(1.06, .96, abs(x));
      float low = top - .078 * smoothstep(-1., -.45, x) * smoothstep(1., .75, x); float teeth = in_ * smoothstep(px, -px, m.y - top) * smoothstep(-px, px, m.y - low); A = mix(A, vec3(1., .985, .975), teeth * shutm); A = mix(A, vec3(.24, .06, .07), ln * shutm);
      A = mix(A, lin(254., 238., 236.), uPressed.x * max(smoothstep(-.05, .02, vRest.x) * smoothstep(.30, .22, vRest.z), smoothstep(-.42, -.34, vRest.x) * smoothstep(-.12, -.20, vRest.z)));
      if (uLips.x > .02) { // grumbling: a dark red mouth, wavy when she is startled, with a fang at its near corner. uLips: how far open, how jagged, how pursed
        float W = mix(.205, .27, uLips.y), X = (m.x - .035) / W, wob = .010 * uLips.y * sin(X * 8.5 + .6), up = .050 + .012 * cos(X * 3.) + wob - .035 * (1. - .7 * uLips.y) * X * X, lo = up - .245 * uLips.x * pow(max(0., 1. - pow(abs(X), 4.)), .55) * (1. - .18 * X) + wob * .6, in_ = step(abs(X), 1.) * smoothstep(-px, px, up - m.y) * smoothstep(-px, px, m.y - lo);
        vec3 M = mix(vec3(.31, .020, .035), vec3(.60, .10, .12), smoothstep(.05, -.04, m.y - mix(lo, up, .42)) ); float f1 = step(m.y, up) * smoothstep(px, -px, abs(X + .66) * W - .048 * (1. - (up - m.y) / .105)), f2 = step(m.y, up) * smoothstep(px, -px, abs(X - .72) * W - .024 * (1. - (up - m.y) / .045)), e = smoothstep(.013 + px, .003, min(abs(m.y - up), abs(m.y - lo))) * smoothstep(1.05, .98, abs(X));
        float k = min(1., uLips.x * 9.); A = mix(A, M, in_ * k); A = mix(A, vec3(.22, .03, .05), e * k); A = mix(A, vec3(1., .97, .96), max(f1, f2) * k); }
      if (uLips.z > .01 && uPressed.x < .5) { // a little kiss of a mouth: pale pink lips pushed out, a dark dot between them
        vec2 q = m - vec2(.02, -.01); A = mix(A, vec3(.97, .47, .52), smoothstep(1.1, .45, length((q - vec2(.035, 0.)) / vec2(.15, .115))) * uLips.z * .62); A = mix(A, vec3(1., .93, .92), smoothstep(1., .4, length((q - vec2(.06, .045)) / vec2(.065, .022))) * uLips.z * .7); A = mix(A, vec3(.30, .05, .07), smoothstep(1. + px * 20., .8, length((q + vec2(.055, 0.)) / vec2(.030, .050 + .012 * sin(q.x * 40.)))) * uLips.z); }
    }
#endif
#ifdef FACE
    if (uGrin > .001 && vRest.y < -.2) { // a broad smile with a row of teeth
      vec2 m = vec2(vRest.x, vRest.z + .86); float px = length(fwidth(vRest.xz)) * .7; A = mix(A, texture2D(uMap, vUv2 + vec2(0., .045)).rgb, smoothstep(1.25, .85, length(m / vec2(.34, .13))) * uGrin);
      float x = m.x / .215, up = .020 + .040 * x * x, lo = -.062 + .122 * x * x, in_ = step(abs(x), 1.); A = mix(A, vec3(1., .985, .975), in_ * smoothstep(px, -px, m.y - up) * smoothstep(-px, px, m.y - lo) * uGrin);
      float ln = max(smoothstep(.010 + px, .002, abs(m.y - up)), smoothstep(.008 + px, .001, abs(m.y - lo)) * .75) * smoothstep(1.07, .98, abs(x)); A = mix(A, vec3(.30, .06, .07), ln * uGrin); }
#endif
    float lit = smoothstep(p1.a, p2.a, nl) * open; c = mix(A * p1.rgb, A, lit);
#ifndef TEX
    c = mix(p1.rgb, A, lit);
#endif
    c = mix(c, p2.rgb, step(P(3).a, dot(n, normalize(uLight + vec3(0., .1, 1.)))) * lit);
  }
#ifndef FACE
#ifndef HAIR
  if (uCheek > 0. && vRest.z < -1.2 && vRest.z > -6.) c *= mix(vec3(1.), vec3(.36, .13, .17), min(1., uCheek) * smoothstep(-5.0, -3.5, vRest.z) * smoothstep(1.75, 1.35, length(vRest.xy))); // under the round chin the neck lies in deep shade
#endif
#endif
  if (type == 1 || type == 3) c = mix(c, uFlashColor * 1.25, uFlash * (.10 + .75 * pow(1. - abs(dot(n, normalize(cameraPosition - vW))), 2.)));
  // light from the glowing horizon catches the far edge of the shaded side
  if (uAura > 0.) { // charged with the skill: a hot pink edge with gold sparks running along it
    float e = 1. - abs(dot(n, normalize(cameraPosition - vW))); vec3 q = vW * .9 + vec3(0., -uClock * 5., 0.); float sp = sin(q.x * 2.1 + sin(q.y * 1.3) * 2.) * sin(q.y * 1.9 + sin(q.z * 1.7) * 2.) * sin(q.z * 2.3 + q.x);
    c = mix(c, vec3(1., .03, .17), uAura * smoothstep(.42, .92, e) * .85); c = mix(c, vec3(1.5, .60, .10), uAura * smoothstep(.22, .50, sp) * smoothstep(.45, .75, e)); }
  if (uRim > 0. && p5.y < .5) { float e = 1. - abs(dot(n, normalize(cameraPosition - vW))); c += vec3(.15, .13, .36) * uRim * (p5.z < -1.5 ? .15 : 1.) * (vRest.z < -9. && vRest.y > .3 ? uRimTail : 1.) * smoothstep(-.45, .0, n.y) * (uRimSide > 0. && abs(vRest.x) < 3.4 && vRest.z < -3.2 && vRest.z > -9. ? .24 * smoothstep(.78, .95, e) : smoothstep(.58, .78, e)) * smoothstep(.25, -.35, key); }      // under a raised arm the coat side keeps a thin rim
  if (p5.z < -.5 && p5.z > -1.5) { float e = 1. - abs(dot(normalize(vN), normalize(cameraPosition - vW))); c = mix(c, lin(236., 240., 250.), .62 * smoothstep(.66, .84, e) * smoothstep(-.15, .35, vN.y) * smoothstep(1.5, 2.5, vRest.z)); }      // a thin bright edge round her crown
  if (uGaze.w > 0. && (vMat == 13 || vMat == 32) && vRest.y < -.5 && abs(vRest.x) > .3 && c.g < c.r * .42 && c.b > c.g * 1.25) c *= mix(vec3(1.), vec3(.66, .54, .62), uGaze.w * smoothstep(.0, .12, c.b - c.g));
  if (uHush > 0.) { // the close shot on air: flushed skin, a beret of one deep wine red, quieter reds in the braid
    if (vMat == 13 || vMat == 32) { float pale = smoothstep(1., .25, length(vec2(vRest.x - .05, vRest.z + .78) / vec2(.62, .62))) * step(vRest.y, -.2) * step(-1.6, vRest.z); c *= mix(vec3(1.), mix(vec3(.965, .755, .885), vec3(.985, .885, .955), pale), uHush);
      if (vRest.y < -.5 && abs(vRest.x) > .3 && c.g < c.r * .42 && c.b > c.g * 1.25) c *= mix(vec3(1.), vec3(.52, .42, .50), uHush * smoothstep(.0, .12, c.b - c.g)); } // the open eye: deep plum
    else if ((vMat == 40 || vMat == 26) && vRest.z > 1. && dot(vRest.xz, vec2(-.54, .84)) < 2.72) c = mix(c, mix(lin(74., 4., 18.), lin(122., 10., 30.), smoothstep(-.9, .75, n.y * .55 + n.x * .35 + (vRest.x + .8) * .28)), uHush);
    else if (vRest.z < 0. && (vMat == 53 || vMat == 44 || type == 1) && c.r > .55 && c.g > c.r * .55 && c.r - c.b > .03) c = mix(c, c * vec3(.97, .70, .79), uHush);
    else if (vRest.z > .5 && vRest.z < 4. && c.r > c.g * 4.) c = mix(c, c * vec3(.68, .55, .75), uHush);
  }
#ifdef FACE
  if (uPressed.x > 0. && vRest.y < -.2) { // the cheek squashed flat against the glass, drawn in the picture plane of the shot: s is a pixel of the 1280x720 frame
    vec2 s = vec2(dot(vRest, vec3(46.764, 58.810, -17.296)) + 447.37, dot(vRest, vec3(-11.088, -15.715, -72.418)) + 330.30); { vec2 g = (s - vec2(438., 425.)) / 26., h = (s - vec2(407., 457.)) / vec2(24., 18.), f = (s - vec2(348., 428.)) / vec2(22., 31.); s += exp(-.5 * dot(g, g)) * vec2(15., 7.) + exp(-.5 * dot(h, h)) * vec2(-13., -1.) + exp(-.5 * dot(f, f)) * vec2(-20., 2.); } float w = max(.7, length(fwidth(s)) * .7), k = uPressed.x;
    vec2 q = (s - uPress.xy) / uPress.zw; float R = length(q), e = 1. / min(uPress.z, uPress.w);
    float edge = s.y < 372. ? mix(364., 345., smoothstep(338., 372., s.y)) : mix(345., 379., smoothstep(384., 452., s.y)), shade; edge += 24. * max(0., 1. - uPressed.y * 2.); shade = smoothstep(edge + 5., edge - 5., s.x);
    vec3 T = mix(lin(254., 241., 237.), lin(254., 232., 226.), smoothstep(392., 410., s.x)); T = mix(T, lin(252., 202., 207.), shade);
    T = mix(T, lin(253., 197., 198.), smoothstep(-4., 5., s.y - 441. + (s.x - 440.) * .75) * smoothstep(408., 424., s.x)); // the shade under the jaw
    T = mix(T, lin(255., 236., 234.), smoothstep(1. + 9. * e, 1. + 4. * e, R) * smoothstep(-.2, .5, q.y) * uPressed.y); // flesh pushed out around the glass catches the light
    T = mix(T, mix(lin(251., 203., 209.), lin(252., 211., 215.), smoothstep(-.4, 1., q.x * .4 + q.y * .7)), smoothstep(1. + 1.6 * e, 1. - 1.6 * e, R) * uPressed.y); // one flat even tone: no shine, no roundness
    c = mix(c, c / lin(251., 218., 222.) * T, k);
    c = mix(c, c * vec3(.99, .78, .82), smoothstep(1., .5, length((s - vec2(377., 416.)) / vec2(14., 7.5))) * k * (1. - uPressed.z)); // her lips, pushed together
    { vec2 a = s - vec2(351.5, 367.), d = vec2(-5.5, 5.), v = s - vec2(346., 372.); float h = clamp(dot(a, d) / dot(d, d), 0., 1.), l = min(length(a - d * h), length(vec2(v.x, v.y - clamp(v.y, 0., 6.)))); c = mix(c, lin(150., 92., 98.), smoothstep(w * 1.3, w * .4, l) * .75 * k); } // the tip of the nose, one bent stroke
    if (vRest.x < -.6 && c.r > c.g * 2.6 && vRest.z < -.22) c *= .4;
    float a = clamp((s.y - 392.) / 29., 0., 1.), fx = uPress.x - uPress.z - 4.5 + 7. * a * a; float fold = smoothstep(w * 1.3, w * .4, abs(s.x - fx)) * smoothstep(391., 396., s.y) * smoothstep(423., 414., s.y); c = mix(c, lin(150., 98., 104.), fold * k * uPressed.z * .85); // where it folds against the corner of the mouth
    vec2 m = s - vec2(367., 409.); float r = uPress.x - uPress.z - 371., top = 3.2 - 5.2 * smoothstep(-1., 9., m.x) + m.x * .02, ln = max(smoothstep(w * 1.3, w * .4, abs(m.y - top)) * step(0., m.x) * smoothstep(r + 1., r - 1., m.x), smoothstep(w * 1.3, w * .4, abs(m.x + .2 - .012 * m.y * m.y)) * smoothstep(1.8, 3.4, m.y) * smoothstep(12.5, 9., m.y));
    c = mix(c, lin(255., 247., 244.), step(top, m.y) * smoothstep(-.5, 1., m.x) * smoothstep(r + 1., r - 1., m.x) * smoothstep(15., 9., m.y) * k * uPressed.z * .9); c = mix(c, lin(118., 70., 78.), ln * k * uPressed.z);
    c = mix(c, lin(70., 26., 34.), smoothstep(1.15, .75, length((s - vec2(365.5, 413.)) / vec2(1.7, 3.6))) * k * (1. - uPressed.z)); // just the dark far corner of it, before
  }
#endif
  if (uWarm > 0.) { // lamplight in a warm room: the kit's characters are painted as on a sheet, under white light
    vec3 g = c; float lit = 1. - abs(dot(n, normalize(cameraPosition - vW)));
#ifdef COIF
    float low = smoothstep(1.25, .15, vRest.z) * smoothstep(-.85, -1.25, vRest.y); // the fringe thins out to a light brown over the brow, the long hair sinks into warm black
    #ifdef SIDEHAIR
    low *= .15; g *= mix(vec3(1.), vec3(.52, .45, .62), smoothstep(.25, .85, lit) * smoothstep(.05, -.45, viewRest().y)); // the sheet turns dark where it bends away
    #endif
    g = g * mix(vec3(1.04, .93, 1.13), vec3(.76, .67, .86), smoothstep(.5, -3., vRest.z)) + vec3(.040, .026, .036) * low * smoothstep(-1.1, .1, vRest.z);
#endif
#ifdef BLUSH
    g *= mix(vec3(1.), vec3(1., .955, .96), smoothstep(.34, .92, lit)); g *= 1. + .28 * smoothstep(.04, .22, g.b - g.g); // the iris catches the lamp // light bleeds red through the edge of the cheek
#endif
#ifdef SHADE
    g *= vec3(.70, .685, .80);
#endif
    vec3 s = pow(max(g, 0.), vec3(1. / 2.2)); float hi = max(s.r, max(s.g, s.b)), lo = min(s.r, min(s.g, s.b)), pure = smoothstep(.30, .62, (hi - lo) / max(hi, .001)); pure = max(pure, step(1.001, max(c.r, max(c.g, c.b))));
    vec3 t = s; t.b = mix(t.b, min(t.b, max(t.r, t.g)), .12); t *= mix(vec3(1.0, .965, .985), vec3(.952, .950, .950), smoothstep(.15, .85, dot(s, vec3(.3, .6, .1))));
    t *= mix(vec3(1.), vec3(1.05, 1.10, 1.13), smoothstep(.16, .26, s.r - s.g) * step(.7, s.r) * step(s.g * .85, s.b)); // the shade on her skin stays light
    s = mix(s, vec3(1., .90, .58), .42 * smoothstep(.55, .72, s.g) * smoothstep(.75, .95, s.r) * step(s.b, .5) * step(hi, 1.)); // and gold shines pale
    c = mix(c, pow(mix(t, s, pure), vec3(2.2)), uWarm * (1. - uDim) * (type == 0 ? 1. - .85 * min(1., p5.z) : 1.)); }
#ifdef LADY
  if (p5.z > 3.5) { vec3 r = viewRest(); c = mix(c, lin(58., 52., 74.), smoothstep(.02, -.10, dot(normalize(vRest.xy - vec2(-.206, .373)), r.xy)) * smoothstep(.0, -.05, dot(r, vec3(-.143, .099, .985)))); } // seen from below, the far side of the brim has only its ink
  if (p5.z > .5 && p5.z < 1.5) { vec3 q = normalize((viewMatrix * vec4(n, 0.)).xyz); float e = length(q.xy - vec2(-.13, .25)); c = mix(mix(lin(238., 235., 226.), lin(232., 230., 217.), smoothstep(.30, .75, q.z - .35 * q.y + .1)), mix(lin(212., 203., 216.), lin(180., 168., 190.), smoothstep(.88, 1.12, e)), smoothstep(.855, .885, e)) * (1. - uDim); } // a pearl is drawn with a crescent of shade at its lower right, however she turns
#endif
#ifdef SHADE
  c *= mix(vec3(1.), vec3(.62, .60, .74), uDim);
#endif
#ifdef BLADE
  if (uTip > 0. && vRest.z < -13.) { float q = smoothstep(BLADE_A, BLADE_A + .3, vRest.y), g = smoothstep(.10, .45, c.r), z = smoothstep(BLADE_A, 19.5, vRest.y); c = mix(c, mix(mix(vec3(.030, .055, .24), vec3(.08, .42, 1.05), z * z * z), vec3(.80, .92, 1.2), g), q * uTip); }      // lit from inside by the blue fire
#endif
  if (uDim > 0.) { float e = 1. - abs(dot(normalize(n), normalize(cameraPosition - vW))); c = c * mix(vec3(1.), vec3(.15, .155, .24), uDim) + uDimRim * uDim * (uRimSide > 0. && abs(vRest.x) < 3.4 && vRest.z < -3.2 && vRest.z > -9. ? .4 * smoothstep(.82, .98, e) : smoothstep(.62, .95, e)) * .55 * (1. - uBurn * step(vRest.y, -.7) * step(abs(vRest.x), 1.35) * step(-.9, vRest.z) * step(vRest.z, 2.5))
#ifdef NORIM
    * .22
#endif
#ifdef SHADE
    * .14
#endif
    ; }      // she stands in the dark, a cold light behind her
  if (uLit > 0.) { float e = 1. - abs(dot(normalize(n), normalize(cameraPosition - vW))); c += uLit * (c * .55 + vec3(.012, .020, .038) + vec3(.16, .42, .55) * smoothstep(.50, .92, e)); }      // while she fights her dark clothes stay clear of the dark stage
  if (vRest.x > 3.4) c *= mix(vec3(1.), vec3(1.06, .88, .97), uBurn);
  if (vRest.x < -3.4) c = mix(c, vec3(dot(c, vec3(.33))) * vec3(.52, .36, .50) + vec3(.02, .008, .03), uBurn);      // the claws sink into the dark
#ifdef TEX
#ifdef BLUSH
  c *= mix(vec3(1.), vec3(1.24, .90, 1.0), uBurn);
  if (uBurn > 0. && vRest.y < -.9 && abs(vRest.x) < .8) { // the flat line of the mouth gives way to a slow smile
    float w = smoothstep(.62, .50, abs(vRest.x)) * smoothstep(.22, .15, abs(vRest.z + 1.02)) * uBurn; vec3 T0 = texture2D(uMap, vUv2).rgb; c *= mix(vec3(1.), clamp(texture2D(uMap, vUv2, 6.).rgb / max(T0, .01), .96, 12.), w);
    float a = vRest.x / .50, z = vRest.z + 1.02 - .10 * a * a, th = .009 * (1. - .5 * a * a); c = mix(c, vec3(.30, .11, .13), smoothstep(th + .012, th - .004, abs(z)) * step(abs(a), 1.) * uBurn * .85); c += vec3(.10, .07, .075) * smoothstep(.07, .0, abs(z + .06)) * smoothstep(.9, .3, abs(a)) * uBurn; }
  { vec2 q = vec2(abs(vRest.x) / .085, (vRest.z + .40) / .20); c = mix(c, vec3(.92, .72, .74), smoothstep(1.1, .8, q.x + abs(q.y)) * uBurn * .75 * step(vRest.y, -1.2)); }      // a spark of light on the bridge of the nose
#endif
#if defined(COIF) || defined(TRESS)
  c = mix(c, vec3(.010, .006, .019) + min(c, vec3(.05)) * vec3(.30, .20, .46), uBurn);
#endif
#ifdef SHADE
  if (uBurn > 0.) { float r = length((vUv2 - .5) / vec2(.464, .371)); c = mix(c, texture2D(uMap, vUv2).rgb * mix(vec3(.085, .070, .135), vec3(.19, .175, .34), smoothstep(.2, .95, r)), min(1., uBurn * 1.34)); c += (vec3(.05, .16, 1.1) * exp(-max(.985 - r, 0.) * 13.) + vec3(.65, .95, 1.1) * exp(-max(.985 - r, 0.) * 55.) * 1.4) * uBurn; }      // no shadow on the brim, but fire along its edge
#endif
#ifdef LID
  c = mix(c, vec3(.060, .012, .030), uBurn * .94);      // a heavy, shadowed lid
#endif
  if (uBurn > 0. && uWarm > 0.) { // her eyes burn red: the iris itself turns, a hot flush lies under them
    vec2 e = vec2(abs(vRest.x) - .82, vRest.z - .14); float near = smoothstep(.62, .45, abs(e.x)) * smoothstep(.55, .40, abs(e.y)) * step(vRest.y, -.6);
    if (near > 0.) { vec3 T0 = texture2D(uMap, vUv2).rgb; float iris = smoothstep(.30, .55, (T0.b - T0.g) / (T0.b + .02)) * smoothstep(.03, .09, T0.b) * smoothstep(.95, .70, T0.g), k = dot(T0, vec3(.5, .3, .2)); vec3 h = mix(vec3(.10, .0, .012), vec3(1.05, .012, .20), smoothstep(.03, .22, k)); h += vec3(.2, .30, .42) * smoothstep(.30, .75, k); { float g = (vRest.z - .13) / .17; h = h * mix(1.2, .50, smoothstep(-.5, .8, g)) + vec3(.45, .85, .90) * smoothstep(-.05, -.70, g) * smoothstep(.03, .22, k); h = mix(h, vec3(.09, .02, .10), smoothstep(-1.05, -1.15, g)); } c = mix(c, h, iris * near * uBurn); }
    { float e = (abs(vRest.x) - .80) / .37, lo = .185 + .09 * e * e, hi = .325 - .05 * e * e; c = mix(c, vec3(.045, .008, .022), smoothstep(lo - .012, lo + .012, vRest.z) * smoothstep(hi + .012, hi - .012, vRest.z) * step(vRest.y, -.6) * uBurn); }      // the upper lid hangs over a third of the iris
    vec2 q = vec2(abs(vRest.x) - .78, vRest.z + .34); float fl = exp(-dot(q * vec2(1.7, 3.6), q * vec2(1.7, 3.6))) * step(vRest.y, -.6), ha = smoothstep(.030, .012, abs(fract((q.x * 1.0 + q.y * .22) * 13.) - .5) * .16) * smoothstep(.40, .20, abs(q.x)) * smoothstep(.17, .06, abs(q.y)); c = mix(c, vec3(.66, .030, .13), (fl * .78 + ha * .20) * uBurn * smoothstep(1.14, 1.02, abs(vRest.x)) * smoothstep(.10, .20, c.r));
  }
#endif
  float alpha = 1.;
#ifdef SHEER
#ifdef LADY
  { vec3 a = texture2D(uMap, vUv2).rgb; c = mix(c, a * vec3(.90, .90, .84), smoothstep(.08, .16, a.b - a.r)); }      // the folded-under band is one even lavender
#endif
  alpha = texture2D(uMap, vUv2).a;      // the loops of the bow thin out towards their ends, the embroidery stays
#endif
  gl_FragColor = vec4(c, alpha);
  #include <colorspace_fragment>
}`;

const LINE_VERT = /* glsl */`
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
attribute vec4 _mat; attribute vec4 _ol; ${FAR_PARS} uniform float uLineMin, uFlash, uAura; uniform vec3 uLines[8], uFlashColor, uFarLine; varying vec3 vC; varying float vFront;
void main(){
  vec3 objectNormal = _ol.xyz; vC = uLines[int(_mat.y + .5)];
  #include <morphnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <morphtarget_vertex>
  ${FAR}
  #include <skinning_vertex>
  vec4 w = modelMatrix * vec4(transformed, 1.); float wd = _ol.w * .06, far = distance(w.xyz, cameraPosition) * uLineMin;
  vec3 d = normalize(mat3(modelMatrix) * objectNormal); vFront = dot(d, normalize(cameraPosition - w.xyz));
  // hundreds of strands would turn to noise far away, so their lines grow softer instead of staying one pixel wide
  float hair = step(abs(_mat.y - 2.), .5) * step(1e-6, uLineMin) * smoothstep(40., 110., distance(w.xyz, cameraPosition)); vC = mix(vC, uFarLine, hair * .75);
  float glow = max(_mat.y < .5 ? uFlash : 0., uAura * (_mat.y > 1.5 && _mat.y < 2.5 ? .7 : 1.)); vC = mix(vC, mix(uFlashColor, vec3(1.), .18 - .14 * uAura) * 1.5, min(1., glow)); // charged: the ink line turns to light
  w.xyz += d * max(wd, min(far * (1. - (uFarLine.x < .1 ? .9 : -.30) * hair), wd * (uFarLine.x < .1 ? 2.6 : 2.6 + 5. * hair))) * (1. + glow * (1.5 + 1.1 * uAura)); w.xyz += normalize(cameraPosition - w.xyz) * (.045 * hair * step(.004, _ol.w) - .05 * _mat.z); gl_Position = projectionMatrix * viewMatrix * w;      // drawn a touch nearer, or a strand lying on the next one leaves a dotted line; _mat.z sinks the line of a dented surface behind its far ridge
}`;
const LINE_FRAG = /* glsl */`
varying vec3 vC; varying float vFront;
// in narrow creases the shell folds over itself; those pieces face the viewer and are not outlines
void main(){ if (vFront > .3) discard; gl_FragColor = vec4(vC, 1.);
  #include <colorspace_fragment>
}`;
const DEPTH_VERT = /* glsl */`
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
void main(){
  #include <skinbase_vertex>
  #include <begin_vertex>
  #include <morphtarget_vertex>
  #include <skinning_vertex>
  gl_Position = projectionMatrix * modelViewMatrix * vec4(transformed, 1.);
}`;

// the warm shade a fringe throws on the face: a copy of each lock just behind it, drawn only where the face shows (stencil), once per pixel, so it hugs the hair from every side
const hairShade = () => new THREE.ShaderMaterial({ name: 'HairShade', uniforms: { uFar: shared.uFar }, vertexShader: DEPTH_VERT.replace('void main', '#define NEAR_EYE 0.\n' + FAR_PARS + '\nvoid main').replace('#include <morphtarget_vertex>', '#include <morphtarget_vertex>' + FAR), fragmentShader: 'void main(){ gl_FragColor = vec4(.945, .80, .735, 1.); }', side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor, stencilWrite: true, stencilRef: 1, stencilFunc: THREE.EqualStencilFunc, stencilZPass: THREE.IncrementStencilOp });
export function surfaceMaterial(name, map, lady = false) {
  if (name === 'HairShade') return hairShade();
  return new THREE.ShaderMaterial({ name, stencilWrite: true, stencilRef: /^Face_?$/.test(name) ? 1 : 0, stencilZPass: THREE.ReplaceStencilOp, uniforms: { ...shared, uMap: { value: map || null } }, vertexShader: VERT, fragmentShader: FRAG, side: name === 'Scarf' ? THREE.FrontSide : THREE.DoubleSide, transparent: name === 'Scarf', defines: { ...(lady ? { LADY: 1 } : {}), ...(/^Petal(Tip|Blue|Vein|Plain|Black|Navy)$/.test(name) ? { PETAL: 1 } : {}), ...(name === 'Scarf' ? { SHEER: 1 } : {}), ...(name === 'BowPlate' ? { PLATE: 1 } : {}), ...(name === 'Hair' ? { HAIR: 1 } : {}), ...(/^Hair/.test(name) ? { NORIM: 1 } : {}), ...(/^Fringe/.test(name) ? { TRESS: 1 } : {}), ...(/^(Hair_|HairF|HairSide|HairBack|PlaitT)$/.test(name) ? { COIF: 1 } : {}), ...(name === 'HairSide' ? { SIDEHAIR: 1 } : {}), ...(map ? { TEX: 1 } : {}), ...(name === 'Face' ? { FACE: 1 } : {}), ...(name === 'Face_' ? { BLUSH: 1 } : {}), ...(name === 'Lid_' ? { LID: 1 } : {}),  ...(/^(FrontInk|NoseHi|NoseBr)$/.test(name) ? { FRONTINK: 1 } : {}), ...(name === 'Under' ? { SHADE: 1 } : {}), ...(/^(Solid|Tail)$/.test(name) ? { BLADE: 1, BLADE_A: '15.2' } : {}) } });
}
export const lineMaterial = () => new THREE.ShaderMaterial({ uniforms: shared, vertexShader: LINE_VERT, fragmentShader: LINE_FRAG, side: THREE.BackSide, stencilWrite: true, stencilRef: 0, stencilZPass: THREE.ReplaceStencilOp, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 });
const depthMaterial = () => new THREE.ShaderMaterial({ vertexShader: DEPTH_VERT, fragmentShader: 'void main(){ gl_FragColor = vec4(1.); }', side: THREE.DoubleSide });

// depth of the character as seen from the light; shared by the contact shadows on her and by the shadow on the floor
export class LightDepth {
  constructor(size = 2048, half = 22) {
    this.scene = new THREE.Scene(); this.cam = new THREE.OrthographicCamera(-half, half, half, -half, 0, 110); this.mat = depthMaterial();
    this.rt = new THREE.WebGLRenderTarget(size, size, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false }); this.rt.depthTexture = new THREE.DepthTexture(size, size, THREE.UnsignedIntType);
    shared.uShadowMap.value = this.rt.depthTexture; shared.uShadowRange.value = 110; shared.uShadowTexel.value = 1 / size; shared.uShadowBias.value = half * 2 / size;
  }
  render(renderer, scene, centre) {
    const c = this.cam; c.position.copy(centre).addScaledVector(LIGHT, 55); c.up.set(0, 1, 0); c.lookAt(centre); c.updateMatrixWorld(); c.layers.set(2);
    shared.uShadowMat.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse);
    const old = renderer.getRenderTarget(), bg = scene.background; scene.background = null; renderer.setRenderTarget(this.rt); renderer.clear(); renderer.render(scene, c); renderer.setRenderTarget(old); scene.background = bg;
  }
}
