# face, ears, hair, bun, tail and ornaments (run inside build.py)
HEAD = 'head'; nu, nv = 81, 104; ZT, ZB = 1.75, -1.366; fb = (-1.6, 1.6, -1.6, 1.6)
# half width, y at the widest point, how full the section is
FT = table([(1.75, 1.10, -.10, 2.0), (1.3, 1.20, .02, 2.1), (.8, 1.225, .08, 2.25), (.3, 1.205, .10, 2.4), (0, 1.18, .10, 2.5), (-.25, 1.145, .08, 2.55), (-.45, 1.072, .02, 2.55), (-.62, .965, -.08, 2.5), (-.76, .845, -.20, 2.45), (-.88, .735, -.32, 2.4), (-1.0, .610, -.45, 2.3), (-1.12, .455, -.60, 2.2), (-1.22, .300, -.78, 2.1), (-1.30, .175, -.92, 2.0), (-1.345, .105, -1.01, 2.0), (-1.366, .035, -1.07, 2.0)])
MID = lambda z: mono(z, *np.array([(1.75, -1.32), (1.38, -1.41), (.95, -1.455), (.70, -1.45), (.51, -1.405), (.32, -1.36), (.196, -1.345), (.05, -1.36), (-.15, -1.375), (-.45, -1.385), (-.62, -1.375), (-.80, -1.30), (-.93, -1.270), (-1.02, -1.262), (-1.18, -1.262), (-1.27, -1.235), (-1.32, -1.175), (-1.345, -1.11), (-1.366, -1.07)]).T)      # the line of brow, lips and chin without the nose
NOSE = table([(.32, 0, .10), (.20, .015, .10), (.07, .045, .095), (-.05, .105, .10), (-.18, .190, .11), (-.27, .240, .118), (-.325, .252, .12), (-.37, .215, .13), (-.42, .145, .14), (-.46, .100, .14), (-.52, .035, .13), (-.60, 0, .12)])
def lips(x, z): return np.exp(-(np.abs(x) / .25) ** 2.4) * (.050 * np.exp(-((z + .690) / .055) ** 2) - .030 * np.exp(-((z + .772) / .016) ** 2) + .035 * np.exp(-((z + .835) / .050) ** 2)) + .004
zz = np.interp(np.linspace(0, 1, nv), [0, .10, .34, .74, 1], [ZB, -1.30, -.60, .55, ZT]); u = np.linspace(-1, 1, nu); G = []
for z in zz:
    w, ye, pw = FT(np.array([z]))[0]; yf = float(MID(np.array([z]))[0]); t = u * np.pi / 2; e = 2 / pw; s = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e; c = np.abs(np.cos(t)) ** e; x = w * s; ax = np.abs(x); y = ye + (yf - ye) * c
    y += .16 * np.exp(-(np.abs(ax - .64) / .40) ** 3.2) * sm(-.12, .16, z) * sm(.72, .46, z)      # the sockets
    y -= .030 * np.exp(-((ax - .78) / .34) ** 2) * np.exp(-((z + .18) / .22) ** 2)                 # cheekbones
    d, sg = NOSE(np.array([z]))[0]; y -= d * np.exp(-(ax / sg) ** 1.7) + lips(x, z); y += .035 * np.exp(-((ax - .34) / .12) ** 2) * np.exp(-((z + .77) / .08) ** 2); G.append(np.stack([x, y, 0 * x + z], -1))
FACE = np.array(G); P = FACE.reshape(-1, 3); prox = lambda q: np.asarray(q) * V(1, 1, .8) - V(0, .35, 0)
def uvbox(b, x, y): return np.c_[(np.asarray(x) - b[0]) / (b[1] - b[0]), (np.asarray(y) - b[2]) / (b[3] - b[2])]
def skin(x, z):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); o = []
    for a, b in zip(x.ravel(), z.ravel()): j = int(np.clip(np.searchsorted(zz, b) - 1, 0, nv - 2)); k = (b - zz[j]) / (zz[j + 1] - zz[j]); o.append(np.interp(a, FACE[j, :, 0], FACE[j, :, 1]) * (1 - k) + np.interp(a, FACE[j + 1, :, 0], FACE[j + 1, :, 1]) * k)
    return np.array(o).reshape(x.shape)
