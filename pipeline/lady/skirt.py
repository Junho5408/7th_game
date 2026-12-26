# the long open skirt, front panel, hip flowers, ribbons and tail (run inside build.py)
SKT = table([(-9.8, 3.00, 1.86, 1.78, .2), (-10.6, 3.16, 1.92, 2.10, .2), (-12.2, 3.30, 1.95, 2.70, .25), (-14, 3.36, 1.92, 3.35, .3), (-17, 3.42, 1.75, 4.2, .4), (-20, 3.62, 1.55, 5.0, .5), (-23, 4.15, 1.35, 5.9, .6), (-26, 5.6, 1.15, 7.6, .8), (-28, 6.7, 1.0, 8.6, .9), (-29.5, 7.7, .9, 9.5, 1.0), (-31.2, 8.9, .7, 10.4, 1.1)])
def flare(deg, z, off=0.):
    """Skirt surface: angle from the front in degrees. It hugs the hip and flares backwards to the floor."""
    t = np.radians(np.asarray(deg, float)); z = np.asarray(z, float); rx, rf, rb, cy = np.moveaxis(SKT(z), -1, 0); k = sm(-12, -21, z); f = np.cos(t * 11 + 1.3 * np.sin(t * 5) + z * .10); r = 1 + .045 * f * k; s, c = np.sin(t), np.cos(t); p = 2.5; e = 2 / p; q = np.stack([(rx + off) * r * np.sign(s) * np.abs(s) ** e, cy - np.where(c > 0, rf + off, rb + off) * r * np.sign(c) * np.abs(c) ** e, z + 0 * t], -1); da = np.degrees(t) % 360; da = np.minimum(da, 360 - da); q[..., 0] += np.sign(s) * (1.35 * np.exp(-((da - 106) / 15) ** 2) * sm(-19.5, -26.5, z) - .85 * sm(82, 68, da) * sm(-25, -31, z)); q[..., 1] += 1.1 * np.exp(-((da - 153) / 11) ** 2) * sm(-25, -30.5, z); h = sm(-9.7, -11.6, z)[..., None]; return torso(t, z, .10 + off) * (1 - h) + q * h      # one cloth from belt to hem
def cloth(deg, z, off=0.):
    """The flare, but below the corner of the front leaf that leaf keeps the curve it has there: it only slides along its front edge, and flattens, or it would bulge just above its point."""
    q = flare(deg, z, off); d = np.asarray(deg, float) % 360; z = np.asarray(z, float); m = np.minimum(d, 360 - d); k = (sm(107, 100, m) * (z < LZ))[..., None]
    if not k.any(): return q
    e = np.where(d > 180, 296., 64.); at = lambda g, o=0.: flare(g, np.full(z.shape, LZ), o); c0, c1 = at(e), at(np.where(d > 180, 260., 100.)); l = at(deg); t = at(deg, off) - l; w = c1 - c0; u = np.sum((l - c0) * w, -1, keepdims=True) / np.sum(w * w, -1, keepdims=True); l = l + (c0 + w * u - l) * .8 * sm(LZ, -29.5, z)[..., None] + t + flare(e, z) - c0; l[..., 2] = z; return q * (1 - k) + l * k
LZ = -26.
NS = 10; CDEG = np.linspace(46, 314, NS); ZC = [-10.2, -14.5, -19.0, -23.5, -25.2, -26.9, -28.5]      # the last three are one link to the solver, bent into a hook
for i, d in enumerate(CDEG): R.chain(f'skirt{i}', [cloth(d, z) for z in ZC], 'hips', kind='skirt', deg=float(d))
TONGUE = [30, 46, 88, 100, 122, 134, 146, 158, 168, 180], [46, 50, 74, 103, 108, 122, 137, 143, 165, 180]      # below the slits each tongue of the hem keeps to its own chain: the angle whose movement it follows
def skirtw(deg, raw=False):
    """deg: angle per point. Between two chains the weight glides from one to the other. raw: exactly this angle, not that of the tongue around it."""
    def f(P):
        z = np.asarray(P)[:, 2]; u = np.interp(-z, [-q for q in ZC], np.arange(len(ZC))); m = np.minimum(np.asarray(deg, float), 360 - np.asarray(deg, float)); t = np.interp(m, TONGUE[0], TONGUE[1]); g_ = m if raw else m + (t - m) * sm(-21.2, -24.6, z); dg = np.where(np.asarray(deg) > 180, 360 - g_, g_); x = np.clip((dg - CDEG[0]) / (CDEG[1] - CDEG[0]), 0, NS - 1.001); i = x.astype(int); q = x - i; o = np.ones(len(P)); out = {}
        for c in range(NS):
            k = np.where(i == c, 1 - q, 0) + np.where(i + 1 == c, q, 0)
            if k.any():
                for n, w in W.along(u, R.chains[f'skirt{c}']['bones']).items(): out[n] = out.get(n, 0) + w * k
        return mixw({'hips': o}, out, sm(-9.9, -12.2, z))
    return f
