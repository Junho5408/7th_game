# her sword and its sheath (run inside build.py, after robe.py; ref: sword sheet, .0112 units a pixel)
# own axes: x across the blade, y through it, s towards the point; s = 0 is the middle of the grip. In the sheath's frame s = 0 is its mouth.
for n_ in ('Chased',): C.mat(n_, shade=(122, 122, 138), thr=.12, soft=.35, tex=cached('chasedpic'), wrap=True, cast=.1, spec=((236, 237, 241), .975))
C.mat('SilverS', (212, 212, 216), (108, 108, 124), thr=.30, soft=.45, cast=.1, spec=((240, 241, 245), .97)); C.mat('SilverM', (147, 146, 154), (92, 92, 106), thr=.2, soft=.4, cast=0); C.mat('CordS', shade=(190, 200, 220), thr=-.2, tex=cached('cordpic'), wrap=True, cast=0); C.mat('TassS', shade=(190, 200, 224), thr=-.2, tex=cached('silkpicS'), cast=0); C.mat('ScaleS', shade=(150, 150, 168), thr=.1, soft=.3, tex=cached('scalepic'), wrap=True, cast=.1, spec=((240, 241, 245), .97)); C.mat('EnamelS', (40, 58, 116), (28, 40, 84), cast=0); C.mat('EnamelL', (92, 148, 208), (58, 102, 172), cast=0)
C.mat('Blade', shade=(196, 204, 228), thr=-.35, soft=.05, tex=cached('bladepic'), cast=0, q=94); C.mat('Wrap', shade=(178, 184, 214), thr=-.05, tex=cached('wrappic'), cast=.1); C.mat('Lacquer', shade=(186, 192, 220), thr=-.1, soft=.06, tex=cached('sheathpic'), cast=.1, q=92); N_SW = len(C.parts)
HOME = '--home' in sys.argv; mr = V(-1, 1, 1); GR = (WR + V(.98, 0, -.42 * 1.1) * HK @ HF) * mr; bz = nrm(hb * mr); by = nrm(hn * mr); BR = np.stack([np.cross(by, bz), by, bz], 1)
SD = nrm(V(.26, .32, -.92)); SX_ = nrm(V(.86, .50, 0) - SD * (V(.86, .50, 0) @ SD)); BS = np.stack([SX_, np.cross(SD, SX_), SD], 1); S0_ = V(3.0, -2.3, -8.4)      # the sheath on her left hip: its mouth, which way the point goes (clear of skirt, sash and arm)
OUTH = 2.24      # the grip's middle is this far above the mouth when the sword is home
R.bone('sword', GR, GR + BR[:, 2] * 2, 'hand_R'); R.bone('edgeP', GR, GR + BR[:, 2], 'sword'); R.bone('edgeM', GR, GR + BR[:, 2], 'sword'); R.bone('scabbard', S0_, S0_ + BS[:, 2] * 2, 'hips'); C.extras['sword'] = [GR.tolist(), BR.T.tolist()]; C.extras['scabbard'] = [S0_.tolist(), BS.T.tolist()]; C.extras['home'] = OUTH
SHOW = '--swordonly' in sys.argv      # the sword and its sheath by themselves, laid out as on the sheet
if SHOW: GR, S0_, SD = V(-3.6, 0, 0), V(3.6, 0, 1.58), V(0, 0, -1); BR = BS = np.stack([V(1, 0, 0), V(0, -1, 0), V(0, 0, -1)], 1)
O, Bm, wS = (S0_ - SD * OUTH, BS, 'scabbard') if HOME else (GR, BR, 'sword')
def framed(O, B): X, Y, Z = np.asarray(B, float).T; return (lambda x, y, s: O + X * x + Y * y + Z * s), X, Y, Z
at, X, Y, Z = framed(O, Bm); L12 = dict(line='dark', lw=.012); face = lambda f: np.stack([X * f, -Z, Y * f], 1)      # the plane of one side: right, towards the pommel, out
def band(name, prof, k, mat, w, at=None, X=None, n=28, p=2., **kw): at_, X_ = at or globals()['at'], globals()['X'] if X is None else X; return C.tube(name, [at_(0, 0, s) for s, _ in prof], [r for _, r in prof], [r * k for _, r in prof], mat, w, n, side=X_, p=p, caps=False, **{**L12, **kw})
# ---- blade: two bevels, a raised middle and a groove
B_W = PB.BLW * (.72 if HOME else 1); ss = np.r_[2.0, 2.4, 2.75, np.linspace(3.2, 11.6, 10), 12.2, 12.8, 13.3, 13.9, 14.3, 14.7, 14.92, 15.0]; hw = np.interp(ss, [2, 13.9, 14.3, 14.7, 15], [B_W, B_W, .42, .195, .004]); th = np.interp(ss, [2, 13.3, 14.4, 15], [.135, .10, .075, .004]); gd = np.interp(ss, [2.4, 2.75, 11, 12.8], [0, .055, .045, 0])
pr = [(1, 0, 0), (.245 / PB.BLW, 1, 0), (.10 / PB.BLW, 1, 0), (.075 / PB.BLW, 1, 1), (-.075 / PB.BLW, 1, 1), (-.10 / PB.BLW, 1, 0), (-.245 / PB.BLW, 1, 0), (-1, 0, 0)]; PB_ = []
def edged(x, hw): e = np.repeat(hw / hw.max(), 8) * (np.abs(x) > .62 * np.repeat(hw, 8)); return {'sword': 1 - e, 'edgeP': e * (x > 0), 'edgeM': e * (x < 0)}      # the sheath is slimmer than the blade: at home both edges draw in
for f in (1, -1): Pf = np.array([at(h * a, f * (max(.006, t) * b - g * c if b else 0), s) for s, h, t, g in zip(ss, hw, th, gd) for a, b, c in pr]); uv = np.array([(f * h * a * PB.BLW / B_W, s) for s, h in zip(ss, hw) for a, b, c in pr]); C.add(f'Blade{f}', Pf, grid(8, len(ss)), 'Blade', wS if HOME else edged(uv[:, 0], hw), np.c_[(uv[:, 0] + .62) / 1.24, (uv[:, 1] - 2.0) / 13.1], 'dark', np.repeat(np.interp(ss, [2, 14, 15], [.014, .013, .004]), 8), centre=at(0, 0, 8))
# ---- grip and pommel
band('Grip', [(s, .242 + .008 * (i % 2)) for i, s in enumerate(np.linspace(-1.22, 1.15, 29))], .84, 'Wrap', wS, n=20, line='navy')
ps = lambda L: [(-1.75 + (s_ + 1.75) * .76, r_ * .90) for s_, r_ in L]
band('PomA', ps([(-.98, .25), (-.99, .315), (-1.09, .325), (-1.12, .295), (-1.20, .295), (-1.29, .40), (-1.34, .405), (-1.45, .33), (-1.47, .33), (-1.48, .24)]), .88, 'Silver', wS, n=24, p=2.3); band('PomB', ps([(-1.46, .285), (-1.54, .27), (-1.60, .20), (-1.63, .10)]), .88, 'EnamelS', wS, n=20, lw=.008); band('PomC', ps([(-1.565, .20), (-1.60, .19), (-1.68, .09), (-1.75, .004)]), .88, 'Silver', wS, n=16)
def lozenge(name, o, M, a, b, w, g=(.10, .15), n=64):      # a stepped silver diamond with its stone
    q = [(0, b), (a * .42, b * .52), (a * .48, b * .30), (a, 0), (a * .48, -b * .30), (a * .42, -b * .52), (0, -b)]; rows(name, np.array(q + [(-x, y) for x, y in q[-2:0:-1]]), M, o, [(1, .02), (.94, .055), (.86, .07), (.72, .045), (.5, .05)], 'Silver', w, n=n); gem(name + 'G', o + M[:, 2] * .045, M, *g, .065, w, 'Gem', .022)
