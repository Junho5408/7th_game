# the skirt, the sash, the shoulder plates and the half cape (run inside build.py, after body.py)
C.mat('SkirtF', tex=cached('panel', 'F'), cast=.2, q=92, **ws); C.mat('SkirtB', tex=cached('panel', 'B'), cast=.2, q=92, **ws); C.mat('SkirtIn', (92, 140, 220), (66, 108, 196), cast=0); C.mat('Under', shade=(150, 160, 205), tex=cached('under'), thr=-.05, cast=.2); C.mat('UnderIn', shade=(200, 206, 235), tex=cached('under', True), thr=-.1, cast=0); C.mat('Sash', shade=(170, 176, 208), thr=-.1, tex=cached('sash'), cast=.1)
pm = dict(shade=(158, 164, 200), thr=-.02, soft=.08, cast=.1); C.mat('PlateN', tex=cached('plate', 'navy'), **pm); C.mat('PlateM', tex=cached('plate', 'lame'), **pm); C.mat('PlateL', tex=cached('plate', 'light'), **pm); C.mat('PlateS', shade=(142, 144, 160), tex=cached('plate', 'silver'), thr=.25, soft=.35, spec=((240, 240, 244), .95), cast=.1); C.mat('Cape', shade=(166, 178, 220), thr=-.12, tex=cached('cape'), cast=.1); C.mat('CapeIn', (56, 120, 214), (44, 96, 192), cast=0); C.mat('Jade', (96, 206, 236), (48, 150, 204), thr=.0, soft=.10, spec=((235, 252, 255), .94), cast=.1); C.mat('Tass', shade=(190, 196, 226), tex=cached('tasselpic'), cast=.1); C.mat('BeadB', (36, 110, 214), (22, 70, 160), spec=((200, 230, 255), .92), cast=.1)
FLIP = lambda: C.parts[-1].update(T=C.parts[-1]['T'][:, ::-1])
# ---------------------------------------------------------------- skirt
CDEG = np.array([-30, 0, 30, 60, 92, 128, 162, 198, 232, 268, 300, 330.]) ; CDEG = CDEG[1:]; ZC = [-9.3, -13, -17.2, -21.6, -26.2]
for i, d in enumerate(CDEG): R.chain(f'skirt{i}', [skirt(d, z_, 0, 0) for z_ in ZC], 'hips', kind='coat', deg=float(d))
def skw(deg):
    deg = np.asarray(deg, float).ravel() % 360
    def f(P):
        z = np.asarray(P)[:, 2]; u = np.interp(-z, [-q for q in ZC], np.arange(5)); o = np.ones(len(P)); out = {}; n = len(CDEG); x = np.interp(deg, np.r_[CDEG, 360], np.arange(n + 1)); i = np.minimum(x.astype(int), n - 1); q = x - i; q = q * q * (3 - 2 * q)
        for c in range(n):
            k = np.where(i == c, 1 - q, 0) + np.where((i + 1) % n == c, q, 0)
            if k.any():
                for b, w in W.along(u, R.chains[f'skirt{c}']['bones']).items(): out[b] = out.get(b, 0) + w * k
        return mixw({'hips': o}, out, sm(-9.0, -11.2, z))
    return f
