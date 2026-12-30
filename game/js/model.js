// Loads a character made with pipeline/kit.py: parts, ink lines, shadow twins, bones and clips.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { makePalette, surfaceMaterial, lineMaterial, shared } from './toon.js';

export async function loadModel(url, light, onProgress) { // light: the LightDepth whose material draws the shadow twins
  const loader = new GLTFLoader().register(p => { p.textureLoader = new THREE.TextureLoader(p.options.manager); return { name: 'img-textures' }; });
  const g = await loader.loadAsync(url, onProgress), json = g.parser.json, ex = json.extras; makePalette(ex.palette, ex.lines); shared.uWarm.value = ex.warm ?? 1; shared.uFar.value = ex.far ?? 0;
  const root = new THREE.Group(); root.add(g.scene); const parts = {}, line = lineMaterial(), skinned = [], morphs = [], depth = []; g.scene.traverse(o => { if (o.isSkinnedMesh) skinned.push(o); });
  for (const m of skinned) {
    const name = m.name; m.frustumCulled = false; if (m.material.map) m.material.map.anisotropy = 8; m.material = surfaceMaterial(name === 'Hair' ? 'Hair_' : name === 'Face' ? 'Face_' : name, m.material.map || null, true);
    const twin = (geo, mat) => { const t = new THREE.SkinnedMesh(geo, mat); t.bind(m.skeleton, m.bindMatrix); t.frustumCulled = false; if (m.morphTargetInfluences) { t.morphTargetInfluences = m.morphTargetInfluences; t.morphTargetDictionary = m.morphTargetDictionary; } m.parent.add(t); return t; };
    if (m.userData.line !== undefined) { const geo = new THREE.BufferGeometry(); Object.assign(geo.attributes, m.geometry.attributes); geo.morphAttributes = m.geometry.morphAttributes; geo.morphTargetsRelative = m.geometry.morphTargetsRelative; geo.setIndex(await g.parser.getDependency('accessor', m.userData.line)); twin(geo, line); }
    { const d = twin(m.geometry, null); d.layers.set(2); depth.push(d); } if (m.morphTargetDictionary) morphs.push(m); parts[name] = m;
  }
  const bones = {}; g.scene.traverse(o => { if (o.isBone) bones[o.name] = o; }); const clips = {}; g.animations.forEach((c, i) => { clips[c.name] = { clip: c, ...json.animations[i].extras }; });
  const face = v => { for (const m of morphs) for (const k in m.morphTargetDictionary) m.morphTargetInfluences[m.morphTargetDictionary[k]] = v[k] || 0; };
  for (const d of depth) d.material = light.mat;
  let tris = 0; for (const p of Object.values(parts)) tris += p.geometry.index.count / 3;
  return { root, scene: g.scene, parts, bones, clips, face, depth, tris, rig: ex.rig, caps: ex.caps, extras: ex };
}
