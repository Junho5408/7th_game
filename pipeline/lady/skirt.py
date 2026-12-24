# the long open skirt, front panel, hip flowers, ribbons and tail (run inside build.py)
SKT = table([(-9.8, 3.00, 1.86, 1.78, .2), (-10.6, 3.16, 1.92, 2.10, .2), (-12.2, 3.30, 1.95, 2.70, .25), (-14, 3.36, 1.92, 3.35, .3), (-17, 3.42, 1.75, 4.2, .4), (-20, 3.62, 1.55, 5.0, .5), (-23, 4.15, 1.35, 5.9, .6), (-26, 5.6, 1.15, 7.6, .8), (-28, 6.7, 1.0, 8.6, .9), (-29.5, 7.7, .9, 9.5, 1.0), (-31.2, 8.9, .7, 10.4, 1.1)])
def cloth(deg, z, off=0.):
    """Skirt surface: angle from the front in degrees. It hugs the hip and flares backwards to the floor."""
    t = np.radians(np.asarray(deg, float)); z = np.asarray(z, float); rx, rf, rb, cy = np.moveaxis(SKT(z), -1, 0); k = sm(-12, -21, z); f = np.cos(t * 11 + 1.3 * np.sin(t * 5) + z * .10); r = 1 + .045 * f * k; s, c = np.sin(t), np.cos(t); p = 2.5; e = 2 / p; q = np.stack([(rx + off) * r * np.sign(s) * np.abs(s) ** e, cy - np.where(c > 0, rf + off, rb + off) * r * np.sign(c) * np.abs(c) ** e, z + 0 * t], -1); h = sm(-9.7, -11.6, z)[..., None]; return torso(t, z, .10 + off) * (1 - h) + q * h      # one cloth from belt to hem
NS = 10; CDEG = np.linspace(46, 314, NS); ZC = [-10.2, -14.5, -19.0, -23.5, -28.5]
for i, d in enumerate(CDEG): R.chain(f'skirt{i}', [cloth(d, z) for z in ZC], 'hips', kind='skirt', deg=float(d))
def skirtw(deg):
    """deg: angle per point. Between two chains the weight glides from one to the other."""
    def f(P):
        z = np.asarray(P)[:, 2]; u = np.interp(-z, [-q for q in ZC], np.arange(len(ZC))); x = np.clip((deg - CDEG[0]) / (CDEG[1] - CDEG[0]), 0, NS - 1.001); i = x.astype(int); q = x - i; o = np.ones(len(P)); out = {}
        for c in range(NS):
            k = np.where(i == c, 1 - q, 0) + np.where(i + 1 == c, q, 0)
            if k.any():
                for n, w in W.along(u, R.chains[f'skirt{c}']['bones']).items(): out[n] = out.get(n, 0) + w * k
        return mixw({'hips': o}, out, sm(-9.9, -12.2, z))
    return f
# hem height by angle; the panels part along the slits. (from, to, slit height, hem table)
FRONT = lambda z: mono(z, [-8.3, -10.2, -11.3, -13, -16, -18, -23, -27, -31], [34, 33, 38, 53, 58, 62, 69, 76, 80])       # degrees of the front edge
PAN = [('A', 0, 109, -8.35, [(0, -29.3), (.10, -30.6), (.22, -31.2), (.34, -30.0), (.50, -28.6), (.66, -27.7), (.82, -27.9), (1, -25.6)], -20.8), ('B', 109, 158, -8.35, [(0, -29.6), (.05, -29.9), (.30, -27.6), (.44, -26.7), (.55, -27.6), (.70, -28.6), (.74, -29.6), (.93, -31.0), (1, -30.4)], -20.8), ('C', 158, 202, -8.35, [(0, -29.6), (.10, -28.7), (.22, -27.6), (.36, -26.7), (.46, -27.0), (.58, -27.5), (.70, -28.8), (.86, -30.3), (1, -29.7)], -21.0)]
def panelgrid(s, k0, k1, hem, slit, nu, nv, z0, off, name, mat, inner):
    P = np.zeros((nv, nu, 3)); D_ = np.zeros((nv, nu)); H = np.array(hem); hz = np.interp(np.linspace(0, 1, nu), H[:, 0], H[:, 1])
    uu_ = np.linspace(0, 1, nu); hz = hz - ((-.75 + .55 * np.abs(np.sin(uu_ * 9.4))) if inner and name[0] == 'A' else .22 * np.sin(uu_ * 17) * np.sin(uu_ * np.pi) if name[0] != 'A' else 0)      # the hem runs in waves
    for j, v in enumerate(np.linspace(0, 1, nv)):
        for i, u in enumerate(np.linspace(0, 1, nu)):
            z = z0 + (hz[i] - z0) * v; g = (1.3 if name[0] == 'C' else .9) * max(0, (slit - z)) ** 1.15; a = FRONT(np.array([z]))[0] if k0 == 0 else k0 + g; b = k1 - g if k1 < 180 or name[0] != 'C' else k1 - g; D_[j, i] = a + (b - a) * u if s > 0 else 360 - (a + (b - a) * u); P[j, i] = cloth(D_[j, i], z, off + (.28 * math.cos(u * 15.7 + z * .3) * v ** 2 if name[0] == 'C' else 0))
    D = D_.ravel(); Q = P.reshape(-1, 3); uv = np.c_[(D - 20) / 320, (Q[:, 2] + 31.5) / 23.3]; C.add(name, Q, grid(nu, nv), mat, skirtw(D), uv, None if inner else 'dark', .028, centre=V(0, .6, -18)); return P, D_