ax = np.abs(P[:, 0]); C.add('Face', P, grid(nu, nv), 'Face', HEAD, uvbox(fb, P[:, 0], P[:, 2]), 'skin', .017 * (1 - .9 * np.exp(-(np.abs(ax - .64) / .50) ** 6) * sm(-.35, -.10, P[:, 2]) * sm(1.0, .8, P[:, 2])), nor=prox(P), centre=V(0, .5, 0))
f_ = C.parts[-1]; tn = normals(f_['P'], f_['T']); g_ = np.maximum(sm(.36, .56, ax), sm(-1.0, -1.12, P[:, 2]))[:, None]; f_['ON'] = nrm(f_['N'] * (1 - g_) + tn * g_)
# under the jaw
kk = [j for j in range(nv) if zz[j] < .55][::-1]; E0 = np.vstack([FACE[kk, 0], FACE[0, 1:-1], FACE[kk[::-1], -1]]); J = []
for t in np.linspace(0, 1, 9): q = E0 * (1 - t) + np.c_[E0[:, 0] * .45, np.maximum(E0[:, 1], -.35) * .3 + .32, np.full(len(E0), -.98)] * t; q[:, 2] += .10 * np.sin(t * np.pi) * sm(-.9, -.4, E0[:, 2]); J.append(q)
C.add('Jaw', np.vstack(J), grid(len(E0), 9), 'JawUnder', HEAD, None, 'skin', np.repeat([0, .012, .014, .014, .012, .010, .008, .006, 0], len(E0)), centre=V(0, .3, 0))
jl = [j for j in range(nv) if zz[j] < -.30][::-1]; JL = even(np.vstack([FACE[jl, 0], FACE[0, 1:-1:4], FACE[jl[::-1], -1]]), 161); jq = np.abs(np.linspace(-1, 1, 161)); C.tube('JawInk', JL + V(0, .012, -.004), np.interp(jq, [0, .5, .85, 1], [.013, .012, .008, .001]), np.interp(jq, [0, .5, .85, 1], [.013, .012, .008, .001]), 'JawLine', HEAD, 6)
neckw = W.ladder(V(0, 0, 1), ['chest', ((-2.5, -2.0), 'neck'), ((-1.7, -1.1), 'head')])
C.tube('Neck', [(0, .62, -2.9), (0, .58, -2.4), (0, .54, -1.9), (0, .53, -1.4), (0, .52, -.9), (0, .50, -.4)], [.80, .72, .665, .65, .66, .70], [.52, .52, .51, .51, .52, .55], 'NeckT', neckw, 30, line='skin', lw=np.repeat([.014, .014, .012, .012, .008, 0], 31))
# ---- lids, lashes, brows
cv = lambda L, x: (lambda q: np.interp(x, q[:, 0], q[:, 1]))(spline(L, 200)); EH = lambda L: [(float(hx(a)), float(hz(b))) for a, b in L]
SHUT = EH([(434, 612), (448, 621), (466, 628), (486, 631), (506, 629), (524, 622), (540, 612), (554, 600)]); HAPPY = EH([(436, 618), (450, 606), (466, 599), (484, 596), (502, 598), (520, 604), (536, 612), (548, 619)])
for s in (-1, 1):
    a = np.linspace(float(hx(429)), float(hx(562)), 40); top = cv(EH([(427, 612), (437, 600), (450, 589), (466, 580), (484, 574), (504, 571), (524, 573), (545, 580), (564, 586)]), a); low = cv(EH([(427, 616), (440, 622), (462, 636), (484, 638), (505, 637), (524, 632), (540, 622), (553, 608), (564, 596)]), a)
    on = lambda a, z, off: np.c_[s * a, skin(s * a, z) - off, z]; roll = lambda p_, q_, off, n: np.vstack([on(a, p_ * (1 - k) + q_ * k, off + .016 * math.sin(math.pi * k)) for k in np.linspace(0, 1, n)]); c0, c1 = cv(SHUT, a), cv(HAPPY, a); wk = 'wink' if s > 0 else 'winkR'
    for nm, e_, off, n in (('Lid', top, .014, 10), ('Lid2', low, .012, 5)): b_, j_ = roll(e_, c0, off, n), roll(e_, c1, off, n); r_ = np.vstack([on(a, e_, -.05)] * n); C.add(f'{nm}{s}', r_, grid(40, n), 'Lid', HEAD, uvbox(fb, b_[:, 0], b_[:, 2]), nor=prox(b_), morph={'blink': b_, 'joy': j_, wk: j_}, fix=False)
    lx = np.linspace(float(hx(434)), float(hx(558)), 28); wd = np.interp(np.linspace(0, 1, 28), [0, .2, .5, .8, .93, 1], [.05, .6, 1, 1.1, .8, .05]); tp_ = np.interp(np.linspace(0, 1, 28), [0, .75, 1], [.034, .034, .014]); led = lambda z, th: np.concatenate([on(lx, z + q * wd * th, b) for q, b in ((1, .012), (1, tp_), (-.7, tp_), (-.7, .012))]); r_ = np.concatenate([on(lx, cv([(q_, w_) for q_, w_ in zip(a, top)], lx), -.05)] * 4); J_ = led(cv(HAPPY, lx), .030); C.add(f'Lash{s}', r_, grid(28, 4), 'Lash', HEAD, morph={'blink': led(cv(SHUT, lx), .030), 'joy': J_, wk: J_})
    bxs = np.linspace(float(hx(428)), float(hx(548)), 24); bzs = cv(EH([(426, 556), (440, 548), (458, 541), (480, 535), (505, 533), (528, 533), (550, 537)]), bxs); bw = np.interp(np.linspace(0, 1, 24), [0, .12, .35, .7, 1], [.25, .85, 1, .7, .06]) * .024; br = lambda dz: np.vstack([on(bxs, bzs + dz + q * bw, .010) for q in (1, -1)]); C.add(f'Brow{s}', br(0), grid(24, 2), 'Brow', HEAD, nor=prox(br(0)), morph=dict(angry=br(np.linspace(-.13, .03, 24)), lift=br(.07)))
