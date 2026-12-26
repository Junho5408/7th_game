# body, clothes and boots (run inside build.py). Points called c1, c2 ... are read off enlarged cuttings of the body sheet
_bx = lambda px: (px - 458) / 49.5; _bz = lambda py: -1.36 - (py - 306) / 49.5; _by = lambda px: (px - 1177) / 49.5
c1 = lambda L: [(_bx(290 + X / 2.917), _bz(280 + Y / 2.917)) for X, Y in L]      # chest
c2 = lambda L: [(_bx(280 + X / 2.625), _bz(590 + Y / 2.625)) for X, Y in L]      # hips
NV, NVD, NVL = (48, 55, 78), (28, 32, 49), (66, 77, 110); GD = (178, 130, 64); LE, LED, LEL = (88, 65, 49), (50, 36, 29), (130, 98, 74); GLV, GLD = (74, 55, 42), (46, 34, 27)
def tex(n, w, h, box, bg, ops, **k): b, t = cached('sheet', w, h, box, bg, ops, key=n); C.mat(n, tex=t, **k); return b
def orient(P, T, c): fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); return T if np.sum(fn * (P[T].mean(1) - c[T[:, 0]])) >= 0 else T[:, ::-1]
def loft(name, G, mat, w, uv=None, S='L', line='dark', lw=.016, ctr=None, closed=False, keep=None, box=None, **k):
    """A surface through rings of points; S='R' mirrors it. uv: (m, n, 2), or taken along the rings."""
    G = np.asarray(G, float); m, n = G.shape[:2]; P = G.reshape(-1, 3) * V(SG[S], 1, 1); T = tris(grid(n, m, closed, keep=keep)); c = np.repeat(G.mean(1), n, 0) if ctr is None else np.tile(V(*ctr), (m * n, 1)); T = orient(P, T, c * V(SG[S], 1, 1))
    if uv is None: a, b = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); uv = np.stack([a, b], -1)
    uv = np.asarray(uv, float).reshape(-1, 2); uv = uv if box is None else uvbox(box, uv[:, 0], uv[:, 1]); return C.add(name, P, T, mat, w, uv, line, lw * 1.5, fix=False, **k)
def rings(c, rx, ry, n=28, p=2., side=V(1, 0, 0), fold=None):
    """Closed sections along the line c; the angle runs from outside (0) over the front (90) round to the back."""
    c = np.asarray(c, float); m = len(c); T = nrm(np.gradient(c, axis=0)); q = np.linspace(0, 1, m); rx, ry = (np.interp(q, np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)) if len(np.atleast_1d(r)) != m else np.asarray(r) for r in (rx, ry)); S_ = nrm(side - T * (T @ side)[:, None]); B = nrm(np.cross(T, S_)); t = np.linspace(0, 2 * np.pi, n + 1); e = 2 / p; a, b = np.cos(t), np.sin(t); a = np.sign(a) * np.abs(a) ** e; b = np.sign(b) * np.abs(b) ** e
    f = 1 if fold is None else 1 + fold(t[None], q[:, None]); return c[:, None] + S_[:, None] * (rx[:, None] * a * f)[..., None] + B[:, None] * (ry[:, None] * b * f)[..., None]
def prof(u, L): L = np.array(L, float); return [np.interp(u, L[:, 0], L[:, i]) for i in range(1, L.shape[1])]
# ================================================================ skeleton
S0, EL, WR = V(2.25, .45, -3.25), V(4.12, .88, -6.35), V(6.15, .90, -9.75); FD = 1.17 * nrm(V(1.50, -.05, -2.55)); HIPJ, KNEE, ANK, BALL = V(1.6, -.3, -10.4), V(2.25, .25, -17.9), V(2.80, .75, -25.4), V(2.88, -1.25, -27.0)
for S, s in SG.items():
    m = V(s, 1, 1); R.bone('clavicle_' + S, V(.4, .4, -2.5) * m, S0 * m, 'chest'); R.bone('upperarm_' + S, S0 * m, EL * m, 'clavicle_' + S); R.bone('forearm_' + S, EL * m, WR * m, 'upperarm_' + S); R.bone('hand_' + S, WR * m, (WR + FD * 1.2) * m, 'forearm_' + S)
    R.bone('thigh_' + S, HIPJ * m, KNEE * m, 'hips'); R.bone('shin_' + S, KNEE * m, ANK * m, 'thigh_' + S); R.bone('foot_' + S, ANK * m, BALL * m, 'shin_' + S); R.bone('toe_' + S, BALL * m, V(2.9, -2.6, -27.2) * m, 'foot_' + S)
Ha = V(-.62, -.80, 0); Ha = 1.10 * nrm(Ha - nrm(FD) * (Ha @ nrm(FD))); Hn = 1.10 * nrm(np.cross(FD, Ha)); Hn *= np.sign(Hn[0]); FING = []
for i, (o, ln) in enumerate(((.37, 1.22), (.12, 1.40), (-.125, 1.32), (-.37, 1.06))): p = WR + FD * (1.14 - .05 * abs(i - 1.2)) + Ha * o; FING.append((f'finger{i + 1}', [p, p + (FD + Ha * o * .52) * ln * .42 + Hn * .04, p + (FD + Ha * o * .58) * ln * .75 - Hn * .02, p + (FD + Ha * o * .58) * ln - Hn * (.13 + .10 * i)], [.150, .142, .128, .094]))
tb = WR + FD * .30 + Ha * .24; FING.append(('thumb', [tb, tb + FD * .42 + Ha * .38 - Hn * .06, tb + FD * .84 + Ha * .62 - Hn * .12, tb + FD * 1.18 + Ha * .74 - Hn * .14], [.182, .174, .150, .10]))
for S, s in SG.items():
    m = V(s, 1, 1)
    for n, P, r in FING: P = [q * m for q in P]; R.bone(f'{n}a_{S}', P[0], P[1], 'hand_' + S); R.bone(f'{n}b_{S}', P[1], P[2], f'{n}a_{S}'); R.bone(f'{n}c_{S}', P[2], P[3], f'{n}b_{S}')
trunk = W.ladder(V(0, 0, 1), ['hips', ((-8.3, -6.8), 'spine'), ((-6.4, -5.2), 'chest')])
def armw(S, soft=.8):
    m = V(SG[S], 1, 1); d1, d2 = nrm(EL - S0), nrm(WR - EL)
    def f(P):
        Q = np.asarray(P) * m; a = (Q - S0) @ d1; b = (Q - EL) @ nrm(d1 + d2); h = (Q - WR) @ d2; k1, k2, k3, k0 = sm(-.2, 1.2, a), sm(-soft, soft, b), sm(-.25, .35, h), sm(-1.0, .2, a); o = np.ones(len(Q)); w = {'chest': o * (1 - k0), 'clavicle_' + S: k0 * (1 - k1), 'upperarm_' + S: k0 * k1}; w = mixw(w, {'forearm_' + S: o}, k2); return mixw(w, {'hand_' + S: o}, k3)
    return f
def legw(S):
    m = V(SG[S], 1, 1)
    def f(P): z = np.asarray(P)[:, 2]; o = np.ones(len(z)); w = mixw({'hips': o}, {'thigh_' + S: o}, sm(-9.6, -11.6, z)); w = mixw(w, {'shin_' + S: o}, sm(-17.0, -18.8, z)); return mixw(w, {'foot_' + S: o}, sm(-24.8, -26.0, z))
    return f
def shoulderw(P):
    """The jacket near the shoulder gives way to the arm a little."""
    P = np.asarray(P); w = trunk(P)
    for S in SG: k = sm(1.35, 2.15, P[:, 0] * SG[S]) * sm(-4.6, -3.0, P[:, 2]) * .8; w = mixw(w, {'clavicle_' + S: np.ones(len(P))}, k)
    return w
# ================================================================ torso
TT = table([(-1.62, .74, -.42, 1.02), (-1.85, 1.02, -.56, 1.16), (-2.05, 1.52, -.76, 1.34), (-2.25, 2.18, -.98, 1.52), (-2.45, 2.34, -1.18, 1.66), (-2.8, 2.34, -1.36, 1.76), (-3.3, 2.26, -1.66, 1.84), (-3.8, 2.20, -1.97, 1.86), (-4.3, 2.18, -2.32, 1.83), (-4.8, 2.18, -2.44, 1.78), (-5.4, 2.13, -2.42, 1.72), (-6.0, 2.06, -2.34, 1.64), (-6.6, 2.04, -2.30, 1.56), (-7.3, 2.04, -2.28, 1.50)])
def torso(t, z, off=0., tab=TT, cy=.15, p=2.35):
    """t: degrees from the front towards her left."""
    t, z = np.broadcast_arrays(np.radians(np.asarray(t, float)), np.asarray(z, float)); w, yf, yb = np.moveaxis(tab(z.ravel()).reshape(z.shape + (3,)), -1, 0); s, c = np.sin(t), np.cos(t); e = 2 / p; L = np.where(c > 0, cy - yf, yb - cy) + off; return np.stack([(w + off) * np.sign(s) * np.abs(s) ** e, cy - L * np.sign(c) * np.abs(c) ** e, z], -1)
def tof(x, z, tab=TT, p=2.35): w = tab(np.atleast_1d(np.asarray(z, float)))[:, 0]; return np.degrees(np.arcsin(np.clip(np.sign(x) * (np.abs(x) / w) ** (p / 2), -1, 1)))
def on(L, off=.0, n=None, **k):      # front-view points laid on the torso
    L = np.array(L, float); L = L if n is None else spline(L, n); return torso(tof(L[:, 0], L[:, 1], **{q: v for q, v in k.items() if q == 'tab'}), L[:, 1], off, **k)