zl = lambda L: (lambda z: np.interp(-np.asarray(z, float), [-a for a, _ in L], [b for _, b in L]))
Xl, Xr = zl([(-8.5, -1.62), (-9.5, -1.64), (-13, -.92), (-17, -.10), (-21.7, .72), (-26.3, 1.55), (-28.4, 1.9)]), zl([(-8.5, 1.35), (-10.8, 1.50), (-14, 2.08), (-18.6, 2.80), (-26.2, 3.85), (-28.4, 4.2)]); Ys = zl([(-8.5, .10), (-10.8, .35), (-17, .85), (-25, 1.45), (-28.4, 1.6)]); Bk = zl([(-8.5, .02), (-11, .08), (-14, .32), (-20, .66), (-26, .92), (-28.4, 1.0)])
nu, nv = 53, 44; ZW = -8.62
def sheet(name, ea, eb, hem, off, mat, inner, s=1, z1=-26.3, off0=0., fold=1., line='robe', edge='White', uv=True, zig=None):
    """A panel between two edges (angle by height); hem: height by its share across. s = -1 mirrors it."""
    u = np.linspace(0, 1, nu); v = np.linspace(0, 1, nv); T_ = np.zeros((nv, nu)); Z_ = np.zeros((nv, nu)); H = hem(u)
    for j, q in enumerate(v): Z_[j] = ZW + (H - ZW) * q; T_[j] = ea(np.array([ZW + (H[0] - ZW) * q]))[0] * (1 - u) + eb(np.array([ZW + (H[-1] - ZW) * q]))[0] * u
    o = off0 + (off - off0) * sm(-9, -15, Z_) + (zig(u)[None] * sm(-14, -26, Z_) if zig else 0); P = skirt(T_ * s, Z_, o, fold); w = skw(T_ * s); UV = np.c_[np.tile(u, nv), 1 - np.repeat(v, nu)]; C.add(name, P.reshape(-1, 3), grid(nu, nv), mat, w, UV, line, .026, centre=V(0, .7, -17)); C.add(name + 'In', skirt(T_ * s, Z_, o - .06, fold).reshape(-1, 3), grid(nu, nv), inner, w, UV, None, 0, centre=V(0, .7, -17)); FLIP()
    if edge: L = np.concatenate([P[:, 0], P[-1, 1:]]); d = np.r_[T_[:, 0], T_[-1, 1:]] * s; C.tube(name + 'E', L - V(0, 0, 0), .030, .030, edge, skw(np.repeat(d, 7)), 6, line=line, lw=.016)
hF = lambda u: -26.3 + 1.75 * u ** .85; hB = lambda u: -26.4 + 1.65 * u ** .9
sheet('SkFL', lambda z: at_x(Xl(z), z), lambda z: at_y(Ys(z), z), hF, .10, 'SkirtF', 'SkirtIn', 1, off0=.05); sheet('SkFR', lambda z: at_x(Xr(z), z), lambda z: at_y(Ys(z), z), hF, .04, 'SkirtF', 'SkirtIn', -1, off0=.02)
for s in (1, -1): sheet(f'SkB{s}', lambda z: at_b(Bk(z), z), lambda z: at_y(Ys(z) - .15 + .42 * sm(-11, -25, np.asarray(z, float)), z), hB, .04, 'SkirtB', 'SkirtIn', s, off0=.03)
def zz(L): L = np.array(L, float); return lambda u: np.interp(u, L[:, 0], L[:, 1])      # the blue layer ends in points
wave = lambda k, a, p=0: (lambda u: a * (np.abs(((u * k + p) % 1) * 4 - 2) - 1) - a * 1.2)
def turned(name, ub, z0, z1, z2, z3, ea, eb, off, s, du=.17):      # a corner of the blue layer folded back: its pale side shows
    n = 9; q = np.linspace(0, 1, n); A, B_ = np.array([(ub - du, z0), (ub, z1)]), np.array([(ub - du, z0), (ub + .015, z2)]); P, Td = [], []
    for k in np.linspace(0, 1, 6):
        L = (A[0] + (A[1] - A[0]) * q[:, None]) * (1 - k) + (B_[0] + (B_[1] - B_[0]) * q[:, None]) * k; T_ = np.array([ea(np.array([z]))[0] * (1 - u) + eb(np.array([z]))[0] * u for u, z in L]) * s; P.append(skirt(T_, L[:, 1], off, 1.)); Td.append(T_)
    C.add(name, np.concatenate(P), grid(n, 6), 'UnderIn', skw(np.concatenate(Td)), np.c_[.30 + .05 * np.tile(q, 6), np.full(n * 6, .02) + np.repeat(np.linspace(.10, 0, 6), n)], 'blue', .022, centre=V(0, .7, -20))