# ---- mouth shapes
q = np.linspace(-1, 1, 25); zM = float(hz(775)); hide = lambda n: np.vstack([np.c_[q * .05, skin(q * .05, zM) + .06, zM + 0 * q]] * n)
def lens(w, z0, up, dn, off, n=8, f=(0, 1)): return np.vstack([np.c_[q * w, skin(q * w, z) - off, z] for k in np.linspace(*f, n) for z in [z0 + up * q * q - dn * k * np.sqrt(np.maximum(0, 1 - q * q)) ** .8]])
SH = dict(laugh=(.27, zM + .03, .035, .25), oh=(.13, zM + .03, -.04, .17), grin=(.30, zM + .01, .055, .10)); C.add('MouthHole', hide(8), grid(25, 8), 'MouthIn', HEAD, nor=prox(hide(8)), morph={k: lens(*v, .012) for k, v in SH.items()}, fix=False)
C.add('Tongue', hide(4), grid(25, 4), 'Tongue', HEAD, nor=prox(hide(4)), morph=dict(laugh=lens(.20, zM - .06, 0, .15, .016, 4, (.2, 1)), oh=lens(.09, zM - .04, 0, .09, .016, 4, (.2, 1))), fix=False); C.add('Teeth', hide(4), grid(25, 4), 'Teeth', HEAD, nor=prox(hide(4)), morph=dict(laugh=lens(.24, zM + .027, .033, .055, .018, 4), grin=lens(.28, zM + .005, .055, .085, .018, 4)), fix=False)
def rim(w, z0, up, dn, th): t = np.linspace(0, 2 * np.pi, 50); x = np.cos(t); hi = z0 + up * x * x; z = np.where(np.sin(t) > 0, hi, hi - dn * np.sqrt(np.maximum(0, 1 - x * x)) ** .8); return np.vstack([np.c_[x * w, skin(x * w, z) - .020, z + o * np.where(np.sin(t) > 0, 1, -1)] for o in (0, th)])
r0 = np.vstack([np.c_[0 * np.ones(50), np.full(50, skin(0, zM) + .06), np.full(50, zM)]] * 2); C.add('MouthRim', r0, grid(50, 2), 'Lash', HEAD, nor=prox(r0), morph={k: rim(*v, .013) for k, v in SH.items()}, fix=False)
# ---- ears: thin shells beside the head, read off her side view
eo = spline(np.array([(312, 640), (318, 600), (338, 568), (362, 557), (388, 572), (398, 606), (392, 645), (374, 682), (350, 708), (326, 708), (314, 690), (312, 640)], float), 56)[:-1]; ey, ez = hy(eo[:, 0]), hz(eo[:, 1]); ec = V(ey.mean(), ez.mean())
for s in (-1, 1):
    R_, U_ = [], []
    for k, l in ((0, .00), (.35, .02), (.62, .05), (.84, .10), (.95, .11), (1, .08), (1, 0), (.9, -.08)):
        y, z = ec[0] + (ey - ec[0]) * k, ec[1] + (ez - ec[1]) * k; x = 1.25 + .30 * (y - .02) + .05 * (z - .1) + l; R_.append(np.c_[s * x, y, z]); U_.append(np.c_[(y - ey.min()) / np.ptp(ey), (z - ez.min()) / np.ptp(ez)])
    C.add(f'Ear{s}', np.vstack(R_), grid(55, 8, True), 'Ear', HEAD, np.vstack(U_), 'skin', np.repeat([0, 0, 0, .008, .012, .014, .012, .006], 55), centre=V(s * 1.0, .32, .1))
# ================================================================ hair
R.chain('tail', TAILC, HEAD, kind='lock')
pg = np.unique(np.round(np.r_[np.linspace(-180, 180, 121), np.linspace(68, 114, 47), -np.linspace(68, 114, 47)], 3)); nphi = len(pg); ph, vv = np.meshgrid(pg, np.r_[0, .01, .03, .06, np.linspace(.10, 1, 34)]); zc = 2.845 + (EDGE(ph) - 2.845) * vv; q3 = cap(ph, zc); t_ = .05 * sm(1, .93, vv); q3 = cap(ph, zc, t_ - .05); C.add('Cap', q3.reshape(-1, 3), grid(nphi, 38), 'Cap', HEAD, np.c_[(ph.ravel() + 180) / 360, 1 - vv.ravel()], 'hair', .022 * sm(1.0, .9, vv.ravel()), centre=V(0, .35, .6))
zi = np.where(np.abs(ph) > 88, 2.5 + (EDGE(ph) + .02 - 2.5) * vv, 2.5 + (np.maximum(EDGE(ph), .3) - 2.5) * vv); C.add('CapIn', cap(ph, zi, -.12).reshape(-1, 3), grid(nphi, 38), 'HairIn', HEAD, centre=V(0, .35, .6))
for s in (-1, 1):
    for nm, z0, z1, mt in (('Mastoid', .22, -1.0, 'Skin'), ('EarHair', 1.0, .20, 'HairIn')): of_ = -.22 if nm == 'Mastoid' else -.34; p_, z_ = np.meshgrid(np.linspace(74, 132, 20), np.linspace(z0, z1, 14)); C.add(f'{nm}{s}', cap(p_ * s, z_, of_).reshape(-1, 3), grid(20, 14), mt, HEAD, centre=V(0, .35, 0))