# hem height by angle; the panels part along the slits. (from, to, slit height, hem table)
FRONT = lambda z: mono(z, [-8.3, -10.2, -11.3, -13, -16, -18, -23, -27, -31], [34, 33, 38, 53, 58, 60, 62, 64, 62])       # degrees of the front edge
def degy(y, z):       # the angle at which the cloth, at height z, lies y behind her
    d = np.linspace(62, 172, 441); return float(np.interp(y, np.maximum.accumulate(cloth(d, np.full(441, float(z)))[:, 1]), d))
KA = [98.5, degy(2.29, -21.3), degy(2.72, -26.4), degy(3.3, -31)]; KB = [98.5, degy(2.29, -21.3), degy(3.98, -26.5), degy(4.7, -29.7), degy(5.0, -31)]; SA = lambda z: float(np.interp(-z, [12, 21.3, 26.4, 31], KA)); SB = lambda z: float(np.interp(-z, [12, 21.3, 26.5, 29.7, 31], KB)); 
BE = lambda z: float(np.interp(-z, [23.8, 24.6, 26, 28, 30.6], [158, 161, 164.2, 164.6, 162.5])); CE = lambda z: float(np.interp(-z, [24.0, 24.8, 26, 27.5, 29], [158, 163.5, 168, 171, 173]))      # inner edge of the side panels and edge of the middle one: a narrow wedge stays open between them
def degx(x, z): d = np.linspace(132, 179, 377); return float(np.interp(-x, -cloth(d, np.full(377, float(z)))[:, 0], d))
def skewd(L, f): zs = [z for _, z in L]; ds = [f(q, z) for q, z in L]; return lambda z: float(np.interp(-z, [-q for q in zs], ds))
def degb(x, z): d = np.linspace(140, 220, 641); return float(np.interp(-x, -cloth(d, np.full(641, float(z)))[:, 0], d))       # the same across the middle of her back
# Every tongue is a blade of its own: two edges that meet in a point. The edge along the hem is traced from the sheet (distance behind her, or to her left as seen from behind, and height).
SEAM = lambda z, d_=degy(6.38, -26.7): SB(z) + (BE(z) - SB(z)) * (d_ - SB(-26.7)) / (BE(-26.7) - SB(-26.7))      # where the side panel forks further down
FE = lambda z: float(FRONT(np.array([z]))[0]); PA = lambda u, z: FE(z) + u * (SA(z) - FE(z)); DL = np.linspace(64, SA(-26.0), 80); AL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cloth(DL, np.full(80, LZ)), axis=0), axis=1))]; WIDE = lambda u: float(np.interp(u * AL[-1], AL, DL))      # the angle at a share of the width of the front leaf
HEMA = lambda z: WIDE(float(np.interp(-z, [25.6, 26.3, 26.9, 27.7, 28.5, 29.3, 30.1, 30.8, 31.3], [1, 1, .86, .67, .50, .36, .23, .13, .07])))      # it narrows in one sweep from its corner to its point
HEMB = skewd([(6.38, -26.7), (6.42, -27.2), (5.70, -27.85), (5.72, -28.3), (5.15, -29.2), (4.88, -30.0)], degy); HEMR = skewd([(4.95, -27.0), (4.30, -27.6), (4.15, -28.3), (4.05, -28.8), (3.35, -29.6), (2.95, -30.4)], degx)
HEMC = skewd([(.31, -25.5), (.95, -26.3), (1.35, -27.0), (1.80, -27.9)], degb); HEMD = skewd([(.31, -25.5), (0, -25.9), (-.75, -26.5), (-.98, -27.2), (-1.75, -27.9)], degb); MID = lambda z: degb(.31, z)
def close(f, g, z1, z2, p=1.): return lambda z: f(z) if z > z1 else f(z) + (g(z) - f(z)) * float(np.clip((z1 - z) / (z1 - z2), 0, 1)) ** p       # edge f runs into edge g at height z2
FA = close(FE, lambda z: WIDE(.07), -29.4, -31.3, 1.4)
BLADE = [('A', FA, close(lambda z: SA(z) if z > -25.6 else HEMA(z), FA, -30.8, -31.3), -25.6, -31.3, None, 'b', -21.3), ('B', SB, close(lambda z: SEAM(z) if z > -26.7 else HEMB(z), SB, -28.8, -30.7), -26.7, -30.7, 105.6, 'b', -21.3), ('R', close(lambda z: SEAM(z) if z > -26.7 else max(SEAM(-26.7), HEMR(z)) if z < -27.0 else SEAM(-26.7) + (HEMR(-27.0) - SEAM(-26.7)) * (-26.7 - z) / .3, BE, -29.2, -31.1), BE, -26.7, -31.1, 135.3, 'a', -21.3), ('C', CE, close(lambda z: MID(z) if z > -25.5 else HEMC(z), CE, -27.4, -28.9), -25.5, -28.9, 165.1, 'b', -24.2), ('D', close(lambda z: MID(z) if z > -25.5 else HEMD(z), lambda z: 360 - CE(z), -27.6, -29.1), lambda z: 360 - CE(z), -25.5, -29.1, 165.1, 'a', -24.2)]      # name, front edge, back edge, where the point begins, its end, chain it follows, which edge is the hem, top of the slit
def follow(deg, to, z1):       # below the fork a blade moves with the one chain that carries it
    def f(P):
        z = np.asarray(P)[:, 2]; g = np.asarray(deg, float); m = np.minimum(g, 360 - g); t = np.interp(m, TONGUE[0], TONGUE[1]) if to is None else to; k = sm(z1 + .1, z1 - 1.6, z); base = skirtw(deg)(P)
        if to is None: return base
        own = skirtw(np.where(g > 180, 360 - t, t), raw=True)(P); return mixw(base, own, k)
    return f
