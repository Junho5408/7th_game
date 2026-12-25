// The cut of the skill, painted over everything that stands farther away than she does: a white burst that tears along a line through her waist,
// thins to a few pink threads, and leaves violet, blue and black strokes hanging in the dark.
import * as THREE from 'three';
export const beam = noise => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, a: { value: 0 }, asp: { value: 1.78 }, w: { value: new THREE.Vector2(-.44, -.02) } }, vertexShader: 'varying vec2 u; void main(){ u = position.xy; vec4 q = projectionMatrix * vec4(0., 0., -45., 1.); gl_Position = vec4(position.xy, q.z / q.w, 1.); }',
    fragmentShader: noise + `varying vec2 u; uniform float t, a, asp; uniform vec2 w;
  mat2 rot(float q){ float c = cos(q), s = sin(q); return mat2(c, -s, s, c); }
  void main(){
    vec2 p = vec2((u.x - w.x) * asp, u.y - w.y); float ease = 1. - exp(-t * 7.), slow = t * .10;
    p.y -= .020 * max(0., p.x) * max(0., p.x);                       // the whole sweep bends upwards
    vec2 b = rot(.135) * p; float sd = step(0., b.x), ax = abs(b.x), blur = exp(-t * 9.);
    // the dark: teal and night blue below, violet smoke along the line, long soft streaks that follow it
    vec2 s = vec2(b.x * .8 - t * .5, b.y * 3.6); float f1 = fbm(s + 3.), f2 = fbm(vec2(b.x * 1.5 - t * .8, b.y * 9.) + 11.); vec3 c = mix(vec3(.030, .070, .125), vec3(.012, .022, .060), smoothstep(-.9, .5, u.y)); c += vec3(.030, .055, .15) * smoothstep(.42, .72, f1) + vec3(.02, .10, .16) * smoothstep(.55, .75, fbm(s * .7 + 20.)) * smoothstep(.35, -.25, u.y);
    float fan = .10 + .42 * ax; c += vec3(.17, .05, .62) * exp(-pow(abs(b.y - .10 * ax) / fan, 2.) * 1.6) * (.45 + .9 * smoothstep(.35, .7, f2)) * (.55 + .45 * exp(-t * 1.5));
    // torn strokes, laid like a wide brush: they fan out from the line and drift on
    float te = fbm(vec2(b.x * 7. - t * 2., b.y * 34.)) - .5, td = fbm(vec2(b.x * 2.6, b.y * 11.) + 5.) - .5;
    for (int i = 0; i < 38; i++) { float f = float(i), r1 = h1(vec2(f, 1.7)), r2 = h1(vec2(f, 5.1)), r3 = h1(vec2(f, 9.4)), r4 = h1(vec2(f, 13.8)), left = step(.84, r4);
      float an = mix(-.13, .40, pow(r1, 1.25)); vec2 q = rot(an * (1. - left * .5)) * b; if (left > .5) q = vec2(-q.x, -q.y); float x0 = .10 + 1.35 * r2 + ease * .26 + slow * (1. + r3), L = .38 + .85 * r3, k = (q.x - x0) / L; if (k <= 0. || k >= 1.) continue;
      float H = (.018 + .058 * r4 * r4 + .018 * r2) * (.55 + .75 * q.x) * pow(k, .55) * pow(1. - k, .8) * 2.2, y = q.y - (.055 * (r2 - .5)) - .07 * (k - .5) * (k - .5) * (r3 - .3) * 4., e = H - abs(y) + te * .040 * (.4 + k) + td * .030, in_ = smoothstep(0., .006 + blur * .05, e); if (in_ <= 0.) continue;
      float kind = fract(r1 * 5.3 + r3 * 3.7), up = smoothstep(-.5, .9, y / max(H, .004) + te * 2.2); vec3 z = kind < .30 ? mix(vec3(.010, .008, .060), vec3(.030, .024, .20), up) : kind < .60 ? mix(vec3(.13, .04, .62), vec3(.42, .16, 1.05), up) : kind < .86 ? mix(vec3(.04, .12, .70), vec3(.16, .52, 1.05), up) : mix(vec3(.12, .45, .95), vec3(.50, .92, 1.1), up); c = mix(c, z, in_ * (kind < .30 ? .92 : .80) * (1. - .45 * smoothstep(.25, .85, t) * step(.30, kind))); }
    { float wd = .055 + .150 * max(0., b.x), vb = exp(-pow(abs(b.y - .02 * b.x) / wd, 2.) * 1.3) * smoothstep(-.12, .30, b.x) * (.55 + .75 * smoothstep(.30, .70, f2 + te * .5)); c = mix(c, vec3(.48, .125, .90), min(.86, vb * .82)); }      // the wide violet body stays to the end
    // black flat shadows of the strokes on the ground
    for (int i = 0; i < 0; i++) { float f = float(i), r1 = h1(vec2(f, 31.)), r2 = h1(vec2(f, 37.)); vec2 q = rot(-.18) * b - vec2(.35 + 1.5 * r1 + slow, -.12 - .40 * r2); float e = .020 + .020 * r1 - abs(q.y) - .05 * q.x * q.x / (.05 + .1 * r2) * .4 + te * .03; c = mix(c, vec3(.006, .008, .040), smoothstep(0., .008, e) * .85); }
    // the light itself: at first a white mass with pink and cyan rags, then narrow tongues, at last threads
    float big = exp(-t * 15.), mid = exp(-t * 3.0), wide = .30 * big * (.55 + .8 * ax) + .105 * mid * smoothstep(-.05, .5, ax) + .034 * exp(-t * .9) + .008, off = .06 * big * ax, rag = fbm(vec2(b.x * 3.2 - t * 5., b.y * mix(26., 9., big))) - .5, rg2 = fbm(vec2(b.x * 1.3 - t * 3., b.y * 4.) + 9.) - .5;
    float side = mix(.30, 1., sd), y = b.y - off - .012 * sin(b.x * 5.), d = wide * side * (1. + 1.6 * rag + 1.2 * rg2) - abs(y), glow = exp(-max(0., -d) * mix(11., 6., big)); c += mix(vec3(.62, .10, .95), vec3(1., .22, .95), big) * glow * mix(.55, 1.1, max(big, mid * .6)) * smoothstep(1.35, .3, t);
    float pk = smoothstep(-.050 - .07 * big, -.012, d + rag * .06) * max(mid, big); c = mix(c, vec3(1.02, .36, .98), pk * .85); float cy = smoothstep(.56, .66, fbm(vec2(b.x * 2.2 - t * 4., b.y * 7.) + 40.)) * big * smoothstep(.95, .2, abs(b.y) / (.25 + .55 * ax)); c = mix(c, vec3(.45, .95, 1.1), cy * .9);
    float core = smoothstep(0., .022 + .10 * blur, d * (1. - .3 * smoothstep(.0, .5, t))) * mix(smoothstep(1.0, .55, t), 1., big); c = mix(c, vec3(1.15, .98, 1.12), core);
    for (int i = 0; i < 12; i++) { float f = float(i) + step(.5, float(i)), r1 = h1(vec2(f, 51.)), r2 = h1(vec2(f, 57.)), an = (r1 - .42) * .17; vec2 q = rot(an) * b; float x0 = .05 + 1.1 * r2 * (.3 + ease), L = i < 1 ? 4. : .22 + .45 * r1, k = i < 1 ? .5 : cl01((q.x - x0) / L), h = (i < 1 ? .0040 : .011 * pow(k, .5) * pow(1. - k, .6) * 2.) * (1. - .35 * smoothstep(.3, .9, t)) + te * .003; float l = abs(q.y - (i < 1 ? 0. : .02 * (r2 - .5))) - h; c += vec3(.95, .18, .85) * exp(-max(0., l) * 95.) * (i < 1 ? .75 : step(.001, k) * step(k, .999) * .55) * smoothstep(.02, .12, t); c = mix(c, vec3(1.25, .92, 1.1), smoothstep(.0035, 0., l) * smoothstep(.02, .1, t) * (i < 1 ? 1. : step(.001, k) * step(k, .999))); }
    // rags of blue light and sparks in the air
    for (int i = 0; i < 40; i++) { float f = float(i), r1 = h1(vec2(f, 71.)), r2 = h1(vec2(f, 73.)), r3 = h1(vec2(f, 79.)); vec2 o = vec2(.15 + 2. * r1 + ease * .15 + slow * r2 * 2., (r2 - .42) * (.35 + .75 * r1)) , q = rot(.25 + (r3 - .5) * 1.1) * (b - o); float z = .012 + .070 * r3 * r3 * r3, e = 1. - abs(q.x) / z / 1.9 - abs(q.y + q.x * q.x * 6.) / z * 1.9 + te * 1.1; vec3 k = r2 < .45 ? vec3(.10, .42, 1.) : r2 < .75 ? vec3(.50, .85, 1.05) : vec3(.05, .05, .32); c = mix(c, k, smoothstep(0., .25, e) * .9 * smoothstep(.04, .16, t)); c += vec3(.10, .30, .9) * exp(-length(q) / z * 1.4) * .22 * step(r2, .75); }
    c += vec3(1., .9, 1.05) * blur * blur * .5 * smoothstep(1.6, .0, length(p * vec2(.8, 1.4)));
    gl_FragColor = vec4(c, a); }`.replace('mat2 rot', 'float cl01(float x){ return clamp(x, 0., 1.); }\n  mat2 rot') }));
  m.frustumCulled = false; m.renderOrder = 60; m.visible = false; return m;
};