def sheet(name, A, B, depth, mat='Lock0', w8=HEAD, n=30, k=7, bulge=.05, off=0., lw=.014, back=True, uvk=(0, 1), line='hair'):
    """A lock between two edges drawn in the front view (units, x and z); depth(x, z) lays it out in space."""
    a, b = even(spline(np.array(A, float), 80), n), even(spline(np.array(B, float), 80), n); f = np.linspace(0, 1, k); X = a[:, None] * (1 - f[None, :, None]) + b[:, None] * f[None, :, None]; x, z = X[..., 0], X[..., 1]; Y = depth(x, z); wd = np.linalg.norm(a - b, axis=1)[:, None]; r = np.minimum(1, wd / .25); Y = Y - off * (1 - .7 * sm(1.75, 2.35, z)) - bulge * r * (1 - (2 * f[None] - 1) ** 2)
    P = np.stack([x, Y, z], -1); uv = np.stack(np.broadcast_arrays(f[None], 1 - np.linspace(0, 1, n)[:, None] * uvk[1]), -1); T = tris(grid(k, n)); Pb = P + V(0, .035, 0) * r[..., None]; Q = np.vstack([P.reshape(-1, 3), Pb.reshape(-1, 3)]); T2 = T[:, ::-1] + n * k; fn = np.cross(P.reshape(-1, 3)[T[:, 1]] - P.reshape(-1, 3)[T[:, 0]], P.reshape(-1, 3)[T[:, 2]] - P.reshape(-1, 3)[T[:, 0]]); m_ = P.reshape(-1, 3)[T].mean(1) - V(0, .4, .5)
    if np.sum(fn * m_) < 0: T, T2 = T[:, ::-1], T2[:, ::-1]
    L_ = lw * np.clip(np.tile(np.repeat(wd[:, 0] / .10, k), 2), .3, 1); return C.add(name, Q, np.vstack([T, T2]), mat, w8, np.tile(uv.reshape(-1, 2), (2, 1)), line, L_, fix=False)
def low(y, x, z):      # towards the parting the locks lie down on the combed hair
    w, yf, _ = np.moveaxis(CAP(np.clip(z, -1, 2.84).ravel()).reshape(z.shape + (3,)), -1, 0); c = YC - (YC - yf) * np.maximum(0, 1 - np.minimum(1, np.abs(x) / w) ** 1.72) ** (1 / 1.72); k = sm(1.75, 2.35, z); return y * (1 - k) + np.maximum(y, c - .05) * k
def YR(x, z):      # the big sweep over her right brow
    y = np.interp(x, [-2.1, -1.9, -1.7, -1.45, -1.2, -.9, -.55, -.2, .1, .3, .5], [-.40, -.54, -.74, -1.00, -1.26, -1.50, -1.68, -1.74, -1.65, -1.50, -1.24]); return low(y + .62 * sm(1.5, 2.6, z) ** 1.3, x, z) + .16 * sm(1.0, 0, z) * sm(-1.4, -.6, x) + .50 * sm(.7, -.3, z) * sm(-1.15, -1.7, x)
def YL(x, z):      # the small one over her left temple
    y = np.interp(x, [.35, .5, .75, 1.0, 1.2, 1.35, 1.5], [-1.32, -1.32, -1.28, -1.08, -.80, -.52, -.18]); return low(y + .45 * sm(1.6, 2.3, z) ** 1.3, x, z) + .10 * sm(.6, -.3, z)
A_ = [H_(L) for L in ([(460, 372), (462, 325), (440, 285), (395, 258), (340, 252), (285, 268), (232, 306), (185, 356), (148, 412), (120, 470), (100, 522), (70, 553)],
     [(460, 372), (448, 322), (414, 290), (368, 278), (318, 292), (264, 328), (215, 376), (172, 432), (138, 492), (104, 560), (60, 615)],
     [(458, 372), (436, 330), (400, 312), (354, 316), (306, 346), (260, 392), (216, 446), (180, 502), (150, 552), (118, 600), (78, 640)],
     [(452, 376), (424, 346), (388, 344), (348, 372), (308, 416), (268, 466), (234, 516), (203, 560), (172, 602), (140, 642), (104, 672)],
     [(440, 386), (412, 372), (384, 394), (352, 434), (320, 478), (284, 516), (246, 552), (212, 584), (184, 614), (156, 646)],
     [(428, 398), (408, 398), (386, 420), (358, 462), (330, 504), (296, 538), (262, 560), (232, 578), (204, 604), (178, 640)])]
for i in range(5):
    a, b = [even(spline(np.array(q), 60), 24) for q in A_[i:i + 2]]; n_ = len(a); g = sm(.72, 1, np.linspace(0, 1, n_))[:, None]; tip = b[-1]
    if i < 4: a = a * (1 - g) + (b + (a - b) * .45 * (1 - g)) * g; b = b + (b - a) * .22 * (1 - g)
    else: m_ = (a + b) / 2; g = sm(.55, 1, np.linspace(0, 1, n_))[:, None]; a, b = a + (m_ - a) * g, b + (m_ - b) * g
    sheet(f'Sweep{i}', a, b, YR, off=.10 - .025 * i, uvk=(0, 1), mat=f'Lock{i % 3}')