for f in (1, -1): lozenge(f'PomL{f}', at(0, f * .27, -1.38), face(f), .25, .30, wS, (.085, .125))
# ---- guard: clouds that run out to two points, a blue heart, the stone
band('GuardIn', [(1.10, .24), (1.14, .33), (1.42, .40), (1.60, .52), (1.86, .56), (1.90, .5)], .48, 'EnamelS', wS, n=30, p=2.4); band('GuardLo', [(1.80, .52), (1.84, .59), (1.98, .62), (2.16, .62), (2.22, .52)], .48, 'Silver', wS, n=30, p=2.4); band('Collar', [(1.02, .25), (1.04, .305), (1.16, .32), (1.20, .27)], .9, 'Silver', wS, n=20); band('Ledge', [(2.06, .56), (2.08, .655), (2.17, .665), (2.23, .60)], .34, 'Silver', wS, n=28, p=3.)
for m in (1, -1):
    ti = np.linspace(0, 1, 14); C.tube(f'Horn{m}', [at(m * x, 0, s) for x, s in spline(np.array([(.45, 1.93), (.9, 1.90), (1.3, 1.86), (1.80, 1.86)]), 14)], np.interp(ti, [0, .5, .68, 1], [.17, .18, .19, .003]), np.interp(ti, [0, .5, .68, 1], [.19, .17, .12, .003]), 'Silver', wS, 12, side=Z, **L12)
    for f in (1, -1):
        M = face(f); k = m * f; cl = lambda nm, x, s, y, cs, cu: cloud(f'{nm}{m}{f}', [([(a * k, b, r_) for a, b, r_ in q], z_) for q, z_ in cs], [(a * k, b, r_, math.pi - a0 if k > 0 else a0, -k * g, tn, z_, w_) for a, b, r_, a0, g, tn, z_, w_ in cu], M, at(m * x, f * y, s), wS)
        cl('GCb', 1.02, 1.90, .08, [([(-.30, -.10, .14), (-.10, -.24, .15), (.14, -.21, .14), (.33, -.07, .12), (.08, .0, .24)], 0)], [(-.10, -.26, .09, .4, -1, 1.1, .0, .020), (.16, -.21, .085, .4, 1, 1.1, .0, .018), (.33, -.08, .07, .4, 1, 1.0, 0, .014)])
        cl('GCc', 1.00, 1.74, .125, [([(-.23, .0, .14), (-.12, .19, .13), (.14, .20, .13), (.27, .05, .14), (.0, .05, .22)], 0)], [(.27, .05, .085, .4, 1, 1.1, 0, .018), (-.25, .0, .08, .4, -1, 1.1, 0, .017)])
        rows(f'GCx{m}{f}', lobes([(a * k, b, r_) for a, b, r_ in ((-.02, .04, .225), (.10, -.05, .155), (-.12, -.06, .145))]), M, at(m * .99, f * .165, 1.755), [(1, .01), (.95, .075), (.8, .085)], 'SilverM', wS, n=80, bend=.25, line=None)
        cl('GCt', .99, 1.74, .19, [([(-.02, .04, .205), (.10, -.05, .13), (-.12, -.06, .12)], 0)], [(.015, .025, .185, .1, 1, 2.0, 0, .026)])
        cl('GCv', .78, 1.96, .19, [([(-.06, .0, .09), (.05, -.03, .09), (.0, .06, .09)], 0)], [(.0, .0, .075, .4, -1, 1.2, 0, .016)])
        rows(f'GCz{m}{f}', lobes([(a * k, b, r_) for a, b, r_ in ((-.10, .06, .150), (.06, .12, .160), (.16, .0, .150), (.02, -.10, .160))]), M, at(m * .40, f * .235, 1.87), [(1, .01), (.95, .075), (.8, .085)], 'SilverM', wS, n=80, bend=.25, line=None)
        cl('GCi', .40, 1.86, .27, [([(-.10, .06, .13), (.06, .12, .14), (.16, .0, .13), (.02, -.10, .14)], 0)], [(.05, .03, .13, .3, 1, 1.5, 0, .024)]); cl('GCu', .34, 1.52, .24, [([(-.08, .02, .10), (.05, .08, .11), (.12, -.03, .09)], 0)], [(.03, .02, .09, .3, -1, 1.4, 0, .019)])
        rows(f'GCe{m}{f}', lobes([(-.10 * k, .0, .11), (.05 * k, .06, .11), (.0, -.08, .10)]), M, at(m * .52, f * .19, 1.64), [(1, .02), (.9, .05)], 'EnamelL', wS, n=60, line='navy', lw=.008)
        C.tube(f'GLeg{m}{f}', [at(m * x, f * y, s) for x, y, s in ((.06, .32, 2.20), (.22, .31, 2.04), (.40, .28, 2.00), (.58, .24, 2.10), (.70, .18, 2.12))], [.03, .06, .06, .055, .008], .05, 'Silver', wS, 7, side=Z, line='dark', lw=.008)