pj = lambda L: [(float(tof(x, z)[0]), z) for x, z in c1(L)]
mirr = lambda L: [(-a, b) for a, b in L]
# the blouse
SH, SHD, SHI = (240, 232, 220), (205, 194, 184), (140, 124, 116); PX = lambda L: [(x, z) for x, z in c1(L)]
ops = [('poly', PX([(330, 612), (660, 612), (660, 690), (600, 712), (540, 705), (490, 692), (440, 704), (385, 716), (330, 700)]), SHD, .02, .55), ('poly', PX([(330, 640), (660, 640), (660, 690), (600, 712), (540, 705), (490, 692), (440, 704), (385, 716), (330, 700)]), SHD, .03, .7), ('poly', PX([(330, 240), (660, 240), (640, 340), (610, 420), (565, 492), (520, 420), (488, 400), (458, 430), (425, 494), (365, 420), (340, 320)]), SHD, .03, .9)]
for x in (466, 508): ops.append(('pen', PX([(x, 330), (x + 1, 600), (x + 3, 935)]), [.012, .014, .012], SHI, .9))
ops += [('pen', PX(L), [.004, w_, .004], c_, .9) for L, w_, c_ in (([(390, 722), (440, 706), (490, 694), (540, 706), (592, 716)], .018, SHI), ([(470, 545), (490, 551), (506, 546)], .014, SHI), ([(470, 655), (490, 662), (506, 655)], .016, SHI), ([(474, 765), (492, 772), (508, 766)], .012, SHI), ([(520, 530), (545, 540), (565, 538)], .010, SHI), ([(412, 850), (440, 870), (470, 885)], .016, SHI), ([(570, 838), (545, 862), (515, 884)], .016, SHI), ([(400, 925), (440, 912), (470, 900)], .016, SHI), ([(575, 920), (545, 908), (515, 898)], .014, SHI), ([(395, 520), (420, 560), (440, 575)], .010, SHI), ([(582, 660), (560, 672), (530, 676)], .012, SHI))]
for y in (415, 520, 640, 770, 888): ops.append(('disc', *PX([(488, y)])[0], .045, .05, SHI, 0, 1.)); ops.append(('disc', *PX([(487, y - 1)])[0], .032, .036, (250, 244, 234), 0, 1.))
bS = tex('Shirt', 640, 1024, (-1.6, 1.6, -7.8, -1.6), SH, ops, shade=(214, 200, 196), thr=-.02, cast=.35)
WT = table([(-1.62, .70, -.38, .98), (-2.05, 1.30, -.66, 1.22), (-2.45, 2.0, -1.06, 1.54), (-3.3, 2.1, -1.54, 1.72), (-4.3, 2.04, -2.20, 1.71), (-4.8, 2.04, -2.32, 1.66), (-5.4, 1.99, -2.30, 1.60), (-6.0, 1.92, -2.22, 1.52), (-6.6, 1.88, -2.16, 1.42), (-7.1, 1.72, -2.08, 1.34), (-7.3, 1.70, -2.02, 1.27), (-7.7, 1.45, -1.85, 1.0)])
t_, z_ = np.meshgrid(np.linspace(-180, 180, 65), np.linspace(-1.7, -7.7, 34)); G = torso(t_, z_, 0, WT); loft('Blouse', G, 'Shirt', trunk, np.stack([G[..., 0], np.where(np.abs(t_) > 90, -7.75, G[..., 2])], -1), box=bS, line=None)
# the stand-up collar, folded over
C.mat('CollarI', (188, 170, 158), (170, 152, 142), cast=0); C.mat('Collar', SH, (200, 186, 178), thr=.02, cast=.4); a = np.radians(np.linspace(3, 357, 61)); sc = lambda r, yf, yb, z, z2: np.stack([r * np.sin(a) * (1 - .16 * np.maximum(0, np.cos(a - .6 * np.sign(np.sin(a))))), .28 - np.where(np.cos(a) > 0, .28 - yf, yb - .28) * np.cos(a), z + (z2 - z) * (1 - np.cos(a)) / 2 ], -1)
colw = W.ladder(V(0, 0, 1), ['chest', ((-1.9, -1.3), 'neck')]); loft('CollarIn', [sc(.98, -.52, 1.1, -2.1, -1.92), sc(.80, -.42, .98, -1.75, -1.60), sc(.70, -.36, .92, -1.46, -1.22)], 'Collar', colw, lw=.012)
loft('CollarOut', [sc(.70, -.36, .92, -1.45, -1.21), sc(.75, -.41, .97, -1.44, -1.21), sc(.86, -.50, 1.05, -1.75, -1.50), sc(.99, -.62, 1.14, -2.08, -1.78), sc(.95, -.58, 1.10, -2.09, -1.79)], 'Collar', colw, lw=.014)
for s in (-1, 1):      # the two points of the folded collar, a shade between them
    L = np.array([[(.03, -.60, -1.60), (.30, -.56, -1.50), (.58, -.42, -1.40)], [(.10, -.76, -1.86), (.36, -.70, -1.80), (.66, -.54, -1.74)], [(.20, -.94, -2.20), (.42, -.86, -2.14), (.76, -.62, -2.02)]]); q = np.concatenate([L, L[:, ::-1] + V(0, .05, 0), L[:, :1]], 1); loft(f'CollarTip{s}', q * V(s, 1, 1), 'Collar', colw, lw=.012)
C.add('CollarGap', np.array([(-.04, -.56, -1.62), (.04, -.56, -1.62), (.22, -.86, -2.25), (-.22, -.86, -2.25)]), np.array([(0, 2, 1), (0, 3, 2)]), 'CollarI', colw, None, None, 0, nor=np.tile(V(0, -1, 0), (4, 1)), fix=False)
# ---------------------------------------------------------------- the jacket
xe = lambda z: mono(np.asarray(z, float).ravel(), [-7.3, -6.5, -5.6, -5.0, -4.0, -3.0, -2.3, -1.8], [.76, .73, .73, .75, .82, .90, .96, .92]).reshape(np.shape(z)); hem = lambda t: -6.98 + .14 * np.exp(-((np.abs(t) - 88) / 26) ** 2) - .20 * sm(60, 22, np.abs(t)) - .30 * sm(140, 180, np.abs(t))
nu, nv = 97, 44; q = np.linspace(-1, 1, nu); G = np.zeros((nv, nu, 3)); TZ = np.zeros((nv, nu, 2))
for j, k in enumerate(np.linspace(0, 1, nv)):
    z0 = -1.80 - 5.2 * k; te = float(tof(float(xe(np.array(z0))), z0)[0]); t = np.where(q >= 0, te + (180 - te) * (1 - q), -te - (180 - te) * (1 + q)); t = np.sign(q + 1e-9) * (180 - (180 - te) * np.abs(q)); z = -1.80 + (hem(t) + 1.80) * k; G[j] = torso(t, z, .05); TZ[j] = np.stack([t, z], -1)
dk = lambda L, w, a=.95: ('pen', L, w, NVD, a); ops = []
for m in (lambda L: L, mirr):
    ops += [('poly', m(pj([(860, 560), (800, 580), (760, 640), (690, 660), (612, 640), (600, 720), (640, 690), (700, 712), (735, 760), (752, 860), (800, 870)])), NVD, .02, .75), ('poly', m([(62, -3.9), (74, -4.4), (96, -4.6), (118, -4.4), (112, -5.2), (92, -5.8), (78, -5.4), (66, -4.8)]), NVD, .08, .4)]
    ops += [dk(m(pj(L)), [.002, w_, .002], .9) for L, w_ in (([(800, 535), (745, 560), (690, 585)], .05), ([(805, 610), (740, 645), (670, 650)], .06), ([(790, 700), (740, 740), (700, 735)], .05), ([(790, 800), (730, 790), (690, 830)], .04), ([(760, 590), (752, 700), (745, 860)], .018), ([(690, 690), (672, 760), (668, 880)], .02))]
    ops += [('pen', m(L), [.012, .016, .012], NVD, .9) for L in ([(150, -3.9), (146, -5.2), (150, -7.2)], [(112, -4.2), (116, -5.6), (112, -7.0)])]; ops += [('poly', m([(100, -5.2), (128, -5.0), (150, -5.9), (168, -7.3), (150, -7.0), (130, -6.2), (108, -5.8)]), NVD, .08, .4)]
ops += [('poly', [(-181, -6.0), (-90, -5.7), (0, -6.0), (90, -5.7), (181, -6.0), (181, -7.6), (-181, -7.6)], NVD, .10, .35)]
ops += [('pen', [(s * 179.6, -1.9), (s * 179.6, -4.4), (s * 179.6, -7.4)], .012, NVD, .9) for s in (-1, 1)]
ops += [('pen', pj(L), .02, (22, 25, 40), 1.) for L in ([(702, 440), (704, 505), (716, 514), (800, 515), (810, 508), (806, 445)],)]
bJ = tex('Jacket', 2048, 1024, (-180, 180, -7.5, -1.7), NV, ops, shade=(158, 156, 176), thr=-.55, cast=.25)
loft('Jacket', G, 'Jacket', shoulderw, TZ, box=bJ, line='navy', lw=.02); loft('JacketIn', torso(TZ[..., 0], TZ[..., 1], -.03)[14:], 'NavyIn', shoulderw, line=None)
C.mat('Pipe', GD, (124, 84, 40), thr=.0, cast=.2, spec=((250, 214, 130), .93)); C.mat('Navy', NV, NVD, thr=-.5, cast=.25)
def pipe(name, P, r=.032, w8=None, mat='Pipe', lw=.008, caps=True): return C.tube(name, P, r, r, mat, w8 or shoulderw, 6, caps=caps, line='brown', lw=lw)
lip = np.vstack([torso(np.full(12, TZ[-1, 0, 0]), np.linspace(-5.4, TZ[-1, 0, 1], 12), .06) * 0, ]) ; hp = torso(TZ[-1, :, 0], TZ[-1, :, 1] + .05, .075); pipe('HemPipe', hp, .036)
for s in (-1, 1):
    j0 = [j for j in range(nv) if TZ[j, 0, 1] < -4.95]; e = torso(np.array([TZ[j, 0 if s < 0 else -1, 0] for j in j0]), np.array([TZ[j, 0 if s < 0 else -1, 1] for j in j0]), .06); C.tube(f'EdgeRoll{s}', e, .03, .03, 'Navy', shoulderw, 6, line='navy', lw=.012)