def blade(n, a, b, z1, z2, to, hem, slit, s, off, name, mat, inner, nu=22):
    zs = np.r_[np.linspace(-8.35, z1, 40), np.linspace(z1, z2, 38)[1:]]; A, B_ = np.array([a(z) for z in zs]), np.array([b(z) for z in zs]); u = np.linspace(0, 1, nu); D = A[:, None] + (B_ - A)[:, None] * u; Z = np.repeat(zs[:, None], nu, 1); thin = np.clip((B_ - A) / 9, 0, 1)[:, None]
    o = off * (.25 + .75 * thin) + (.10 * np.cos(D * .36 + Z * .3) * sm(-20, -26, Z) * thin if n in 'CD' else .09 * np.cos(D * .5) * sm(-26.5, -28.5, Z) * thin); D = D if s > 0 else 360 - D; P = np.stack([cloth(d, z, q) for d, z, q in zip(D, Z, o)])
    seam = np.zeros((len(zs), nu)); j = {'B': -1, 'R': 0, 'C': -1, 'D': 0}.get(n)
    if j is not None: seam[:, j] = zs > z1 + .02
    uv = np.c_[(D.ravel() - 20) / 320, (Z.ravel() + 31.5) / 23.3]; jag = z1 - np.array([1.2, .3, .9, .1, .7, 1.3, .4, 1.0])[(u * 7.99).astype(int)] - {'A': 1.0, 'B': .2, 'R': -1.2}.get(n, -1.2); low = Z[:-1, :-1] < jag[None, :-1]      # inside, the blue ends torn above the blades: these are dark on both faces
    if inner: C.add(name + 'Tip', P.reshape(-1, 3), grid(nu, len(zs), keep=low), 'Skirt', follow(D.ravel(), to, z1), np.c_[(D.ravel() - 20) / 320, (Z.ravel() + 31.5) / 23.3], None, centre=V(0, .6, -18))
    q = C.add(name, P.reshape(-1, 3), grid(nu, len(zs), keep=~low if inner else None), mat, follow(D.ravel(), to, z1), uv, None if inner else 'dark', .028 * (1 - seam.ravel()), centre=V(0, .6, -18)); return P, D, zs, q, j