B_ = [H_(L) for L in ([(458, 372), (470, 338), (500, 322), (540, 332), (576, 362), (600, 410), (612, 470), (612, 530), (604, 590), (580, 650), (520, 712)],
     [(458, 372), (474, 346), (498, 346), (524, 374), (548, 418), (566, 470), (576, 526), (578, 576), (574, 622), (560, 656), (532, 686)],
     [(462, 380), (474, 372), (490, 382), (508, 410), (526, 450), (540, 496), (549, 540), (554, 580), (558, 616), (556, 640), (548, 664)])]
for i in range(2):
    a, b = [even(spline(np.array(q), 60), 24) for q in B_[i:i + 2]]; g = sm(.70, 1, np.linspace(0, 1, len(a)))[:, None]; b = b * (1 - g) + (a + (b - a) * .3 * (1 - g)) * g if i == 0 else b; a = a * (1 - g) + (b + (a - b) * .3 * (1 - g)) * g if i else a; sheet(f'Wing{i}', a, b, YL, off=.09 - .03 * i, mat=f'Lock{i + 1}')
sheet('Wing2', H_([(520, 440), (538, 500), (543, 560), (546, 600)]), H_([(528, 440), (546, 500), (549, 560), (547, 600)]), YL, off=-.02, k=3, bulge=.01, lw=.006); sheet('Loose', H_([(421, 398), (424, 440), (411, 500), (376, 556), (338, 603)]), H_([(432, 398), (433, 442), (419, 504), (381, 560), (339, 604)]), lambda x, z: skin(x, np.minimum(z, 1.7)) - .16 - .10 * sm(.5, 1.6, z), k=3, bulge=.02, lw=.008, uvk=(0, 1))
# the side of the sweep: one broad lock from the parting over her temple; it lies on the combed hair, so that no skin shows behind the fringe from her right
def side(y, z, off):
    w, yf, _ = np.moveaxis(CAP(np.clip(z, -.9, 2.84).ravel()).reshape(z.shape + (3,)), -1, 0); q = np.clip(np.abs(y - YC) / np.where(y < YC, YC - yf, 2.2), 0, .995); return -(w * (1 - q ** 1.72) ** (1 / 1.72) + off)
def temple(name, A, B, off, n=34, k=11, mat='Lock1', ends=None, lw=.014):
    a, b = even(spline(np.array(A, float), 90), n), even(spline(np.array(B, float), 90), n); f = np.linspace(0, 1, k)[None, :, None]; Q = a[:, None] * (1 - f) + b[:, None] * f; X = side(Q[..., 0], Q[..., 1], off * (1 - .9 * np.abs(2 * f[..., 0] - 1) ** 4)); P = np.stack([X, Q[..., 0], Q[..., 1]], -1); C.add(name, P.reshape(-1, 3), grid(k, n), mat, HEAD, np.stack(np.broadcast_arrays(f[..., 0], 1 - np.linspace(0, 1, n)[:, None]), -1).reshape(-1, 2), 'hair', lw, centre=V(0, YC, .5))
temple('Temple0', [(-.95, 2.30), (-.70, 1.95), (-.42, 1.40), (-.30, .80), (-.28, .25), (-.34, -.40)], [(-1.05, 2.28), (-1.12, 1.70), (-1.08, 1.10), (-.98, .60), (-.78, .10), (-.36, -.42)], .13)
for i_, (a_, b_) in enumerate(((V(-.62, .30), V(-.50, -.52)), (V(-.74, .44), V(-.70, -.34)))):      # its ends: short wedges, the hindmost longest
    d_ = V(.13, .02); temple(f'Tip{i_}', [a_ + d_ + V(0, .5), a_ + d_, a_ * .45 + b_ * .55 + d_ * .7, b_], [a_ - d_ + V(-.06, .5), a_ - d_, a_ * .45 + b_ * .55 - d_ * .5, b_ - V(.004, .012)], .16 + .03 * i_, k=7, n=22, mat='Lock' + str(i_), lw=.010)
# the two long locks before her ears
for s in (-1, 1):
    S = 'L' if s > 0 else 'R'; c_ = V(s, 1, 1) * spline([cap(56, 1.25, -.34), cap(59, .85, -.24), cap(62, .42, -.05), cap(64.5, .0, .05), (1.215, -.36, -.55), (1.225, -.36, -1.3), (1.27, -.52, -2.1), (1.30, -1.08, -2.75), (1.18, -1.66, -3.45), (.82, -2.10, -4.0)], 46); R.chain('front_' + S, [c_[i] for i in (10, 18, 26, 34, 45)], HEAD, kind='lock'); w8 = W.chain('front_' + S, (.1, .9), W.one(HEAD))
    out = np.array([nrm(V(s * .9, -.55, 0)) * (1 - k) + nrm(V(s * .35, -1, .25)) * k for k in sm(.55, .9, np.linspace(0, 1, 46))]); P_, F_, uv_ = strand(c_, .245, .10, out, np.interp(np.linspace(0, 1, 46), [0, .10, .20, .32, .6, .76, .88, 1], [.05, .30, .62, .84, .92, .92, .52, .03]), 10, .5); C.add('Front' + S, P_, F_, 'LockS', w8, np.c_[uv_[:, 0], 1 - uv_[:, 1]], 'hair', .014)
    for j, (dx, dy, dz, w_, k0, e_) in enumerate(((.24, .16, .10, .085, .45, 1), (-.17, .06, .22, .10, .55, .97), (.10, -.03, .42, .09, .60, .93), (.34, .24, .55, .05, .40, .92))):      # its end falls apart into thin wisps
        k = np.linspace(0, 1, 46); d_ = np.stack([np.interp(k * e_, k, c_[:, q]) for q in range(3)], 1) + np.outer(sm(k0, 1, k) ** 1.3, V(s * dx, dy, 0)); P_, F_, uv_ = strand(d_, w_, .05, out, np.interp(k, [0, .15, .35, .7, .86, 1], [.02, .3, .8, 1, .6, .02]), 6, .5); C.add(f'FrontB{j}' + S, P_, F_, 'LockS', w8, np.c_[uv_[:, 0], 1 - uv_[:, 1]], 'hair', .010)
