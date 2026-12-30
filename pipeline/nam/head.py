# face, ears, neck and the skull under the hair (run inside build.py)
HEAD = 'head'; FACE = face(); nv, nu = FACE.shape[:2]; P = FACE.reshape(-1, 3); fb = (-1.6, 1.6, -1.6, 1.6); prox = lambda q: np.asarray(q) * V(1, 1, .8) - V(0, .35, 0)
def uvbox(b, x, y): return np.c_[(np.asarray(x) - b[0]) / (b[1] - b[0]), (np.asarray(y) - b[2]) / (b[3] - b[2])]
from scipy.interpolate import LinearNDInterpolator
_k = (P[:, 1] < -.30); _S = LinearNDInterpolator(P[_k][:, [0, 2]], P[_k][:, 1])
def skin(x, z):
    """Depth of the face surface at (x, z)."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.nan_to_num(_S(x, z), nan=-.4)
ax = np.abs(P[:, 0]); C.add('Face', P, grid(nu, nv), 'Face', HEAD, uvbox(fb, P[:, 0], P[:, 2]), 'skin', .016 * (1 - .9 * np.exp(-(np.abs(ax - .62) / .355) ** 8) * sm(-.35, -.10, P[:, 2]) * sm(1.0, .8, P[:, 2])) * sm(.24, .02, P[:, 1]) * np.where(P[:, 2] < -.45, sm(1, 3, np.minimum(np.minimum(np.tile(np.arange(nu), nv), np.tile(np.arange(nu)[::-1], nv)), np.repeat(np.arange(nv), nu) * 1. + 3 * sm(.10, .05, ax))), 1) * (1 - .45 * np.exp(-(ax / .26) ** 4) * sm(-.40, -.48, P[:, 2]) * sm(-1.30, -1.20, P[:, 2])), nor=prox(P), centre=V(0, .5, 0))
f_ = C.parts[-1]; tn = normals(f_['P'], f_['T']); g_ = np.maximum(np.maximum(sm(.36, .56, ax), sm(-1.0, -1.12, P[:, 2])), sm(.36, .24, ax) * sm(.95, .60, P[:, 2]))[:, None]; f_['ON'] = nrm(f_['N'] * (1 - g_) + tn * g_)
# a short line under the tip of the nose, that shows only when she turns
nz_ = np.linspace(-.33, -.50, 16); ny_ = skin(0, nz_); nk = .017 * np.sin(np.pi * np.linspace(.12, 1, 16)) ** .8; C.add('NoseInk', np.vstack([np.c_[0 * nz_, ny_ + .01, nz_], np.c_[0 * nz_, ny_ - nk, nz_ - nk * .6]]), grid(16, 2), 'JawLine', HEAD)
f_['lw'] = f_['lw'] * (1 - sm(.93, .84, -tn[:, 1] / np.maximum(np.hypot(tn[:, 0], tn[:, 1]), 1e-6)) * sm(.30, .22, ax) * sm(-.50, -.42, P[:, 2]) * sm(.75, .60, P[:, 2]))      # no ink along the bridge before the nose stands out against what is behind it
# under the jaw, and its ink from ear to ear
e_ = [j for j in range(nv) if FACE[j, -1, 2] < .5][::-1]; E0 = np.vstack([FACE[e_, 0], FACE[0, 1:-1], FACE[e_[::-1], -1]]); J = []
for t in np.linspace(0, 1, 13): q = E0 * (1 - t) + np.c_[E0[:, 0] * .45, np.maximum(E0[:, 1], -.35) * .3 + .32, np.maximum(-.98, E0[:, 2] + .12)] * t; q[:, 2] += .22 * np.sin(t * np.pi); J.append(q)
C.add('Jaw', np.vstack(J), grid(len(E0), 13), 'JawUnder', HEAD, None, 'skin', 0, centre=V(0, .3, 0))
jl = [j for j in range(nv) if FACE[j, -1, 2] < -.60][::-1]; JL = even(np.vstack([FACE[jl[:-1], 0], FACE[0, nu // 2:nu // 2 + 1], FACE[jl[:-1][::-1], -1]]), 181); JL[:, 0] = (JL[:, 0] - JL[::-1, 0]) / 2
for _ in range(5): JL[1:-1] = (JL[:-2] + 2 * JL[1:-1] + JL[2:]) / 4
JL = even(JL, 181); jq = np.abs(np.linspace(-1, 1, 181)); C.tube('JawInk', JL + np.c_[0 * jq, .010 - .014 * sm(.30, .05, jq), 0 * jq - .003], np.interp(jq, [0, .5, .85, 1], [.013, .012, .010, .001]), np.interp(jq, [0, .5, .85, 1], [.013, .012, .008, .001]), 'JawLine', HEAD, 8, side=V(0, 0, 1))
neckw = W.ladder(V(0, 0, 1), ['chest', ((-2.5, -2.0), 'neck'), ((-1.7, -1.1), 'head')])
C.tube('Neck', [(0, .66, -2.9), (0, .60, -2.4), (0, .52, -1.9), (0, .49, -1.4), (0, .49, -.9), (0, .49, -.4), (0, .49, .1)], [.80, .72, .655, .64, .65, .75, 1.0], [.52, .52, .54, .56, .56, .56, .56], 'Neck', neckw, 48, line='skin', lw=np.repeat([.014, .014, .012, .012, .008, 0, 0], 49))
# ---- lids, lashes, brows
cv = lambda L, x: (lambda q: np.interp(x, q[:, 0], q[:, 1]))(spline(L, 200))
# the edge of the upper lashes in every look: (top, bottom), read off the sheet of expressions
LOOK = dict(blink=([(.36, .182), (.43, .190), (.58, .200), (.80, .210), (.995, .236), (1.16, .286), (1.30, .322)], [(.36, .176), (.43, .172), (.58, .152), (.80, .130), (.967, .146), (1.13, .212), (1.30, .318)]),
    joy=([(.36, .135), (.46, .22), (.60, .292), (.74, .315), (.88, .302), (1.02, .258), (1.15, .20), (1.24, .160)], [(.36, .130), (.46, .195), (.60, .250), (.74, .262), (.88, .245), (1.02, .200), (1.15, .165), (1.24, .158)]),
    angry=([(.36, .16), (.415, .22), (.515, .322), (.62, .39), (.748, .432), (.90, .447), (1.04, .438), (1.18, .400), (1.29, .378)], [(.36, .15), (.433, .194), (.556, .281), (.65, .318), (.748, .331), (.90, .343), (1.03, .336), (1.15, .315), (1.29, .374)]),
    half=([(.36, .125), (.42, .165), (.534, .232), (.64, .278), (.753, .312), (1.0, .347), (1.18, .362), (1.31, .400)], [(.36, .12), (.425, .152), (.56, .205), (.75, .235), (.97, .262), (1.12, .282), (1.31, .396)]))
BROW = dict(angry=[(.27, .335), (.40, .395), (.556, .458), (.75, .545), (.912, .612), (1.06, .662), (1.17, .688)], half=[(.30, .472), (.40, .505), (.55, .548), (.75, .605), (.92, .652), (1.06, .684), (1.17, .70)])
for s in (-1, 1):
    a = np.linspace(.30, 1.255, 48); on = lambda a, z, off: np.c_[s * a, skin(s * a, z) - off, z]; wk = 'wink' if s > 0 else 'winkR'; top = cv([(.29, .26), (.33, .42), (.42, .51), (.55, .550), (.70, .560), (.85, .568), (1.0, .555), (1.12, .52), (1.24, .46), (1.34, .40)], a); low = cv(F([(410, 672), (424, 682), (440, 689), (460, 693), (482, 696), (504, 697), (520, 691), (534, 680), (546, 666), (562, 640)]), a)
    roll = lambda p_, q_, off, n: np.vstack([on(a, p_ * (1 - k) + q_ * k, off + .016 * math.sin(math.pi * k)) for k in np.linspace(0, 1, n)]); ln = {k: (cv(t, a) + cv(b, a)) / 2 for k, (t, b) in LOOK.items()}
    for nm, e_, off, n, use in (('Lid', top, .014, 12, ('blink', 'joy', 'angry', 'half')), ('Lid2', low, .012, 6, ('blink', 'joy'))): m_ = {k: roll(e_, ln[k], off, n) for k in use}; m_[wk] = m_['joy']; b_ = m_['blink']; r_ = np.vstack([on(a, e_, -.05)] * n); C.add(f'{nm}{s}', r_, grid(48, n), 'Lid', HEAD, uvbox(fb, b_[:, 0], b_[:, 2]), nor=prox(b_), morph=m_, fix=False)
    lx = np.linspace(.37, 1.245, 40); tp_ = np.interp(np.linspace(0, 1, 40), [0, .8, 1], [.024, .022, .013]); led = lambda t, b: np.concatenate([on(lx, z, o) for z, o in ((cv(t, lx), .012), (cv(t, lx), tp_), (cv(b, lx), tp_), (cv(b, lx), .012))]); m_ = {k: led(*v) for k, v in LOOK.items()}; m_[wk] = m_['joy']; r_ = np.concatenate([on(lx, cv(np.c_[a, top], lx), -.05)] * 4); C.add(f'Lash{s}', r_, grid(40, 4), 'Lash', HEAD, morph=m_)
    fl = dict(blink=[(.80, .142, .86, .078, .04), (.93, .150, 1.02, .090, .04), (1.05, .192, 1.15, .138, .035), (1.12, .27, 1.22, .345, .035)], angry=[(.98, .43, 1.06, .487, .035), (1.10, .41, 1.19, .452, .035)], half=[(.98, .335, 1.07, .382, .035), (1.12, .345, 1.21, .398, .035)])
    def fk(L): L = (L + L[-1:] * 4)[:4]; return np.vstack([on(np.array([x0 - w, x0, x0 + w * .4, x1]), np.array([z0 + .004, z0, z0, z1]), .020) for x0, z0, x1, z1, w in L])
    m_ = {k: fk(v) for k, v in fl.items()}; T_ = np.array([(0, 1, 3), (1, 2, 3)]); C.add(f'LashF{s}', np.vstack([on(np.array([.8]), np.array([.5]), -.05)] * 16), np.vstack([T_ + 4 * i for i in range(4)] + [T_[:, ::-1] + 4 * i for i in range(4)]), 'Lash', HEAD, nor=prox(m_['blink']), morph=m_, fix=False)
    bxs = np.linspace(float(hx(404)), float(hx(540)), 30); bzs = cv(F([(402, 604), (412, 597), (424, 591), (440, 587), (458, 584.5), (478, 583), (500, 582.8), (522, 586), (542, 592)]), bxs); bw = np.interp(np.linspace(0, 1, 30), [0, .06, .14, .28, .6, 1], [.08, .55, .9, 1, .74, .06]) * .029; br = lambda x, z, off=lambda z: .010 + 0 * z: np.vstack([on(x, z + q * bw, off(z)) for q in (1, -1)]); bm = {k: (lambda L: br(L[:, 0], L[:, 1], lambda z: .012 + .026 * sm(.62, .56, z)))(spline(np.array(v), 30)) for k, v in BROW.items()}; bm['lift'] = br(bxs, bzs + .07); C.add(f'Brow{s}', br(bxs, bzs), grid(30, 2), 'Brow', HEAD, np.c_[np.tile(np.linspace(0, 1, 30), 2), np.repeat([.98, .02], 30)], nor=prox(br(bxs, bzs)), morph=bm)
# ---- mouth shapes
q = np.linspace(-1, 1, 25); zM = float(hz(820.5)); hide = lambda n: np.vstack([np.c_[q * .05, skin(q * .05, zM) + .06, zM + 0 * q]] * n)
def lens(w, z0, up, dn, off, n=8, f=(0, 1)): return np.vstack([np.c_[q * w, skin(q * w, z) - off, z] for k in np.linspace(*f, n) for z in [z0 + up * q * q - dn * k * np.sqrt(np.maximum(0, 1 - q * q)) ** .8]])
def yell(off, n=14, f=(0, 1), g=1.):
    """Her shout: a rounded trapezoid, wide below, as on the sheet."""
    O = []
    for k in np.linspace(*f, n): x = q * g * np.interp(k, [0, .06, .2, .42, .55, .7, .8, .9, .95, 1], [.165, .235, .29, .318, .318, .296, .262, .205, .162, .10]); z = (-.728 + .012 * q * q) * (1 - k) - 1.15 * k + .012 * q * q * k; O.append(np.c_[x, skin(x, z) - off, z])
    return np.vstack(O)
SH = dict(laugh=(.29, zM + .03, .035, .26), oh=(.17, zM + .05, -.04, .22), grin=(.33, zM + .01, .055, .11)); ALL = [*SH, 'shout', 'firm']
cvr = lambda off: np.vstack([np.c_[q * .46, skin(q * .46, z) - off, z + 0 * q] for z in np.linspace(zM + .10, zM - .10, 12)]); r0 = cvr(-.05); C.add('MouthSkin', r0, grid(25, 12), 'Lid', HEAD, uvbox(fb, cvr(0)[:, 0], cvr(0)[:, 2]), nor=prox(cvr(0)), morph={k: cvr(.005) for k in ALL}, fix=False)      # skin over the closed mouth
C.add('MouthHole', hide(14), grid(25, 14), 'MouthIn', HEAD, nor=prox(hide(14)), morph=dict({k: lens(*v, .018, 14) for k, v in SH.items()}, shout=yell(.018)), fix=False)
C.add('Tongue', hide(6), grid(25, 6), 'Tongue', HEAD, nor=prox(hide(6)), morph=dict(laugh=lens(.22, zM - .06, 0, .16, .030, 6, (.2, 1)), oh=lens(.13, zM - .05, 0, .11, .030, 6, (.2, 1)), shout=yell(.030, 6, (.36, .97), .93)), fix=False); C.add('Teeth', hide(4), grid(25, 4), 'Teeth', HEAD, nor=prox(hide(4)), morph=dict(laugh=lens(.27, zM + .028, .034, .055, .034, 4), grin=lens(.315, zM + .006, .055, .098, .034, 4), shout=yell(.034, 4, (.02, .13), .97)), fix=False)
def rim(L, th): """An ink line round a closed edge."""; L = even(np.vstack([L, L[:1]]), 61); d = np.roll(L[:-1], -1, 0) - np.roll(L[:-1], 1, 0); d = np.vstack([d, d[:1]]); n = np.c_[d[:, 1], -d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]; n *= np.sign((n * (L - L.mean(0))).sum()); return np.vstack([np.c_[p_[:, 0], skin(p_[:, 0], p_[:, 1]) - .038, p_[:, 1]] for p_ in (L - n * th * .3, L + n * th)])
def edge(G, n): G = G.reshape(n, 25, 3)[..., [0, 2]]; return np.vstack([G[0], G[1:, -1], G[-1, ::-1][1:], G[1:-1, 0][::-1]]) if abs(G[-1, -1, 1] - G[0, -1, 1]) > .02 else np.vstack([G[0], G[-1, ::-1][1:-1]])
r0 = np.vstack([np.c_[0 * np.ones(61), np.full(61, skin(0, zM) + .06), np.full(61, zM)]] * 2); C.add('MouthRim', r0, grid(61, 2), 'MouthInk', HEAD, nor=prox(r0), morph=dict({k: rim(edge(lens(*v, 0), 8), .013) for k, v in SH.items()}, shout=rim(edge(yell(0), 14), .006)), fix=False)
# a firm mouth: level, its corners a little down
fx = np.linspace(-1, 1, 25); fz = zM + .012 - .016 * np.abs(fx) ** 3; ft = .0065 * (1 - fx ** 8) + .0008; fl_ = lambda x, *Z: np.vstack([np.c_[x, skin(x, z) - o, z] for z, o in Z])
C.add('MouthFirm', hide(2), grid(25, 2), 'MouthInk', HEAD, nor=prox(hide(2)), morph=dict(firm=fl_(fx * .275, (fz + ft, .012), (fz - ft, .012))), fix=False); C.add('LipFirm', hide(2), grid(25, 2), 'Lip', HEAD, nor=prox(hide(2)), morph=dict(firm=fl_(fx * .15, (fz + 0, .009), (fz - .040 * np.sqrt(1 - fx ** 2), .009))), fix=False)
# ---- ears: shells that stand off the head towards the back, read off her side view
eo = spline(np.array([(300, 650), (308, 639), (318, 631), (331, 623.5), (345, 620.5), (358, 625), (370, 638), (377, 656), (379.5, 676), (376, 696), (368, 713), (357, 728.5), (343, 745), (331, 757), (321, 764.5), (310, 766.5), (300, 760), (296, 745), (297, 720), (297, 695), (297, 670), (300, 650)], float), 72)[:-1]; ey, ez = hy(eo[:, 0]), hz(eo[:, 1]); ec = V(ey.mean(), ez.mean())
for s in (-1, 1):
    R_, U_ = [], []
    for k, l in ((0, .00), (.35, .02), (.62, .05), (.84, .10), (.95, .11), (1, .08), (1, 0), (.9, -.08)): y, z = ec[0] + (ey - ec[0]) * k, ec[1] + (ez - ec[1]) * k; x = 1.235 + .42 * (y - .20) + .16 * np.minimum(z + .05, 0) + l * (.55 + .45 * sm(.15, .45, y)); R_.append(np.c_[s * x, y, z]); U_.append(np.c_[(y + .02) / .84, (z + .75) / 1.47])
    C.add(f'Ear{s}', np.vstack(R_), grid(71, 8, True), 'Ear', HEAD, np.vstack(U_), 'skin', (np.array([0, 0, 0, .008, .012, .014, .012, .006])[:, None] * sm(.17, .26, ey)[None]).ravel(), centre=V(s * 1.0, .42, .05))
# ---- the combed hair, for now a plain cap with her hairline
pg = np.linspace(-180, 180, 181); ph, vv = np.meshgrid(pg, np.r_[0, .01, .03, .06, np.linspace(.10, 1, 34)]); zc = TOP + (EDGE(ph) - TOP) * vv; C.add('Cap', cap(ph, zc, .05 * sm(1, .93, vv) - .05 + EARIN(ph, zc)).reshape(-1, 3), grid(181, 38), 'Skull', HEAD, np.c_[(ph.ravel() + 180) / 360, 1 - vv.ravel()], 'hair', .020 * sm(1.0, .9, vv.ravel()) * np.maximum(sm(46, 58, np.abs(ph.ravel())), sm(.6, .4, vv.ravel())), centre=V(0, .42, .8))
C.add('CapIn', cap(ph, 2.7 + (np.maximum(EDGE(ph), -.6) + .02 + .35 * sm(58, 44, np.abs(ph)) - 2.7) * vv, -.14 + EARIN(ph, 2.7 + (EDGE(ph) - 2.7) * vv)).reshape(-1, 3), grid(181, 38), 'HairIn', HEAD, centre=V(0, .42, .6))