def ribbon(n, D, zs, z1, hem, s, w):       # the satin border along the hem edge of a blade
    k = zs <= z1 + .01; z = zs[k]; e = D[k][:, -1 if hem == 'b' else 0]; o = D[k][:, 0 if hem == 'b' else -1]; r = np.array([np.linalg.norm(cloth(a + .5, q) - cloth(a - .5, q)) for a, q in zip(e, z)]); t = np.stack([np.gradient(e) * r, np.gradient(z)], 1); t /= np.linalg.norm(t, axis=1, keepdims=True); m = np.stack([-t[:, 1], t[:, 0]], 1); m *= np.sign(np.sum(m * np.stack([np.sign(o - e), 0 * z], 1), 1))[:, None] + 1e-9
    L = np.r_[0, np.cumsum(np.hypot(np.diff(e) * r[1:], np.diff(z)))]; sc = w * np.minimum(1, (L[-1] - L) / 3.2 + .04); P = []; D_ = []
    for f in (1., .5, .0):
        d = e + m[:, 0] * sc * f / r; d = np.where(o > e, np.clip(d, e, o), np.clip(d, o, e)); zz = z + m[:, 1] * sc * f; P.append(cloth(d, zz, .075)); D_.append(d)
    return np.stack(P), np.stack(D_), L
for s, S in ((1, 'L'), (-1, 'R')):
    done = {}
    for n, a, b, z1, z2, to, hem, slit in BLADE:
        if n in 'CD' and s < 0: continue
        P, D, zs, q, j = blade(n, a, b, z1, z2, to, hem, slit, s, .02, f'{n}{S}Cloth', 'Skirt', False); blade(n, a, b, z1, z2, to, hem, slit, s, -.17, f'{n}{S}Lining', 'Lining', True); done[n] = (P, D, zs, q, j)
        Pb_, Db_, L = ribbon(n, D, zs, z1, hem, s, .34); C.add(f'{n}{S}Band', Pb_.reshape(-1, 3), grid(Pb_.shape[1], 3), 'Satin', follow(Db_.ravel(), to, z1), np.c_[np.tile(L / 7, 3), np.full(3 * len(L), .5)], None, centre=V(0, .6, -18))
        for nm, i in (('EdgeA', 0), ('EdgeB', -1)):       # black piping along hem and slits
            top = z1 + .02 if (hem == 'b') == (nm == 'EdgeB') and n != 'A' else slit if not (n == 'A' and nm == 'EdgeA') else -11.0 if s > 0 else -10.2; k = zs < top; L_, d_ = P[k][:, i], D[k][:, i]; C.tube(f'{n}{S}{nm}', L_, [.03, .085, .085, .085, .08, .012], [.03, .05, .05, .05, .05, .010], 'Black', follow(np.repeat(d_, 7), to, z1), 6)
    for m, n in (('B', 'R'), ('C', 'D')):       # the two halves of a panel are one cloth down to the fork: they share their shading there
        if m not in done: continue
        (P1, D1, zs1, q1, _), (P2, D2, zs2, q2, _) = done[m], done[n]; i1 = np.arange(40) * 22 + 21; i2 = np.arange(40) * 22; N_ = nrm(q1['N'][i1] + q2['N'][i2]); q1['N'][i1] = N_; q2['N'][i2] = N_
        for nm, w, r, off, mt in ((('NotchB', 1.0, .19, .035, 'Blue'), ('Notch', .62, .10, .075, 'Glow')) if m == 'B' else (('NotchC', .75, .10, .02, 'Glow'),)):       # light in the fork: a deep blue border that turns bright at the point
            for sd, D_, zz in ((0, D1[:, -1], zs1), (1, D2[:, 0], zs2)):
                z0_ = zz[39]; z = np.linspace(z0_ + .03, z0_ - w, 14); d = np.interp(-z, -zz, D_); C.tube(f'{nm}{S}{sd}', cloth(d, z, off), [r, r * .8, r * .5, .01], .018, mt, follow(np.repeat(d, 7), BLADE[[q[0] for q in BLADE].index((m, n)[sd])][5], z0_), 6)
