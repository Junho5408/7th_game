import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { makePalette, surfaceMaterial, lineMaterial, shared } from './toon.js';
import { Springs } from './springs.js';
export const PROPS = ['blink', 'joy', 'mouth_open', 'weapon', 'fist', 'short', 'puff', 'phone'];

export async function loadCharacter(url, onProgress) {
  // plain <img> loading: fetching blob: addresses, the loader's default, can be blocked where the page is hosted
  const loader = new GLTFLoader().register(p => { p.textureLoader = new THREE.TextureLoader(p.options.manager); return { name: 'img-textures' }; });
  const g = await loader.loadAsync(url, onProgress), json = g.parser.json, ex = json.extras; makePalette(ex.palette, ex.lines);
  const root = new THREE.Group(); root.add(g.scene); const parts = {}, line = lineMaterial(), skinned = []; g.scene.traverse(o => { if (o.isSkinnedMesh) skinned.push(o); });
  const depth = [];
  for (const m of skinned) {
    const name = m.name; m.frustumCulled = false; if (m.material.map) m.material.map.anisotropy = 8; m.material = surfaceMaterial(name, m.material.map || null); m.renderOrder = 0; const twins = [m];
    const twin = (geo, mat) => { const t = new THREE.SkinnedMesh(geo, mat); t.bind(m.skeleton, m.bindMatrix); t.frustumCulled = false; if (m.morphTargetInfluences) { t.morphTargetInfluences = m.morphTargetInfluences; t.morphTargetDictionary = m.morphTargetDictionary; } t.position.copy(m.position); t.quaternion.copy(m.quaternion); m.parent.add(t); twins.push(t); return t; };
    if (m.userData.line !== undefined) { const geo = new THREE.BufferGeometry(); Object.assign(geo.attributes, m.geometry.attributes); geo.morphAttributes = m.geometry.morphAttributes; geo.morphTargetsRelative = m.geometry.morphTargetsRelative; geo.setIndex(await g.parser.getDependency('accessor', m.userData.line)); twin(geo, line); }
    if (name !== 'Lash' && name !== 'Mouth' && name !== 'Lid') { const d = twin(m.geometry, null); d.layers.set(2); depth.push(d); }
    parts[name] = { mesh: m, twins };
  }
  const bones = {}; g.scene.traverse(o => { if (o.isBone) bones[o.name] = o; }); // the loader strips dots from names
  const byName = {}; for (const n of Object.keys(ex.rig.bones)) byName[n] = bones[n] || bones[THREE.PropertyBinding.sanitizeNodeName(n)];
  const springs = new Springs(ex.rig, byName), sec = new Set(Object.values(ex.rig.chains).flat().map(n => THREE.PropertyBinding.sanitizeNodeName(n))), clips = {};
  g.animations.forEach((c, i) => { const e = json.animations[i].extras; clips[c.name] = { clip: c, live: new THREE.AnimationClip(c.name, c.duration, c.tracks.filter(t => !sec.has(t.name.split('.')[0]))), ...e }; });
  const face = v => {
    for (const p of Object.values(parts)) { const d = p.mesh.morphTargetDictionary; if (d) for (const k in d) p.mesh.morphTargetInfluences[d[k]] = v[k] || 0; }
    for (const t of parts.Hammer.twins) t.visible = v.weapon > .5; for (const t of parts.Phone.twins) t.visible = v.phone > .5; shared.uFistOpen.value = 1 - v.fist; shared.uCheek.value = v.cheek || 0; shared.uGrin.value = v.grin || 0; shared.uSulk.value = v.sulk || 0; shared.uAsh.value = v.ash || 0; if (v.pressed) { shared.uPress.value.fromArray(v.pressed, 1); shared.uPressed.value.fromArray(v.pressed, 5); } else shared.uPressed.value.x = 0; if (v.gaze) shared.uGaze.value.set(v.gaze[1], v.gaze[2], v.gaze[3], 1); else shared.uGaze.value.w = 0; if (v.lips) shared.uLips.value.fromArray(v.lips, 1); else shared.uLips.value.set(0, 0, 0); { const s = (v.joy || 0) * 1.3 + Math.max(0, (v.blink || 0) - .6) * 2.5; shared.uSquint.value = Math.min(1, s); shared.uWink.value = Math.min(1, s + (v.wink || 0) * 1.6); }
  };
  let tris = 0; for (const p of Object.values(parts)) tris += p.mesh.geometry.index.count / 3;
  return { root, scene: g.scene, parts, bones: byName, springs, clips, face, depth, tris, propsAt(name, t, out = {}) { const c = clips[name], a = c.props, n = a.blink.length, f = Math.min(n - 1, Math.max(0, t * 30)), i = Math.floor(f), u = f - i, j = Math.min(n - 1, i + 1); for (const k of PROPS) out[k] = a[k][i] * (1 - u) + a[k][j] * u; return out; } };
}