eF = lambda X, d: (lambda z: at_x(X(z) + d, z)); eS = lambda d: (lambda z: at_y(Ys(z) + d, z)); eR = lambda z: at_x(Xr(z) - .50 * float(sm(-11, -19, np.asarray(z).ravel()[0])) + .10, z); eK = lambda z: at_b(Bk(z) + .04, z)
sheet('UnFL', eF(Xl, -.02), eS(.10), zz([(0, -27.2), (.49, -26.0), (.50, -28.3), (1, -25.5)]), -.24, 'Under', 'UnderIn', 1, off0=-.09, zig=wave(2, .15), line='blue', edge=None); turned('FoldFL', .50, -26.2, -25.8, -27.4, 0, eF(Xl, -.02), eS(.10), -.17, 1)
sheet('UnFR', eR, eS(.10), zz([(0, -28.3), (.60, -26.2), (.61, -27.4), (1, -25.5)]), -.24, 'Under', 'UnderIn', -1, off0=-.09, zig=wave(2, .15), line='blue', edge=None); turned('FoldFR', .61, -26.6, -26.0, -27.1, 0, eR, eS(.10), -.17, -1, .2)
for s in (1, -1): sheet(f'UnB{s}', eK, eS(-.10), zz([(0, -27.1), (.47, -26.0), (.48, -28.3), (1, -25.5)]), -.26, 'Under', 'UnderIn', s, off0=-.10, zig=wave(2, .15), line='blue', edge=None); turned(f'FoldB{s}', .48, -26.2, -25.8, -27.4, 0, eK, eS(-.10), -.19, s)
for s in (1, -1): sheet(f'Slit{s}', eS(-.40), eS(.62), lambda u: -24.45 + 0 * u, -.07, 'White', 'White', s, off0=.0, edge=None, line=None)      # white silk inside the side slits
# ---------------------------------------------------------------- sash and what hangs from it
SA = table([(-6.66, 1.90, -2.12, 1.50), (-6.9, 1.85, -2.09, 1.46), (-7.6, 1.82, -2.05, 1.44), (-8.3, 2.00, -2.12, 1.54), (-8.95, 2.20, -2.22, 1.70)]); belt = lambda t, z, off=0.: sup(t, z, SA, 2.3, off + .075); t = np.linspace(-180, 180, 97); v = np.array([-.02, 0, .06, .18, .30, .42, .5, .58, .70, .82, .94, 1, 1.02]); of = np.array([-.12, 0, .03, .03, .01, .02, .0, .03, .03, .0, .03, 0, -.12]); T_, V_ = np.meshgrid(t, v); C.add('Sash', belt(T_, -6.68 - 2.24 * V_, of[:, None]).reshape(-1, 3), grid(97, 13), 'Sash', trunk, np.c_[np.abs((T_.ravel() + 180) / 180 - 1), 1 - np.clip(V_.ravel(), 0, 1)], 'navy', .018, centre=V(0, -.2, -7.8))
ca = np.linspace(-180, 180, 181); C.tube('BeltCord', belt(ca, np.full(181, -7.74), .05), .055, .055, 'SkyC', trunk, 7, caps=False, line='blue', lw=.010)
for a in (-62, -48, 62, 100, 140, 180, -140, -100): q = belt(np.array([a - 3., a + 3.]), np.full(2, -7.74), .05); C.tube(f'BeltBead{a}', q, .095, .095, 'Silver', trunk, 10, **DK)
def onbelt(x, z, off): g = belt(_g, np.full(181, z)); a = np.interp(x, g[:, 0], _g); o = belt(np.array([a]), np.array([z]), 0)[0]; n = nrm(belt(np.array([a]), np.array([z]), .2)[0] - o); return o + n * off, n
o, n = onbelt(1.02, -7.76, .08); M = fr(n, V(0, 0, 1))
for k, (cs, cu, z_) in enumerate((([(-1.02, .02, .17), (-1.24, .02, .11), (-.84, .06, .20)], (-.90, .04, .15, 0, 1, 1.2, .034), 0), ([(-.52, .22, .27), (-.72, .10, .20), (-.40, .34, .20)], (-.54, .20, .20, 150, -1, 1.4, .040), .03), ([(.62, .10, .28), (.84, -.04, .20), (.66, -.12, .22)], (.66, .02, .19, 30, 1, 1.4, .040), .03), ([(-.42, -.30, .24), (-.18, -.46, .24), (-.60, -.18, .16)], (-.32, -.34, .19, 200, -1, 1.4, .038), .05), ([(-.18, .56, .30), (.16, .62, .28), (.36, .42, .22), (-.02, .40, .26)], (-.02, .56, .23, 170, -1, 1.5, .044), .07), ([(.12, .02, .42), (.36, -.18, .26), (-.12, -.06, .28), (.30, .18, .26)], (.13, .02, .33, 150, -1, 1.7, .052), .11))): x, y, r, a0, sg, tn, w_ = cu; cloud(f'Buckle{k}', [(cs, z_)], [(x, y, r, math.radians(a0), sg, tn, z_, w_)], M, o, 'hips')
xc = 1.20; yc = -2.62; R.chain('charm', [V(xc, yc + .05, -8.5), V(xc, yc, -10.0), V(xc, yc, -11.6), V(xc, yc - .02, -13.4), V(xc, yc - .02, -15.2)], 'hips', kind='charm'); cw = W.chain('charm', (.1, .6), W.one('hips'))
C.tube('CharmC', spline(np.array([(xc, yc + .34, -8.12), (xc, yc + .15, -8.40), (xc, yc + .03, -8.80), (xc, yc, -9.35)]), 14), .055, .055, 'Cord', cw, 7, line='blue', lw=.008)
for s in (1, -1): a = np.linspace(0, 2 * np.pi, 25); C.tube(f'CharmK{s}', np.c_[xc + s * .13 + .13 * np.cos(a), yc + .02 + 0 * a, -8.78 + .17 * np.sin(a)], .04, .04, 'Cord', cw, 6, caps=False, line='blue', lw=.008)
def ringof(name, c, r0, r1, h, mat, w8, line='blue'): a = np.linspace(0, 2 * np.pi, 41); b = np.linspace(0, 2 * np.pi, 13); m_, d_ = (r0 + r1) / 2, (r1 - r0) / 2; P = np.array([(c[0] + math.sin(q) * (m_ + d_ * math.cos(e)), c[1] + h * math.sin(e), c[2] + math.cos(q) * (m_ + d_ * math.cos(e))) for e in b for q in a]); N = np.array([(math.sin(q) * math.cos(e) / d_, math.sin(e) / h, math.cos(q) * math.cos(e) / d_) for e in b for q in a]); T = tris(grid(41, 13)); g = np.sum(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]) * N[T[:, 0]]); C.add(name, P, T if g > 0 else T[:, ::-1], mat, w8, None, line, .014, nor=N, fix=False)
ringof('Ring', V(xc, yc, -9.88), .17, .58, .13, 'Jade', cw); q = C.parts[-1]; M = np.array([[math.cos(.4), -math.sin(.4), 0], [math.sin(.4), math.cos(.4), 0], [0, 0, 1]]); q['P'] = (q['P'] - V(xc, yc, 0)) @ M.T + V(xc, yc, 0); q['N'] = q['N'] @ M.T      # it hangs a little turned
def turnv(name, c, L, mat, w8, n=16, **k): a = np.linspace(0, 2 * np.pi, n + 1); P = np.concatenate([V(c[0], c[1], z) + np.c_[np.cos(a) * r, np.sin(a) * r, 0 * a] for z, r in L]); C.add(name, P, grid(n + 1, len(L)), mat, w8, np.c_[np.tile(a / 2 / np.pi, len(L)), np.repeat([(z - L[-1][0]) / (L[0][0] - L[-1][0]) for z, _ in L], n + 1)], centre=V(c[0], c[1], (L[0][0] + L[-1][0]) / 2), **{**DK, **k})
C.ball('CharmB', V(xc, yc, -10.98), .20, 'BeadB', cw, 16, 11, line='blue', lw=.010); turnv('CharmP', (xc, yc), [(-10.36, .01), (-10.40, .06), (-10.60, .07), (-10.78, .05), (-10.82, .12), (-10.86, .02)], 'Silver', cw); turnv('CharmQ', (xc, yc), [(-11.14, .02), (-11.18, .10), (-11.28, .16), (-11.38, .10), (-11.50, .15), (-11.62, .10), (-11.66, .02)], 'Silver', cw)
turnv('CharmT', (xc, yc), [(-11.60, .10), (-11.9, .15), (-12.6, .20), (-13.6, .26), (-14.6, .33), (-15.15, .36), (-15.05, .05)], 'Tass', cw, 20, line='blue', lw=.014)
for i, (x0, x1, ys, z1, w0) in enumerate(((-1.62, -1.66, 0, -11.0, .30), (0, 0, .9, -11.6, 7.5))):      # the ends of the sash
    zs = np.linspace(-8.7, z1, 26); q = np.linspace(0, 1, 26); cx = x0 + (x1 - x0) * q; f = 1 if i == 0 else 1.0; P = []
    for z_, x_, qq in zip(zs, cx, q): w_ = w0 * (1 + .15 * qq) * float(np.interp(qq, [0, .86, 1], [1, 1, .06])); aa = at_x(np.array([x_ - w_, x_, x_ + w_]), np.full(3, z_)) if i == 0 else 57 - 5 * qq + np.array([-w_, 0, w_]); P.append(skirt(aa, np.full(3, z_), .16))
    P = np.array(P); N_ = V(0, -.035, 0); C.add(f'SashEnd{i}', np.concatenate([P[:, 0] * V(1, 1, 1) - N_, P[:, 0] + N_, P[:, 1] + N_ * 1.5, P[:, 2] + N_, P[:, 2] - N_]).reshape(5, 26, 3).transpose(1, 0, 2).reshape(-1, 3), grid(5, 26), 'Navy', skw(np.full(130, 330. if i == 0 else 40.)), None, 'navy', .014, centre=V(0, 1, -10)); L = np.concatenate([P[-9:, 0], P[-9:-1, 2][::-1]]) + N_ * 1.4; C.tube(f'SashTrim{i}', L, .028, .022, 'Silver', skw(np.full(len(L) * 7, 330. if i == 0 else 40.)), 6)