for n, k0, k1, z0, hem, slit in PAN:
    for s, S in ((1, 'L'), (-1, 'R')):
        if n == 'C' and s < 0: continue
        nu_ = 30 if n != 'C' else 34; P, D = panelgrid(s, k0, k1, hem, slit, nu_, 46, z0, .02, f'{n}{S}Cloth', 'Skirt', False); panelgrid(s, k0, k1, hem if n != 'B' else [(0, -29.6), (.05, -29.9), (.22, -29.2), (.40, -31.0), (.52, -29.6), (.74, -29.6), (.93, -31.0), (1, -30.4)], slit, nu_, 46, z0, -.17, f'{n}{S}Lining', 'Lining', True)
        band = P[-3:] + (cloth(D[-3:], P[-3:, :, 2], .10) - cloth(D[-3:], P[-3:, :, 2], .05)); C.add(f'{n}{S}Band', band.reshape(-1, 3), grid(nu_, 3), 'Band', skirtw(D[-3:].ravel()), None, None, centre=V(0, .6, -18))
        for nm, L, d in (('Hem', P[-1], D[-1]), ('EdgeA', P[:, 0], D[:, 0]), ('EdgeB', P[:, -1], D[:, -1])):   # black piping along hem and slits
            if nm != 'Hem': k = L[:, 2] < (slit if not (n == 'A' and nm == 'EdgeA') else -11.0 if s > 0 else -10.2); L, d = L[k], d[k]
            if len(L) < 3: continue
            r = .085 if nm != 'Hem' else .16; q = np.repeat(d, 7); C.tube(f'{n}{S}{nm}', L, [.03, .13, r, r, .13, .03] if nm == 'Hem' else [.03, r, r, r], r * .6, 'Black', skirtw(q), 6)