for f in (1, -1): rows(f'GuardV{f}', np.array([(-.62, .16), (-.40, .10), (-.20, .16), (.20, .16), (.40, .10), (.62, .16), (.60, .0), (.38, -.08), (.22, -.24), (.10, -.36), (0, -.52), (-.10, -.36), (-.22, -.24), (-.38, -.08), (-.60, .0)]), face(f), at(0, f * .20, 2.14), [(1, .0), (.95, .05), (.86, .065)], 'Silver', wS, n=120, bend=.12)
for f in (1, -1): lozenge(f'Heart{f}', at(0, f * .315, 1.80), face(f), .24, .50, wS, (.125, .21), 80)
# ---- the dragon that winds round the foot of the grip (its head is the crown's, smaller)
def coil(nm, L, r, **k): c = even(spline(np.array([at(x, y, s) for x, y, s in L]), 90), 64); q = KN(64); C.tube(nm, c, np.interp(q, KN(len(r)), r), np.interp(q, KN(len(r)), r), 'ScaleS', wS, 11, side=Y, uv=np.c_[np.tile(np.linspace(0, 5, 12), 64), np.repeat(q * 26, 12)], line='dark', lw=.010); return c; [C.tube(f'{nm}R{i}', c[i] + (np.c_[np.cos(b_), np.sin(b_)] * np.interp(q[i], KN(len(r)), r) * 1.03) @ np.stack([Y, np.cross(nrm(c[i + 1] - c[i - 1]), Y)]), .007, .006, 'SilverM', wS, 4, caps=False) for i in range(4, 60, 3) for b_ in [np.linspace(-1.5, 1.5, 9)]]; return c
dc2 = coil('SwDragon', [(-.12, .30, 1.62), (-.32, .30, 1.50), (-.42, .28, 1.32), (-.33, .32, 1.14), (-.12, .33, 1.02), (.08, .34, .93), (.22, .34, .92)], [.05, .11, .135, .135, .125, .115, .095]); coil('SwTail', [(.20, .34, 1.00), (.36, .30, 1.10), (.38, .27, 1.28), (.26, .27, 1.44), (.34, .20, 1.60)], [.08, .09, .085, .07, .02]); keep = HEAD; HEAD = wS; ho = at(.14, .37, .92); hx_ = nrm(X * 1 + Z * .10); hu = nrm(-Z); hs = np.cross(hx_, hu); HS = .98
src = open(HERE + '/crown.py').read(); i_ = src.index("ht('DHead'"); exec(src[i_:src.index('# ---- the hanging', i_)].replace("'D", "'SwD")); HEAD = keep
for j, (a_, b_, l_) in enumerate(((-.10, .02, .30), (-.13, -.05, .34), (-.14, -.12, .30), (-.08, .09, .26), (-.12, -.18, .24), (-.18, .0, .26))):      # its mane
    for y_ in (.05, -.03): C.tube(f'SwMane{j}{y_}', [at(.14 + a_, .37 + y_, .92 + b_), at(.14 + a_ - l_ * .55, .39 + y_, .90 + b_ - .02), at(.14 + a_ - l_, .37 + y_, .86 + b_ - .09)], [.050, .040, .002], [.030, .024, .002], 'Silver', wS, 5, side=Z, line='dark', lw=.006)