# ---------------------------------------------------------------- shoulder plates: surfaces through a few curves that run from the front over the shoulder to the back
def plateof(name, cs, mat, w8, s=1, nu=49, nv=15, inner='SilverD', rim='Silver', rw=.040, th=.06, clear=.05, rims=(1, 1, 1), lw=.014, push=True):
    G = np.array([even(spline(np.array(c), 120), nu) for c in cs]); G = np.array([spline(G[:, i], nv) for i in range(nu)]).transpose(1, 0, 2); G = outside(G, clear) if push else G; n = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); n = nrm(n); c0 = V(1.2, .8, -5); n *= np.sign(np.sum(n * (G - c0))); m = V(s, 1, 1); UV = np.c_[np.tile(np.linspace(0, 1, nu), nv), 1 - np.repeat(np.linspace(0, 1, nv), nu)]; C.add(name, G.reshape(-1, 3) * m, grid(nu, nv), mat, w8, UV, 'dark' if rim == 'Silver' else 'blue', lw, centre=c0 * m); C.add(name + 'In', (G - n * th).reshape(-1, 3) * m, grid(nu, nv), inner, w8, None, None, centre=c0 * m); FLIP()
    if rim: L = np.concatenate(([G[:-1, 0]] if rims[0] else []) + [G[-1]] + ([G[::-1][1:, -1]] if rims[2] else [])); C.tube(name + 'Rim', (L - V(0, 0, 0)) * m, rw, rw, rim, w8, 7, line='dark' if rim == 'Silver' else 'blue', lw=.008)
    return G