u_ = np.linspace(.20, .62, 16); hz_ = np.interp(u_, *np.array(PAN[2][4]).T); C.tube('NotchC', cloth(158 + 44 * u_, hz_ - .06, .02), [.02, .10, .12, .10, .02], .05, 'Glow', skirtw(np.repeat(158 + 44 * u_, 7)), 6)
# blue light in the notch of the fishtail
for s, S in ((1, 'L'), (-1, 'R')): d = np.linspace(126, 136, 9); d = d if s > 0 else 360 - d; z = -26.75 - .85 * np.abs(np.linspace(-1, 1, 9)); L = cloth(d, z, .04); C.tube('Notch' + S, L, [.02, .10, .13, .10, .02], .05, 'Glow', skirtw(np.repeat(d, 7)), 6)
# draped cascade at the back: folded cloth that zigzags down beside the tail
BD = np.linspace(110, 250, 281)
def flap(name, L, off, zt, zb, mat='Drape', dark=None, puff=.13):
    """A fold of cloth lying on the skirt. L: outline as seen from behind (x to the right, z); zt..zb: which heights of the skirt's shading it shows; dark: (from, to) corner numbers of its black hem."""
    L = [np.array(q, float) for q in L]; n = 7; Q = np.vstack([a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None] for a, b in zip(L, L[1:] + L[:1])])
    for _ in range(2): Q = (np.roll(Q, 1, 0) + 4 * Q + np.roll(Q, -1, 0)) / 6
    deg = lambda q: np.array([np.interp(x, -cloth(BD, z)[:, 0][::1], BD) for x, z in q]); K = len(Q); P = []; uv = []; D = []; zs = np.linspace(Q[:, 1].min() + .04, Q[:, 1].max() - .04, 40)      # shrink towards a spine, not a point: the outlines are not convex
    def mid(z): e = [a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(Q, np.roll(Q, -1, 0)) if (a[1] - z) * (b[1] - z) < 0]; return (min(e) + max(e)) / 2
    ms = np.array([mid(z) for z in zs]); H_ = np.ptp(Q[:, 1]); zc = np.clip(Q[:, 1], Q[:, 1].min() + .16 * H_, Q[:, 1].max() - .16 * H_); c = np.c_[np.interp(zc, zs, ms), zc]
    for r in np.linspace(1, 0, 9): q = c + (Q - c) * r; h = (q[:, 1] - Q[:, 1].min()) / np.ptp(Q[:, 1]); d = deg(q); P.append(cloth(d, q[:, 1], off + puff * math.sqrt(1 - r * r) + .13 * np.sin(q[:, 0] * 3.4 + q[:, 1] * 1.1))); D.append(d); uv.append(np.c_[(107 - 20) / 320 + .001 * q[:, 0], (zb + (zt - zb) * h + 31.5) / 23.3])
    P = np.vstack(P); D = np.concatenate(D); C.add(name, P, grid(K, 9), mat, skirtw(D), np.vstack(uv), 'dark', .032, centre=V(0, .6, -18))
    if dark: e = Q[dark[0] * n:dark[1] * n + 1]; d = deg(e); C.tube(name + 'Rim', cloth(d, e[:, 1], off + .03), [.02, .08, .09, .08, .02], .05, 'Black', skirtw(np.repeat(d, 7)), 6)
flap('FlapL', [(-1.5, -10.6), (-.3, -10.6), (-.5, -14.5), (-1.2, -16.8), (-1.35, -17.6), (-2.6, -18.7), (-2.1, -14.5)], .14, -14.5, -23, dark=(3, 5)); flap('FlapIn', [(-1.35, -20.4), (0, -21.6), (2.4, -22.9), (1.2, -23.8), (-.65, -23.4), (-.8, -22)], .16, -19, -23.4, dark=(1, 4))
flap('FlapM', [(-.5, -11.5), (.9, -11.5), (1.5, -16.5), (2.5, -22.9), (1.3, -22.4), (0, -21.7), (-1.0, -20.9), (-1.4, -20.2), (-.9, -19.2), (-.3, -15)], .34, -14.5, -23.5, dark=(3, 8)); flap('FlapB', [(-.3, -13.5), (.15, -14.6), (.6, -16.2), (1.05, -17.4), (.7, -18.6), (-.2, -19.1), (-1.15, -19.6), (-1.0, -18.3), (-1.25, -16.9), (-.7, -15.6)], .55, -15, -22, dark=(3, 7))
# ---------------------------------------------------------------- front panel: hangs between the slits, its hem runs down to her left
xl = lambda z: mono(z, [-10.2, -11, -13, -16.4, -18.6], [-1.80, -1.66, -1.36, -1.0, -.95]); xr = lambda z: mono(z, [-10.2, -11.2, -13, -16.4, -18.6], [1.95, 1.86, 1.52, 1.12, .96]); R.chain('front', [V(0, -2.0, -10.4), V(.0, -2.05, -12.8), V(0, -2.0, -15.2), V(.1, -1.9, -18.2)], 'hips', kind='front')
def edgex(z, s, f, z1): e = cloth(FRONT(np.array([z]))[0], z)[0]; k = float(sm(z1, z1 - 1.0, z)); return s * e * (1 - k) + f(np.array([z]))[0] * k + s * .02
def front(u, z, off=0.):
    a, b = edgex(z, -1, xl, -10.2), edgex(z, 1, xr, -11.0); x = a + (b - a) * u; up = float(sm(-11.4, -9.6, z)); f = V(x, -2.02 - .10 * math.cos(x * 1.0) - .10 * sm(-10.4, -13, z) - .07 * math.sin(x * 4 + 1) * sm(-11, -16, z) + .10 * (x / 1.6) ** 2 - .11 * math.sin(x * 9) * sm(-14, -17.2, z) - off, z)
    if up > 0: f[1] = f[1] * (1 - up) + torso(tedge(z, x, 1), z, .10 + off)[1] * up
    return f
