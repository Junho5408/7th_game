// The lens of the film. The finished picture is copied off the canvas and drawn again with a glow out of its bright parts, dark corners, colours
// parting towards the edges, a blur that runs away from a point, coarse blocks, or as pure black and white ink. Only the ultimate uses it.
import * as THREE from 'three';
const F = `varying vec2 v; uniform sampler2D map; uniform vec2 res, at; uniform float bloom, split, zoom, block, dark, ink, heat, top;
vec3 px(vec2 p){ return textureLod(map, p, 0.).rgb; }
// one coarse level, smoothed so that its squares never show
vec3 far(vec2 p, float l){ vec2 o = exp2(l) / res * .85; vec3 c = textureLod(map, p + o, l).rgb + textureLod(map, p - o, l).rgb + textureLod(map, p + vec2(o.x, -o.y), l).rgb + textureLod(map, p + vec2(-o.x, o.y), l).rgb; c *= .25; return c * smoothstep(.40, 1.05, max(c.r, max(c.g, c.b))); }
float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main(){ vec2 p = v; if (block > .5) p = (floor(p * res / block) + .5) * block / res; vec2 d = p - at; float asp = res.x / res.y, R = length(d * vec2(asp, 1.));
  if (ink > .5) { // the same picture torn outwards and cut to black and white; the three colours are cut a little apart, so the edges flare
    vec3 s = vec3(0.); float A = atan(d.y, d.x * asp), tear = .30 + .55 * fract(sin(floor(A * 13.) * 91.7) * 437.5); for (int i = 0; i < 18; i++) { float k = 1. - tear * float(i) / 17. * smoothstep(.10, .85, R); s += textureLod(map, at + d * k, 1.).rgb; } s /= 18.; float l = dot(s, vec3(.35, .45, .20)); vec3 cut = smoothstep(vec3(.53, .56, .59), vec3(.57, .60, .63), vec3(l)); if (ink > 1.5) cut = 1. - cut.bgr; gl_FragColor = vec4(cut, 1.); return; }
  float s = split * (.25 + R) , j = hash(gl_FragCoord.xy); vec3 c;
  if (zoom > .002) { c = vec3(0.); float w = 0.; for (int i = 0; i < 12; i++) { float t = (float(i) + j) / 12., k = 1. - zoom * t * smoothstep(.04, .5, R), g = 1. - .5 * t; c += g * vec3(px(at + d * k * (1. + s)).r, px(at + d * k).g, px(at + d * k * (1. - s)).b); w += g; } c /= w; }
  else c = vec3(px(at + d * (1. + s)).r, px(p).g, px(at + d * (1. - s)).b);
  vec3 b = far(p, 2.5) * .22 + far(p, 4.) * .28 + far(p, 5.2) * .28 + far(p, min(top, 6.5)) * .30; float gr = max(b.r, max(b.g, b.b)); b = mix(vec3(gr), b, 1.35); c = 1. - (1. - min(c, 1.)) * (1. - clamp(b * bloom, 0., .9));
  c = mix(c, c * vec3(1.10, .92, .72) + vec3(.16, .07, .02), heat); vec2 q = (v - .5) * vec2(min(asp, 1.6), 1.); c *= 1. - dark * smoothstep(.28, 1.0, length(q)) * (1. - .75 * smoothstep(.55, 1., dot(c, vec3(.33)))); c += (j - .5) * .014; gl_FragColor = vec4(c, 1.); }`;
export class Lens {
  constructor() {
    this.u = { map: { value: null }, res: { value: new THREE.Vector2(1, 1) }, at: { value: new THREE.Vector2(.5, .5) }, top: { value: 6 } }; for (const k of ['bloom', 'split', 'zoom', 'block', 'dark', 'ink', 'heat']) this.u[k] = { value: 0 };
    this.scene = new THREE.Scene(); this.cam = new THREE.Camera(); const m = this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ vertexShader: 'varying vec2 v; void main(){ v = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: F, uniforms: this.u, depthTest: false, depthWrite: false })); m.frustumCulled = false; this.scene.add(m); this.tex = null;
  }
  // everything back to a plain, gently glowing picture; `at` is in -1..1
  set(o = {}) { const u = this.u; u.bloom.value = .55; u.split.value = .003; u.dark.value = .45; u.zoom.value = u.block.value = u.ink.value = u.heat.value = 0; u.at.value.set(.5, .5); for (const k in o) if (k === 'at') u.at.value.set(o.at.x * .5 + .5, o.at.y * .5 + .5); else u[k].value = o[k]; }
  draw(renderer, size) {
    const w = size.width, h = size.height, gl = renderer.getContext(); if (this.tex && (this.tex.image.width !== w || this.tex.image.height !== h)) { this.tex.dispose(); this.tex = null; }
    if (!this.tex) { const t = this.tex = new THREE.FramebufferTexture(w, h); t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; this.u.map.value = t; this.u.res.value.set(w, h); this.u.top.value = Math.log2(Math.max(w, h)) - 3; }
    renderer.copyFramebufferToTexture(this.tex); const id = renderer.properties.get(this.tex).__webglTexture; renderer.state.bindTexture(gl.TEXTURE_2D, id); gl.generateMipmap(gl.TEXTURE_2D); renderer.state.unbindTexture(); renderer.render(this.scene, this.cam);
  }
}