def shw(S):
    def f(P): P = np.asarray(P); o = np.ones(len(P)); k = sm(1.2, 2.2, P[:, 0] * SG[S]); return mixw({'chest': o}, mixw({'clavicle_' + S: o}, {'cap_' + S: o}, sm(2.6, 3.6, P[:, 0] * SG[S]) * .5), k)
    return f
capw = lambda S: (lambda P: mixw({'cap_' + S: np.ones(len(P))}, {'upperarm_' + S: np.ones(len(P))}, sm(-3.6, -5.6, np.asarray(P)[:, 2])))
GS = plateof('Paul', [[(1.45, -.70, -3.20), (1.40, .05, -2.56), (1.36, .80, -2.26), (1.40, 1.55, -2.56), (1.5, 2.0, -3.25)], [(2.2, -.55, -3.42), (2.42, .0, -2.80), (2.5, .80, -2.48), (2.42, 1.65, -2.80), (2.25, 2.05, -3.55)], [(2.80, -.48, -3.36), (3.30, .02, -2.98), (3.66, .80, -2.74), (3.30, 1.70, -2.98), (2.8, 2.05, -3.52)]], 'PlateS', shw('L'), 1, rw=.050)
plateof('Lame2', [[(2.3, -.42, -3.3), (2.95, -.1, -3.05), (3.25, .8, -2.95), (2.95, 1.65, -3.05), (2.3, 1.95, -3.4)], [(2.6, -.58, -3.95), (3.32, -.28, -3.9), (3.72, .8, -3.9), (3.32, 1.85, -3.9), (2.6, 2.1, -4.0)], [(2.72, -.66, -4.55), (3.55, -.42, -4.80), (4.05, .75, -5.05), (3.55, 1.95, -4.80), (2.72, 2.12, -4.65)]], 'PlateM', capw('R'), -1)
plateof('Lame3', [[(2.6, -.45, -4.1), (3.2, -.25, -4.0), (3.6, .75, -4.1), (3.2, 1.7, -4.0), (2.6, 1.9, -4.2)], [(2.8, -.60, -4.6), (3.5, -.42, -4.95), (3.95, .70, -5.25), (3.5, 1.75, -4.95), (2.8, 1.95, -4.7)], [(2.92, -.66, -5.05), (3.66, -.55, -5.75), (4.22, .62, -6.25), (3.66, 1.78, -5.75), (2.92, 1.94, -5.1)]], 'PlateL', capw('R'), -1)
GN = plateof('PlateA', [[(1.55, -.75, -3.3), (1.46, 0, -2.56), (1.42, .80, -2.24), (1.46, 1.6, -2.56), (1.6, 2.0, -3.35)], [(2.2, -.95, -3.80), (2.46, -.25, -2.92), (2.56, .80, -2.48), (2.46, 1.75, -2.92), (2.2, 2.2, -3.90)], [(2.78, -.84, -4.18), (3.24, -.20, -3.40), (3.55, .80, -2.92), (3.24, 1.82, -3.40), (2.74, 2.2, -4.28)]], 'PlateN', shw('R'), -1, rw=.046)
spiral = B.spiral
def flower(name, o, n, r, w8, up=V(0, 0, 1)):      # a silver blossom of scrolls round a blue stone
    M = fr(n, up)
    C.ball(name + 'B', o + M[:, 2] * .02, (r * .86, r * .86, .05), 'Enamel', w8, 22, 7, M=M, **DK); lay = lambda q, h: o + np.asarray(q) @ M[:, :2].T + M[:, 2] * h
    for i in range(5):      # every petal is a scroll that leaves the middle and rolls in
        a = math.radians(90 + 72 * i); D = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); t = np.linspace(0, 1, 34); S_ = np.vstack([[(.18, -.26), (.42, -.36)], spiral(.74, .02, .36, 260, 1.35, 1, 32)]) * r; C.tube(f'{name}P{i}', lay(S_ @ D.T, .08), r * np.interp(t, [0, .3, .7, 1], [.07, .115, .095, .05]), r * .11, 'Silver', w8, 7, side=M[:, 2], line='dark', lw=.009); b = a + math.radians(36); C.ball(f'{name}G{i}', lay([(math.cos(b) * r * .98, math.sin(b) * r * .98)], .05)[0], r * .10, 'Silver', w8, 9, 6, line='dark', lw=.008)
    c_ = o + M[:, 2] * .10; C.ball(name + 'C', c_, (r * .20, r * .20, .10), 'BeadB', w8, 14, 8, M=M, **DK); a = np.linspace(0, 2 * np.pi, 25); C.tube(name + 'R', c_ + np.c_[np.cos(a), np.sin(a)] * r * .23 @ M[:, :2].T, .030, .04, 'Silver', w8, 6, caps=False, side=M[:, 2], **DK); return M