# a pearl and a narrow white ribbon on each side of the hips
for k, d0 in enumerate((116, 247)): C.ball(f'HipPearl{k}', cloth(d0, -10.5, .16), .10, 'Pearl', 'hips', 10, 7, line='dark', lw=.012); z_ = np.linspace(-10.6, -13.3, 10); d_ = np.full(10, float(d0)); C.tube(f'HipTassel{k}', cloth(d_, z_, .10), [.05, .20, .24, .22, .28, .30, .02], .025, 'White', skirtw(np.repeat(d_, 9)), 8, side=V(0, 1, 0), line='dark', lw=.014)
# draped cascade at the back: folded cloth that zigzags down beside the tail
BD = np.linspace(110, 250, 281)
DX, DZ = lambda X: (X - 1041) / 17.7, lambda Y: -31 + (700 - Y) / 17.7      # points of the sheet -> model, as seen from behind
YY = np.r_[np.linspace(299.4, 480, 48), np.linspace(483, 582, 50)]; EL = np.interp(YY, [322,  370, 445, 480, 490, 497, 504, 514, 523, 535, 548, 562, 575, 582], [1012, 1010, 1003, 999.5, 1001, 1012, 1022, 1024, 1029.5, 1034, 1037, 1038.5, 1039.5, 1039]); ER = np.interp(YY, [322, 365, 400, 455, 497, 530, 560, 563, 566, 570, 574, 577, 582], [1066, 1069.5, 1075, 1082, 1088, 1092, 1094, 1092, 1089.5, 1084.5, 1078, 1070, 1048]); nu_ = 40
P = []; D = []; uv = []; bump = lambda X, Y, L: max(math.exp(-((X - a) / w) ** 2 - ((Y - b) / h) ** 2) * k for a, b, w, h, k in L)
for Y, l, r in zip(YY, EL, ER):
    z = DZ(Y); ref = -cloth(BD, np.full(len(BD), z))[:, 0]; X = np.linspace(l, r, nu_); d = np.interp(DX(X), ref, BD) if ref[-1] > ref[0] else np.interp(DX(X), ref[::-1], BD[::-1]); e = np.minimum(1, np.minimum(np.arange(nu_), np.arange(nu_)[::-1]) / 5)
    off = np.array([.10 + bump(x, Y, ((1016, 440, 14, 50, .32), (1048, 470, 17, 24, .55), (1060, 525, 24, 34, .60), (1068, 566, 26, 14, .30))) for x in X]) * e + .05; zz_ = DZ(np.minimum(Y, np.interp(X, [1030, 1036, 1040, 1046, 1052, 1060, 1070, 1080, 1088, 1093], [582, 581, 580, 575, 573.5, 576, 576, 572, 565, 560]))); P.append(cloth(d, zz_, 0) + (cloth(d, zz_, 1.) - cloth(d, zz_, 0.)) * off[:, None]); D.append(d); uv.append(np.c_[(X - db[0]) / (db[1] - db[0]), ((zz_ + 31) * 17.7 - 700 - db[2]) / (db[3] - db[2])])
C.add('Drape', np.vstack(P), grid(nu_, len(YY)), 'Drape', skirtw(np.concatenate(D)), np.vstack(uv), None, centre=V(0, .6, -18))
# ---------------------------------------------------------------- front panel: hangs between the slits, its hem runs down to her left
xl = lambda z: mono(z, [-10.2, -11, -13, -16.4, -18.6], [-1.80, -1.60, -1.17, -.86, -.84]); xr = lambda z: mono(z, [-10.2, -11.2, -13, -16.4, -18.6], [1.95, 1.86, 1.52, 1.12, .96]); [R.chain('front' + S, [V(s * .95, y, z) for y, z in ((-2.0, -10.4), (-2.05, -12.8), (-2.0, -15.2), (-1.9, -18.2))], 'hips', kind='front') for S, s in (('L', 1), ('R', -1))]
def frontw(P):       # each half lies on the thigh behind it
    P = np.asarray(P); return mixw(W.chain('frontR', (0, .8), W.one('hips'))(P), W.chain('frontL', (0, .8), W.one('hips'))(P), sm(-1.0, 1.0, P[:, 0]))
def edgex(z, s, f, z1): e = cloth(FRONT(np.array([z]))[0], z)[0]; k = float(sm(z1, z1 - 1.0, z)); return s * e * (1 - k) + f(np.array([z]))[0] * k + s * .02
def front(u, z, off=0.):
    a, b = edgex(z, -1, xl, -10.2), edgex(z, 1, xr, -11.0); x = a + (b - a) * u; up = float(sm(-11.4, -9.6, z)); f = V(x, -2.02 - .10 * math.cos(x * 1.0) - .10 * sm(-10.4, -13, z) - .07 * math.sin(x * 4 + 1) * sm(-11, -16, z) + .10 * (x / 1.6) ** 2 - .11 * math.sin(x * 9) * sm(-14, -17.2, z) - off, z)
    if up > 0: f[1] = f[1] * (1 - up) + torso(tedge(z, x, 1), z, .10 + off)[1] * up
    return f