# lapels and collar
CR = lambda k: spline(k, 24)
Lin_, Lout = c1([(603, 612), (616, 480), (624, 360), (630, 268)]), c1([(603, 612), (660, 512), (720, 412), (777, 318)])
notch = {}; A_, B_ = CR(Lin_), CR(Lout); sv = np.linspace(0, 1, 9)
Cin = [(630, 268), (636, 200), (628, 130)]; 
def layer(P, off): P = np.asarray(P); return torso(tof(P[..., 0].ravel(), P[..., 1].ravel()).reshape(P.shape[:-1]), P[..., 1], off)
for S, s in SG.items():
    Q = A_[:, None] * (1 - sv[:, None]) + B_[:, None] * sv[:, None]; lift = .10 + .05 * np.sin(np.pi * sv) + .03 * sv; G = layer(Q, lift * np.minimum(1, np.linspace(0, 6, 24))[:, None] + .02); loft('Lapel' + S, G, 'Navy', shoulderw, S=S, line='navy', lw=.016, ctr=(0, 0, -3.5)); tip = G[-1, ::-1]; notch[S] = [tip[5] * V(s, 1, 1)]; pipe('LapelPipe' + S, np.vstack([G[:, -1], tip[1:6]]) * V(s, 1, 1), .034)
    # the collar: from the notch over the shoulder to the back of the neck; its outer edge lies on the jacket, its fold stands up at the neck
    f = np.linspace(0, 1, 26); o1 = spline([torso(tof(x, z)[0], z, .16) for x, z in c1([(694, 276), (764, 258)])[1:]] + [V(1.56, -.78, -2.18), V(1.50, -.10, -1.99), V(1.47, .55, -2.03), V(1.22, 1.24, -2.18), V(.62, 1.70, -2.36), V(0, 1.82, -2.42)], 26); i1 = spline([layer(c1([(634, 262)]), .10)[0], V(1.00, -.98, -1.98), V(1.13, -.40, -1.84), V(1.18, .32, -1.82), V(.80, 1.20, -1.84), V(0, 1.47, -1.86)], 26)
    k = np.linspace(0, 1, 7)[None, :, None]; G = i1[:, None] * (1 - k) + o1[:, None] * k; G[..., 2] += .10 * np.sin(np.pi * k[..., 0]) * sm(.05, .3, f)[:, None]; notch[S].append(G[0, 2] * V(s, 1, 1)); loft('Collar_' + S, G, 'Navy', shoulderw, S=S, line='navy', lw=.016, ctr=(0, .3, -3.2)); pipe('CollarPipe' + S, np.vstack([G[0, 2:], G[1:, -1]]) * V(s, 1, 1), .034)
for S, s in SG.items(): a_, b_ = notch[S]; C.tube('NotchPipe' + S, [a_, (a_ + b_) / 2 + V(-s * .05, 0, 0), b_], .034, .034, 'Pipe', shoulderw, 6, line='brown', lw=.008)
YK = [(180, -3.73), (158, -3.73), (150, -3.56), (116, -3.53), (108, -3.57)]; YK = np.array([(a, z) for a, z in YK]); YK = np.vstack([YK[::-1], [(360 - a, z) for a, z in YK[1:]]]); g = np.linspace(0, len(YK) - 1, 60); pipe('YokePipe', torso(np.interp(g, np.arange(len(YK)), YK[:, 0]), np.interp(g, np.arange(len(YK)), YK[:, 1]), .065), .028); pipe('PocketPipe', on(c1([(706, 432), (806, 438)]), .07, 8), .026)
nrmof = lambda x, z: nrm(on([(x, z)], .5)[0] - on([(x, z)], 0.)[0])
for i, (X, Y) in enumerate(((224, 470), (300, 612), (322, 771), (678, 612), (657, 771))): x, z = c1([(X, Y)])[0]; gear(f'Btn{i}', on([(x, z)], .06)[0], nrmof(x, z), .215, shoulderw, .045)
x, z = c1([(763, 475)])[0]; C.ball('PocketBtn', on([(x, z)], .07)[0], .115, 'Gold', shoulderw, 12, 7, line='brown', lw=.01)
# ---------------------------------------------------------------- the neckerchief
SC, SCD = (52, 112, 120), (30, 74, 86); C.mat('Scarf_', SC, SCD, thr=.05, cast=.4)
K_ = np.array([(0, 1.26, -1.92, .22), (.74, 1.02, -1.92, .24), (.94, .36, -1.88, .28), (.82, -.38, -1.88, .33), (.72, -.90, -2.12, .42), (.46, -1.16, -2.38, .40), (.10, -1.24, -2.52, .15)]); K_ = np.vstack([K_[::-1], K_[1:] * V(-1, 1, 1).tolist().__add__([1])]); q = even(spline(K_[:, :3], 61), 61); wd = np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, len(K_)), K_[:, 3]); T_ = nrm(np.gradient(q, axis=0)); O_ = nrm((q - V(0, .3, 0)) * V(1, 1, 0) + V(0, 0, .45)); O_ = nrm(O_ - T_ * np.sum(O_ * T_, 1, keepdims=True)); U_ = np.cross(T_, O_); a = np.linspace(0, 2 * np.pi, 33); G = q[:, None] + U_[:, None] * (wd[:, None] * np.cos(a))[..., None] + O_[:, None] * ((.13 + .045 * np.cos(np.cos(a) * 9 + 1)) * np.sin(a))[..., None]; loft('ScarfRing', G, 'Scarf_', 'chest', lw=.016)
for s in (-1, 1):
    for i, h in enumerate((-.45, .05, .5)): kk = np.arange(38 + i * 2, 59); kk = kk if s > 0 else 60 - kk; C.tube(f'ScarfPl{s}{i}', q[kk] + U_[kk] * (wd[kk] * h)[:, None] + O_[kk] * .165, [.004, .022, .03, .02], .012, 'ScarfD', 'chest', 6)
KN = V(0, -1.02, -2.52)
for i, L in enumerate(([(440, 262), (395, 320), (370, 366), (425, 482)], [(536, 262), (585, 316), (612, 362), (560, 480)])):
    e_ = spline(c1(L[:3]) + c1(L[3:]), 24) if 0 else np.array(c1([L[0], L[1], L[2]])); O = np.vstack([spline(np.array(c1(L[:3])), 14), np.linspace(c1([L[2]])[0], c1([L[3]])[0], 10)[1:]]); I_ = np.vstack([spline(np.array(c1([(488, 262), (488, 320), (488, 376)])), 14), np.linspace(c1([(488, 376)])[0], c1([L[3]])[0], 10)[1:]]); k = np.linspace(0, 1, 11)[None, :, None]; Q = O[:, None] * (1 - k) + I_[:, None] * k; b = .13 + .13 * np.sin(np.pi * k[..., 0]) * np.interp(np.linspace(0, 1, 23), [0, .5, 1], [1.2, 1, .25])[:, None] + .05 * np.sin(k[..., 0] * 9 + i * 2); F_ = layer(Q, b); F_[..., 1] = np.minimum(F_[..., 1], np.linspace(-1.12, -9, 23)[:, None] * 0 + F_[..., 1]); Bk_ = layer(Q, b * 0 + .06)
    loft(f'ScarfTail{i}', np.concatenate([F_, Bk_[:, ::-1], F_[:, :1]], 1), 'Scarf_', shoulderw, lw=.014)
    for j, (x0, x1) in enumerate(((.25, .40), (.52, .52), (.8, .66))): kk = np.linspace(0, 11, 12).astype(int); C.tube(f'ScarfFold{i}{j}', [layer(np.array([[O[q_] * (1 - (x0 + (x1 - x0) * q_ / 11)) + I_[q_] * (x0 + (x1 - x0) * q_ / 11)]]), .31 - .004 * q_)[0, 0] for q_ in kk], [.055, .035, .004], [.012, .012, .004], 'ScarfD', shoulderw, 6)
def cog(name, o, n, r, w8, teeth=12, th=.07, up=V(0, 0, 1), inner=.66, spokes=5, mat='GearG'):
    """A real gear wheel: toothed rim, spokes, hub."""
    o = np.asarray(o, float); n = nrm(n); a = nrm(np.cross(up, n)); b = np.cross(n, a); t = np.linspace(0, 2 * np.pi, teeth * 8 + 1); ph = (t * teeth / 2 / np.pi) % 1; R_ = r * np.interp(ph, [0, .22, .30, .70, .78, 1], [.86, .86, 1, 1, .86, .86]); at = lambda q, h: o + n * h + a * (q * np.cos(t))[:, None] + b * (q * np.sin(t))[:, None]; q_ = np.full(len(t), r * inner)
    G = np.array([at(R_, th), at(R_, -th), at(q_, -th), at(q_, th), at(R_, th)]); m, N = G.shape[:2]; P = G.reshape(-1, 3); T = tris(grid(N, m)); mid = np.tile(at(r * .78 + 0 * t, 0), (m, 1)); C.add(name, P, orient(P, T, mid), mat, w8, None, 'brown', .012, fix=False)
    for i in range(spokes): d = a * math.sin(2 * np.pi * i / spokes) + b * math.cos(2 * np.pi * i / spokes); C.tube(f'{name}Sp{i}', [o + d * r * .1, o + d * r * (inner + .05)], r * .07, th * .7, mat, w8, 8, side=np.cross(n, d), line='brown', lw=.008)
    lathe(name + 'Hub', o, n, [(-th * 1.3, r * .20), (th * 1.3, r * .20), (th * 1.9, r * .12), (th * 2, 0)], mat, 16, 'brown', .008, w8)