flower('Blossom', V(2.02, -.72, -3.38), V(.28, -.92, .28), .52, shw('L')); flower('BlossomB', V(2.0, 2.14, -3.60), V(.22, .95, .20), .34, shw('L')); flower('Clasp', V(-2.18, -1.02, -4.05), V(-.2, -.95, .2), .22, shw('R')); flower('ClaspB', V(-2.2, 2.26, -4.12), V(-.2, .95, .2), .22, shw('R'))
def pend(name, p, S, l=1.0):      # a chain of beads with a small tassel
    x, y, z = p; R.chain(name, [V(x, y, z - q * l) for q in (0, .9, 1.8, 3.1)], 'cap_' + S, kind='charm'); w8 = W.chain(name, (.05, .5), W.one('cap_' + S)); C.tube(name + 'L', [(x, y, z + .1), (x, y, z - 1.6 * l)], .022, .022, 'Silver', w8, 6); [C.ball(f'{name}{i}', V(x, y, z - q * l), r, mt, w8, 10, 7, **DK) for i, (q, r, mt) in enumerate(((.16, .075, 'Silver'), (.36, .055, 'Silver'), (.58, .085, 'BeadB'), (.80, .055, 'Silver'), (1.0, .075, 'Silver'), (1.24, .055, 'Silver'), (1.46, .070, 'BeadB')))]; turnv(name + 'T', (x, y), [(z - q * l, r) for q, r in ((1.56, .03), (1.62, .08), (1.8, .10), (2.4, .12), (3.0, .15), (2.96, .02))], 'Tass', w8, 12, line='blue', lw=.010)