for j, (x, s) in enumerate(((-.40, 1.14), (-.26, 1.0), (-.08, .90), (.06, .83))): C.tube(f'SwFin{j}', [at(x, .33, s), at(x - .06, .33, s - .10), at(x - .13, .33, s - .15)], [.045, .03, .003], [.02, .015, .003], 'Silver', wS, 5, side=X, line='dark', lw=.006)
# ---- tassels: twin cords, a bead, the knot, a clear stone, a cap and the silk
def braid(nm, L, r_, w):      # a cord with its twist
    c = spline(np.array(L), 26); C.tube(nm, c, r_, r_, 'CordS', w, 7, line='blue', lw=.006); C.parts[-1]['uv'] = C.parts[-1]['uv'] * V(1, float(np.sum(np.linalg.norm(np.diff(c, axis=0), axis=1))) / (r_ * 5), 0)[:2]
def tassel(nm, p0, w, l=1., k=1., top=()):
    q = lambda x, y, z: p0 + V(x * k, y * k, -z * l); fx, fy = .8, .6; g = lambda a, z, r: q(a * fx, a * fy, z); a = np.linspace(0, 2 * np.pi, 15)
    for m in (1, -1): braid(f'{nm}C{m}', [q_ + V(m * .035, m * .03, 0) for q_ in top] + [g(m * .045, .35, 0), g(m * .05, .8, 0), g(m * .03, 1.18, 0)], .036 * k, w)
    if len(top): C.ball(nm + 'S', g(0, .22, 0), .095 * k, 'Silver', w, 12, 9, line='dark', lw=.008)
    for j, (x, z, r) in enumerate(((0, 1.24, .10), (-.13, 1.38, .105), (.13, 1.38, .105), (-.08, 1.56, .10), (.08, 1.56, .10), (0, 1.42, .055))): C.tube(f'{nm}K{j}', [g(x + r * math.cos(b) * .85, z + r * math.sin(b), 0) for b in a], .024 * k, .024 * k, 'CordS', w, 6, caps=False, side=V(-.6, .8, 0), line='blue', lw=.006); C.parts[-1]['uv'] = C.parts[-1]['uv'] * np.array([1, 4])
    C.ball(nm + 'B', g(0, 1.80, 0), .125 * k, 'Jade', w, 14, 10, line='blue', lw=.009)
    pr = [(1.91, .02), (1.92, .06), (1.97, .095), (2.02, .055), (2.06, .05), (2.10, .11), (2.18, .12), (2.26, .10), (2.34, .11), (2.35, .02)]; n = 12; b = np.linspace(0, 2 * np.pi, n + 1); ring = lambda z, r: q(0, 0, z) + np.c_[np.cos(b), np.sin(b), 0 * b] * r * k; C.add(nm + 'P', np.concatenate([ring(z, r) for z, r in pr]), grid(n + 1, len(pr)), 'Silver', w, None, 'dark', .008, centre=q(0, 0, 2.1))
    TL = 4.75; n = 40; b = np.linspace(0, 2 * np.pi, n + 1); pr = [(2.26, .07), (2.45, .10), (3.0, .15), (3.8, .20), (TL, .245), (TL - .05, .05)]; T_ = np.concatenate([ring(z, r * (1 + .05 * np.cos(b * 9))[:, None]) - np.c_[0 * b, 0 * b, (.05 * np.sin(b * 7) + .03 * np.sin(b * 17)) * (z > TL - .03)] for z, r in pr]); C.add(nm + 'T', T_, grid(n + 1, len(pr)), 'TassS', w, np.c_[np.tile(b / 2 / np.pi, len(pr)), np.repeat([1, .92, .68, .35, .02, .02], n + 1)], 'blue', .012, centre=q(0, 0, 3.4))
