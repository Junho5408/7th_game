# the long open skirt, front panel, hip flowers, ribbons and tail (run inside build.py)
SKT = table([(-9.8, 3.00, 1.86, 1.78, .2), (-10.6, 3.16, 1.92, 2.10, .2), (-12.2, 3.30, 1.95, 2.70, .25), (-14, 3.36, 1.92, 3.35, .3), (-17, 3.42, 1.75, 4.2, .4), (-20, 3.62, 1.55, 5.0, .5), (-23, 4.15, 1.35, 5.9, .6), (-26, 5.6, 1.15, 7.6, .8), (-28, 6.7, 1.0, 8.6, .9), (-29.5, 7.7, .9, 9.5, 1.0), (-31.2, 8.9, .7, 10.4, 1.1)])
def cloth(deg, z, off=0.):
    """Skirt surface: angle from the front in degrees. It hugs the hip and flares backwards to the floor."""
    t = np.radians(np.asarray(deg, float)); z = np.asarray(z, float); rx, rf, rb, cy = np.moveaxis(SKT(z), -1, 0); k = sm(-12, -21, z); f = np.cos(t * 11 + 1.3 * np.sin(t * 5) + z * .10); r = 1 + .045 * f * k; s, c = np.sin(t), np.cos(t); p = 2.5; e = 2 / p; q = np.stack([(rx + off) * r * np.sign(s) * np.abs(s) ** e, cy - np.where(c > 0, rf + off, rb + off) * r * np.sign(c) * np.abs(c) ** e, z + 0 * t], -1); da = np.degrees(t) % 360; da = np.minimum(da, 360 - da); q[..., 0] += np.sign(s) * (1.35 * np.exp(-((da - 106) / 15) ** 2) * sm(-19.5, -26.5, z) - .85 * sm(82, 68, da) * sm(-25, -31, z)); q[..., 1] += 1.1 * np.exp(-((da - 153) / 11) ** 2) * sm(-25, -30.5, z); h = sm(-9.7, -11.6, z)[..., None]; return torso(t, z, .10 + off) * (1 - h) + q * h      # one cloth from belt to hem