def frontpanel(z0, hem0, hem1, off, name, mat, nu_=22, nv_=30, line='dark'):
    P = [];
    for v in np.linspace(0, 1, nv_):
        for u in np.linspace(0, 1, nu_): P.append(front(u, z0 + (hem0 + (hem1 - hem0) * u ** .9 + (.16 * math.sin(u * 13 + 1) + .09 * math.sin(u * 29)) * (1.7 if name == 'FrontUnder' else 1) - z0) * v, off))
    P = np.array(P); return C.add(name, P, grid(nu_, nv_), mat, W.chain('front', (0, .8), W.one('hips')), uvbox(pb, P[:, 0], P[:, 2]), line, .026, centre=V(0, 1, -14)), P.reshape(nv_, nu_, 3)
_, Pw = frontpanel(-8.35, -15.6, -17.3, .02, 'FrontPanel', 'Panel'); _, Pb = frontpanel(-10.4, -16.5, -18.6, -.04, 'FrontUnder', 'Black')
for nm, L in (('l', Pw[2:, 0]), ('r', Pw[2:, -1])): C.tube('FrontRim' + nm, L, .05, .04, 'White', W.chain('front', (0, .8), W.one('hips')), 6, line='soft', lw=.014)
for s, e in ((-1, xl), (1, xr)):       # black straps showing in the slits
    z = np.linspace(-10.3 if s < 0 else -11.0, -17.0, 20); P = np.array([front(0 if s < 0 else 1, q, -.10) + V(s * (.05 + .10 * sm(-10, -14, q)), .10, 0) for q in z]); C.tube(f'SlitStrap{s}', P, [.02, .13, .15, .13, .02], .04, 'Black', W.chain('front', (0, .8), W.one('hips')), 8, side=V(1, 0, 0))
# flowers at her left hip with a leaf below, ribbon and tassel at the sides
hipL = lambda P: mixw({'hips': np.ones(len(P))}, W.chain('front')(np.asarray(P)), .25 * np.ones(len(P)))
fw_ = W.chain('front', (0, .8), W.one('hips')); flower('HipA', V(2.12, -2.10, -10.35), V(.45, -1, .05), 1.02, True, 'hips', petals=7, spin=.2); flower('HipB', V(2.55, -1.92, -12.1), V(.55, -1, -.05), .78, False, fw_, 5, .45, .5); C.tube('HipStem', [(2.55, -1.95, -12.6), (2.72, -1.95, -13.3), (3.02, -1.85, -13.9)], .035, .035, 'Black', fw_, 6)
C.tube('HipLeaf', [(2.75, -1.95, -13.3), (2.98, -2.0, -13.7), (3.28, -1.9, -14.3)], [.03, .24, .01], [.02, .05, .01], 'Black', fw_, 8, side=V(1, 0, .6), line='dark', lw=.014); flower('HipR', cloth(250, -10.9, .30), cloth(250, -10.9, 1) - cloth(250, -10.9, 0), .82, True, 'hips', spin=.5)      # the blue flower at her right hip, with its two ribbons
for k, (d0, d1, zb) in enumerate(((249, 246, -15.6), (253, 256, -14.4))): z_ = np.linspace(-11.1, zb, 12); d_ = np.linspace(d0, d1, 12); C.tube(f'HipRib{k}', cloth(d_, z_, .14 + .06 * k), [.05, .16, .22, .24, .24, .20], .025, 'Blue', skirtw(np.repeat(d_, 9)), 8, side=V(0, 1, 0), line='dark', lw=.014)
flower('KneeF', cloth(76, -22.6, .12), cloth(76, -22.6, 1) - cloth(76, -22.6, 0), .62, False, skirtw(np.array([76.])) if 0 else (lambda P: skirtw(np.full(len(P), 76.))(P)), 5, .4)
# ---------------------------------------------------------------- tail
TP = [(0, 1.50, -8.62), (0, 3.0, -8.85), (0, 4.0, -9.9), (0, 5.75, -13.4), (0, 7.1, -16.2), (0, 8.9, -18.5), (0, 11.2, -20.0), (0, 13.2, -20.5), (0, 15.2, -20.3), (0, 17.4, -19.65)]; R.chain('tail', TP, 'hips', kind='tail'); tw_ = W.chain('tail', (-.2, .4), W.one('hips')); c = even(spline(TP, 200), 110)
C.tube('Tail', c, [.23, .21, .19, .18, .17, .165, .16, .15], [.23, .21, .19, .18, .17, .165, .16, .15], 'Tail', tw_, 12, uv=np.c_[np.tile(np.linspace(0, 1, 13), 110), np.repeat(np.linspace(1, 0, 110), 13)], line='dark', lw=.020)
C.tube('TailSleeve', c[92:99], [.20, .26, .23, .22], [.20, .26, .23, .22], 'Gold', tw_, 12, line='dark', lw=.014); C.tube('TailRing', c[100:102], .23, .23, 'Gold', tw_, 12, line='dark', lw=.012); C.tube('TailNeck', c[103:110], [.20, .15, .22, .12], [.20, .15, .22, .12], 'Gold', tw_, 12, line='dark', lw=.014)
td = nrm(c[-1] - c[-6]); ta_ = np.cross(td, V(1, 0, 0)); ta_ *= np.sign(ta_[2]); tn = V(1, 0, 0); at_ = lambda q, h=0: c[-1] + np.outer(np.atleast_2d(q)[:, 0], td) + np.outer(np.atleast_2d(q)[:, 1], ta_) + tn * h      # blade plan: along, up
TL = [(-.05, .0), (.15, .62), (.65, .95), (1.25, 1.0), (2.1, .85), (3.0, .55), (3.85, .0), (3.1, .08), (2.3, -.12), (1.7, -.55), (1.15, -.90), (.65, -.95), (.2, -.62)]; Q = spline(TL + [TL[0]], 90); P = []; uv = []; cq = np.array([1.2, 0.])
for sg in (1, -1):
    for r in np.linspace(1, 0, 6): q = cq + (Q - cq) * r; P.append(at_(q, sg * .15 * math.sqrt(1 - r * r))); uv.append(np.c_[.5 + q[:, 1] * .4, q[:, 0] / 4 + .02])