pt = at(.82, 0, -1.04); R.chain('stas', [pt + V(0, 0, -q) for q in (.0, 1.3, 2.7, 4.6)], wS, kind='charm'); tassel('STas', pt, W.chain('stas', (.05, .5), W.one(wS)), .88, 1, [at(.30, 0, -1.44), at(.46, 0, -1.49), at(.68, 0, -1.32)])
# ---------------------------------------------------------------- the sheath
at, X, Y, Z = framed(S0_, BS); sc = 'scabbard'; LS = PB.SHL; RX, KY = .50, .56; rs = lambda s: np.interp(s, [0, 1.75, 2.0], [.425, .43, RX]); E_ = 2.4; oval = lambda a: max(0., 1 - abs(a) ** E_) ** (1 / E_)
ss = np.r_[0, .02, np.linspace(.4, LS - 1.3, 22), LS - .75]; n = 25; x_ = np.sin(np.linspace(-1, 1, n) * np.pi / 2)
for f in (1, -1): Pf = np.array([at(a * rs(s), f * oval(a) * KY * rs(s), s) for s in ss for a in x_]); C.add(f'Sheath{f}', Pf, grid(n, len(ss)), 'Lacquer', sc, np.c_[(f * np.tile(x_, len(ss)) * .56 + .60) / 1.20, 1 - np.repeat(ss, n) / (LS + .1)], 'navy', .014, centre=at(0, 0, 7))
bs = lambda nm, L, mat='Silver', **k: C.tube(nm, [at(0, 0, s) for s, _ in L], [r for _, r in L], [r * KY + .02 for _, r in L], mat, sc, 32, side=X, p=2.4, caps=False, **{**L12, **k})
def apron(nm, f, top, bot, rad=lambda s: float(rs(s)), lift=.045, mat='Chased', w=.98, n=61):
    """A silver plate that lies on one face, cut along two outlines given over -1..1 of the width."""
    a = np.linspace(-w, w, n); t, b = (np.interp(np.abs(a), *zip(*L)) for L in (top, bot)); b = np.maximum(b, t + .004); P, U = [], []
    for v, h in ((0, -.02), (.0, .7), (.07, 1), (.35, .95), (.65, .95), (.93, 1), (1, .7), (1, -.02)):
        for x, s0, s1 in zip(a, t, b): s_ = s0 + (s1 - s0) * v; r_ = rad(s_); o_ = r_ + lift * h; lh = lift * h * min(1, max(.05, (LS - s_) / .5)); o_ = r_ + lh; P.append(at(x * o_, f * oval(x) * (r_ * KY + lh), s_)); U.append((x * .62 * f + .5, s_ * .9))
    return C.add(nm, np.array(P), grid(n, 8), mat, sc, np.array(U), 'dark', .011, centre=at(0, 0, float(np.mean((t + b) / 2))))