NS = 10; CDEG = np.linspace(46, 314, NS); ZC = [-10.2, -14.5, -19.0, -23.5, -25.2, -26.9, -28.5]      # the last three are one link to the solver, bent into a hook
for i, d in enumerate(CDEG): R.chain(f'skirt{i}', [cloth(d, z) for z in ZC], 'hips', kind='skirt', deg=float(d))
TONGUE = [30, 46, 88, 100, 122, 134, 146, 158, 168, 180], [46, 50, 74, 103, 108, 122, 137, 143, 165, 180]      # below the slits each tongue of the hem keeps to its own chain: the angle whose movement it follows
def skirtw(deg):
    """deg: angle per point. Between two chains the weight glides from one to the other."""
    def f(P):
        z = np.asarray(P)[:, 2]; u = np.interp(-z, [-q for q in ZC], np.arange(len(ZC))); m = np.minimum(np.asarray(deg, float), 360 - np.asarray(deg, float)); t = np.interp(m, TONGUE[0], TONGUE[1]); g_ = m + (t - m) * sm(-21.2, -24.6, z); dg = np.where(np.asarray(deg) > 180, 360 - g_, g_); x = np.clip((dg - CDEG[0]) / (CDEG[1] - CDEG[0]), 0, NS - 1.001); i = x.astype(int); q = x - i; o = np.ones(len(P)); out = {}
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
KA = [98.5, degy(2.29, -21.3), degy(3.14, -26.4), degy(3.6, -31)]; KB = [98.5, degy(2.29, -21.3), degy(3.85, -26.5), degy(4.7, -29.7), degy(5.0, -31)]; SA = lambda z: float(np.interp(-z, [12, 21.3, 26.4, 31], KA)); SB = lambda z: float(np.interp(-z, [12, 21.3, 26.5, 29.7, 31], KB)); 
BE = lambda z: float(np.interp(-z, [23.8, 24.6, 26, 28, 30.6], [158, 161, 164.2, 164.6, 162.5])); CE = lambda z: float(np.interp(-z, [24.0, 24.8, 26, 27.5, 29], [158, 163.5, 168, 171, 173]))      # inner edge of the side panels and edge of the middle one: a narrow wedge stays open between them
def degx(x, z): d = np.linspace(132, 179, 377); return float(np.interp(-x, -cloth(d, np.full(377, float(z)))[:, 0], d))
def hemof(L, a, b): return sorted((float(np.clip((degy(y, z) - a(z)) / (b(z) - a(z)), 0, 1)), z) for y, z in L)
HA = hemof([(3.14, -26.4), (2.2, -27.0), (1.1, -27.8), (.62, -28.8), (.30, -29.8)], lambda z: FRONT(np.array([z]))[0], SA); HA = [(0, -29.7), (.05, -30.5), (.11, -31.0), (.17, -30.6)] + [q for q in HA if q[0] > .20]
HB = hemof([(5.1, -28.9), (5.55, -28.45), (5.75, -28.0), (6.2, -27.4), (6.52, -26.7), (7.2, -27.2), (8.0, -27.9), (8.5, -28.5), (9.1, -28.8), (9.3, -29.3)], SB, BE); k_ = max(q[0] for q in HB if q[1] == -26.7); HB = [(0, -30.2)] + [q for q in HB if .02 < q[0] <= k_] + [q for q in [((degx(x, z) - SB(z)) / (BE(z) - SB(z)), z) for x, z in ((4.95, -27.35), (4.35, -27.95), (4.2, -28.95), (3.5, -29.55))] if k_ < q[0] < .98] + [(1, -30.5)]; u0 = [q[0] for q in HB if q[1] == -26.7][0]; HB = [q if q[0] <= u0 else (q[0], .1 * q[1] + .9 * (-26.2 - 4.9 * ((q[0] - u0) / (1 - u0)) ** 1.8)) for q in HB if q[0] < .84] + [(.86, -30.8), (1, -29.2)]; print('HB', np.round(HB, 2).tolist())
PAN = [('A', 0, 98.5, -8.35, HA, -21.3), ('B', 98.5, 158, -8.35, HB, -21.3), ('C', 158, 202, -8.35, [(0, -28.1), (.06, -27.8), (.20, -26.9), (.32, -26.1), (.40, -25.7), (.46, -26.0), (.60, -26.5), (.70, -26.75), (.80, -27.4), (1, -28.5)], -24.2)]
def panelgrid(s, k0, k1, hem, slit, nu, nv, z0, off, name, mat, inner):
    P = np.zeros((nv, nu, 3)); D_ = np.zeros((nv, nu)); H = np.array(hem); hz = np.interp(np.linspace(0, 1, nu), H[:, 0], H[:, 1])
    uu_ = np.linspace(0, 1, nu); hz = hz + (.04 if inner else 0)      # the hem runs in waves
    for j, v in enumerate(np.linspace(0, 1, nv)):
        for i, u in enumerate(np.linspace(0, 1, nu)):
            z = z0 + (hz[i] - z0) * v; g = (.72 if name[0] == 'C' else .58) * max(0, (slit - z)) ** 1.15; a = FRONT(np.array([z]))[0] if k0 == 0 else k0 + g; b = k1 - g if k1 < 180 or name[0] != 'C' else k1 - g; a, b = (a, SA(z)) if name[0] == 'A' else (SB(z), BE(z)) if name[0] == 'B' else (CE(z), 360 - CE(z)); D_[j, i] = a + (b - a) * u if s > 0 else 360 - (a + (b - a) * u); P[j, i] = cloth(D_[j, i], z, off + (.13 * math.cos(u * 15.7 + z * .3) * v ** 2 if name[0] == 'C' else .26 * (abs((u * 11) % 2 - 1) - .5) * float(sm(.62, .78, u)) * float(sm(-25.5, -28.5, z)) if name[0] == 'B' else 0))
    D = D_.ravel(); Q = P.reshape(-1, 3); uv = np.c_[(D - 20) / 320, (Q[:, 2] + 31.5) / 23.3]; C.add(name, Q, grid(nu, nv), mat, skirtw(D), uv, None if inner else 'dark', .028, centre=V(0, .6, -18)); return P, D_