x, z = c1([(490, 228)])[0]; Kn = nrm(V(0, -1, .28)); Ko = V(0, -1.46, z); lathe('BroochBack', Ko, Kn, [(-.12, .30), (.04, .30), (.05, 0)], 'BrassDark', 24, 'brown', .01, 'chest'); cog('Brooch', Ko + Kn * .06, Kn, .345, 'chest', 14, .05, inner=.62); C.ball('BroochGem', Ko + Kn * .12, .10, 'Gold', 'chest', 12, 7)
# ---------------------------------------------------------------- sleeves
ARM = even(spline([(1.55, .42, -3.02), (2.26, .44, -3.03), (2.76, .52, -3.72), (3.18, .67, -4.72), (3.66, .80, -5.58), (4.16, .90, -6.42), (4.85, .94, -7.55), (5.50, .92, -8.66), WR], 160), 160); au = np.linspace(0, 1, 160); arm = lambda u: np.stack([np.interp(u, au, ARM[:, i]) for i in range(3)], -1); uz = lambda z: float(np.interp(-z, -ARM[:, 2], au))
uC0, uC1 = uz(-7.02), uz(-8.18)
ops = []; cr = lambda L, w_, a=.9: ops.append(('pen', L, [.001, w_ * .62, .001], NVD, .85 * a, .004))
ops += [('poly', [(.55, 0), (.60, .3), (.57, .5), (.62, .75), (.58, 1.0), (.95, 1.0), (.95, 0)], NVD, .025, .12)]
for L, w_ in (([(.02, .47), (.10, .50), (.22, .485)], .026), ([(.0, .56), (.14, .585), (.27, .55)], .034), ([(.05, .66), (.16, .655), (.30, .69)], .028), ([(.33, .52), (.42, .56), (.55, .55)], .030), ([(.34, .62), (.44, .645), (.56, .62)], .026), ([(.05, .22), (.12, .30), (.16, .40)], .022), ([(.42, .10), (.38, .22), (.30, .30)], .028), ([(.48, .16), (.44, .30), (.36, .38)], .022), ([(.72, .55), (.82, .58), (.95, .55)], .028), ([(.70, .66), (.84, .64), (.97, .68)], .026), ([(.08, .80), (.2, .84), (.33, .80)], .022), ([(.60, .82), (.72, .86), (.85, .82)], .022)): cr(L, w_)
bA = tex('Sleeve', 768, 1024, (0, 1, 0, 1), NV, ops, shade=(158, 156, 176), thr=-.55, cast=.25); C.mat('Cuff', NV, NVD, thr=-.55, cast=.25)
sl = [(0, .50, .80), (.05, .75, .96), (.10, .80, 1.0), (.18, .78, 1.0), (.36, .74, .94), (.50, .71, .90), (.58, .74, .92), (.70, .74, .90), (.80, .72, .88)]; pk = lambda t, q: .035 * np.exp(-((q - .60) / .10) ** 2) * np.sin(q * 75 + 1.2 * np.sin(t)) + .018 * np.sin(q * 32 + 2 * np.cos(t)) * sm(.15, .4, q) + .02 * np.sin(t * 3 + q * 12)
aw = {S: armw(S) for S in SG}
for S, s in SG.items():
    M_ = V(s, 1, 1); u = np.linspace(0, .80, 60); rx, ry = prof(u, sl); loft('Sleeve' + S, rings(arm(u), rx, ry, 32, 2.1, V(1, 0, 1), fold=pk), 'Sleeve', aw[S], np.stack(np.meshgrid(np.linspace(0, 1, 33), np.linspace(0, 1, 60)), -1), S, 'navy', .018)
    k = rings(arm(np.linspace(.0, .16, 9)), *prof(np.linspace(0, .16, 9), sl), 40, 2.1, V(1, 0, 1))[4] * M_; C.tube('ArmSeam' + S, k + (k - k.mean(0)) * .008, .013, .010, 'NavyIn', aw[S], 5, caps=False)
    # the turned-back cuff
    L = [(uC0 + .012, .66, .86), (uC0, .78, .96), (uC0 + .003, .82, 1.0), (uC0 + .05, .83, 1.01), (uC1 - .02, .88, 1.05), (uC1, .87, 1.04), (uC1 - .002, .78, .95), (uC1 - .03, .66, .84)]; U = np.array([l[0] for l in L]); c = arm(U); T0 = nrm(arm(np.array([uC1])) - arm(np.array([uC0])))[0]; c = arm(np.array([uC0]))[0] + np.outer((U - uC0) / (uC1 - uC0), arm(np.array([uC1]))[0] - arm(np.array([uC0]))[0]); 
    def flat(c, rx, ry, n=36, p=2.1): S_ = nrm(V(1, 0, 0) - T0 * T0[0]); B = np.cross(T0, S_); t = np.linspace(0, 2 * np.pi, n + 1); e = 2 / p; a, b = np.cos(t), np.sin(t); a = np.sign(a) * np.abs(a) ** e; b = np.sign(b) * np.abs(b) ** e; return np.array([c_ + S_ * (x_ * a)[:, None] + B * (y_ * b)[:, None] for c_, x_, y_ in zip(c, rx, ry)])
    loft('Cuff' + S, flat(c, [l[1] for l in L], [l[2] for l in L]), 'Cuff', aw[S], S=S, line='navy', lw=.018); cp = arm(np.array([uC0]))[0] * .62 + arm(np.array([uC1]))[0] * .38; Fp = flat([cp], [.85], [1.03])[0]; pipe('CuffPipe' + S, Fp * M_, .036, aw[S], caps=False); pipe('CuffEdge' + S, np.array([Fp[0], Fp[0] - T0 * .24 + V(.0, 0, 0), Fp[0] - T0 * .44 - V(.03, 0, 0)]) * M_, .034, aw[S])
    u = np.linspace(uz(-7.6), uz(-9.5), 14); loft('Wrist' + S, rings(arm(u), np.linspace(.46, .36, 14), np.linspace(.50, .40, 14), 24), 'Skin', aw[S], S=S, line='skin', lw=.014)
# ---------------------------------------------------------------- gloves
ops = [('poly', [(0, 0), (1, 0), (1, .16), (0, .16)], LED, .01, .5)] + [('pen', [(x, 0), (x + .02, .5), (x, 1)], [.004, .010, .003], LED, .7) for x in (.12, .38, .63, .88)] + [('pen', [(0, y), (.5, y + .012), (1, y)], .006, c_, .9) for y, c_ in ((.155, LEL), (.145, LED), (.93, LEL))] + [('pen', L, [.002, .022, .002], LED, .8) for L in ([(.05, .62), (.2, .66), (.36, .60)], [(.42, .70), (.55, .66), (.7, .72)], [(.7, .58), (.85, .63), (.98, .58)], [(.1, .80), (.3, .76), (.45, .82)], [(.6, .84), (.75, .80), (.95, .86)])]
bG = tex('Gaunt', 512, 512, (0, 1, 0, 1), GLV, ops, shade=(170, 158, 164), thr=.05, cast=.35); C.mat('GloveL_', GLV, GLD, thr=-.05, cast=.3, spec=((112, 84, 64), .975)); C.mat('StitchL', (140, 100, 72), (110, 78, 56), cast=0)
def fingw(n, S):
    P0 = [R.head[f'{n}a_{S}'], R.head[f'{n}b_{S}'], R.head[f'{n}c_{S}'], R.tail[f'{n}c_{S}']]
    def f(P): u = W.poly(np.asarray(P), P0); w = {'hand_' + S: np.ones(len(P))}; d = nrm(P0[1] - P0[0]); a = (np.asarray(P) - P0[0]) @ d; w = mixw(w, {f'{n}a_{S}': np.ones(len(P))}, sm(-.12, .14, a)); w = mixw(w, {f'{n}b_{S}': np.ones(len(P))}, sm(.72, 1.28, u)); return mixw(w, {f'{n}c_{S}': np.ones(len(P))}, sm(1.72, 2.28, u))
    return f
for S, s in SG.items():
    m = V(s, 1, 1); hw = lambda P, S=S: mixw({'forearm_' + S: np.ones(len(P))}, {'hand_' + S: np.ones(len(P))}, sm(-.45, .15, (np.asarray(P) * V(SG[S], 1, 1) - WR) @ FD)); dA = nrm(WR - EL); g0 = WR - dA * 1.15
    u = np.linspace(0, 1, 18); cc = spline([g0 - dA * .02, g0 + dA * .5, WR - dA * .05, WR + FD * .20], 18); rx, ry = prof(u, [(0, .60, .72), (.10, .61, .73), (.35, .54, .64), (.62, .44, .52), (.80, .39, .46), (1, .40, .44)]); G = rings(cc, rx, ry, 28, fold=lambda t, q: .03 * np.sin(q * 26 + np.sin(t) * 2) * sm(.45, .7, q)); loft('Gauntlet' + S, G, 'Gaunt', hw, np.stack(np.meshgrid(np.linspace(0, 1, 29), u), -1), S, 'brown', .016); rm = G[0]; ci = rm.mean(0); loft('GauntRim' + S, [rm, ci + (rm - ci) * 1.04 - dA * .01, ci + (rm - ci) * .92 - dA * .02, ci + (rm - ci) * .80 + dA * .35], 'GloveL_', hw, S=S, line='brown', lw=.014)
    L = [(-.12, .37, .37), (.10, .40, .34), (.40, .46, .34), (.75, .50, .33), (1.05, .49, .28), (1.24, .46, .20), (1.34, .38, .09)]; cc = np.array([WR + FD * a - Hn * .03 * sm(.1, .6, a) for a, _, _ in L]); C.tube('Palm' + S, spline(cc * m, 18), [b * 1.1 for _, b, _ in L], [c * 1.1 for _, _, c in L], 'GloveL_', hw, 20, side=Ha * m, p=2.4, line='brown', lw=.016)
    C.tube('Thenar' + S, [(WR + FD * a + Ha * b - Hn * n_) * m for a, b, n_ in ((.02, .06, .10), (.25, .20, .15), (.50, .34, .15), (.80, .48, .13))], [.14, .24, .23, .15], [.12, .21, .20, .14], 'GloveL_', hw, 12, side=Ha * m)
    for n, P, r in FING: c = spline(np.array(P) * m, 24); c = np.vstack([c, c[-1] + (c[-1] - c[-2]) * .55, c[-1] + (c[-1] - c[-2]) * .85]); rr = np.interp(np.arange(26), np.r_[np.linspace(0, 23, 8), 24, 25], [r[0] * 1.06, r[0], r[0] * .97, r[1] * 1.03, r[1] * .95, r[2] * 1.02, r[2] * .98, r[2] * .84, r[2] * .55, .012]); C.tube(f'{n}{S}', c, rr, rr * .97, 'GloveL_', fingw(n, S), 12, side=Ha * m, line='brown', lw=.014)
    bk = lambda b, a, o=.0: (WR + FD * a + Ha * b + Hn * (np.interp(a, [0, .4, 1.1], [.345, .33, .265]) + o - .42 * b * b)) * m
    C.tube('GloveSeam' + S, [bk(b, a) for b, a in spline([(-.30, .18), (-.34, .55), (-.26, .98), (0, 1.03), (.27, .98), (.33, .55), (.26, .22)], 40)], .012, .008, 'StitchL', hw, 5)
    # the pressure gauge on the wrist
    o = WR - dA * .72 + V(.60, -.10, .30); n_ = nrm(V(.74, -.62, .22)); lathe('Gauge' + S, o * m, n_ * m, [(-.16, 0), (-.16, .46), (-.10, .60), (.02, .64), (.14, .64), (.20, .59), (.205, .54), (.15, .53)], 'BrassT', 40, 'brown', .012, hw); a = nrm(np.cross(V(0, 0, 1), n_ * m)); b = np.cross(n_ * m, a); gg = [(q_, t) for q_ in (0, .5, 1) for t in np.linspace(0, 2 * np.pi, 33)]; C.add('Dial' + S, [o * m + n_ * m * .165 + (a * math.cos(t) + b * math.sin(t)) * .54 * q_ for q_, t in gg], grid(33, 3), 'DialT', hw, np.array([(.5 + .5 * q_ * math.cos(t), .5 + .5 * q_ * math.sin(t)) for q_, t in gg]), None, 0, nor=np.tile(n_ * m, (len(gg), 1)), centre=(o - n_ * 3) * m); C.tube('GaugeLug' + S, [(o - n_ * .10 + FD * a_) * m for a_ in (.30, .60, .74)], [.24, .22, .16], [.06, .06, .05], 'StrapL', hw, 10, side=np.cross(FD, n_) * m, p=4, line='brown', lw=.016)
    C.ball('GaugeKnob' + S, (o + FD * .66 + n_ * .02) * m, .10, 'Gold', hw, 12, 8, line='brown', lw=.01); C.tube('GaugeStem' + S, [(o + FD * .45) * m, (o + FD * .82) * m], .045, .045, 'Gold', hw, 8, line='brown', lw=.008); C.ball('GaugeTip' + S, (o + FD * .84 + n_ * .02) * m, .055, 'Gold', hw, 10, 6, line='brown', lw=.008)
    c = WR - dA * .55; loft('GaugeStrap' + S, [flat([c + dA * d_], [r_], [r_ * 1.16])[0] for d_, r_ in ((-.14, .50), (-.14, .56), (.14, .54), (.14, .48))], 'Leather', hw, S=S, line='brown', lw=.012)