pend('pendF', (2.42, -.86, -3.72), 'L'); pend('pendB', (2.3, 2.28, -3.85), 'L', .9)
# ---------------------------------------------------------------- the half cape under the silver plate
CE = [[(2.35, .10, -2.98), (2.95, .10, -3.12), (3.42, .20, -4.4), (4.10, .45, -6.2), (4.90, .85, -8.6), (5.65, 1.35, -11.2), (6.0, 1.9, -13.4), (6.05, 2.3, -15.1)], [(2.45, .45, -2.78), (3.12, .42, -3.00), (3.70, .25, -4.4), (4.5, .75, -6.6), (5.35, 1.4, -9.4), (5.90, 2.2, -12.6), (6.10, 2.9, -15.2), (6.0, 3.3, -16.8)], [(2.50, .85, -2.70), (3.28, .85, -2.98), (3.85, 1.0, -4.4), (4.5, 1.5, -7.0), (5.1, 2.2, -10.4), (5.4, 3.0, -13.6), (5.3, 3.6, -16.2), (5.1, 3.9, -17.9)], [(2.45, 1.40, -2.90), (3.0, 1.50, -3.10), (3.35, 1.95, -4.6), (3.7, 2.3, -7.4), (4.05, 2.8, -10.6), (4.15, 3.35, -13.2), (4.10, 3.65, -15.0), (4.0, 3.8, -16.0)], [(2.0, 1.80, -3.25), (2.3, 1.95, -3.62), (2.42, 2.15, -5.0), (2.5, 2.45, -7.6), (2.7, 2.85, -10.0), (2.8, 3.15, -12.0), (2.9, 3.35, -13.4), (2.95, 3.45, -14.3)]]
nu, nv = 61, 50; G = np.array([even(spline(np.array(c), 160), nv) for c in CE]); G = np.array([spline(G[:, j], nu) for j in range(nv)]); n = nrm(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))); n *= np.sign(np.sum(n * (G - V(1, .5, -10)))); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); G = G + n * ((.05 + .20 * v) * np.sin(u * 5.2 * 2 * np.pi + 1.2 * v) * sm(0, .15, v))[..., None]; G[..., 2] -= (.7 * (1 - np.abs(((u * 3.2 + .3) % 1) * 2 - 1)) * v ** 5)
for i, k in enumerate((0, 2, 4)): c = even(spline(np.array(CE[k]), 160), 160); R.chain(f'cape{i}', [c[j] for j in (4, 36, 70, 104, 132, 159)], 'clavicle_L', kind='coat', deg=60. + 50 * i)
def cpw(uu):
    def f(P):
        o = np.ones(len(P)); x = np.clip(uu * 2, 0, 1.999); i = x.astype(int); q = x - i; out = {}
        for c in range(3):
            k = np.where(i == c, 1 - q, 0) + np.where(i + 1 == c, q, 0)
            for b, w in W.chain(f'cape{c}')(P).items(): out[b] = out.get(b, 0) + w * k
        return mixw(shw('L')(P), out, sm(-3.6, -6, np.asarray(P)[:, 2]))
    return f