def frontpanel(z0, hem0, hem1, off, name, mat, nu_=22, nv_=30, line='dark'):
    P = [];
    for v in np.linspace(0, 1, nv_):
        for u in np.linspace(0, 1, nu_): P.append(front(u, z0 + (hem0 + ((hem1 - hem0) * u ** 1.7 - .24 * math.exp(-((u - .20) / .10) ** 2) if name == 'FrontUnder' else (hem1 - hem0) * u ** .9 + .05 * math.sin(u * 13 + 1)) - z0) * v, off))
    P = np.array(P); return C.add(name, P, grid(nu_, nv_), mat, frontw, np.c_[np.tile(np.linspace(0, 1, nu_), nv_), np.repeat(np.linspace(1, 0, nv_), nu_)] if name == 'FrontUnder' else uvbox(pb, P[:, 0], P[:, 2]), line, .026, centre=V(0, 1, -14)), P.reshape(nv_, nu_, 3)
_, Pw = frontpanel(-8.35, -15.6, -17.3, .02, 'FrontPanel', 'Panel'); _, Pb = frontpanel(-10.4, -16.5, -18.6, -.26, 'FrontUnder', 'UnderP')
for nm, L in (('l', Pw[2:, 0]), ('r', Pw[2:, -1])): C.tube('FrontRim' + nm, L, .05, .04, 'White', frontw, 6, line='soft', lw=.014)
for s, e in ((-1, xl), (1, xr)):       # black straps showing in the slits
    z = np.linspace(-10.62 if s < 0 else -11.0, -15.6 if s < 0 else -16.9, 20); P = np.array([front(0 if s < 0 else 1, q, -.10) + V(s * (.05 + (.10 if s > 0 else .0) * sm(-10, -14, q)), .10, 0) for q in z]); C.tube(f'SlitStrap{s}', P + V(-.05 if s < 0 else 0, 0, 0), [.12, .25, .25, .19, .04] if s < 0 else [.08, .25, .28, .23, .04], .04, 'Ink3', frontw, 8, side=V(1, 0, 0)); [C.tube(f'StrapGloss{s}{i_}', P[a_:b_] + V(-.05 if s < 0 else 0, -.045, 0) + V(o_, 0, 0), [.01, .07, .08, .01], .008, 'StrapHi', frontw, 6, side=V(1, 0, 0)) for i_, (a_, b_, o_) in enumerate(((3, 8, .05), (10, 14, -.05)))]
# lace over her right hip: a sheet laid on the cloth, cut along the lower edge of the pattern above the slit
P = []; UV_ = []; py = np.r_[np.linspace(60, 672, 44), np.linspace(676, 930, 16)]; gg = np.radians(np.linspace(0, -125, 400))
for b in py:
    z = -8.2 - b * .0032; q1, q2 = torso(gg, np.full(400, z), .19), cloth(np.degrees(gg) % 360, np.full(400, z), .09); r1, r2 = (np.hypot(q_[:, 0], q_[:, 1] - .3) for q_ in (q1, q2)); q_ = np.where((r1 > r2)[:, None] | (z > -9.9), q1, q2); w_ = float(sm(600, 900, b)); q_ = q_ * (1 - w_) + cloth(np.degrees(gg) % 360, np.full(400, z), .015) * w_; d_ = np.linalg.norm(np.diff(q_[:, :2], axis=0), axis=1); dx = np.maximum(0, -np.diff(q_[:, 0])); uu = -np.r_[0, np.cumsum(np.where(dx / d_ < .6, np.maximum(dx, .8 * d_), dx))]
    xr_ = -3.4 + .0032 * np.interp(b, [60, 120, 200, 270, 340, 400, 480, 540, 600, 640, 676, 680, 760, 930], [870, 862, 826, 756, 700, 730, 776, 774, 700, 648, 588, 480, 440, 330]); xs = np.linspace(-4.55, xr_, 60); row = np.c_[np.interp(-xs, -uu, q_[:, 0]), np.interp(-xs, -uu, q_[:, 1]), np.full(60, z)]; ea, eb = edgex(z, -1, xl, -10.2), edgex(z, 1, xr, -11.0); row[:, 1] = [min(y_, front((x_ - ea) / (eb - ea), z, .06)[1]) if x_ > ea - .15 else y_ for x_, y_ in row[:, :2]]; P.append(row); UV_.append(np.c_[xs, np.full(60, z)])