# ================================================================ shorts, one leg at a time
SZ = np.r_[np.linspace(-7.28, -11.0, 20), np.linspace(-11.25, -15.26, 20)]; sxo = lambda z: np.interp(z, [-15.3, -14.0, -12.3, -10.8, -9.6, -8.8, -8.0, -7.28][::1], [3.42, 3.34, 3.12, 2.72, 2.28, 1.98, 1.80, 1.75]); sxi = lambda z: np.interp(z, [-15.3, -13.0, -11.6, -11.1], [.34, .22, .05, 0.]); syf = lambda z: np.interp(z, [-15.3, -13, -11, -9.5, -8.4, -7.28], [-2.14, -2.20, -2.30, -2.36, -2.32, -2.16]); syb = lambda z: np.interp(z, [-15.3, -12, -10.4, -9.2, -8.2, -7.28], [1.45, 1.62, 1.66, 1.56, 1.42, 1.36])
def short(t, z, off=0.):
    """t: 0 outside, 90 front, 180 inside, 270 back."""
    t, z = np.broadcast_arrays(np.radians(np.asarray(t, float)), np.asarray(z, float)); xo, xi, yf, yb = sxo(z), sxi(z), syf(z), syb(z); k = sm(-10.6, -12.2, z); cx = (xo + xi) / 2; cy = (yf + yb) / 2; c, s = np.cos(t), np.sin(t); pi = 60 * (1 - k) + 2.7 * k; po = 2.25 + .35 * k; p = np.where(c > 0, po, pi); a = np.sign(c) * np.abs(c) ** (2 / p); b = np.sign(s) * np.abs(s) ** (2 / p); x = cx * 1. + ((xo - xi) / 2 + off) * a; return np.stack([np.maximum(x, xi), cy - ((yb - yf) / 2 + off) * b, z], -1)
hq = lambda L: [(x - float(sxo(z)), z) for x, z in L]; H2 = lambda L: hq([(abs(x), z) for x, z in c2(L)])
ops = [('poly', hq([(-.2, -11.0), (.35, -11.0), (.62, -12.4), (.86, -14.2), (.98, -15.6), (-.2, -15.6)]), NVD, .10, .55), ('poly', hq([(0, -9.1), (1.0, -9.1), (2.5, -9.0), (4, -9.0), (4, -9.6), (2.2, -9.5), (1.2, -9.42), (0, -9.5)]), NVD, .05, .7), ('poly', [(-.55, -9.4), (.5, -9.4), (.5, -11.2), (.1, -12.5), (-.25, -11.6), (-.45, -10.6)], NVD, .10, .55)]
ops += [('pen', H2(L), w_, NVD, .95, .012) for L, w_ in (([(465, 520), (520, 500), (605, 452)], [.13, .09, .006]), ([(465, 525), (540, 540), (630, 552)], [.12, .06, .006]), ([(467, 530), (520, 600), (575, 690)], [.14, .10, .006]), ([(467, 540), (500, 660), (525, 800)], [.14, .12, .008]), ([(690, 560), (720, 600), (735, 650)], [.004, .05, .004]), ([(560, 420), (620, 400), (680, 415)], [.004, .04, .004]), ([(600, 330), (650, 345), (690, 380)], [.004, .04, .004]))]
ops += [('pen', L, .012, (22, 26, 42), .95) for L in (hq([(1.40, -7.28), (1.46, -9.2), (1.78, -11.7), (2.15, -13.6), (2.35, -15.3)]), [(-4, -14.88), (0, -14.88), (4, -14.88)], [(.12, -8.8), (.10, -12), (.10, -15.3)], hq([(.34, -9.1), (.34, -10.3), (.02, -10.95)]), hq([(.02, -7.3), (.02, -9.0), (.02, -11)]))] + [('pen', [(-4, -7.95), (0, -7.95), (4, -7.95)], .010, (22, 26, 42), .7)]
bH = tex('Shorts', 1024, 1024, (-4., 4., -15.4, -7.2), NV, ops, shade=(150, 148, 168), thr=.0, cast=.16)
def shortw(S):
    def f(P): P = np.asarray(P); o = np.ones(len(P)); k = sm(-9.8, -13.0, P[:, 2]) * .92 * np.where(P[:, 2] > -11.2, sm(-.1, .8, P[:, 0] * SG[S]), 1.); w = mixw(trunk(P), {'thigh_' + S: o}, k); return w
    return f
T8, Z8 = np.meshgrid(np.linspace(0, 360, 73), SZ); shW = {S: shortw(S) for S in SG}
for S in SG:
    G = short(T8, Z8); front = np.sin(np.radians(T8)) >= 0; UU = np.where(front, G[..., 0] - sxo(Z8), sxo(Z8) - G[..., 0]); G = np.concatenate([G, short(T8[:2], np.array([[-15.26], [-15.0]]) * 1., -.16)]); loft('Shorts' + S, G, 'Shorts', shW[S], np.stack([np.vstack([UU, UU[-1:], UU[-1:]]), np.vstack([Z8, np.full((2, 73), -15.3)])], -1), S, 'navy', .018, box=bH)
def hip(t, z, off=0.):
    """All the way round the hips: t from the front towards her left."""
    t, z = np.broadcast_arrays(np.radians(np.asarray(t, float)), np.asarray(z, float)); xo, yf, yb = sxo(z) + off, syf(z) - off, syb(z) + off; s_, c_ = np.sin(t), np.cos(t); x = xo * np.sign(s_) * np.abs(s_) ** .92; cx = sxo(z) / 2; cy = (yf + yb) / 2; k = np.clip((np.abs(x) - cx) / (xo - cx), 0, 1); h = (1 - k ** 2.25) ** (1 / 2.25); return np.stack([x, np.where(c_ > 0, cy - (yb - yf) / 2 * h, cy + (yb - yf) / 2 * h), z], -1)
C.mat('ShortBtn', GD, (128, 88, 36), thr=.1); x, z = c2([(453, 67)])[0]; C.ball('WaistBtn', V(0, -2.24, z), .125, 'Gold', trunk, 14, 8, line='brown', lw=.01)
# loops and belts
def ringband(name, zf, half, mat, off, th=.06, t0=-180, t1=180, n=90, lw=.014, uvn=10):
    t = np.linspace(t0, t1, n); z = np.array([zf(q) for q in t]); G = np.array([hip(t, z + h * half, off + d) for h, d in ((-1, -.05), (-1, th * .8), (-.86, th), (.86, th), (1, th * .8), (1, -.05))]); uv = np.stack(np.meshgrid(np.linspace(0, 1, n), [0, .06, .14, .86, .94, 1]), -1); loft(name, G, mat, trunk, uv, line='brown', lw=lw, ctr=(0, -.35, -8.6)); return G
bB = tex('BeltT', 2048, 128, (0, 1, 0, 1), LE, [('poly', [(0, 0), (1, 0), (1, .14), (0, .14)], LED, .02, .9), ('poly', [(0, .86), (1, .86), (1, 1), (0, 1)], LED, .02, .6), ('pen', [(0, .84), (1, .84)], .02, LEL, .7)] + [('pen', [(x, .22), (x + .003, .22)], .025, LEL, .6) for x in np.arange(0, 1, .0055)] + [('pen', [(x, .78), (x + .003, .78)], .025, LEL, .6) for x in np.arange(0, 1, .0055)] + [('poly', [(x, .1), (x + .02, .1), (x + .03, .9), (x + .005, .9)], c_, .03, .14) for x, c_ in ((.05, LEL), (.13, LED), (.24, LEL), (.33, LED), (.44, LED), (.56, LEL), (.67, LED), (.78, LEL), (.88, LED))] + [('disc', .5 + d, .5, .0032, .075, (34, 22, 18), 0, 1.) for d in (-.072, .012, .072)], shade=(166, 154, 160), thr=-.45, cast=.15)
for i, (a, b) in enumerate(((17, 178), (-178, -17))): ringband(f'BeltUp{i}', lambda q: -8.06 + .10 * math.sin(math.radians(abs(q) - 90)) * .6, .24, 'BeltT', .06, .05, a, b, 44)
Gb = ringband('Belt', lambda q: float(np.interp(q % 360, [0, 82, 100, 260, 278, 360], [-8.86, -8.86, -8.74, -7.98, -8.86, -8.86])), .37, 'BeltT', .13, .07, n=121)
for i, t in enumerate((-27, 27, 150, -150)): t_ = np.array([t - 4.6, t - 3.8, t + 3.8, t + 4.6]); G = np.array([hip(t_, np.full(4, z), o) for z, o in ((-7.66, .02), (-7.66, .14), (-8.36, .17), (-8.36, .02))]); loft(f'Loop{i}', G, 'Navy', trunk, line='navy', lw=.012, ctr=(0, -.35, -8))
def frame(name, c, ax, up, a, b, r, w8, mat='Gold', lw=.010, sq=.12):
    q = []; 
    for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)): q += [(sx * (a - sq) + sq * math.cos(math.radians(t0 + d)), sy * (b - sq) + sq * math.sin(math.radians(t0 + d))) for d in (0, 22, 45, 68, 90)]
    q = q + [q[0]]; P = [np.asarray(c) + ax * x + up * y for x, y in q]; C.tube(name, P, r, r, mat, w8, 8, caps=False, line='brown', lw=lw)
