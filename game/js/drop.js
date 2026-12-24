// The first shot of the beam storm, seen from low behind her: she drops, and the air under her turns the little cape inside out.
// What shows then is not on the model: the cape standing up behind her head, the puffed white back of the blouse, the black corset and the tiny hat.
import * as THREE from 'three';
const VS = 'varying vec2 u; varying vec3 n; void main(){ u = uv; n = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }';
const FS = 'uniform sampler2D map; uniform vec3 sh; varying vec2 u; varying vec3 n; void main(){ vec4 c = texture2D(map, u); if (c.a < .5) discard; vec3 N = normalize(gl_FrontFacing ? n : -n); float l = smoothstep(-.04, .04, dot(N, normalize(vec3(-.55, .62, .56))) - .16); gl_FragColor = vec4(c.rgb * mix(sh, vec3(1.), l), 1.); }';
const INK = new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'void main(){ gl_Position = projectionMatrix * modelViewMatrix * vec4(position + normalize(normal) * .055, 1.); }', fragmentShader: 'void main(){ gl_FragColor = vec4(.10, .06, .11, 1.); }' });
const art = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.lineCap = x.lineJoin = 'round'; f(x); const t = new THREE.CanvasTexture(c); t.anisotropy = 4; return t; };
const RED = '#7c1220', BLACK = '#1d1a20', WHITE = '#f1ebee', GOLD = '#c9a063';
const line = (x, p, w, c) => { x.lineWidth = w; x.strokeStyle = c; x.beginPath(); p.forEach((q, i) => i ? x.quadraticCurveTo(...q) : x.moveTo(...q)); x.stroke(); };
// the turned-up cape: a notch in the upper edge, frills all round
const cape = () => art(512, 384, x => {
  const edge = k => { x.beginPath(); x.moveTo(34 + k, 40 + k * 1.3); x.quadraticCurveTo(150, 66 + k, 256, 128 + k); x.quadraticCurveTo(362, 66 + k, 478 - k, 40 + k * 1.3); x.quadraticCurveTo(452 - k, 180, 420 - k, 300 - k * .6); x.quadraticCurveTo(256, 380 - k, 92 + k, 300 - k * .6); x.quadraticCurveTo(60 + k, 180, 34 + k, 40 + k * 1.3); x.closePath(); };
  edge(8); x.fillStyle = x.strokeStyle = WHITE; x.setLineDash([1, 25]); x.lineWidth = 34; x.stroke(); x.setLineDash([]); x.lineWidth = 16; x.stroke(); x.fill(); edge(20); x.fillStyle = BLACK; x.fill(); edge(32); x.fillStyle = RED; x.fill(); edge(42); x.lineWidth = 3; x.strokeStyle = '#a83a44'; x.stroke();
  x.save(); x.translate(256, 236); for (const s of [-1, 1]) for (let i = 0; i < 6; i++) { const a = Math.PI / 2 - s * (.35 + i * .42); x.save(); x.translate(Math.cos(a) * 46, Math.sin(a) * 42); x.rotate(a + s * 1.1); x.fillStyle = GOLD; x.beginPath(); x.ellipse(0, 0, 14, 6, 0, 0, 7); x.fill(); x.restore(); }
  x.fillStyle = WHITE; x.beginPath(); x.ellipse(0, 6, 17, 14, 0, 0, 7); x.ellipse(-8, -16, 5, 14, -.15, 0, 7); x.ellipse(8, -16, 5, 14, .15, 0, 7); x.fill(); x.restore();
});
// u .25 of a sphere's texture faces the lens
const blouse = () => art(1024, 512, x => { x.fillStyle = WHITE; x.fillRect(0, 0, 1024, 512); for (const [a, b, c, d, e, f, w] of [[120, 170, 200, 210, 300, 190, 4], [160, 235, 260, 262, 390, 215, 4], [210, 300, 270, 318, 350, 296, 3], [330, 150, 350, 190, 330, 240, 3], [180, 130, 190, 160, 230, 178, 3], [130, 290, 170, 330, 240, 345, 3]]) line(x, [[a, b], [c, d, e, f]], w, '#b9a9b6'); });
const corset = () => art(1024, 512, x => { x.fillStyle = BLACK; x.fillRect(0, 0, 1024, 512); for (let i = 0; i < 9; i++) line(x, [[60 + i * 50, 0], [40 + i * 54, 256, 60 + i * 50, 512]], 3, '#39343d'); line(x, [[120, 150], [250, 196, 400, 142]], 15, '#c01f30'); line(x, [[256, 170], [216, 124, 196, 160], [216, 190, 256, 172], [300, 122, 322, 158], [300, 190, 256, 172]], 12, '#d8283a'); });
const felt = () => art(256, 128, x => { x.fillStyle = BLACK; x.fillRect(0, 0, 256, 128); x.fillStyle = '#b01c2c'; x.fillRect(0, 82, 256, 30); x.strokeStyle = GOLD; x.lineWidth = 5; x.strokeRect(-9, 80, 280, 34); });
const plain = c => art(4, 4, x => { x.fillStyle = c; x.fillRect(0, 0, 4, 4); });
export class Drop {
  constructor(scene) {
    const g = this.g = new THREE.Group(); g.visible = false; scene.add(g);
    const part = (geo, map, sh, ink = true, on = g) => { const m = new THREE.Mesh(geo, new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: { map: { value: map }, sh: { value: new THREE.Vector3(...sh) } }, side: THREE.DoubleSide })); if (ink) m.add(new THREE.Mesh(geo, INK)); on.add(m); return m; };
    const ball = new THREE.SphereGeometry(1, 40, 28), light = [.80, .74, .84], dark = [.62, .58, .72];
    this.waist = part(ball, corset(), dark); this.back = part(ball, blouse(), light);
    const sheet = new THREE.PlaneGeometry(4.5, 3.375, 20, 12), p = sheet.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) / 2.25, y = p.getY(i) / 1.69; p.setXYZ(i, p.getX(i) * (1 + .05 * y), p.getY(i), -.85 * x * x - .30 * y + .10 * Math.sin(x * 9) * Math.max(0, y)); } sheet.computeVertexNormals(); this.cape = part(sheet, cape(), dark, false);
    const hat = this.hat = new THREE.Group(); g.add(hat); part(new THREE.CylinderGeometry(.80, .56, 1.45, 24), felt(), dark, true, hat).position.y = .72; part(new THREE.CylinderGeometry(1.12, 1.12, .10, 28), plain(BLACK), dark, true, hat);
    const bow = new THREE.SphereGeometry(1, 16, 12); for (const s of [-1, 1]) { const b = part(bow, plain('#b01c2c'), dark, true, hat); b.scale.set(.42, .22, .16); b.position.set(s * .42, .16, .78); b.rotation.z = s * .4; const e = part(bow, plain(s < 0 ? WHITE : BLACK), dark, true, hat); e.scale.set(.15, .62, .09); e.position.set(s * .30, 1.85, .1); e.rotation.z = -s * .22; }
  }
  // B: her bones, already posed; t: seconds into the shot
  update(on, B, t) {
    this.g.visible = on; if (!on) return; const c = new THREE.Vector3().setFromMatrixPosition(B.chest.matrixWorld), n = new THREE.Vector3().setFromMatrixPosition(B.neck.matrixWorld), k = Math.min(1, t / .4), f = Math.sin(t * 34) * .05;
    this.back.position.lerpVectors(c, n, .52); this.back.position.z += .55; this.back.scale.set(2.12, 1.85, 1.95); this.back.rotation.set(-.15, 0, .10 - k * .06);
    this.waist.position.copy(c); this.waist.position.x += .40; this.waist.position.y -= 1.75; this.waist.position.z += 2.5; this.waist.scale.set(1.98, 2.3, 1.9); this.waist.rotation.set(.10, 0, .16);
    this.cape.position.copy(n); this.cape.position.y += 1.55 + f; this.cape.position.z += 1.75; this.cape.rotation.set(-.25 + k * .5 + f, 0, .05 - k * .07); this.cape.scale.y = 1 - k * .18;
    this.hat.position.copy(n); this.hat.position.x -= .35; this.hat.position.y += 2.85 - k * .5; this.hat.position.z += .5; this.hat.rotation.set(.12, 0, -.10 - k * .05); this.hat.scale.setScalar(.92);
  }
}