bs('MouthL', [(-.02, .38), (-.05, .42), (-.02, .485), (.05, .485), (.09, .46)]); C.tube('MouthIn', [at(0, 0, -.012), at(0, 0, -.010)], [.42, .01], [.23, .01], 'SilverK', sc, 24, side=X, p=2.4)
bs('Ring', [(.80, .46), (.81, .56), (.88, .60), (1.12, .60), (1.19, .56), (1.20, .46)], uv=None); q = C.parts[-1]; q['mat'] = 'Chased'; Q_ = (q['P'] - S0_) @ BS; q['uv'] = np.c_[np.arctan2(Q_[:, 0], Q_[:, 1] / KY) * .7, Q_[:, 2] * 1.3]
for m in (1, -1): C.tube(f'ThroatE{m}', [at(m * float(rs(s)) + m * .01, 0, s) for s in (.05, .5, .9, 1.4, 1.75, 1.95)], .040, .09, 'Silver', sc, 8, side=X, **L12)
for f in (1, -1):
    apron(f'MouthP{f}', f, [(0, -.16), (.25, -.06), (1, 0)], [(0, .03), (.25, .10), (1, .12)], mat='SilverS'); apron(f'RingU{f}', f, [(0, .44), (.14, .52), (.20, .60), (.42, .62), (.52, .74), (.80, .76), (1, .84)], [(0, .95), (1, .95)]); apron(f'RingD{f}', f, [(0, 1.05), (1, 1.05)], [(0, 1.52), (.12, 1.42), (.22, 1.26), (.5, 1.22), (1, 1.18)], lift=.06)
    apron(f'Bib{f}', f, [(0, 1.86), (.16, 1.78), (.30, 1.82), (.45, 1.66), (.60, 1.74), (.80, 1.62), (1, 1.70)], [(0, 2.52), (.10, 2.36), (.20, 2.26), (.26, 2.12), (.46, 2.16), (.62, 1.98), (.78, 2.02), (1, 1.94)]); M = face(f); lozenge(f'RingL{f}', at(0, f * .345, .98), M, .30, .44, sc, (.135, .19), 72); gem(f'BibG{f}', at(0, f * .335, 2.04), M, .09, .12, .04, sc, 'Gem', .020)
    for s_, r_ in ((.28, .045), (2.62, .022), (1.60, .022)): rows(f'Dot{f}{s_}', np.array([(r_ * 1.4, 0), (0, r_ * 1.6), (-r_ * 1.4, 0), (0, -r_ * 1.6)]), M, at(0, f * .292, s_), [(1, .01), (.6, .02)], 'SilverS', sc, n=20, lw=.005)
    # the chape: rough silver clouds in three steps, down to a point
    cr = lambda s: float(np.interp(s, [LS - 2, LS - .90, LS - .74, LS], [RX, RX + .02, RX + .12, .004])); u_ = np.linspace(0, 1, 34)
    apron(f'Chape{f}', f, [(0, LS - .62), (.14, LS - .74), (.30, LS - .80), (.55, LS - 1.02), (.85, LS - 1.40), (1, LS - 1.70)], [(0, LS - .02), (1, LS - .02)], rad=cr, lift=.040, mat='Chased', w=.995)
    for m in (1, -1):
        for i, (a0, s0, ln, wd) in enumerate(((.93, .75, 1.10, .17), (.70, .70, .88, .19), (.47, .62, .62, .18), (.26, .56, .40, .15))):
            v = np.linspace(0, 1, 15); P, U = [], []
            for v_ in v:
                hw_ = wd * math.sin(math.pi * min(1, .22 + .78 * v_)) ** .8 * (1 if v_ < 1 else 0) + .002
                for u_ in (-1, -.8, -.12, 0, .12, .8, 1):
                    s_ = LS - s0 - ln * v_ + .10 * abs(u_) * (1 - v_); c_ = float(np.clip(a0 + .10 * v_ ** 2 * (a0 < .9) + hw_ * u_ / .6, -1, 1)) * m * f; R0 = cr(s_); h_ = (.055 + .012 * i) * (.3 if abs(u_) == 1 else 1) + (.022 if u_ == 0 else 0); P.append(at(c_ * (R0 + h_), f * (oval(c_) * R0 * KY + h_), s_))
            C.add(f'ChLeaf{i}{m}{f}', np.array(P), grid(7, 15), 'Silver', sc, None, 'dark', .008, centre=at(0, 0, LS - 1.1))
    lozenge(f'ChL{f}', at(0, f * .40, LS - .72), M, .22, .36, sc, (.05, .08), 60)
    for m in (1, -1): cloud(f'ChC{m}{f}', [([(-.06, .0, .10), (.06, .05, .10), (.02, -.08, .10)], 0)], [(0, 0, .09, 2.4 if m > 0 else .7, -m, 1.4, 0, .017)], M, at(m * f * .25, f * .34, LS - .74), sc)