UV_ = np.vstack(UV_); C.add('HipLace', np.vstack(P), grid(60, len(py)), 'HipLace', trunk, uvbox(lb, UV_[:, 0], UV_[:, 1]), None, centre=V(0, .3, -9.8))
o = torso(np.radians(-86.), np.array(-8.98), .32); C.ball('HipDisc', o, (.09, .30, .40), 'Brass', 'hips', 18, 12, line='dark', lw=.016); C.ball('HipDiscIn', o + V(-.05, 0, 0), (.08, .19, .27), 'Bronze', 'hips', 16, 10, line='dark', lw=.010)
# flowers at her left hip with a leaf below, ribbon and tassel at the sides
hipL = lambda P: mixw({'hips': np.ones(len(P))}, W.chain('frontL')(np.asarray(P)), .25 * np.ones(len(P)))
fw_ = lambda P: skirtw(np.full(len(P), 50.))(P); flower('HipA', V(2.12, -2.10, -10.35), V(.45, -1, .05), 1.02, True, 'hips', petals=6, spin=.2); flower('HipB', V(2.80, -1.98, -12.1), V(.55, -1, -.05), .68, False, fw_, 5, .45, .5); C.tube('HipStem', [(2.55, -1.95, -12.6), (2.72, -1.95, -13.3), (3.02, -1.85, -13.9)], .035, .035, 'Black', fw_, 6)
C.tube('HipLeaf', spline([(2.75, -1.95, -13.25), (2.90, -2.0, -13.55), (3.08, -1.98, -13.9), (3.34, -1.88, -14.35)], 14), .20 * np.sin(np.linspace(.08, 3.13, 14)) ** 1.1, .05 * np.sin(np.linspace(.08, 3.13, 14)), 'Black', fw_, 8, side=V(1, 0, .6), line='dark', lw=.014); flower('HipR', cloth(224, -8.45, .34), cloth(224, -8.45, 1) - cloth(224, -8.45, 0), .92, True, 'hips', spin=.5); flower('HipS', cloth(237, -9.75, .32), cloth(237, -9.75, 1) - cloth(237, -9.75, 0), .54, True, 'hips', spin=.9)      # the blue flowers at her right hip, with its two ribbons
for k, (d0, d1, zb) in enumerate(((236, 242, -14.6), (240, 246, -14.45))): z_ = np.linspace(-9.3, zb, 12); d_ = np.linspace(d0, d1, 12); C.tube(f'HipRib{k}', cloth(d_, z_, .14 + .06 * k) + np.outer(np.linspace(0, 1, 12) ** 2, V(-.9, .25, 0)), [.05, .14, .18, .20, .21, .21], .045, 'Blue', skirtw(np.repeat(d_, 9)), 8, side=V(.62, .78, 0), line='dark', lw=.014)
flower('KneeF', cloth(80, -20.4, .10), cloth(80, -20.4, 1) - cloth(80, -20.4, 0) + V(0, 0, .15), .86, False, skirtw(np.array([76.])) if 0 else (lambda P: skirtw(np.full(len(P), 76.))(P)), 5, .4)
# ---------------------------------------------------------------- tail
TP = [(0, 1.50, -8.62), (0, 3.0, -8.85), (0, 4.0, -9.9), (0, 5.75, -13.4), (0, 7.1, -16.2), (0, 8.9, -18.5), (0, 11.2, -20.0), (0, 13.2, -20.5), (0, 15.2, -20.3), (0, 17.4, -19.65)]; R.chain('tail', TP, 'hips', kind='tail'); tw_ = W.chain('tail', (-.2, .4), W.one('hips')); c = even(spline(TP, 200), 110)
C.tube('Tail', c, [.19, .175, .165, .16, .155, .15, .15, .14], [.19, .175, .165, .16, .155, .15, .15, .14], 'Tail', tw_, 12, uv=np.c_[np.tile(np.linspace(0, 1, 13), 110), np.repeat(np.linspace(1, 0, 110), 13)], line='dark', lw=.020)
C.tube('TailSleeve', c[92:99], [.20, .26, .23, .22], [.20, .26, .23, .22], 'Brass', tw_, 12, line='dark', lw=.014); C.tube('TailRing', c[100:102], .23, .23, 'GoldDark', tw_, 12, line='dark', lw=.012); C.tube('TailNeck', c[103:110], [.20, .15, .22, .12], [.20, .15, .22, .12], 'Brass', tw_, 12, line='dark', lw=.014)
td = nrm(c[-1] - c[-6]); ta_ = np.cross(td, V(1, 0, 0)); ta_ *= np.sign(ta_[2]); tn = V(1, 0, 0); at_ = lambda q, h=0: c[-1] + np.outer(np.atleast_2d(q)[:, 0], td) + np.outer(np.atleast_2d(q)[:, 1], ta_) + tn * h      # blade plan: along, up
tq = lambda L: [(.96 * a + .28 * u, .96 * u - .28 * a) for a, u in (((680 - x) / 183, (880 - y) / 183) for x, y in L)]      # points of the enlarged sheet -> plan of the blade, a curved leaf like a horn
TA, TB = (even(spline(tq(L), 90), 34) for L in ([(690, 890), (738, 840), (742, 775), (695, 725), (600, 700), (480, 688), (370, 685), (250, 700), (130, 738), (38, 776)], [(680, 915), (664, 985), (640, 1030), (590, 1034), (530, 1008), (470, 960), (420, 905), (350, 830), (260, 778), (160, 760), (38, 776)])); ha = np.linspace(0, 1, 34); hh_ = .20 * np.minimum(1, ha * 7 + .25) * (1 - ha ** 2.2) + .006; vv = np.linspace(0, 1, 9)
for sg in (1, -1): C.add(f'TailTip{sg}', np.vstack([at_(TA * (1 - v) + TB * v, 0) + np.outer(sg * hh_ * math.sin(np.pi * v) ** .7 if 0 < v < 1 else 0 * hh_, tn) for v in vv]), grid(34, 9), 'Slate', 'tail_8', None, 'dark', .022, centre=at_((1.5, .2))[0])
hb = lambda q: .20 * min(1, .35 + .75 * math.sin(np.pi * np.clip((q[1] + .95) / 1.9, .12, .88)))
for sg in (1, -1):
    for m, (L, w) in enumerate((([(430, 783), (520, 782), (600, 757), (660, 768), (695, 815), (680, 860), (625, 872), (585, 840), (600, 808)], [.035, .055, .065, .070, .070, .062, .05, .035, .006]), ([(430, 783), (485, 835), (510, 910), (550, 962), (610, 968), (640, 920), (612, 872), (565, 868), (566, 898)], [.035, .055, .065, .070, .070, .062, .05, .035, .006]), ([(450, 790), (390, 766), (340, 752), (298, 748)], [.05, .05, .035, .004]), ([(440, 738), (424, 768), (400, 772)], [.004, .035, .02]), ([(408, 812), (404, 786), (376, 762)], [.004, .035, .02]), ([(362, 738), (346, 752), (330, 752)], [.004, .025, .01]))):
        C.tube(f'TailScroll{sg}{m}', np.vstack([at_(q, sg * hb(q))[0] for q in spline(tq(L), 8 * len(L))]), w, w, 'Brass', 'tail_8', 6, line='dark', lw=.010)