for s in (-1, 1): p_ = hip(np.array([s * 20.]), np.array([-8.09]), .125)[0]; C.ball(f'BeltHole{s}', p_, .055, 'HoleD', trunk, 10, 6)
bc = V(0, -2.62, c2([(463, 237)])[0][1]); frame('Buckle', bc, V(1, 0, 0), V(0, 0, 1), .56, .43, .065, trunk); C.tube('BucklePin', [bc + V(-.56, -.03, .02), bc + V(-.16, -.07, .02)], .045, .04, 'Gold', trunk, 8, line='brown', lw=.008)
# pouches
ops = [('poly', [(0, 0), (1, 0), (1, .08), (0, .08)], LED, .03, .7), ('poly', [(0, .0), (.07, 0), (.07, 1), (0, 1)], LED, .02, .6), ('poly', [(.93, .0), (1, 0), (1, 1), (.93, 1)], LED, .02, .6), ('poly', [(.2, .1), (.5, .12), (.45, .5), (.15, .5)], LEL, .08, .35), ('poly', [(.55, .7), (.8, .72), (.75, .95), (.5, .9)], LEL, .06, .35)] + [('pen', L, .010, LEL, .8) for L in ([(.06, .95), (.05, .5), (.06, .06), (.5, .045), (.94, .06), (.95, .5), (.94, .95)],)]
bP = tex('PouchT', 384, 512, (0, 1, 0, 1), LE, ops, shade=(166, 154, 160), thr=-.3, cast=.15)
def box(name, o, X, Y, Z, a, b, d, S, w8, mat='PouchT', r=.10, taper=.0, z0=-1, z1=1, puff=.06):
    """A soft box: X across, Z up, Y outwards. Sections run from the bottom up."""
    t = np.linspace(0, 2 * np.pi, 41); G = []; uv = []; e = 2 / 5.; ca, sa = np.cos(t), np.sin(t); ca = np.sign(ca) * np.abs(ca) ** e; sa = np.sign(sa) * np.abs(sa) ** e; H = np.r_[z0, z0 + .0, z0 + r / b, np.linspace(z0 + 2 * r / b, z1 - 2 * r / b, 7), z1 - r / b, z1, z1]; K = np.r_[.0, 1 - r / a, 1 - .25 * r / a, np.ones(7), 1 - .25 * r / a, 1 - r / a, .0]
    for h, k in zip(H, K): w_ = a * k * (1 - taper * h); f = d * (k if k > .1 else 0) * (1 + puff * (1 - h * h)); G.append(o + Z * (h * b) + X * (w_ * ca)[:, None] + Y * (f * sa)[:, None]); uv.append(np.c_[.5 + .5 * ca, np.full(41, .5 + .5 * h)])
    return loft(name, G, mat, w8, uv, S, 'brown', .016, ctr=o)
for S, s in SG.items():
    Z = nrm(V(-.27, .0, 1)); X = nrm(V(-.30, 1., 0)); X = nrm(X - Z * (X @ Z)); Y = np.cross(X, Z); Y = Y * np.sign(Y[0]); o = V(2.62, -.52, -9.10); w8 = trunk; X = -X      # X: towards the front
    box('Pouch' + S, o - Z * .06, X, Y, Z, .78, 1.12, .40, S, w8); box('PouchLid' + S, o + Z * .60 + Y * .06, X, Y, Z, .82, .55, .43, S, w8, r=.12)
    fr = lambda x, z, y=.50: (o + X * x + Z * z + Y * y) * V(s, 1, 1); st = [(0, .50, .52), (0, .10, .54), (0, -.30, .50), (0, -.52, .47)]; C.tube('PouchStrap' + S, [fr(x, z, y) for x, z, y in st], .13, .035, 'StrapL', w8, 8, side=X * V(s, 1, 1), p=4, line='brown', lw=.022); frame('PouchBk' + S, fr(0, -.02, .575), X * V(s, 1, 1), Z * V(s, 1, 1), .20, .25, .032, w8, sq=.05)
    edge = [(-.80, .20), (-.74, .08), (0, .05), (.74, .08), (.80, .20)]
# ---------------------------------------------------------------- hanging gears
def charm(name, top, zg, y, r, x, y2=None):
    y2 = y if y2 is None else y2; Y_ = lambda z: y + (y2 - y) * np.clip((top[2] - z) / (top[2] - zg), 0, 1)
    zs = np.linspace(top[2], zg, 4); L = R.chain(name, [V(x, Y_(z), z) for z in zs], 'hips', kind='charm'); w8 = lambda P: W.chain(name)(P); N_ = nrm(V(.42 if y < 0 else 0, -1 if y < 0 else 1, .05))
    C.tube(name + 'Tab', [top + V(0, 0, .42), top + V(0, N_[1] * .05, .1), top + V(0, 0, -.12)], .13, .04, 'StrapL', trunk, 8, side=V(1, 0, 0), p=4, line='brown', lw=.022)
    for i, (z0, a, b, tn) in enumerate(((top[2] - .22, .15, .24, 0), (top[2] - .58, .075, .22, 1), (top[2] - .92, .13, .24, 0))): q = np.linspace(0, 2 * np.pi, 21); C.tube(f'{name}Ln{i}', [V(x + a * math.cos(t) * (1 - tn), Y_(z0) + a * math.cos(t) * tn, z0 + b * math.sin(t)) for t in q], .042, .042, 'Gold', w8, 7, caps=False, line='brown', lw=.009)
    cog(name + 'Cog', V(x, y2, zg), N_, r, w8, 12, .06, inner=.62)
x, z = c2([(685, 468)])[0]; charm('charmF', V(x, -2.60, -9.12), z, -2.60, .56, x, -2.52); 
# ---------------------------------------------------------------- the split tails: two broad pleats on each side
TA_ = [(-8.2, -8.9, -10.3, -12.3, -14.4, -16.5)]
def tail(s_, v):
    """s_: 0 at her side ... 1 at the slit behind; v: 0 at the belt ... 1 at the hem."""
    s_, v = np.broadcast_arrays(np.asarray(s_, float), np.asarray(v, float)); t = 126 + 54 * s_; top = hip(t.ravel(), np.full(t.size, -8.3), .06).reshape(t.shape + (3,)); zb = np.interp(s_, [0, .30, .50, .501, 1], [-14.75, -15.55, -16.05, -16.45, -16.70]); xb = np.interp(s_, [0, .15, .3, .5, .75, 1], [3.98, 3.90, 3.50, 2.62, 1.45, .40]); yb = np.interp(s_, [0, .15, .3, .5, .75, 1], [1.32, 1.75, 2.45, 3.40, 4.25, 4.55]); z = -8.3 + (zb + 8.3) * v; e = v ** 1.0
    x = top[..., 0] * (1 - e) + xb * e + .30 * np.sin(np.pi * v) * (1 - s_); y = top[..., 1] * (1 - e ** 1.25) + yb * e ** 1.25; k = np.sin(np.pi * np.clip(s_ / .5 % 1.0001, 0, 1)); x = x * (1 + .03 * k * v); y = y + .10 * k * v; sl = sm(.88, 1, s_) * sm(.42, .30, v); w_ = sm(.6, 1, s_); x = x * (1 - w_) + w_ * (top[..., 0] * (1 - e) + .40 * sm(.28, .75, v) + .015); return np.stack([x, y, z], -1)