# short ends at the nape
for i, a in enumerate(np.r_[np.arange(112, 178, 9.5), 360 - np.arange(112, 178, 9.5), 180]):
    e = float(EDGE(a)); p0, p1 = cap(a, e + .70, -.09), cap(a, e + .06, -.012); d = nrm(p1 - p0); h_ = (i * .618) % 1; ln = .20 + .26 * h_ + .16 * (h_ > .8); c_ = spline([p0, p1, p1 + d * ln * .5 + V(0, .02, 0), p1 + d * ln + V(0, .09, 0)], 10); P_, F_, uv_ = strand(c_, .060 if h_ < .8 else .040, .018, nrm((p1 - V(0, YC, p1[2]))), [.3, 1, .55, .02], 5); C.add(f'Nape{i}', P_, F_, 'HairS', HEAD, uv_, 'hair', .004)
# ---- bun
bc = V(0, 1.49, 2.86); a_, b_ = np.meshgrid(np.linspace(0, 2 * np.pi, 61), np.linspace(.02, 1, 26)); ba = nrm(V(0, .80, -.60)); bs = V(1, 0, 0); bt = np.cross(ba, bs); f_ = 1 + .065 * np.abs(np.cos(a_ * 2.5 + 4.2 * b_)) ** .45 * sm(0, .3, np.sin(b_ * np.pi)); D_ = (np.cos(b_ * np.pi)[..., None] * ba + np.sin(b_ * np.pi)[..., None] * (np.cos(a_)[..., None] * bs + np.sin(a_)[..., None] * bt)); C.add('Bun', (bc + D_ * V(.82, .87, .81) * f_[..., None]).reshape(-1, 3), grid(61, 26), 'Bun', HEAD, np.c_[a_.ravel() / 2 / np.pi, 1 - b_.ravel()], 'hair', .020, centre=bc)
for i in range(3):      # the hair wound round its foot: three strands laid round each other
    t = np.linspace(0, 2 * np.pi, 91); q_ = 4 * t + i * 2.0944; r_, d_ = .50 + .075 * np.cos(q_), .76 + .080 * np.sin(q_); C.tube(f'BunWrap{i}', bc + ba * d_[:, None] + (np.cos(t) * r_)[:, None] * bs + (np.sin(t) * r_)[:, None] * bt, .092, .092, 'HairS', HEAD, 8, caps=False, side=np.tile(ba, (91, 1)), line='hair', lw=.012)
C.tube('BunRoot', [bc - AX * .95, bc - AX * .55, bc - AX * .2], [.62, .70, .74], [.62, .70, .74], 'HairS', HEAD, 28, side=V(1, 0, 0))
# ---- the tail: a full body with loose locks over it
tw = W.chain('tail', (.05, .7), W.one(HEAD)); TC = spline(np.array(TAILC), 60); q_ = np.linspace(0, 1, 60); TX = np.interp(q_, [0, .06, .2, .45, .7, .85, .95, 1], [.36, .50, .76, .96, .96, .62, .20, .02]); TY = np.interp(q_, [0, .06, .2, .45, .7, .85, .95, 1], [.28, .38, .50, .70, .76, .50, .16, .02])
C.tube('Tail', TC, TX, TY, 'Tail', tw, 32, line='hair', lw=.018)
TXs, TYs = np.interp(q_, [0, .06, .2, .45, .7, .85, 1], [.36, .50, .76, .96, 1.0, .86, .50]), np.interp(q_, [0, .06, .2, .45, .7, .85, 1], [.28, .38, .50, .70, .80, .70, .42])
for i, (a, w_, e_) in enumerate(((90, .30, 1.0), (60, .26, .93), (120, .26, .97), (28, .22, .86), (152, .22, .90), (0, .18, .80), (180, .18, .84), (-40, .18, .91), (-140, .18, .88), (75, .14, 1.03), (106, .14, .955), (12, .15, .94), (168, .15, .97), (-90, .20, .95), (45, .12, .985), (135, .12, .82))):      # degrees: 90 is outside (behind her), 0 her left. Every one ends in a point of its own
    k = np.linspace(0, 1, 44); km = np.minimum(1, k * e_); c0 = np.stack([np.interp(km, q_, TC[:, j]) for j in range(3)], 1) + np.outer(np.maximum(0, k * e_ - 1), V(0, -.5, -9)); rx, ry = np.interp(km, q_, TXs), np.interp(km, q_, TYs); T_ = nrm(np.gradient(c0, axis=0)); sd = V(1, 0, 0); bk = np.cross(T_, sd) * -1; bk = bk * np.sign(bk[:, 1:2]); g = math.radians(a) + .22 * np.sin(k * 3.2 + i * 1.7) * k; c_ = c0 + np.outer(rx * np.cos(g) * .93, sd) + bk * (ry * np.sin(g) * .93)[:, None]; o_ = nrm(np.outer(np.cos(g), sd) + bk * np.sin(g)[:, None]); P_, F_, uv_ = strand(c_, w_, .07, o_, np.interp(k, [0, .1, .3, .6, .75, .88, 1], [.45, .7, 1, .95, .78, .46, .02]), 8); C.add(f'TailL{i}', P_, F_, 'TailI' if a < 0 else 'LockS', tw, np.c_[uv_[:, 0], 1 - uv_[:, 1]], 'hair', .012)