P = np.vstack(P); K = len(Q); F1 = grid(K, 6); C.add('TailTip', P, F1 + [tuple(i + K * 6 for i in f)[::-1] for f in F1], 'TailTip', 'tail_8', np.vstack(uv), 'dark', .024)
a = np.linspace(0, 4.6, 16)
for sg in (1, -1):
    for m in (1, -1): L = [(-.05, 0), (.25, m * .40), (.65, m * .66)] + [(.95 + .32 * (1 - t / 6.5) * math.sin(t), m * (.36 + .30 * (1 - t / 6.5) * math.cos(t))) for t in a]; L = spline(L, 60); C.tube(f'TailScroll{sg}{m}', np.vstack([at_(q, sg * (.17 - .03 * abs(q[1])))[0] for q in L]), [.05, .07, .06, .05, .03], [.05, .07, .06, .05, .03], 'Silver', 'tail_8', 6, line='dark', lw=.010)
    C.tube(f'TailVine{sg}', np.vstack([at_(q, sg * .13)[0] for q in spline([(1.2, .05), (1.7, .30), (2.3, .22), (2.8, .42)], 16)]), [.05, .05, .02], [.05, .05, .02], 'Silver', 'tail_8', 6, line='dark', lw=.010)
oj = V(0, torso(np.pi, -7.75, .30)[1], -7.75)       # jewel over the tail root
C.ball('TailGem', oj + V(0, .08, 0), (.13, .10, .22), 'Blue', trunk, 12, 8, line='dark', lw=.012)
for m in (1, -1): L = [(0, -.62), (.28 * m, -.25), (.26 * m, .12), (.12 * m, .38), (.30 * m, .62), (.56 * m, .52), (.46 * m, .34)]; C.tube(f'TailMount{m}', np.array([oj + V(x, .02, z) for x, z in spline(L, 40)]), [.05, .09, .08, .07, .04], [.04, .06, .06, .05, .03], 'Gold', trunk, 7, line='dark', lw=.012)
C.tube('TailRoot', c[:4], [.30, .33, .24], [.30, .33, .24], 'White', tw_, 14, line='dark', lw=.016)