uu = u.ravel(); C.add('Cape', G.reshape(-1, 3), grid(nu, nv), 'Cape', cpw(uu), np.c_[uu, 1 - v.ravel()], 'blue', .020, centre=V(1, .5, -10)); C.add('CapeIn', (G - n * .05).reshape(-1, 3), grid(nu, nv), 'Cape', cpw(uu), np.c_[uu, 1 - v.ravel()], None, 0, centre=V(1, .5, -10)); FLIP()

# the long side locks lie on what she wears
for q in C.parts:
    if q['name'].startswith('Front') or q['name'].startswith('Stray'):
        X = np.abs(q['P'][:, 0]); k = sm(-1.9, -2.5, q['P'][:, 2])[:, None]; q['P'] = q['P'] * (1 - k) + outside(q['P'], .20 + .05 * np.sign(-q['N'][:, 1])) * k
# a paler layer that shows below it
C.mat('CapeLow', shade=(190, 204, 232), thr=-.12, tex=cached('cape', True), cast=.05); CL2 = [[(5.35, 1.9, -11), (5.75, 2.7, -14), (6.1, 3.4, -17), (6.2, 4.0, -19.9)], [(4.9, 2.4, -11), (5.2, 3.15, -14), (5.45, 3.95, -17.2), (5.3, 4.3, -20.2)], [(4.2, 2.6, -11), (4.4, 3.3, -14), (4.6, 4.0, -17), (4.55, 4.4, -19.4)]]; nu, nv = 33, 26; G = np.array([even(spline(np.array(c), 90), nv) for c in CL2]); G = np.array([spline(G[:, j], nu) for j in range(nv)]); n = nrm(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))); n *= np.sign(np.sum(n * (G - V(1, .5, -14)))); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); G = G + n * ((.03 + .08 * v) * np.sin(u * 1.5 * 2 * np.pi))[..., None] - n * .12; G[..., 2] -= 1.5 * np.abs(((u * 1.5 + .25) % 1) * 2 - 1) * v ** 3; uu = .15 + .5 * u.ravel()
C.add('CapeLow', G.reshape(-1, 3), grid(nu, nv), 'CapeLow', cpw(uu), np.c_[u.ravel(), 1 - v.ravel()], 'blue', .016, centre=V(1, .5, -14)); C.add('CapeLowIn', (G - n * .04).reshape(-1, 3), grid(nu, nv), 'CapeLow', cpw(uu), np.c_[u.ravel(), 1 - v.ravel()], None, 0, centre=V(1, .5, -14)); FLIP()
for q in C.parts[N_HEAD:]:      # threads of uneven length
    if q['name'] in ('CharmT', 'pendFT', 'pendBT'): z = q['P'][:, 2]; k = z < z.min() + .2; a = np.arctan2(*(q['P'][:, :2] - q['P'][:, :2].mean(0)).T); q['P'][k, 2] -= .14 * (.5 + .5 * np.sin(a[k] * 7)) + .05 * np.sin(a[k] * 3)
C.mat('SilverB', (226, 227, 233), (124, 126, 144), spec=((250, 250, 252), .955), thr=.30, soft=.42, cast=.1)
for q in C.parts[N_HEAD:]:      # the silver on her clothes is lighter than the crown
    if q['mat'] == 'Silver': q['mat'] = 'SilverB'
    if q['name'].startswith('Buckle'): q['lw'] = q['lw'] * 1.5