# ---- silver band, pin, blossoms, knot, ribbons
band = spline(np.array([(-.70, 1.98, 2.02), (-.90, 1.45, 2.30), (-.84, .92, 2.58), (-.50, .56, 2.80), (0, .44, 2.88), (.50, .56, 2.80), (.84, .92, 2.58), (.90, 1.45, 2.30), (.70, 1.98, 2.02)]), 73); bn = nrm(band - V(0, 1.45, 2.40)); bn = nrm(bn - AX * (bn @ AX)[:, None]); k = np.linspace(-1, 1, 73); hh = .30 * np.interp(np.abs(k), [0, .5, .8, 1], [1, .9, .62, .30]) * (.80 + sum(h_ * np.exp(-((k - c0_) / w0_) ** 2) for c0_, h_, w0_ in ((-.80, .30, .07), (-.55, .38, .10), (-.27, .22, .07), (-.02, .55, .13), (.24, .26, .06), (.48, .42, .10), (.76, .30, .08)))); rows = [(-.35, .02), (-.35, .07), (.0, .10), (.6, .10), (1.0, .06), (1.0, -.02)]
C.add('Band', np.concatenate([band + AX * (hh * a + .02)[:, None] + bn * b for a, b in rows]), grid(73, 6), 'Filigree', HEAD, np.c_[np.tile((k + 1) / 2, 6), np.repeat([0, .1, .4, .8, 1, 1], 73)], 'dark', .012, centre=V(0, 1.45, 2.45))
def twig(name, L, r, w8=HEAD): c_ = spline(np.array(L, float), 40); kn = 1 + .20 * np.sin(np.linspace(0, 23, 40)) ** 8; C.tube(name, c_, np.array(np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(r)), r)) * kn, np.array(np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(r)), r)) * kn, 'Silver', w8, 8, line='dark', lw=.010); C.ball(name + 'E', c_[-1], r[-1] * 1.5, 'Silver', w8, 10, 7, line='dark', lw=.010)
pn = spline(np.array([(-.70, 1.1, 2.80), (-.95, 1.22, 2.71), (-1.12, 1.28, 2.69), (-1.25, 1.32, 2.73), (-1.32, 1.34, 2.82)]), 30); C.tube('Pin', pn, np.interp(np.linspace(0, 1, 30), [0, .4, .7, 1], [.06, .085, .10, .035]), np.interp(np.linspace(0, 1, 30), [0, .4, .7, 1], [.06, .085, .10, .035]), 'Silver', HEAD, 10, line='dark', lw=.010); twig('Branch', [(.62, .92, 2.86), (.92, 1.0, 3.02), (1.2, 1.16, 3.12), (1.42, 1.32, 3.30), (1.75, 1.55, 3.48), (2.23, 1.85, 3.78)], [.080, .072, .060, .052, .046, .042]); twig('BranchB', [(.80, 1.0, 2.70), (1.15, 1.22, 2.60), (1.5, 1.45, 2.47), (1.85, 1.72, 2.36), (2.16, 1.95, 2.22)], [.055, .050, .050, .046, .050]); twig('Spur1', [(1.30, 1.22, 3.14), (1.40, 1.28, 3.04), (1.48, 1.30, 2.98)], [.026, .020, .018]); twig('Spur2', [(1.55, 1.42, 3.36), (1.60, 1.42, 3.50), (1.61, 1.40, 3.60)], [.026, .020, .018]); twig('Spur3', [(1.72, 1.52, 3.46), (1.86, 1.55, 3.38), (1.95, 1.56, 3.32)], [.026, .020, .018])
def blossom(name, c, n, r, w8=HEAD, open_=1., up=V(0, 0, 1), spin=0.):
    """Five round petals and a heart of stamens. open_ 0: a closed bud."""
    n = nrm(n); a = nrm(np.cross(up, n)); b = np.cross(n, a); c = np.asarray(c, float)
    if open_ < .3: C.ball(name, c, r, 'BudS', w8, 20, 14, line='red', lw=.010); return
    P, F, U = [], [], []; m = 10
    for i in range(5):
        t0 = math.radians(90 + spin + 72 * i); d = a * math.cos(t0) + b * math.sin(t0); s_ = np.cross(n, d); g = []
        for v_ in np.linspace(0, 1, m):
            for u_ in np.linspace(-1, 1, m): wd = .64 * max(.10, math.sqrt(max(0, 1 - ((v_ - .58) / .46) ** 2))); g.append(c + d * r * (.06 + .94 * v_ * 1) + s_ * r * wd * u_ + n * r * (.05 + .44 * v_ ** 2 * open_ + .26 * u_ * u_ - .02 * i % 2 * .1)); U.append(((u_ + 1) / 4, v_))
        F += [tuple(j + len(P) for j in f) for f in grid(m, m)]; P += g
    P = np.array(P); T = tris(F); T = np.vstack([T, T[:, ::-1] + len(P)]); P2 = np.vstack([P, P - n * r * .15]); C.add(name, P2, T, 'Petal', w8, np.tile(np.array(U), (2, 1)), 'red', .010, fix=False, nor=nrm(np.vstack([n * 1.0 + (P - c) / r * .5, -n + (P - c) / r * .5]))); t = np.linspace(0, 2 * np.pi, 13)[:-1]; D = np.vstack([[c + n * r * .17], [c + n * r * .13 + (a * math.cos(q) + b * math.sin(q)) * r * .30 for q in t]]); C.add(name + 'H', D, [(0, i + 1, (i + 1) % 12 + 1) for i in range(12)], 'Petal', w8, np.vstack([[.75, .5], np.c_[.75 + .235 * np.cos(t), .5 + .47 * np.sin(t)]]), nor=np.tile(n, (13, 1)), centre=c - n)