for n, k0, k1, z0, hem, slit in PAN:
    for s, S in ((1, 'L'), (-1, 'R')):
        if n == 'C' and s < 0: continue
        nu_ = 41 if n != 'C' else 34; P, D = panelgrid(s, k0, k1, hem, slit, nu_, 46, z0, .02, f'{n}{S}Cloth', 'Skirt', False); panelgrid(s, k0, k1, hem, slit, nu_, 46, z0, -.17, f'{n}{S}Lining', 'Lining', True)
        ez_ = np.stack([P[-1] + (P[-2] - P[-1]) * min(1., 1.15 / max(.2, abs(P[-2, 0, 2] - P[-1, 0, 2]) + .2)) * k for k in (1., .5, 0.)]); band = ez_ + (cloth(D[-3:], P[-3:, :, 2], .10) - cloth(D[-3:], P[-3:, :, 2], .05)); C.add(f'{n}{S}Band', band.reshape(-1, 3), grid(nu_, 3), 'Satin', skirtw(D[-3:].ravel()), [(1.3 * i / (nu_ - 1) * (P[-1, -1, 0] - P[-1, 0, 0] + 9) / 9, .5) for _ in range(3) for i in range(nu_)], None, centre=V(0, .6, -18))
        for nm, L, d in (('Hem', P[-1], D[-1]), ('EdgeA', P[:, 0], D[:, 0]), ('EdgeB', P[:, -1], D[:, -1])):   # black piping along hem and slits
            if nm != 'Hem': k = L[:, 2] < (slit if not (n == 'A' and nm == 'EdgeA') else -11.0 if s > 0 else -10.2); L, d = L[k], d[k]
            if len(L) < 3: continue
            r = .085 if nm != 'Hem' else .09; q = np.repeat(d, 7); C.tube(f'{n}{S}{nm}', L, [.03, .13, r, r, .13, .03] if nm == 'Hem' else [.03, r, r, r, r * .7, .01], r * .6, 'Black', skirtw(q), 6)
u_ = np.linspace(.24, .56, 25); hz_ = np.interp(u_, *np.array(PAN[2][4]).T); dn_ = np.array([CE(z) + (360 - 2 * CE(z)) * u for u, z in zip(u_, hz_)]); C.tube('NotchC', cloth(dn_, hz_ - .06, .02), [.02, .10, .12, .10, .02], .05, 'Glow', skirtw(np.repeat(dn_, 7)), 6)
# blue light in the notch of the fishtail: a deep blue border that turns bright at the point
for s, S in ((1, 'L'), (-1, 'R')):
    qh = np.array(HB); un = qh[int(np.argmax(np.where((qh[:, 0] > .1) & (qh[:, 0] < .9), qh[:, 1], -99))), 0]
    for nm, w, r, off, mt in (('NotchB', .11, .19, .035, 'Blue'), ('Notch', .07, .10, .075, 'Glow')):
        uq = np.linspace(un - w, un + w, 25); z = np.interp(uq, qh[:, 0], qh[:, 1]); d = np.array([SB(a) + (BE(a) - SB(a)) * b for a, b in zip(z, uq)]); d = d if s > 0 else 360 - d; C.tube(nm + S, cloth(d, z - .02, off), [.01, r * .7, r, r * .7, .01], .018, mt, skirtw(np.repeat(d, 7)), 6)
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