NB, NB2 = (44, 56, 90), (40, 55, 88); rg = np.random.default_rng(11); st = [('disc', rg.uniform(.02, 1.98), rg.uniform(.0, 1) ** .8, a_ * 4.2, a_ * .9, (226, 232, 250), 0, float(rg.uniform(.5, 1))) for a_ in rg.choice([.0028, .0042, .0062], 110, p=[.5, .35, .15])]
ops = [('poly', [(-.1, y), (1.1, y), (1.1, 1.2), (-.1, 1.2)], tuple(int(a + (b - a) * k) for a, b in zip(NV, NB2)), .06, 1.) for y, k in ((.35, .15), (.5, .35), (.65, .6), (.8, .85), (.9, 1.))]
ops = [('poly', [(-.1, 1 - y), (1.1, 1 - y), (1.1, -.2), (-.1, -.2)], tuple(int(a + (b - a) * k) for a, b in zip(NV, NB2)), .06, 1.) for y, k in ((.30, .15), (.45, .35), (.6, .6), (.75, .85), (.88, 1.))]
ops = [(o[0], [(x + d, y) for x, y in o[1]], *o[2:]) for o in ops for d in (0, 1)]; bT = tex('TailStar', 1024, 1024, (0, 2, 0, 1), NV, ops + st + [(o[0], [(x + d, y) for x, y in o[1]], *o[2:]) for d in (0, 1) for o in [('poly', [(0, 1), (1, 1), (1, .93), (0, .95)], NVD, .03, .7), ('pen', [(.02, 1), (.02, 0)], .012, NVD, .8), ('pen', [(.6, 1), (.56, .7), (.5, .45)], [.002, .02, .002], NVD, .5)]], shade=(160, 158, 186), thr=-.05, cast=.3)
bT2 = tex('TailNavy', 512, 1024, (0, 1, 0, 1), NV, [('poly', [(0, 1), (1, 1), (1, .90), (0, .92)], NVD, .03, .7), ('pen', [(.45, 1), (.45, .5), (.45, 0)], .006, NVD, .9), ('pen', [(0, .045), (1, .045)], .0022, (22, 26, 42), .9), ('poly', [(.86, 1), (1.1, 1), (1.1, 0), (.80, 0)], NVD, .05, .55), ('pen', [(.2, .9), (.24, .6), (.2, .3)], [.002, .03, .002], NVD, .5)], shade=(150, 148, 168), thr=.0, cast=.4)
TN = 5; tv = np.linspace(0, 1, 30)
for S, s in SG.items():
    m = V(s, 1, 1)
    for i, uc in enumerate((.10, .36, .62, .88)): R.chain(f'tail{i}_{S}', [tail(uc, v) * m for v in np.linspace(.08, 1, TN + 1)], 'hips', kind='skirt', deg=float(s * (126 + 54 * uc)))
    def tw(P, uv_, S=S):
        u, v = uv_; pos = u * 1.; ws = [np.clip(1 - np.abs(pos - c_) / .26, 0, 1) for c_ in (.10, .36, .62, .88)]; ws[0] = np.where(pos < .10, 1, ws[0]); ws[3] = np.where(pos > .88, 1, ws[3]); tot = sum(ws); out = {'hips': np.zeros(len(u))}; k0 = sm(.05, .20, v)
        for i, w_ in enumerate(ws):
            for b_, q_ in W.along(np.clip((v - .08) / .92, 0, 1) * TN, R.chains[f'tail{i}_{S}']['bones']).items(): out[b_] = out.get(b_, 0) + q_ * w_ / tot * k0
        out['hips'] = out['hips'] + 1 - k0; return out
    for n_, (a, b), mt in (('A', (0, .505), 'TailNavy'), ('B', (.485, 1), 'TailStar')):
        su = np.linspace(a, b, 19); U, V_ = np.meshgrid(su, tv); G = tail(np.clip(U, 0, .5) if n_ == 'A' else np.clip(U, .502, 1), V_); nn = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); nn = nrm(nn); nn *= np.sign(np.sum(nn * (G - V(.8, .2, -12)), -1, keepdims=True)); G = G + nn * (.0 if n_ == 'A' else .07); I_ = G - nn * .05; uv = np.stack([(U - a) / (b - a) if n_ == 'A' else ((U - a) / (b - a) + (S == 'R')) / 2, 1 - V_], -1)
        full = np.concatenate([G, I_[:, ::-1], G[:, :1]], 1); fu = np.concatenate([uv, uv[:, ::-1], uv[:, :1]], 1); UU = np.concatenate([U, U[:, ::-1], U[:, :1]], 1).ravel(); VV = np.concatenate([V_, V_[:, ::-1], V_[:, :1]], 1).ravel(); full = np.concatenate([full, full[-1:].mean(1, keepdims=True) * 0 + (G[-1:, :] [:, np.r_[np.arange(19), np.arange(18, -1, -1), 0]] - nn[-1:][:, np.r_[np.arange(19), np.arange(18, -1, -1), 0]] * .025)]); fu = np.concatenate([fu, fu[-1:]]); UU = np.r_[UU, UU[-39:]]; VV = np.r_[VV, VV[-39:]]; Wg = tw(None, (UU, VV)); ctr = np.repeat(np.concatenate([(G + I_) / 2, ((G + I_) / 2)[-1:]])[:, np.r_[np.arange(19), np.arange(18, -1, -1), 0]].reshape(-1, 3)[None], 1, 0)[0]
        P = full.reshape(-1, 3) * m; T = orient(P, tris(grid(39, 31)), ctr * m); C.add(f'Tail{n_}{S}', P, T, mt, lambda P_, Wg=Wg: Wg, fu.reshape(-1, 2), 'navy', .016, fix=False)
charm('charmB', V(0, 1.72, -8.62), -10.22, 1.90, .52, 0., 2.20)
# ================================================================ legs
TI_, TID, TIL = (62, 63, 69), (38, 37, 42), (98, 98, 108); LGZ = [-13.0, -14.5, -16.4, -17.4, -18.4, -19.9, -21.4, -22.6]; lgx = lambda z: mono(z, LGZ[::-1], [2.78, 2.78, 2.68, 2.42, 2.22, 2.06, 1.95, 1.9]); lgy = lambda z: mono(z, LGZ[::-1], [.80, .80, .80, .46, .16, -.12, -.35, -.40]); rgx = lambda z: mono(z, LGZ[::-1], [.68, .82, 1.0, .87, .90, 1.05, 1.22, 1.32]); rgy = lambda z: mono(z, LGZ[::-1], [.80, 1.0, 1.16, 1.12, 1.10, 1.22, 1.40, 1.46])
ops = [('poly', [(-.1, 1.05), (1.1, 1.05), (1.1, .765), (.5, .75), (-.1, .765)], TID, .002, .95), ('pen', [(.25, .74), (.255, .5), (.25, .02)], [.001, .0022, .0022, .001], TIL, .8), ('pen', [(.72, .74), (.73, .4), (.72, .02)], [.001, .0018, .0018, .001], TIL, .5), ('poly', [(.36, .75), (.42, .52), (.40, .40), (.44, .2), (.40, 0), (.62, 0), (.62, .75)], TID, .03, .55), ('pen', [(.15, .545), (.19, .528), (.24, .53)], [.001, .005, .001], TID, .9), ('pen', [(.27, .505), (.30, .515), (.315, .54)], [.001, .005, .001], TID, .9)]
bL = tex('Tights', 512, 1024, (0, 1, 0, 1), TI_, ops, shade=(158, 154, 166), thr=-.42, cast=.15)
for S, s in SG.items():
    z = np.linspace(-13.0, -22.6, 44); loft('Leg' + S, rings(np.c_[lgx(z), lgy(z), z], rgx(z) * np.interp(z, [-15.3, -14.3], [1, .84]), rgy(z) * np.interp(z, [-15.3, -14.3], [1, .84]), 32, 2.05), 'Tights', legw(S), np.stack(np.meshgrid(np.linspace(0, 1, 33), 1 - np.linspace(0, 1, 44)), -1), S, 'dark', .018)
# ================================================================ boots
c4 = lambda L: [(_by(1020 + X / 2.414), _bz(1320 + Y / 2.414)) for X, Y in L]
bz_ = [-26.6, -26.0, -25.4, -24.85, -24.3, -23.75, -23.1, -22.5, -22.18]; bcx = lambda z: np.interp(z, bz_, [2.86, 2.84, 2.82, 2.80, 2.78, 2.75, 2.73, 2.72, 2.72]); brx = lambda z: np.interp(z, bz_, [.78, .76, .70, .70, .76, .82, .86, .88, .90]); bf = lambda z: np.interp(z, bz_, [-.9, -.82, -.60, -.42, -.36, -.33, -.36, -.40, -.42]); bb_ = lambda z: np.interp(z, bz_, [1.98, 1.98, 1.86, 1.70, 1.74, 1.82, 1.92, 2.0, 2.06])
ops = [('poly', [(-.1, .0), (1.1, 0), (1.1, .12), (.6, .10), (-.1, .13)], LED, .03, .5), ('poly', [(.40, 0), (.60, 0), (.60, 1), (.42, 1)], LED, .03, .4), ('poly', [(-.1, .70), (1.1, .70), (1.1, .755), (-.1, .755)], LED, .01, .6), ('poly', [(.0, .60), (.08, .66), (.12, .5), (.06, .35), (.02, .45)], LEL, .03, .3)] + [('pen', L, [.002, w_ * .7, .002], LED, .75, .006) for L, w_ in (([(.10, .50), (.2, .54), (.32, .49)], .03), ([(.14, .42), (.25, .455), (.38, .41)], .035), ([(.05, .37), (.17, .39), (.27, .35)], .03), ([(.36, .56), (.48, .52), (.6, .55)], .025), ([(.62, .43), (.75, .47), (.92, .42)], .035), ([(.55, .35), (.7, .38), (.85, .34)], .03), ([(.9, .52), (.98, .49), (1.05, .52)], .025), ([(.3, .30), (.2, .33), (.08, .30)], .025), ([(.02, .45), (.0, .3), (.06, .2)], .02))]
ops += [('poly', [(.12, .58), (.2, .62), (.24, .52), (.18, .46)], LEL, .02, .35), ('poly', [(.62, .55), (.72, .6), (.74, .48), (.66, .44)], LEL, .02, .3), ('pen', [(.13, 1), (.14, .6), (.13, .2)], .004, (48, 31, 24), .9), ('pen', [(.75, 1), (.75, .5), (.75, .25)], .004, (48, 31, 24), .9), ('pen', [(-.05, .855), (.5, .845), (1.05, .855)], .008, (48, 31, 24), .9), ('pen', [(-.05, .835), (.5, .825), (1.05, .835)], .005, LEL, .8), ('pen', [(-.05, .975), (1.05, .975)], .006, LEL, .8)]
ops += [('pen', L, .006, (48, 31, 24), .95) for L in ([(1.0, .03), (.93, .13), (.88, .27), (.80, .345), (.75, .35)], [(.5, .03), (.57, .13), (.62, .27), (.70, .345), (.75, .35)])]
ops = [(o[0], [(x + d, y) for x, y in o[1]], *o[2:]) for o in ops for d in (-1, 0, 1)]
bO = tex('BootT', 768, 768, (0, 1, 0, 1), LE, ops, shade=(162, 150, 156), thr=-.42, cast=.12); C.mat('BootF', LE, LED, thr=-.42, cast=.12, spec=((160, 118, 88), .97)); C.mat('Sole', (92, 76, 62), (76, 62, 52), thr=-.75, soft=.05, cast=0); C.mat('SoleL', (124, 104, 86), (92, 76, 62), thr=-.5, cast=0); C.mat('Seam', (52, 34, 27), (44, 28, 24), cast=0)
FT_ = [(-2.80, .01, -26.85), (-2.78, .34, -26.66), (-2.71, .58, -26.32), (-2.52, .80, -26.14), (-2.2, .92, -26.00), (-1.7, .965, -25.92), (-1.25, .94, -25.72), (-.9, .88, -25.48), (-.55, .80, -25.22), (-.1, .70, -24.9), (.6, .66, -24.9), (1.3, .60, -25.0), (1.75, .50, -25.8), (1.98, .30, -26.3)]; FS_ = [(y, .30 if y == -2.80 else w_ if y < -.6 else np.interp(y, [-.6, .6, 1.3, 1.75, 1.98], [.84, .84, .82, .68, .36]), z) for y, w_, z in FT_]; fcx = lambda y: 2.88 - .02 * y
footw = lambda S: (lambda P: mixw({'foot_' + S: np.ones(len(P))}, {'toe_' + S: np.ones(len(P))}, sm(-.9, -1.6, np.asarray(P)[:, 1])))
def footpt(y, a):      # a: 0 outside, 90 on top
    hw_, zt = prof(np.asarray(y, float), FT_); zb = np.interp(y, [-2.8, -.2, .3, 2], [-26.95, -26.95, -26.65, -26.6]); a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.stack([fcx(y) + hw_ * np.sign(c) * np.abs(c) ** .8, y + 0 * c, np.where(s > 0, zb + (zt - zb) * np.abs(s) ** .85, zb - .06 * np.abs(s))], -1)
