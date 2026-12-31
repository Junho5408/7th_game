// What is left of a fighter where she just was: her outline in the pose she had, eaten by a dry brush. Used by those who are gone between two places.
import * as THREE from 'three';
import { NOISE } from './plum/magic.js';
const V = () => new THREE.Vector3(), mat = (C, thin) => new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: thin, uniforms: { t: { value: 0 }, dir: { value: V() }, red: { value: 1 }, ...Object.fromEntries(['a0', 'a1', 'r0', 'r1', 'hot'].map((k, i) => [k, { value: new THREE.Vector3(...C[i]) }])) }, vertexShader: `#include <common>
    #include <skinning_pars_vertex>
    varying vec3 w, nn; void main(){
    #include <beginnormal_vertex>
    #include <skinbase_vertex>
    #include <skinnormal_vertex>
    #include <begin_vertex>
    #include <skinning_vertex>
    vec4 q = modelMatrix * vec4(transformed, 1.); w = q.xyz; nn = normalize(mat3(viewMatrix) * mat3(modelMatrix) * objectNormal); gl_Position = projectionMatrix * viewMatrix * q; }`,
  fragmentShader: NOISE + 'varying vec3 w, nn; uniform float t, red; uniform vec3 dir, a0, a1, r0, r1, hot; void main(){ float a = dot(w, dir), ' + (thin ? 'n = .15 + .85 * (ns(vec2(a * .32 + w.y * .12, w.y * .26 + a * .1)) * .65 + ns(vec2(a * 1.1, w.y * .8)) * .15 + ns(vec2(a * 3.1, w.y * 2.7)) * .20);' : 'n = ns(vec2(a * .10, w.y * 1.5)) * .7 + ns(vec2(a * .3, w.y * 4.)) * .3;') + ' if (n < t * 1.15 - .05) discard; float rim = pow(1. - abs(nn.z), 1.6); vec3 c = mix(mix(a0, a1, red), mix(r0, r1, red), rim); c = mix(c, hot, smoothstep(.10, .0, n - t * 1.15 + .05) * step(.02, t)); ' + (thin ? 'float e = pow(1. - abs(nn.z), 2.2), g = smoothstep(.09, .0, n - t * 1.15 + .05) * step(.02, t); c = mix(a0 * 1.2, r1 * 1.25, e) + a1 * .35 * n; c = mix(c, vec3(.85, .55, 1.25), g); gl_FragColor = vec4(c, clamp((.12 + .70 * e) * (1. - .8 * t) + g * .22 * (1. - t), 0., 1.)); }' : 'gl_FragColor = vec4(c, 1.); }') });
export class Shades {
  // names: the parts that make her outline. C: ink and full colour of the body, the same of the rim, the burning edge
  constructor(ch, group, names, n, C, cell = .55, thin = false) {      // thin: one sees through them, only their rims shine
    const L = names.map(n => ch.parts[n]).filter(Boolean), src = this.src = L[0], g = new THREE.BufferGeometry(), N = L.reduce((s, m) => s + m.geometry.attributes.position.count, 0), at = { position: [Float32Array, 3], normal: [Float32Array, 3], skinIndex: [Uint16Array, 4], skinWeight: [Float32Array, 4] };
    for (const k in at) { const [T, n] = at[k], A = new T(N * n); let o = 0; for (const m of L) { const b = m.geometry.attributes[k], c = b.count; for (let i = 0; i < c; i++) for (let j = 0; j < n; j++) A[(o + i) * n + j] = b.getComponent(i, j); o += c; } g.setAttribute(k, new THREE.BufferAttribute(A, n)); }
    // an outline needs few faces: points of one small cell on one bone become one
    const I = [], P = g.attributes.position, S = g.attributes.skinIndex, W = g.attributes.skinWeight, cells = new Map(), to = new Uint32Array(N), seen = new Set(); for (let i = 0; i < N; i++) { let b = 0; for (let j = 1; j < 4; j++) if (W.getComponent(i, j) > W.getComponent(i, b)) b = j; const k = `${Math.round(P.getX(i) / cell)},${Math.round(P.getY(i) / cell)},${Math.round(P.getZ(i) / cell)},${S.getComponent(i, b)}`; if (!cells.has(k)) cells.set(k, i); to[i] = cells.get(k); }
    let o = 0; for (const m of L) { const x = m.geometry.index; for (let i = 0; i < x.count; i += 3) { const a = to[x.getX(i) + o], b = to[x.getX(i + 1) + o], c = to[x.getX(i + 2) + o]; if (a === b || b === c || a === c) continue; const k = [a, b, c].sort((u, v) => u - v).join(); if (seen.has(k)) continue; seen.add(k); I.push(a, b, c); } o += m.geometry.attributes.position.count; } g.setIndex(I); this.faces = I.length / 3;
    this.L = Array.from({ length: n }, () => { const m = new THREE.SkinnedMesh(g, mat(C, thin)), k = new THREE.Skeleton(src.skeleton.bones, src.skeleton.boneInverses); k.update = () => {}; m.bindMode = 'detached'; m.bind(k, src.bindMatrix);      /* frozen bones: her place then */ m.frustumCulled = false; m.visible = false; m.life = 0; group.add(m); return m; });
  }
  // her pose of this moment, moved by `off`; or put down at `to`, turned by `turn` about where she stands
  add(p, { off, to, turn = 0, life = .26, red = 1, age = 0, held = false } = {}) {
    const m = this.L.reduce((a, b) => b.life < a.life ? b : a), s = this.src.skeleton, k = m.skeleton; s.update(); if (!k.boneTexture) k.computeBoneTexture(); k.boneMatrices.set(s.boneMatrices.subarray(0, s.bones.length * 16)); k.boneTexture.needsUpdate = true;
    if (to) { const c = Math.cos(turn), n = Math.sin(turn); m.rotation.y = turn; m.position.set(to.x - (p.pos.x * c + p.pos.z * n), 0, to.z - (-p.pos.x * n + p.pos.z * c)); m.at = to.clone(); } else { m.rotation.y = 0; m.position.copy(off || V()); m.at = p.pos.clone().add(m.position); }
    m.updateMatrixWorld(true); const u = m.material.uniforms, y = p.yaw + turn; u.t.value = age; u.red.value = red; u.dir.value.set(Math.sin(y), 0, Math.cos(y)); m.len = life; m.life = life * (1 - age); m.held = held; m.visible = true; return m;
  }
  update(dt) { for (const m of this.L) if (m.life > 0 && !m.held) { m.life -= dt; m.material.uniforms.t.value = 1 - Math.max(0, m.life) / m.len; if (m.life <= 0) m.visible = false; } }
  drop(all = true) { for (const m of this.L) if (all || m.held) { m.held = false; m.life = 0; m.visible = false; } }
}