# the spike on one side of the ring, the knob with the tassel on the other
C.tube('Spike', [at(x, 0, .98) for x in (-.55, -.66, -.73, -.82, -1.04)], [.10, .06, .10, .115, .003], [.10, .06, .10, .115, .003], 'Silver', sc, 10, side=Z, **L12); C.tube('Knob', [at(x, 0, .98) for x in (.55, .72, .78, .90, 1.02, 1.12)], [.09, .06, .10, .15, .10, .003], [.09, .06, .10, .15, .10, .003], 'Silver', sc, 10, side=Z, **L12)
pt = at(.83, 0, 1.02) + V(0, 0, -.10); R.chain('ctas', [pt + V(0, 0, -q) for q in (.0, 1.7, 3.6, 6.4)], sc, kind='charm'); tassel('CTas', pt, W.chain('ctas', (.05, .5), W.one(sc)), 1.38, 1.26, [at(.83, 0, 1.0)])
# the straps to her sash
for i, (s, z, x, y) in enumerate(((.40, -8.3, 1.75, -1.0), (1.50, -8.8, 1.95, -.4))): e = at(0, -.26, s); C.tube(f'Strap{i}', spline(np.array([(x, y, z), (V(x, y, z) + e) / 2 + V(.05, 0, -.10), e]), 12), .17, .05, 'Navy', 'hips', 8, side=V(0, 0, 1), line='navy', lw=.010)
for q in C.parts[N_SW:]:
    if q['mat'] == 'Silver': q['mat'] = 'SilverM' if re.match(r'(GC|ChC).*S\d$', q['name']) else 'SilverS'
if SHOW: C.parts = [q for q in C.parts[N_SW:] if not q['name'].startswith('Strap')]