ops = [('poly', [(-.3, -.1), (.10, -.1), (.12, .5), (.10, 1.1), (-.3, 1.1)], LED, .03, .6), ('poly', [(.90, -.1), (1.3, -.1), (1.3, 1.1), (.90, 1.1), (.88, .5)], LED, .03, .7), ('poly', [(.1, .27), (.9, .27), (.9, .34), (.5, .37), (.1, .34)], LED, .02, .45), ('poly', [(-.2, .60), (.45, .52), (.55, .52), (1.2, .60), (1.2, .70), (-.2, .70)], LED, .03, .45)]
ops += [('pen', L, w_, (196, 146, 110), .85, .004) for L, w_ in (([(.30, .10), (.33, .13), (.32, .17)], [.002, .010, .002]), ([(.40, .10), (.43, .125)], [.002, .006, .002]), ([(.63, .10), (.66, .13), (.65, .16)], [.002, .009, .002]), ([(.24, .30), (.27, .34)], [.002, .008, .002]), ([(.18, .42), (.24, .45)], [.002, .009, .002]))] + [('pen', L, [.002, w_, .002], LED, .8, .003) for L, w_ in (([(.1, .47), (.25, .49), (.42, .455)], .010), ([(.6, .46), (.75, .49), (.92, .46)], .010), ([(.15, .55), (.3, .56), (.42, .53)], .012), ([(.05, .40), (.18, .42), (.26, .40)], .008))]
ops += [('pen', L, .004, (50, 34, 27), .95) for L in ([(-.2, .82), (.02, .80), (.10, .84), (.16, .94), (.17, 1.05)], [(1.2, .82), (.98, .80), (.90, .84), (.84, .94), (.83, 1.05)])]; bF = tex('FootT', 512, 768, (-.2, 1.2, 0, 1), LE, ops, shade=(162, 150, 156), thr=-.42, cast=.15)
for S, s in SG.items():
    m = V(s, 1, 1); z = np.linspace(-26.5, -22.18, 40); cr = rings(np.c_[bcx(z), (bf(z) + bb_(z)) / 2, z], brx(z), (bb_(z) - bf(z)) / 2, 36, 2.25, fold=lambda t, q: .045 * np.sin(q * 46 + 1.6 * np.sin(t) + t) * np.exp(-((q - .42) / .13) ** 2)); fw = footw(S); lw_ = legw(S); bw = lambda P, lw_=lw_, S=S: mixw({'shin_' + S: np.ones(len(P))}, {'foot_' + S: np.ones(len(P))}, sm(-24.6, -25.8, np.asarray(P)[:, 2]))
    loft('Boot' + S, cr, 'BootT', bw, np.stack(np.meshgrid(1 - np.linspace(0, 1, 37), np.linspace(0, 1, 40)), -1), S, 'brown', .018); r0 = cr[-1]; ci = r0.mean(0); loft('BootRim' + S, [r0, ci + (r0 - ci) * 1.03 + V(0, 0, .04), ci + (r0 - ci) * .92 + V(0, 0, .03), ci + (r0 - ci) * .84 - V(0, 0, .5)], 'BootF', bw, S=S, line='brown', lw=.014)
    Y, A = np.meshgrid(np.r_[-2.80, -2.785, -2.76, np.linspace(-2.70, 1.98, 33)], np.linspace(-90, 270, 41), indexing='ij'); loft('Foot' + S, footpt(Y, A), 'FootT', fw, np.stack([np.clip(A / 180, -.2, 1.2), (Y + 2.8) / 4.8], -1), S, box=bF, line='brown', lw=.018)
    # welt, sole and heel
    ys = np.r_[-2.79, -2.76, np.linspace(-2.70, 1.98, 30)]; hw_ = prof(ys, FS_)[0]; out = np.vstack([np.c_[fcx(ys) + hw_ + .05, ys], np.c_[fcx(ys) - hw_ - .05, ys][::-1]]); out[:, 1] = np.where(out[:, 1] < -2.6, out[:, 1] - .05, out[:, 1])
    def plate(name, sel, z1, z0, lift=None): o = out[sel(out[:, 1])]; o = np.vstack([o, o[:1]]); c_ = np.r_[o[:-1].mean(0)]; L = lambda k, zz: np.c_[c_ + (o - c_) * k, zz(o[:, 1])]; loft(name + S, [L(0, z1), L(.97, z1), L(1, z1), L(1, lambda y: z1(y) - .02), L(1., lambda y: z0(y) + .05), L(.985, z0), L(.95, z0), L(0, z0)], 'Sole', fw, S=S, line='brown', lw=.016, ctr=(c_[0], c_[1], float(z1(np.array([0.]))[0]) - .2))
    plate('Sole', lambda y: y < 2.5, lambda y: -27.0 + .58 * sm(-1.1, 1.0, y), lambda y: np.interp(y, [-2.8, -2.5, -2.1], [-27.34, -27.41, -27.44]) + .66 * sm(-.75, .75, y)); plate('Heel', lambda y: y > .62, lambda y: y * 0 - 26.66, lambda y: y * 0 - 27.45)
    ry_ = np.linspace(-2.84, 1.9, 34); hr = prof(ry_, FS_)[0]; rm_ = np.vstack([np.c_[fcx(ry_) + hr + .06, ry_], np.c_[fcx(ry_) - hr - .06, ry_][::-1]]); C.tube('Welt' + S, np.c_[rm_, -27.0 + .58 * sm(-1.1, 1.0, rm_[:, 1])] * m, .035, .03, 'SoleL', fw, 6, line='brown', lw=.012)
    # seams on the toe cap and the heel
    for i, (y0, y1) in enumerate(((-1.62, -1.42), (-.62, -.30))): a_ = np.linspace(4, 176, 30); C.tube(f'ToeSeam{i}{S}', footpt(y0 + (y1 - y0) * np.sin(np.radians(a_)), a_) * m + V(0, -.004, .006), .016, .012, 'Seam', fw, 5)
    # straps
    def bandboot(name, zf, half, off, t0=0, t1=360, n=61, mat='BeltT'):
        t = np.radians(np.linspace(t0, t1, n)); G = []; 
        for h, d in ((-1, -.03), (-1, .055), (1, .055), (1, -.03)): zz_ = np.array([zf(q) for q in np.degrees(t)]) + h * half; a_, b_ = np.cos(t), np.sin(t); e = 2 / 2.25; G.append(np.stack([bcx(zz_) + (brx(zz_) + off + d) * np.sign(a_) * np.abs(a_) ** e, (bf(zz_) + bb_(zz_)) / 2 - ((bb_(zz_) - bf(zz_)) / 2 + off + d) * np.sign(b_) * np.abs(b_) ** e, zz_], -1))
        loft(name + S, G, mat, bw, np.stack(np.meshgrid(np.linspace(0, 1, n), [0, .03, .97, 1]), -1), S=S, line='brown', lw=.018, ctr=(2.75, .8, -24)); return (G[1] + G[2]) / 2
    q = bandboot('StrapTop', lambda t: -23.52, .27, .03); k = 2; o = q[k]; T = nrm(q[k + 2] - q[k - 2]); N = nrm(np.cross(T, V(0, 0, 1))); N *= np.sign(N[0]); frame('BootBk' + S, (o + N * .06) * m, T * m, V(0, 0, 1), .32, .37, .048, bw, sq=.09); C.tube('BootPin' + S, [(o + N * .08 - T * .0) * m, (o + N * .08 + T * .27) * m], .032, .03, 'Gold', bw, 6, line='brown', lw=.007); C.tube('BootTongue' + S, [(o + N * .05 - T * d_) * m for d_ in (.15, .50, .80, .92)], [.22, .22, .19, .02], .035, 'StrapL', bw, 8, side=V(0, 0, 1), p=3, line='brown', lw=.02)
    bandboot('Tongue', lambda t: -22.56, .40, .0, 50, 130, 15, 'BootF'); bandboot('Cuff_', lambda t: -22.58 - .10 * math.exp(-((t - 112) / 14) ** 2) - .10 * math.exp(-((t - 428) / 14) ** 2), .32, .045, 112, 428, 61)
    for i, t0 in enumerate((40, 140)): bandboot(f'Tab{i}', lambda t: -22.60, .37, .095, t0 - 9, t0 + 9, 7, 'PouchT')
    bandboot('BackTab', lambda t: -22.34, .30, .06, 262, 278, 7, 'PouchT')
    a_ = np.linspace(24, 176, 33); mid = np.array([footpt(np.interp(np.sin(np.radians(max(0, min(180, q_)))), [0, 1], [-.10, -.92]), q_) for q_ in a_]); T = nrm(np.gradient(mid, axis=0)); N = nrm(mid - V(2.85, .1, -26.2)); B = nrm(np.cross(T, N)); N = np.cross(B, T); G = [mid + B * h * .24 + N * d for h, d in ((-1, -.03), (-1, .10), (1, .10), (1, -.03))]; loft('StrapFoot' + S, G, 'BeltT', fw, np.stack(np.meshgrid(np.linspace(0, .3, 33), [0, .03, .97, 1]), -1), S=S, line='brown', lw=.014, ctr=(2.85, .1, -26.2)); k = 4; frame('FootBk' + S, (mid[k] + N[k] * .17) * m, T[k] * m, B[k] * m, .22, .30, .040, fw, sq=.08)