for i, (c_, r, n) in enumerate((((1.61, 1.36, 3.64), .185, (.10, -1, .15)), ((1.97, 1.52, 3.30), .180, (.35, -1, -.05)), ((1.48, 1.24, 2.97), .165, (.2, -1, -.1)), ((1.06, .86, 2.64), .21, (.45, -1, .05)))): blossom(f'Bloom{i}', c_, n, r, spin=i * 17)
for i, (c_, r) in enumerate((((1.02, 1.04, 3.20), .115), ((1.53, 1.44, 2.26), .135), ((1.80, 1.66, 2.50), .10), ((1.90, 1.62, 3.72), .05))): blossom(f'Bud{i}', c_, V(0, -1, 0), r, open_=0)
RIB = [([(.80, 1.45, 2.44), (1.26, 1.72, 1.8), (1.52, 2.0, .7), (1.68, 2.25, -1.4), (1.76, 2.6, -3.6), (1.72, 3.0, -5.6), (1.62, 3.2, -7.2)], .085), ([(.42, 1.62, 2.52), (.66, 1.92, 2.28), (1.02, 2.2, 1.7), (1.28, 2.55, .5), (1.38, 2.95, -1.4), (1.52, 3.4, -3.6), (1.50, 3.9, -6.0), (1.38, 4.2, -7.8)], .085), ([(-.06, 1.75, 2.45), (-.10, 2.16, 2.26), (-.14, 2.62, 1.6), (-.16, 3.12, .2), (-.15, 3.65, -2.0), (-.14, 4.2, -4.4), (-.16, 4.62, -6.6), (-.18, 4.80, -8.0)], .085), ([(-.36, 1.62, 2.52), (-.55, 1.95, 2.28), (-.74, 2.34, 1.7), (-.80, 2.86, .3), (-.80, 3.38, -2.0), (-.84, 3.96, -4.4), (-.90, 4.45, -6.4), (-.95, 4.7, -7.8)], .085)]
for i, (L, w_) in enumerate(RIB):
    c_ = spline(np.array(L), 40)
    if i > 1: j_ = np.argsort(TC[:, 2]); bx_ = np.interp(c_[:, 2], TC[j_, 2], TX[j_]); c_[:, 1] = np.maximum(c_[:, 1], np.interp(c_[:, 2], TC[j_, 2], TC[j_, 1] + TYs[j_]) + .16 * sm(2.35, 1.9, c_[:, 2]))
    R.chain(f'rib{i}', [c_[j] for j in (3, 10, 18, 27, 39)], HEAD, kind='lock'); T_ = nrm(np.gradient(c_, axis=0)); o_ = nrm(V(.55 if i == 0 else 0, 1, .3)); sd = nrm(np.cross(o_, T_)); tw_ = np.sin(np.linspace(0, 5, 40) + i) * .5; sd = nrm(sd * np.cos(tw_)[:, None] + np.cross(T_, sd) * np.sin(tw_)[:, None]); C.tube(f'Ribbon{i}', c_, w_ * np.interp(np.linspace(0, 1, 40), [0, .2, 1], [.7, 1, 1.15]), .012, 'Ribbon', W.chain(f'rib{i}', (.05, .7), W.one(HEAD)), 6, side=sd, p=5, line='red', lw=.008)
for i, L in enumerate(([(.55, 1.2, 2.6), (.85, 1.05, 2.72), (1.05, .92, 2.62)], [(.6, 1.45, 2.44), (.9, 1.2, 2.45), (1.06, .95, 2.6)], [(1.06, .95, 2.6), (1.15, 1.05, 2.4), (1.05, 1.2, 2.25)])): C.tube(f'KnotT{i}', spline(np.array(L), 14), [.05, .11, .05], .03, 'Ribbon', HEAD, 8, side=V(0, -.4, 1), line='red', lw=.010)
