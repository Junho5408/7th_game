# the overskirt, apron, hip drape, sash and the belt of poison (run inside build.py, after body.py)
_r = open(PIPE + '/nam/robe.py').read(); exec(_r[_r.index('CDEG = '):_r.index("hF = lambda")]); exec(_r[_r.index('def turnv('):_r.index("C.ball('CharmB'")])
C.mat('SkirtF', tex=cached('vine', 'F'), cast=.2, q=92, **gs); C.mat('SkirtB', tex=cached('vine', 'B'), cast=.2, q=92, **gs); C.mat('Inner', tex=cached('tint', 43, (28, 28, 30), 10, .20), cast=.15, **bs); C.mat('Apron', tex=cached('apronpic'), cast=.2, q=92, **bs); C.mat('Drape', tex=cached('drapepic'), cast=.25, **gs); C.mat('Sash', tex=cached('sashpic'), cast=.1, **bs)
Xl, Xr = zl([(-8.5, 1.05), (-10.8, 1.12), (-12, 1.32), (-14.5, 1.75), (-16.3, 2.1), (-20, 2.55), (-24, 3.0), (-28.4, 3.3)]), zl([(-8.5, 1.42), (-10, 1.58), (-12, 1.98), (-14, 2.38), (-16.5, 2.58), (-20, 2.92), (-24, 3.22), (-28.4, 3.52)]); Bk = zl([(-8.5, .33), (-10, .55), (-12, .82), (-14, 1.0), (-16, 1.12), (-20, 1.10), (-28.4, 1.05)])
def panel(name, ea, eb, hem, off, mat, s, off0, fold=1., line='green', arc=True, inner='BlackIn', **k):
    """A sheet whose picture is laid on by true distance from its first edge."""
    sheet(name, ea, eb, hem, off, mat, inner, s, off0=off0, fold=fold, line=line, edge=None, **k)
    if arc: q = C.parts[-2]; P = q['P'].reshape(nv, nu, 3); d = np.concatenate([np.zeros((nv, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); q['uv'] = np.c_[d.ravel() / 8.4, (P[..., 2].ravel() + 28.4) / 20.]; ix = np.r_[np.arange(nv) * nu, (nv - 1) * nu + np.arange(1, nu)]; C.tube(name + 'E', q['P'][ix], .028, .022, 'Green', {b: np.repeat(a[ix], 7) for b, a in q['W'].items()}, 6, caps=False, line='green', lw=.012)
aL_, aR_ = (lambda z: at_x(Xl(z), z)), (lambda z: at_x(Xr(z), z)); bK = lambda z: at_b(Bk(z), z)
hF = lambda u: -28.2 + 2.0 * u ** 1.1; hB = lambda u: -27.7 + 1.35 * u
pl_ = lambda k, a: (lambda u: a * np.sin(u * k * 2 * np.pi) * sm(.35, .6, u))
for s in (1, -1): panel(f'SkB{s}', bK, lambda z: 88. + 0 * z, hB, -.02, 'SkirtB', s, -.03, zig=pl_(2.5, .16))
panel('SkFL', aL_, lambda z: 122. + 0 * z, hF, .10, 'SkirtF', 1, .04, zig=pl_(3, .16)); panel('SkFR', aR_, lambda z: 122. + 0 * z, hF, .10, 'SkirtF', -1, .04, zig=pl_(3, .16))
eI = lambda X, d0, d1: (lambda z: at_x(X(z) - np.interp(-np.asarray(z, float), [11, 15, 20, 28], [d0, .38, .52, d1 - .15]), z))      # the black layer shows as a strip along both edges
pk = dict(arc=False, line='black')
panel('InL', eI(Xl, .15, 1.0), lambda z: 80. + 0 * z, lambda u: -28.25 + 2.3 * u, -.20, 'Inner', 1, -.08, **pk); panel('InR', eI(Xr, .30, 1.0), lambda z: 80. + 0 * z, lambda u: -28.25 + 2.3 * u, -.20, 'Inner', -1, -.08, **pk)
for n_ in ('InL', 'InR'):      # the black strips stand forward of the emerald edges
    for q in C.parts:
        if q['name'] in (n_, n_ + 'In'): P = q['P'].reshape(nv, nu, 3); u = np.linspace(0, 1, nu)[None]; P[..., 1] -= 1.0 * sm(.34, .02, u) * sm(-10, -17, P[..., 2]); q['P'] = P.reshape(-1, 3)
for s in (1, -1): panel(f'InB{s}', lambda z: 179.6 - 3.4 * sm(-10, -26, np.asarray(z, float)), lambda z: 84. + 0 * z, lambda u: -26.7 + .6 * u, -.16 - .05 * (s > 0), 'Inner', s, -.07, **pk)
zz = lambda *L: (lambda u: np.interp(u, *np.array(L, float).T))
sheet('Apron', lambda z: at_x(np.full(np.shape(z), -1.75), z), lambda z: at_x(np.full(np.shape(z), 1.95), z), zz((0, -10.0), (.12, -10.7), (.28, -11.9), (.46, -12.95), (.65, -13.65), (.85, -14.05), (1, -14.2)), -.10, 'Apron', 'BlackIn', 1, off0=-.05, line='black', edge=None); q = C.parts[-2]; q['uv'] = np.c_[(q['P'][:, 0] + 2.2) / 4.4, (q['P'][:, 2] + 14.6) / 6.2]
# the emerald cloth drawn across her hips from the right front to the left side, and the black fall behind it
def drape(name, a0, a1, top, bot, off, mat, line, n=60, m=20, edge=None, puff=.10):
    a = np.linspace(a0, a1, n); u = np.linspace(0, 1, n); v = np.linspace(0, 1, m); T_, V_ = np.meshgrid(a, v); Zq = top(u)[None] * (1 - V_) + bot(u)[None] * V_; o = off + puff * np.sin(np.pi * V_ ** .8) * (.6 + .4 * np.sin(V_ * 15 + 2 * T_ / 60)); P = skirt(T_, np.minimum(Zq, -8.5), o, 0); P[..., 2] = Zq; w = skw(T_); f = lambda P_: mixw({'hips': np.ones(len(P_))}, w(P_), .85); C.add(name, P.reshape(-1, 3), grid(n, m), mat, f, np.c_[np.tile(u, m), 1 - np.repeat(v, n)], line, .020, centre=V(0, .7, -10)); C.add(name + 'In', skirt(T_, np.minimum(Zq, -8.5), o - .05, 0).reshape(-1, 3), grid(n, m), 'BlackIn', f, None, None, centre=V(0, .7, -10)); FLIP()
    if edge: w1 = skw(np.repeat(a, 7)); C.tube(name + 'E', P[-1], .05, .04, edge, lambda P_: mixw({'hips': np.ones(len(P_))}, w1(P_), .85), 6, line=line, lw=.012)
    return P
x0 = at_x(-1.35, -9.2)[0]; ax_ = np.linspace(x0, 112, 60); fx_ = skirt(ax_, np.full(60, -10.5), 0, 0)[:, 0]
drape('Hip', x0, 112, lambda u: -9.0 + 0 * u, lambda u: np.interp(u, [0, .10, .25, .42, .60, .80, 1], [-9.25, -9.62, -10.3, -10.95, -11.5, -11.95, -12.2]), .15, 'Drape', 'green', edge='Green')
drape('Fall', 86, 118, lambda u: -8.45 + .0 * u, lambda u: np.interp(u, [0, .4, 1], [-11.6, -12.0, -10.6]), .24, 'Inner', 'black', puff=.16)
# ---------------------------------------------------------------- sash
SA = table([(-6.20, 1.96, -2.13, 1.50), (-6.6, 1.88, -2.09, 1.46), (-7.4, 1.80, -2.03, 1.43), (-8.3, 1.90, -2.08, 1.50), (-9.2, 2.12, -2.20, 1.72)]); belt = lambda t, z, off=0.: sup(t, z, SA, 2.3, off + .06); t = np.linspace(-180, 180, 97)
def wrap(name, z0, z1, off, tilt=0.):
    v = np.array([-.02, 0, .05, .16, .22, .36, .42, .56, .62, .78, .84, .95, 1, 1.02]); of = np.array([-.12, 0, .045, .05, .02, .05, .015, .05, .02, .05, .02, .04, 0, -.12]); T_, V_ = np.meshgrid(t, v); C.add(name, belt(T_, z0 + (z1 - z0) * V_ + tilt * np.sin(np.radians(T_)), of[:, None] + off).reshape(-1, 3), grid(97, 14), 'Sash', trunk, np.c_[(T_.ravel() + 180) / 360, 1 - np.clip(V_.ravel(), 0, 1)], 'black', .018, centre=V(0, -.2, -7.8))
wrap('SashA', -6.32, -8.6, 0.); wrap('SashB', -8.42, -9.18, .15, .04)
def onbelt(x, z, off): g = belt(_g, np.full(181, z)); a = np.interp(x, g[:, 0], _g); o = belt(np.array([a]), np.array([z]), 0)[0]; n = nrm(belt(np.array([a]), np.array([z]), .2)[0] - o); return o + n * off, n
# ---------------------------------------------------------------- the belt of poison: glass vials with cork stoppers on a silver cord
for n, a in dict(VialV=((124, 62, 214), (206, 160, 255), .26), VialG=((36, 158, 76), (120, 240, 150), .52)).items(): C.mat(n, shade=(212, 210, 224), thr=-.4, cast=0, tex=cached('vialpic', *a))
C.mat('Cork', (122, 88, 66), (82, 58, 46), cast=.1); ca = np.linspace(-78, 78, 81); C.tube('VialCord', belt(ca, np.full(81, -7.72), .16), .040, .040, 'Silver', trunk, 6, line='dark', lw=.008)
for k, (x, kd) in enumerate(((-1.76, 'V'), (-1.40, 'V'), (-.92, 'V'), (-.36, 'V'), (.24, 'V'), (.82, 'V'), (1.36, 'G'), (1.72, 'G'))):
    o, n = onbelt(x, -7.9, .22); turnv(f'Vial{k}', o[:2], [(-7.52, .02), (-7.53, .135), (-7.64, .135), (-7.72, .185), (-7.80, .190), (-8.26, .190), (-8.38, .160), (-8.46, .095), (-8.49, .005)], 'Vial' + kd, trunk, 16, line='dark', lw=.012); turnv(f'Cork{k}', o[:2], [(-7.36, .005), (-7.365, .165), (-7.47, .165), (-7.475, .12), (-7.54, .115)], 'Cork', trunk, 14, line='dark', lw=.010); turnv(f'Ring{k}', o[:2], [(-7.54, .10), (-7.55, .160), (-7.62, .160), (-7.63, .10)], 'Silver', trunk, 14)
