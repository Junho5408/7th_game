// The cut of the skill, painted over everything that stands farther away than she does: a white burst that throws streaks out of her waist,
// tears into crossing white tongues in a magenta band, and leaves violet, blue and black brush strokes hanging in the dark.
import * as THREE from 'three';
export const beam = noise => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, a: { value: 0 }, asp: { value: 1.78 }, w: { value: new THREE.Vector2(-.44, -.02) } }, vertexShader: 'varying vec2 u; void main(){ u = position.xy; vec4 q = projectionMatrix * vec4(0., 0., -45., 1.); gl_Position = vec4(position.xy, q.z / q.w, 1.); }',
    fragmentShader: noise + `varying vec2 u; uniform float t, a, asp; uniform vec2 w;
  mat2 rot(float q){ float c = cos(q), s = sin(q); return mat2(c, -s, s, c); }
  float sm(float a, float b, float x){ x = clamp((x - a) / (b - a), 0., 1.); return x * x * (3. - 2. * x); }
  void main(){
    vec2 p = vec2((u.x - w.x) * asp, u.y - w.y); p.y -= .018 * max(0., p.x) * max(0., p.x);
    vec2 b = rot(.13) * p; float L = step(b.x, 0.); vec2 q = L > .5 ? -b : b;      // behind her the same line runs on, thin
    float x = q.x, y = q.y, r = length(q), go = 1. - exp(-t * 6.), burst = exp(-t * 17.), soft = .5 * burst;
    // fan coordinates: every stroke flies out of a point a little behind her waist
    float th = 1.9 * atan(y - .05 * x * x * step(0., y), x + 1.05), R = length(vec2(x + 1.05, y));
    float n1 = fbm(vec2(th * 9., R * 1.1 - t * 1.0)), n2 = fbm(vec2(th * 24. + 4., R * 2.3 - t * 1.6)), n3 = fbm(vec2(th * 60. + 9., R * 5. - t * 2.)), torn = (n3 - .5) * .5 + (n2 - .5) * .5;
    // the dark, with long soft streaks in it
    vec3 c = mix(vec3(.050, .070, .100), vec3(.026, .036, .050), sm(-.8, .6, u.y)); float s0 = fbm(vec2(th * 5. + 20., R * .7 - t * .5)); c += vec3(.030, .040, .060) * sm(.45, .75, s0) + vec3(.02, .10, .30) * sm(.52, .75, fbm(vec2(th * 6. + 33., R * .6))) * sm(-.15, -.45, th) * sm(.8, 1.9, x);
    float up = sm(-.02, .06, th) * sm(.80, .25, th) * sm(-.05, .35, x + y), dn = sm(.01, -.05, th) * sm(-.42, -.14, th), fade = 1. - .55 * sm(.35, 1.0, t);
    // broad violet and night-blue brushwork
    float v1 = sm(.40, .62, n1 + .20 * up - .10 + torn * .25); c = mix(c, mix(vec3(.035, .030, .30), vec3(.15, .06, .78), sm(.45, .75, n2)), v1 * up * (1. - .4 * L) * (.92 - .55 * sm(.4, .85, t)));
    float v2 = sm(.47, .53, n1 * .6 + n2 * .5 + torn * .2); c = mix(c, mix(vec3(.02, .015, .16), vec3(.10, .07, .62), sm(.5, .7, n2)), v2 * dn * .95);
    // clear blue, then cyan rags riding on it: flat, with hard torn edges
    float k1 = fbm(vec2(th * 21. + 51. + t * .3, R * 1.05 - t * .9)), k2 = fbm(vec2(b.x * 5. - t * 1.2, b.y * 11.) + 70.);
    float e1 = k1 * .60 + n3 * .22 + n2 * .18 + .02 - .17 * sm(.18, .75, t) - .13 * sm(.55, .35, fbm(vec2(b.x * 1.8 - t * .8, b.y * 3.) + 130.)) + .16 * up * sm(.05, .28, th) + .02 * dn - .20 * L; c = mix(c, vec3(.07, .22, .95), sm(.53, .60 + .06 * burst, e1) * max(up, dn * .9) * sm(.05, .4, x) * .92 * fade); c = mix(c, vec3(.18, .72, 1.12), sm(.60, .64 + .06 * burst, e1 + (k2 - .5) * .16) * max(up, dn * .8) * sm(.08, .4, x) * (1. - .3 * sm(.5, 1., t)));
    { float e = k2 * .8 + n3 * .2 - 1.3 * abs(y + .17 + .03 * x) + .06; c = mix(c, vec3(.10, .34, 1.05), sm(.56, .58, e) * step(.06, x) * (1. - L) * .95); c = mix(c, vec3(.50, .90, 1.15), sm(.63, .65, e) * step(.06, x) * (1. - L)); }      // small blue flames along the ground
    // the magenta body, wide at first, then a violet band that stays
    float wd = (.028 + .115 * pow(max(x, 0.), .85)) * mix(1., .35, L), mid = exp(-t * 2.6), bd = wd * (1. + .8 * burst) * (1. + torn * 1.5) - abs(y - .012 * sin(x * 4.)), vb = sm(-.030 - soft * .1, .025, bd);
    vec3 hot = mix(vec3(.30, .10, .92), vec3(1.0, .46, 1.04), clamp(mid * 1.0 - .20 + (n2 - .5) * 2.4 + (n1 - .5) * 1.4 - .12 * x * (1. - mid), 0., 1.)); c += hot * exp(-max(0., -bd) * 9.) * .34 * (.35 + mid); c = mix(c, hot * (.70 + .55 * sm(.3, .7, n2)), vb * (.96 - .62 * sm(.38, .85, t))); c = mix(c, vec3(.11, .06, .60), vb * sm(.50, .60, fbm(vec2(th * 30. + 15., R * .9 - t * 1.1))) * .80 * (1. - burst));
    // black strokes laid over its lower edge
    { float e = fbm(vec2(th * 20. + 80., R * 1.2 - t * .8)) + (n3 - .5) * .25 - abs(y + wd * 1.05 + .010) * (5.5 - 1.2 * min(x, 2.)); c = mix(c, vec3(.008, .006, .055), sm(.47, .50 + soft * .1, e) * sm(.10, .4, x) * (1. - L) * .95 * (1. - burst)); }
    // white tongues that cross one another, sharp at both ends
    float heat = 0., glow = 0.; for (int i = 0; i < 13; i++) { float f = float(i), r1 = h1(vec2(f, 1.7)), r2 = h1(vec2(f, 5.1)), r3 = h1(vec2(f, 9.4)), main_ = step(f, 1.5); float x0 = main_ > .5 ? -.05 : -.05 + 1.0 * r1 * r1 + go * .35 * r2, len = (main_ > .5 ? 2.9 - f * .9 : .55 + 1.1 * r3), k = (x - x0) / len; if (k <= 0. || k >= 1. || (L > .5 && f > 3.5)) continue;
      float sl = (r2 - .5) * .19 + (main_ > .5 ? .01 - f * .035 : 0.), cy = sl * x + .030 * (r3 - .5) + .030 * sin(x * (1.4 + r1) + f * 2.) * x, life = main_ > .5 ? (f < .5 ? .16 : .16 * sm(.8, .4, t)) + .84 * exp(-t * 3.6) : exp(-t * (1.6 + 2.6 * r1)) * sm(.80, .35, t); float h = (main_ > .5 ? .050 - f * .018 : .010 + .022 * r3 * r3) * life * pow(k, .45) * pow(1. - k, .75) * 2.1 * mix(1., .5, L) * (1. + torn * 1.7), d = h - abs(y - cy); heat = max(heat, sm(-.002 - soft * .03, .004 + soft * .03, d) * sm(.03, .16, life)); glow += exp(-max(0., -d) * 46.) * (.25 + .75 * life); }
    c = mix(c, vec3(1.08, .42, 1.0), min(1., glow * .55)); c = mix(c, vec3(1.22, 1.0, 1.16), heat);
    // the first frames: a white heart, magenta and cyan streaks blown out of it
    { float rag = (fbm(vec2(th * 15., R * 1.3 - t * 5.)) - .5) * 1.0 + (n3 - .5) * .35, top = .46 * sm(-.1, .75, x) * sm(3.2, .5, x) + .05, low = .16 + .05 * x, e = (y > 0. ? 1. - y / top : 1. + y / low) + rag * 1.5; e = mix(e, .5 - abs(y) * 14., L); float bb = min(1., burst * 1.5), pk = sm(-.62, -.05, e - (1. - bb) * 1.7) , wh = sm(.05, .42, e - (1. - bb) * 1.5); vec3 z = mix(vec3(.38, .12, .95), vec3(1.02, .42, 1.06), sm(-.45, .15, e + (n1 - .5) * 1.6)); z = mix(z, vec3(.45, .92, 1.15), sm(.60, .68, fbm(vec2(th * 17. + 40., R * 2. - t * 3.)))); c = mix(c, z, pk * sm(0., .25, bb)); c = mix(c, vec3(1.2, 1.06, 1.18), wh * sm(0., .2, bb));
      float g = fbm(vec2(th * 16. + 90., R * 1.8 - t * 3.)) * .7 + n3 * .35 - 1.6 * abs(y + .27 + .05 * x); c = mix(c, vec3(.98, .36, 1.0), sm(.40, .52, g) * sm(.1, .3, x) * (1. - L) * bb); c = mix(c, vec3(1.15, .95, 1.15), sm(.56, .66, g) * sm(.1, .3, x) * (1. - L) * bb); }
    // glints in the air
    for (int i = 0; i < 26; i++) { float f = float(i), r1 = h1(vec2(f, 71.)), r2 = h1(vec2(f, 73.)), r3 = h1(vec2(f, 79.)); vec2 o = vec2(.15 + 2.1 * r1 + go * .15 + t * .2 * r2, (r2 - .42) * (.35 + .80 * r1)), z = rot(.25 + (r3 - .5) * .9) * (b - o); float s = .008 + .022 * r3 * r3, e = 1. - abs(z.x) / s / 2.2 - abs(z.y) / s * 2.6; c = mix(c, r2 < .6 ? vec3(.45, .85, 1.15) : vec3(1.1, .45, 1.1), sm(0., .3, e) * sm(.05, .16, t)); }
    gl_FragColor = vec4(c, a); }` }));
  m.frustumCulled = false; m.renderOrder = 60; m.visible = false; return m;
};
// the cut itself, four pictures long. k 0..1: blue and white bands race past; white with a black wedge torn into it; black with a torn white band
export const ink = noise => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, uniforms: { k: { value: 0 }, asp: { value: 1.7 } }, vertexShader: 'varying vec2 u; void main(){ u = position.xy; gl_Position = vec4(position.xy, 0., 1.); }',
    fragmentShader: noise + `varying vec2 u; uniform float k, asp; float sm(float a, float b, float x){ x = clamp((x - a) / (b - a), 0., 1.); return x * x * (3. - 2. * x); }
  void main(){ vec2 p = vec2(u.x * asp, u.y); vec3 c;
    if (k < .52) { float q = p.y - p.x * .27 + .62 - .30 * k, s = fbm(vec2(p.x * .35 + k * 4., q * 9.)), s2 = fbm(vec2(p.x * .6 - k * 3., q * 26.) + 5.), w = q + (s - .5) * .10 * (1. + p.x * .3); c = vec3(.004, .005, .040);
      c = mix(c, vec3(.030, .035, .30), sm(.60, .40, w)); c = mix(c, vec3(.05, .07, .72), sm(.44, .28, w) * (.55 + .45 * sm(.35, .6, s2))); c = mix(c, vec3(.010, .012, .14), sm(.54, .62, s) * sm(.62, .45, q) * sm(.14, .24, q) * .8); c = mix(c, vec3(.36, .50, 1.12), sm(.56, .66, s2) * sm(.50, .36, q) * sm(-.8, .9, p.x) * .85);
      c = mix(c, vec3(.32, .52, 1.10), sm(.17, .06, w)); c = mix(c, vec3(.66, .96, 1.12), sm(.08, .02, w)); c = mix(c, vec3(1.12, 1.16, 1.18), sm(.0, -.07, w + (s2 - .5) * .10)); c += vec3(.05, .09, .60) * exp(-abs(q) * 4.) * .30; }
    else { bool one = k < .78; float x = p.x + 1.62, n = fbm(vec2(p.x * 1.6 - p.y * .8, p.y * 7. - p.x * 1.6) + (one ? 0. : 30.)) - .5, n2 = fbm(vec2(p.x * 5., p.y * 20. - p.x * 5.)) - .5;
      if (one) { float hi = -.17 + .33 * x - .018 * x * x, lo = -.19 + .10 * x - .040 * x * x, e = min(hi - p.y, p.y - lo) + (n * .13 + n2 * .035) * sm(0., .8, x); c = mix(vec3(1.12, 1.17, 1.16), vec3(.008, .030, .030), sm(-.012, .030, e)); c = mix(c, vec3(.60, .80, .78), exp(-abs(e) * 60.) * .5); }
      else { float mid = -.12 + .16 * p.x, wd = .15 + .035 * p.x, e = wd - abs(p.y - mid) + n * .24 + n2 * .10; c = vec3(.004, .006, .014) + vec3(.10, .20, .62) * exp(-max(0., -e) * 6.) * .8; c = mix(c, vec3(.62, .72, 1.05), sm(-.03, .02, e)); c = mix(c, vec3(1.15, 1.18, 1.22), sm(.0, .06, e)); } }
    gl_FragColor = vec4(c, 1.); }` })); m.frustumCulled = false; m.renderOrder = 40; m.visible = false; return m;
};