oj = V(0, torso(np.pi, -7.75, .30)[1], -7.75)       # clasp over the tail root
DQ = [(0, .42), (.16, .16), (.22, -.08), (.13, -.36), (0, -.60), (-.13, -.36), (-.22, -.08), (-.16, .16)]
C.ball('TailGemBack', oj + V(0, -.04, -.10), (.24, .05, .42), 'Black', trunk, 14, 9); C.ball('TailGem', oj + V(0, .08, -.10), (.105, .08, .20), 'Blue', trunk, 14, 10, line='dark', lw=.014)
for m in (1, -1):       # the lyre-shaped clasp that holds the slit: heavy arms curl outwards at the top and close in a point below
    L = [(.34 * m, .28), (.47 * m, .30), (.46 * m, .48), (.28 * m, .54), (.10 * m, .40), (.10 * m, .22), (.23 * m, .04), (.24 * m, -.16), (.075 * m, -.42), (.0, -.66)]; C.tube(f'TailMount{m}', np.array([oj + V(.84 * x, .05 + .03 * (z > .2), .84 * z) for x, z in spline(L, 56)]), [.03, .055, .075, .075, .070, .062, .068, .072, .07, .05], [.04, .06, .07, .07, .06, .05, .05, .05, .05, .02], 'Brass', trunk, 8, line='dark', lw=.016)
