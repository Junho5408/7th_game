# torso, arms, sleeves, gloves, legs, shoes, scarf, belt (run inside build.py)
TR = table([(-2.2, .92, -.30, .95), (-2.45, 1.45, -.36, 1.06), (-2.75, 1.98, -.52, 1.16), (-3.1, 2.10, -.80, 1.24), (-3.8, 2.12, -1.15, 1.30), (-4.6, 2.05, -1.40, 1.24), (-5.35, 2.02, -1.50, 1.08), (-6.0, 1.84, -1.52, .90), (-6.6, 1.60, -1.55, .74), (-7.2, 1.48, -1.60, .66), (-7.8, 1.54, -1.68, .78), (-8.5, 1.86, -1.78, 1.10), (-9.2, 2.48, -1.86, 1.50), (-9.8, 2.94, -1.92, 1.80), (-10.5, 3.15, -1.96, 2.08), (-11.0, 3.20, -1.96, 2.15)])
BST = table([(-2.6, 0, 0), (-3.1, .26, .12), (-3.75, .82, .36), (-4.35, 1.28, .66), (-4.85, 1.55, .92), (-5.25, 1.62, 1.04), (-5.65, 1.52, 1.05), (-6.05, 1.18, .90), (-6.4, .66, .56), (-6.7, .22, .2), (-6.95, 0, 0)])
def torso(t, z, off=0.):
    """Body surface. t: angle from the front towards her left; the bust is a pair of soft swells on the front."""
    t, z = np.broadcast_arrays(np.asarray(t, float), np.asarray(z, float)); w, yf, yb = np.moveaxis(TR(z), -1, 0); cy = (yf + yb) / 2 * .3 + .7 * (.15 + np.minimum(0, (yf + 1.2) * .25)); p = 2.35; e = 2 / p; s, c = np.sin(t), np.cos(t); x = (w + off) * np.sign(s) * np.abs(s) ** e; y = cy - np.where(c > 0, cy - yf + off, yb - cy + off) * np.sign(c) * np.abs(c) ** e
    a, k = np.moveaxis(BST(z), -1, 0); f = np.where(c > -.15, 1, 0) * sm(-.15, .25, c); q = np.exp(-np.abs((np.abs(x) - 1.12) / .98) ** 2.6); y = y - a * q * f * (1 - .30 * np.exp(-(x / .42) ** 2)); x = x + np.sign(s) * .30 * k * sm(1.1, 2.2, np.abs(x)) * sm(-.35, .35, c); return np.stack([x, y, z], -1)
trunk = W.ladder(V(0, 0, 1), ['hips', ((-8.6, -7.0), 'spine'), ((-6.7, -5.5), 'chest')])
def shoulderw(P):          # cloth over the shoulder follows the collarbone and a little of the arm
    P = np.asarray(P); w = trunk(P); k = sm(1.0, 2.1, np.abs(P[:, 0])) * sm(-4.6, -3.0, P[:, 2]) * .75
    for S, s in SG.items(): w = mixw(w, {'clavicle_' + S: np.ones(len(P))}, k * (P[:, 0] * s > 0))
    return w
t = np.linspace(-1.35, 1.35, 61); z = np.linspace(-1.95, -7.0, 52); T_, Z_ = np.meshgrid(t, z); P = torso(T_, Z_).reshape(-1, 3); k_ = (lambda q: q * q * (3 - 2 * q))(np.clip((P[:, 2] + 3.05) / .5, 0, 1))[:, None]; r_ = np.interp(P[:, 2], [-3.0, -2.65, -2.35, -2.15, -1.95], [1.12, .81, .64, .54, .40]); rx = np.interp(P[:, 2], [-3.0, -2.65, -2.35, -2.10, -1.95], [1.20, 1.13, 1.07, .98, .60]); P = P * (1 - k_) + k_ * np.c_[rx * np.sin(T_.ravel()), .30 - .06 * (P[:, 2] + 2.6) - r_ * .95 * np.cos(T_.ravel()), P[:, 2]]; lx = np.interp(P[:, 2], [-7, -5, -4.6, -4.0, -3.7, -2.9, -2.4, -2.1], [.9, 1.1, 1.3, 1.45, 1.5, 1.30, 1.10, .99]); ov_ = np.clip((np.abs(P[:, 0]) - lx) / .15, 0, 1); ov_ = ov_ + .45 * np.clip((np.abs(P[:, 0]) - lx + .16) / .16, 0, 1) * (P[:, 2] > -3.6); P[:, 0] = np.clip(P[:, 0], -lx, lx); P[:, 1] += .35 * ov_; b_ = [f for f in tris(grid(61, 52))]; [C.add(n_, P, np.array([f for f in b_ if (P[f][:, 2].mean() > -3.72) == q]), n_, shoulderw, uvbox(bb, P[:, 0], P[:, 2]), centre=V(0, .3, -4.5)) for n_, q in (('BustT', True), ('Bust', False))]
t = np.linspace(1.15, 2 * np.pi - 1.15, 41); z = np.array([-2.16, -2.20, -2.26, -2.34, -2.5, -2.9]); T_, Z_ = np.meshgrid(t, z); rx = np.interp(Z_, [-2.9, -2.35, -2.10, -1.95, -1.85], [1.12, 1.03, .95, .62, .50]); ry = np.interp(Z_, [-2.9, -2.35, -2.10, -1.95, -1.85], [1.0, .75, .66, .55, .45]); C.add('BustN', np.c_[(rx * np.sin(T_)).ravel(), (.34 - ry * np.cos(T_)).ravel(), Z_.ravel()], grid(41, 6), 'BustT', shoulderw, uvbox(bb, .55 + 0 * T_.ravel(), -3.0 + 0 * T_.ravel()), centre=V(0, .3, -4.5))      # and closes round the neck under the pearls
# jacket: two fronts that meet below the bust, and a back
VX = lambda z: mono(z, [-2.2, -2.7, -3.3, -4.0, -4.6, -5.1, -5.55, -5.8, -6.6, -8.8], [1.14, 1.24, 1.24, 1.08, .84, .52, .14, .0, -.32, -.40])      # neckline: x of the edge
zj = np.r_[np.linspace(-2.2, -5.7, 34), np.linspace(-5.85, -8.8, 18)]; EDGE = {}
def tedge(z, x, s):   # angle at which the torso surface reaches x
    g = np.linspace(-1.5, 1.5, 241); q = torso(g, np.full(241, z), .07)[:, 0]; return np.interp(x, q, g)
for s, S in ((1, 'L'), (-1, 'R')):
    P = []; n = 32
    for z in zj:
        te = tedge(z, s * VX(np.array([z]))[0], s); q = torso(np.linspace(te, s * np.pi / 2, n), np.full(n, z), .09 if s > 0 else .06); P.append(q)
    P = np.array(P); EDGE[S] = P[:, 0].copy(); P = P[8:]; Q = P.reshape(-1, 3); C.add('Jacket' + S, Q, grid(n, len(P)), 'Jacket', shoulderw, uvbox(jb, Q[:, 0], Q[:, 2]), 'dark', np.where(Q[:, 2] > -3.3, 0, .022), centre=V(0, .3, -4.5))
    L = EDGE[S][9:33]; C.tube('Lapel' + S, L + V(0, -.05, 0), [.012, .014, .02, .06, .075, .03], [.012, .014, .02, .05, .05, .04], 'White', shoulderw, 8, line='dark', lw=.014)
t = np.linspace(np.pi / 2, 3 * np.pi / 2, 49); T_, Z_ = np.meshgrid(t, zj[7:]); P = torso(T_, Z_, .07).reshape(-1, 3); C.add('JacketBack', P, grid(49, (len(zj) - 7)), 'Jacket', shoulderw, uvbox(jb, 6.8 - P[:, 0], P[:, 2]), 'dark', np.repeat(np.where(np.arange((len(zj) - 7)) < (len(zj) - 7) - 2, .022, 0), 49), centre=V(0, .3, -4.5))
# the shoulders: one smooth cloth from the neckline over the shoulder to a hard corner, then straight down the slope of the sleeve (outline read off the turn)
def yoke(u, q):
    """u: 0 at the neckline .. 1 on the upper arm; q: -1 down the back .. 0 on the ridge .. 1 down the front."""
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float)); xi = np.where(q > 0, np.interp(q, [0, .35, .7, 1], [1.05, 1.15, 1.22, 1.27]), 1.05 + .35 * q); x = xi + (3.74 - xi) * u; zt = A.YZ(x); H = A.YH(x)
    a = np.abs(q) * np.pi / 2; k = sm(1.7, 2.7, x); round_ = np.where(q > 0, k, 1); dn = (1 - np.cos(a) ** .85) * round_ + np.abs(q) ** 1.45 * (1 - round_); z = zt - H * dn; fl = np.sin(a) ** .85 * round_ + np.abs(q) * (1 - round_); sh = x.shape; X, Z = x.ravel(), (zt - H).ravel(); yf = np.empty(X.size); yb = np.empty(X.size)
    for i, (xx, zz) in enumerate(zip(X, Z)):
        g = np.linspace(0, np.pi, 121); T = torso(g, np.full(121, zz), .14); m = T[:, 0].argmax(); xc = min(xx, T[m, 0]); yf[i] = np.interp(xc, T[:m + 1, 0], T[:m + 1, 1]); yb[i] = np.interp(xc, T[m:, 0][::-1], T[m:, 1][::-1])
    yf, yb = yf.reshape(sh), yb.reshape(sh); yf = yf * (1 - k) + (-.36) * k; yb = np.maximum(yb, 1.55) * (1 - k) + 1.60 * k; return np.stack([x, .62 + (np.where(q > 0, yf, yb) - .62) * fl, z], -1)
yu, yq = np.linspace(0, 1, 34), np.linspace(-1, 1, 49); U_, Q_ = np.meshgrid(yu, yq); YK = yoke(U_, Q_)
for S, s in SG.items():
    def yokew(P, S=S): P = np.asarray(P); return mixw(shoulderw(P), {'clavicle_' + S: .45 * np.ones(len(P)), 'upperarm_' + S: .55 * np.ones(len(P))}, sm(2.2, 3.5, np.abs(P[:, 0])))
    P = YK.reshape(-1, 3) * V(s, 1, 1); C.add('Yoke' + S, P, grid(34, 49), 'Yoke', yokew, np.c_[U_.ravel(), .5 + .5 * Q_.ravel()], 'dark', np.where((U_ < .08) & (Q_ > 0), .010, .020).ravel(), centre=V(s * 1.9, .5, -4.2))
# waist: stiff white panel, strap, buckle and its scroll
def around(z0, z1, off, a0, a1, n=60, m=5, dz=lambda t: 0 * t, th=.04): t = np.linspace(a0, a1, n); return np.vstack([torso(t, z + dz(t), off + th * math.sin(np.pi * j / (m - 1)) ** .5) for j, z in enumerate(np.linspace(z0, z1, m))]).reshape(-1, 3), grid(n, m)
P, F = around(-7.12, -8.42, .13, -(np.pi - .85), np.pi - .85, 81, 7); C.add('Waist', P, F, 'White', trunk, None, 'soft', .018)
BZ = -7.82; tb0, tb1 = tedge(BZ, -.42, 1), 1.75; P, F = around(BZ + .30, BZ - .30, .21, tb0, tb1, 40, 5); C.add('Belt', P, F, 'Black', trunk, None, 'dark', .024)
for i, x in enumerate((-.22, 1.42)): C.ball(f'BeltStud{i}', torso(tedge(BZ, x, 1), BZ, .27), .045, 'Pearl', trunk, 8, 6)
b0 = torso(tedge(BZ, .50, 1), BZ, .32); a = np.linspace(0, 2 * np.pi, 41); seg = lambda r, k: r * (1 + .05 * np.clip(3 * np.cos(np.linspace(0, 2 * np.pi, 97) * k), -1, 1)); a = np.linspace(0, 2 * np.pi, 97); C.tube('BuckleRing', b0 + np.c_[.45 * np.cos(a), .05 * np.cos(a), .45 * np.sin(a)], seg(.072, 6), seg(.060, 6), 'Bronze', trunk, 8, caps=False, line='dark', lw=.018)
C.tube('BuckleRing2', b0 + np.c_[.50 + .34 * np.cos(a), .10 - .16 * np.cos(a), .02 + .34 * np.sin(a)], seg(.055, 5), seg(.050, 5), 'Bronze', trunk, 8, caps=False, line='dark', lw=.016); C.tube('BuckleTongue', [b0 + V(.30, -.12, -.26), b0 + V(.42, -.16, -.16), b0 + V(.58, -.16, .02), b0 + V(.74, -.12, .28)], [.03, .11, .09, .005], [.03, .035, .035, .005], 'Bronze', trunk, 8, line='dark', lw=.014); C.ball('BuckleDisc', b0 + V(-.02, .05, 0), (.34, .06, .34), 'Black', trunk, 16, 8)
def curls(name, o, k, w8, mat='Silver', on=None, r=.045, flip=1, line='dark'):
    """Raised filigree laid on a surface: on(x, z) -> point."""
    A_ = np.linspace(0, 4.6, 18); L = [[(0, -.5), (-.05, -.2), (-.03, .05)] + [(.23 + .20 * (1 - t / 5.4) * math.cos(t + 2.7), .24 + .20 * (1 - t / 5.4) * math.sin(t + 2.7)) for t in A_], [(-.05, -.15), (0, -.3)] + [(.17 - .15 * (1 - t / 5.4) * math.cos(t + 2.2), -.22 + .15 * (1 - t / 5.4) * math.sin(t + 2.2)) for t in A_], [(-.03, .05), (-.16, .25), (-.10, .5)], [(-.05, -.2), (-.22, -.1), (-.28, .08), (-.17, .14)], [(-.05, -.2), (-.25, -.32), (-.20, -.46)]]
    for i, l in enumerate(L): P = spline([on(o[0] + flip * a * k, o[1] + b * k) for a, b in l], 8 * len(l) if len(l) < 9 else 60); C.tube(f'{name}{i}', P, np.array([.6, 1, 1, .5]) * r, np.array([.6, 1, 1, .5]) * r, mat, w8, 7, line=line, lw=.014)
on_ = lambda x, z, o=.245: torso(tedge(z, x, 1), z, o)
a_ = np.linspace(0, 1, 44) ** 1.5; te_ = tedge(BZ, -.40, 1); tp_ = te_ + (-2.5 - te_) * a_; ds = np.r_[0, np.cumsum(np.linalg.norm(np.diff(torso(tp_, np.full(44, BZ), .2), axis=0), axis=1))]; RD = .26; hh = np.where(ds < RD, .64 - RD + np.sqrt(np.maximum(0, RD ** 2 - (RD - np.minimum(ds, RD)) ** 2)), .64)      # the stiff plate the strap comes out of: rounded at the end, running back round the hip
def beltplate(name, tp, ds, hh, mat):
    P = np.vstack([torso(tp, BZ + .02 + q * hh, .20 + .10 * (1 - abs(q) ** 6)) for q in np.linspace(-1, 1, 13)]); uv = np.vstack([np.c_[ds / 3.2, .5 + q * hh / 1.3] for q in np.linspace(-1, 1, 13)]); C.add(name, P, grid(len(tp), 13), mat, trunk, uv, 'dark', .030)
    E_ = np.vstack([torso(tp[::-1], BZ + .02 + hh[::-1], .23), torso(np.full(6, tp[0]), BZ + .02 + np.linspace(hh[0], -hh[0], 6), .23), torso(tp, BZ + .02 - hh, .23), torso(np.full(6, tp[-1]), BZ + .02 + np.linspace(-hh[-1], hh[-1], 6), .23)]); C.tube(name + 'Rim', E_, .030, .030, 'Rim', trunk, 6)
beltplate('BeltPlate', tp_, ds, hh, 'PlateF')
for m, S in ((1, 'L'), (-1, 'R')):       # two more plates come round from the sides and end, rounded, short of the slit in the back
    tq = m * (np.pi - .235 - (1.66 if m > 0 else 1.02) * a_); dq = np.r_[0, np.cumsum(np.linalg.norm(np.diff(torso(tq, np.full(44, BZ), .2), axis=0), axis=1))]; beltplate('BackPlate' + S, tq, dq, (lambda e: np.where(e < .5, .14 + np.sqrt(np.maximum(0, .5 ** 2 - (.5 - np.minimum(e, .5)) ** 2)), .64))(np.minimum(dq, dq[-1] - dq) if m > 0 else dq), 'PlateB')
# a fine chain with pearls swings from the buckle round her left hip to the back
cz = lambda q: -8.20 - 1.25 * np.sin(np.pi * q ** .8) - .15 * q; tc = np.linspace(0, 1, 40); Pc = np.array([torso(.42 + 1.75 * q, cz(q), .20) for q in tc]); C.tube('HipChain', Pc, .022, .022, 'Bronze', trunk, 6, line='dark', lw=.010)
for i, q in enumerate((.05, .115, .18, .90, .96)): C.ball(f'HipBead{i}', torso(.42 + 1.75 * q, cz(q), .24), .075 if i != 1 else .095, 'Pearl', trunk, 10, 7, line='dark', lw=.012)
for i, q in enumerate((.0, .245)): o = torso(.42 + 1.75 * q, cz(q), .23); a = np.linspace(0, 2 * np.pi, 17); C.tube(f'HipLink{i}', o + np.c_[.09 * np.cos(a), 0 * a, .12 * np.sin(a)], .028, .028, 'Bronze', trunk, 6, caps=False, line='dark', lw=.010)
# ---------------------------------------------------------------- arms
def armw(S, soft=.9):
    m = V(SG[S], 1, 1); d1, d2 = nrm(EL - S0), nrm(WR - EL)
    def f(P):
        Q = np.asarray(P) * m; a = (Q - S0) @ d1; b = (Q - EL) @ nrm(d1 + d2); h = (Q - WR) @ d2; k1, k2, k3, k0 = sm(-.2, 1.2, a), sm(-soft, soft, b), sm(-.25, .35, h), sm(-1.0, .2, a); o = np.ones(len(Q)); w = {'chest': o * (1 - k0), 'clavicle_' + S: k0 * (1 - k1), 'upperarm_' + S: k0 * k1}; w = mixw(w, {'forearm_' + S: o}, k2); return mixw(w, {'hand_' + S: o}, k3)
    return f
ARM = np.vstack([spline([S0 + V(-.55, .02, .12), S0 + V(.15, .02, -.05), (S0 + EL) / 2 + V(.12, .02, .0), EL + V(.02, .03, .05), (EL + WR) / 2 + V(.08, .0, .0), WR], 90)]); ARM = even(ARM, 90)
def arm(u): return np.stack([np.interp(u, np.linspace(0, 1, 90), ARM[:, k]) for k in range(3)], -1)
def armtube(name, S, prof, mat, w8=None, n=28, m=None, fold=None, uvs=(1, 1), out=V(0, -1, 0), v01=(1, 0), squash=1., sag=0., **k):
    """Tube along the arm. prof: (u along the arm, radius). fold(angle, u): relative ripple."""
    prof = np.array(prof, float); m = m or max(10, int((prof[-1, 0] - prof[0, 0]) * 70)); uu = np.linspace(prof[0, 0], prof[-1, 0], m) if np.all(np.diff(prof[:, 0]) > 0) else None
    if uu is None: q = np.linspace(0, len(prof) - 1, m); uu = np.interp(q, np.arange(len(prof)), prof[:, 0]); rr = np.interp(q, np.arange(len(prof)), prof[:, 1])
    else: rr = mono(uu, prof[:, 0], prof[:, 1])
    c = arm(uu); T = nrm(np.gradient(arm(np.linspace(0, 1, 90)), axis=0)); T = nrm(np.stack([np.interp(uu, np.linspace(0, 1, 90), T[:, j]) for j in range(3)], -1)); A1 = nrm(np.cross(T, np.tile(V(0, 1, 0), (m, 1)))); A1 *= np.sign(A1[:, :1]); A2 = nrm(np.cross(T, A1)); A2 *= -np.sign(A2[:, 1:2])        # A1: outwards, A2: forward
    g = np.linspace(-np.pi, np.pi, n + 1); P = []; uv = []
    for j in range(m):
        r = rr[j] * (1 + (fold(g, uu[j]) if fold else 0)); P.append(c[j] + A1[j] * (r * np.cos(g))[:, None] + A2[j] * (r * np.sin(g) * squash)[:, None] + V(0, 0, -1) * (sag * rr[j] * np.maximum(0, -np.cos(g) * A1[j][2] - np.sin(g) * 0))[:, None]); uv += [(uvs[0] * (q / np.pi / 2 + .5), v01[0] + (v01[1] - v01[0]) * j / (m - 1)) for q in g]
    P = np.vstack(P) * V(SG[S], 1, 1); F = grid(n + 1, m); T_ = tris(F); ctr = np.repeat(c * V(SG[S], 1, 1), n + 1, 0)[T_[:, 0]]; fn = np.cross(P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]]); T_ = T_ if np.sum(fn * (P[T_].mean(1) - ctr)) > 0 else T_[:, ::-1]; return C.add(name, P, T_, mat, w8 or armw(S), uv, k.pop('line', 'dark'), k.pop('lw', .024), fix=False, **k)
rip = lambda n, a, ph=0.: (lambda g, u: a * np.cos(g * n + ph + 1.2 * np.sin(g * 2 + ph)))
# her left: a long sleeve that swells below the elbow and is gathered above the wrist
armtube('SleeveL', 'L', [(.0, .50), (.05, .70), (.13, .80), (.25, .82), (.34, .84), (.39, .76), (.43, .72), (.47, .80), (.53, .92), (.58, .98), (.63, 1.04), (.69, 1.03), (.735, .87), (.765, .60)], 'SleeveL', n=36, m=52, fold=lambda g, u: .035 * np.cos(g * 7 + 2 * u) * sm(.5, .74, u) + .05 * np.sin(u * 60 + g) * np.exp(-((u - .45) / .08) ** 2) + .05 * np.maximum(0, np.cos(g * 3 + 1)) ** 3 * np.exp(-((u - .58) / .05) ** 2), squash=.95)
armtube('CuffL', 'L', [(.755, .52), (.765, .58), (.80, .72), (.858, .90)], 'CuffW', n=160, m=8, fold=lambda g, u: .17 * np.tanh(2.6 * np.sin(g * 5 + 1.0 * np.sin(g * 5) + .7 * np.sin(g * 2))) * sm(.76, .88, u)); armtube('CuffInL', 'L', [(.858, .87), (.80, .65), (.775, .48)], 'CuffIn', n=160, m=6, fold=lambda g, u: .17 * np.tanh(2.6 * np.sin(g * 5 + 1.0 * np.sin(g * 5) + .7 * np.sin(g * 2))) * sm(.76, .88, u), line=None); armtube('CuffTieL', 'L', [(.748, .60), (.757, .64), (.768, .60)], 'Silver', n=28, m=5)
armtube('GloveL', 'L', [(.70, .46), (.80, .43), (.90, .35), (.97, .30), (1.0, .295)], 'GloveW', n=20, m=16, line='soft', uvs=(1, 1), v01=(1, 0))
# her right: a short puff tied with black flowers, a frill below it, then the black glove
armtube('SleeveR', 'R', [(.0, .50), (.05, .70), (.13, .80), (.24, .93), (.32, 1.16), (.395, 1.18), (.445, .90), (.47, .64)], 'SleeveR', n=36, m=36, fold=lambda g, u: .04 * np.cos(g * 7) * sm(.28, .46, u), v01=(1, .22), squash=.95)
armtube('BandR', 'R', [(.452, .70), (.462, .80), (.474, .72)], 'Black', n=28, m=6)
def frillR(name, off, mat, line, u1=.638):       # a soft ruffle that parts in front and lets the arm show
    P = []; ng, nu_ = 97, 11
    for j in range(nu_):
        v = j / (nu_ - 1); u = .462 + (u1 - .462) * v; op_ = .10 + .72 * v ** .8
        for i in range(ng): w = i / (ng - 1); g = np.pi / 2 + op_ + (2 * np.pi - 2 * op_) * w; f = np.sin(w * 2 * np.pi * 6.5 + .9 * np.sin(w * 2 * np.pi * 6.5) + .6); P.append(onarm(u - .034 * v * f, g, .66 + .60 * v ** .85 + .36 * v * f + off, 'R')[0])
    C.add(name, np.array(P), grid(ng, nu_), mat, armw('R'), None, line, .024 if line else 0, centre=arm(np.array([.54]))[0] * V(-1, 1, 1)); return np.array(P).reshape(nu_, ng, 3)
armtube('ArmSkinR', 'R', [(.40, .50), (.62, .48)], 'Skin', n=18, m=8, line=None); armtube('GloveR', 'R', [(.565, .50), (.578, .535), (.62, .55), (.72, .52), (.82, .43), (.92, .35), (1.0, .345)], 'Glove', n=24, m=28, uvs=(1, 1), v01=(1.9, .3)); armtube('GloveRimR', 'R', [(.560, .53), (.566, .56), (.574, .53)], 'Black', n=24, m=5)
def onarm(u, g, off, S):   # a point on the arm surface: g = 0 outside, pi/2 in front
    c = arm(np.array([u]))[0]; T = nrm(arm(np.array([min(1, u + .01)]))[0] - arm(np.array([u - .01]))[0]); a1 = nrm(np.cross(T, V(0, 1, 0))); a1 *= np.sign(a1[0]); a2 = nrm(np.cross(T, a1)); a2 *= -np.sign(a2[1]); d = a1 * math.cos(g) + a2 * math.sin(g); m = V(SG[S], 1, 1); return (c + d * off) * m, d * m
_ = frillR('FrillR', 0, 'CuffW', 'dark'), frillR('FrillInR', -.03, 'CuffIn', None); armtube('ArmStrapR', 'R', [(.526, .50), (.532, .53), (.542, .53), (.548, .50)], 'Black', n=20, m=5); o, d = onarm(.537, 1.35, .55, 'R'); C.tube('ArmBuckle', [o + V(-.09, 0, -.07), o + V(.09, 0, -.07), o + V(.09, 0, .09), o + V(-.09, 0, .09), o + V(-.09, 0, -.07)], .018, .018, 'Silver', armw('R'), 5)
for i, (g, r) in enumerate(((.02, .60), (.60, .42), (-.60, .40))): o, d = onarm(.468, g, 1.0, 'R'); d = d + V(0, 0, -.30); flower(f'BandF{i}', o, d, r, False, armw('R'), 5, .35, i)
o, d = onarm(.90, .55, .40, 'R'); flower('WristF', o, d, .62, False, armw('R'), 5, .5, .3); armtube('BraceletR', 'R', [(.925, .37), (.930, .405), (.937, .405), (.942, .37)], 'Bronze', n=20, m=5)
o, d = onarm(.94, .75, .42, 'R'); e, _ = onarm(.94, 2.2, .42, 'R'); ch = even(spline([o, (o + e) / 2 + V(0, -.12, -.62), (o + e) / 2 + V(0, -.12, -.80), e], 60), 12); g = np.linspace(0, 2 * np.pi, 9)       # a chain of square links swings below the bracelet
for i in range(11): t = nrm(ch[i + 1] - ch[i]); k = nrm(np.cross(t, V(0, 1, 0) if i % 2 else V(.8, .2, .6))); C.tube(f'WristLink{i}', (ch[i] + ch[i + 1]) / 2 + np.outer(np.cos(g), t) * .12 + np.outer(np.sin(g), k) * .055, .020, .020, 'Brass', 'forearm_R', 5, caps=False, line='dark', lw=.008)
o, d = onarm(.915, 1.5, .39, 'R'); q, _ = onarm(.985, 1.5, .36, 'R')
# ---------------------------------------------------------------- hands
CL = dict(finger1=(2.45, .16), finger2=(2.95, .03), finger3=(2.80, -.08), finger4=(2.20, -.20), thumb=(2.05, .20))      # blades: length, how far they fan out
def fingw(n, S):
    m = V(SG[S], 1, 1); P0 = [R.head[f'{n}a_{S}'], R.head[f'{n}b_{S}'], R.head[f'{n}c_{S}'], R.tail[f'{n}c_{S}']]
    def f(P): u = W.poly(np.asarray(P), P0); w = {'hand_' + S: np.ones(len(P))}; d = nrm(P0[1] - P0[0]); a = (np.asarray(P) - P0[0]) @ d; w = mixw(w, {f'{n}a_{S}': np.ones(len(P))}, sm(-.12, .14, a)); w = mixw(w, {f'{n}b_{S}': np.ones(len(P))}, sm(.72, 1.28, u)); return mixw(w, {f'{n}c_{S}': np.ones(len(P))}, sm(1.72, 2.28, u))
    return f
for S, s in SG.items():
    m = V(s, 1, 1); mat = 'White' if S == 'L' else 'Glove'; ln = 'soft' if S == 'L' else 'dark'; hw = lambda P, S=S: mixw({'forearm_' + S: np.ones(len(P))}, {'hand_' + S: np.ones(len(P))}, sm(-.35, .15, (np.asarray(P) * V(SG[S], 1, 1) - WR) @ FD))
    L = [(-.12, .285, .285), (.10, .31, .28), (.40, .43, .30), (.75, .51, .30), (1.05, .51, .25), (1.28, .48, .19), (1.38, .40, .08)]; cc = np.array([WR + FD * a - Hn * .03 * sm(.1, .6, a) for a, _, _ in L]); C.tube('Palm' + S, spline(cc * m, 18), [b for _, b, _ in L], [c for _, _, c in L], mat, hw, 18, side=Ha * m, p=2.4, line=ln, lw=.018)
    C.tube('Thenar' + S, [(WR + FD * a + Ha * b - Hn * n_) * m for a, b, n_ in ((.02, .06, .10), (.25, .20, .15), (.50, .36, .15), (.80, .50, .13))], [.12, .23, .22, .13], [.10, .19, .18, .12], mat, hw, 12, side=Ha * m, line=None)      # the soft heel of the thumb
    for n, P, r in FING:
        big = 1.0 if S == 'L' else 1.08; c = spline(np.array(P) * m, 24); rr = np.array([r[0] * 1.08, r[0], r[0] * .96, r[1] * 1.02, r[1] * .94, r[2] * .98, r[2] * .95, r[2] * (.84 if S == 'L' else .6), r[2] * .42]) * big; C.tube(f'{n}{S}', c, rr, rr * .97, mat, fingw(n, S), 12, side=Ha * m, line=ln, lw=.016)
        if S == 'R':      # an armoured finger: three scales, each flaring over the next and ending in a thorn, then a long hooked talon; the blade of light grows out of it
            d = nrm(c[-1] - c[-5]); bk = Hn * m; L_ = CL[n][0]; sp = Ha * m * CL[n][1]; r1 = r[1] * big; c0 = c[17]
            tal = spline([c[15] + bk * r1 * .15, c[-3] + bk * r1 * .20, c[-1] + d * .34 + bk * .10, c[-1] + d * .80 + bk * .04], 14); C.tube(f'Talon{n}', tal, [r1 * 1.12, r1 * 1.30, r1 * .95, r1 * .46, .004], [r1 * 1.05, r1 * 1.22, r1 * .90, r1 * .44, .004], 'Talon', f'{n}c_R', 10, side=Ha * m, line='dark', lw=.013)
            cl = spline([c[-4], c[-1] + d * .15, c[-1] + d * L_ * .35 + bk * .10 + sp * .10, c[-1] + d * L_ * .70 + bk * .02 + sp * .20, c[-1] + d * L_ * .97 - bk * .46 + sp * .40], 18); C.tube(f'Claw{n}', cl, [r1 * .95, r1 * .88, r1 * .70, r1 * .40, .006], [r1 * 1.0, r1 * 1.0, r1 * .82, r1 * .46, .008], 'Claw', f'{n}c_R', 8, morph=dict(sheathe=np.tile(c0, (18 * 9, 1))), uv=np.c_[np.tile(np.linspace(0, 1, 9), 18), np.repeat(np.linspace(1, 0, 18), 9)], side=Ha * m, line='glow', lw=np.repeat(np.interp(np.arange(18), [0, 11, 17], [.030, .030, .006]), 9))
            for j, (q, e, k, hz) in enumerate(((0, 8, 1.18, 2.1), (7, 13, 1.14, 1.9), (12, 18, 1.08, 1.6))):
                C.tube(f'Scale{n}{j}', spline([c[q] + bk * r1 * .10, (c[q] + c[e]) / 2 + bk * r1 * .16, c[e] + bk * r1 * .34], 7), [r1 * k, r1 * k * 1.06, r1 * k * 1.24], [r1 * k * .96, r1 * k, r1 * k * 1.08], 'Black', fingw(n, S), 10, side=Ha * m, line='dark', lw=.012)
            # one long pale blade lies over the finger, its thorn standing up behind the knuckle; a dark bronze scale grips the root of the light
            o_ = lambda q, h: c[q] + bk * r1 * h; up_ = 1.0 if n != 'thumb' else .55; BL = spline([c[0] - d * .30 * up_ + bk * r1 * 3.8 * up_, o_(3, 2.5), o_(10, 1.75), o_(17, 1.75), o_(23, 1.45), c[-1] + d * .42 + bk * r1 * 1.05], 22)
            C.tube(f'Blade{n}', BL, [.004, r1 * .46, r1 * .90, r1 * 1.02, r1 * .66, .006], [.004, r1 * .50, r1 * .66, r1 * .66, r1 * .46, .006], 'Bone', fingw(n, S), 8, side=Ha * m, p=1.35, line='dark', lw=.013)
            if n != 'thumb':       # a fine chain runs from the scroll on the hand to every blade
                A_, B_ = (WR + FD * .62 + Ha * np.dot(P[0] - WR, Ha) * .55 + Hn * .33) * m, c[2] + bk * r1 * 1.7; ax = nrm(B_ - A_); e1 = nrm(np.cross(ax, bk)); e2 = np.cross(ax, e1); g = np.linspace(0, 2 * np.pi, 9)
                for i in range(6): o = A_ + (B_ - A_) * (i + .5) / 6; e = e1 if i % 2 else e2; C.tube(f'HandLink{n}{i}', o + np.outer(np.cos(g), ax) * np.linalg.norm(B_ - A_) / 9 + np.outer(np.sin(g), e) * .034, .012, .012, 'Bronze', hw, 4, caps=False)
hp = lambda b, a: (WR + FD * a + Ha * b + Hn * (.300 + .02 * float(sm(.1, .4, a)) - .55 * b * b)) * V(-1, 1, 1)       # the scroll of dark gold on the back of the hand
for q in (1, -1):
    for i, (L, w) in enumerate((([(0, .10), (q * .05, .24), (q * .16, .30), (q * .24, .22), (q * .18, .14), (q * .12, .19)], [.02, .034, .036, .030, .022, .010]), ([(0, .26), (q * .07, .40), (q * .20, .42), (q * .31, .52), (q * .36, .66)], [.02, .036, .040, .030, .004]), ([(q * .02, .44), (q * .06, .56), (0, .72)], [.02, .030, .006]))): C.tube(f'HandScroll{i}{q}', np.array([hp(b, a) for b, a in spline(L, 20)]), w, np.array(w) * .7, 'Brass', hw, 6, line='dark', lw=.010)
# ---------------------------------------------------------------- legs
LG = table([(-10.4, 1.36, .12, 1.40, 1.45, 1.75), (-12.0, 1.44, .06, 1.40, 1.42, 1.62), (-13.5, 1.50, .02, 1.32, 1.34, 1.46), (-15.0, 1.56, -.02, 1.27, 1.32, 1.36), (-17.0, 1.61, -.06, 1.13, 1.19, 1.15), (-18.8, 1.65, -.08, .92, 1.00, .87), (-19.7, 1.67, -.08, .84, .95, .74), (-20.6, 1.70, -.03, .81, .81, .86), (-22.0, 1.76, .10, .88, .75, 1.15), (-23.2, 1.81, .20, .86, .70, 1.14), (-24.8, 1.85, .34, .72, .59, .89), (-26.4, 1.87, .48, .51, .46, .58), (-27.6, 1.88, .57, .425, .42, .47), (-28.3, 1.89, .60, .445, .48, .48), (-29.0, 1.89, .55, .50, .60, .50)])
def leg(t, z, off=0.): cx, cy, rx, rf, rb = np.moveaxis(LG(z), -1, 0); s, c = np.sin(t), np.cos(t); return np.stack([cx + (rx + off) * s, cy - np.where(c > 0, rf + off, rb + off) * c, np.broadcast_to(z, np.shape(cx))], -1)
def legw(S):
    def f(P): z = np.asarray(P)[:, 2]; o = np.ones(len(z)); w = mixw({'hips': o}, {'thigh_' + S: o}, sm(-10.3, -11.9, z)); w = mixw(w, {'shin_' + S: o}, sm(-18.8, -20.6, z)); return mixw(w, {'foot_' + S: o}, sm(-27.9, -28.8, z))
    return f
mixer = lambda S: (lambda P: footw(S)(P))
FT_ = table([(1.46, -28.95, -29.20, .05), (1.41, -28.66, -29.42, .24), (1.20, -28.30, -29.72, .42), (.75, -28.0, -29.88, .47), (.25, -28.45, -30.0, .47), (-.30, -29.20, -30.28, .50), (-.80, -29.80, -30.66, .58), (-1.26, -30.18, -30.90, .58), (-1.68, -30.40, -30.98, .47), (-2.04, -30.54, -31.0, .32), (-2.34, -30.70, -31.0, .19), (-2.54, -30.82, -31.0, .07)])
def foot(y, g, k=0.): t, b, w = np.moveaxis(FT_(y), -1, 0); c = (t + b) / 2; h = (t - b) / 2; s, q = np.sin(g), np.cos(g); f = sm(-.4, -1.5, y); e = np.where(q < 0, .82 - .36 * f, .82); return np.stack([1.90 + (w + k) * (1 - .15 * f * q) * np.sign(s) * np.abs(s) ** .82, y + 0 * g, np.maximum(c + (h + k) * np.sign(q) * np.abs(q) ** e, -31.)], -1)
def footw(S): return lambda P: mixw(mixw({'shin_' + S: np.ones(len(P))}, {'foot_' + S: np.ones(len(P))}, sm(-27.9, -28.8, np.asarray(P)[:, 2])), {'toe_' + S: np.ones(len(P))}, sm(-1.05, -1.65, np.asarray(P)[:, 1]) * (np.asarray(P)[:, 2] < -29))
for S, s in SG.items():
    m = V(s, 1, 1); t = np.linspace(0, 2 * np.pi, 33); z = np.linspace(-10.4, -28.9, 64); T_, Z_ = np.meshgrid(t, z); C.add('Leg' + S, leg(T_, Z_).reshape(-1, 3) * m, grid(33, 64), 'Stocking' if S == 'L' else 'StockingR', legw(S), np.c_[(np.where(T_.ravel() > np.pi, T_.ravel() - 2 * np.pi, T_.ravel()) * s + np.pi) / 2 / np.pi, (Z_.ravel() + 29) / 18.6], 'skin', .020, centre=V(1.7 * s, 0, -20))
    y = np.linspace(.52, -1.45, 26); g = np.linspace(0, 2 * np.pi, 25); G_, Y_ = np.meshgrid(g, y); C.add('Foot' + S, foot(Y_, G_, np.interp(Y_, [-1.45, -.9, .2, .52], [-.22, -.10, -.06, -.16])).reshape(-1, 3) * m, grid(25, 26), 'SkinLeg', footw(S), None, 'mid', .012, centre=V(1.9 * s, -.5, -29.9))
    y = np.linspace(1.46, -2.56, 46); op = mono(-y, [-1.46, -1.30, -1.12, -.75, 0, .7, 1.05, 1.28, 2.6], [.0, .0, .30, 1.25, 1.62, 1.62, 1.25, .0, .0]); P = np.array([foot(np.full(25, a), np.linspace(o, 2 * np.pi - o, 25), .04) for a, o in zip(y, op)]); hc = np.interp(y, [-.36, -.35, .2, .7, 1.1, 1.46], [9, -29.0, -28.92, -28.90, -28.88, -29.0])[:, None]; zb_ = P[:, :, 2].min(1)[:, None]; zt_ = np.maximum(P[:, :, 2].max(1)[:, None], zb_ + 1e-3); P[:, :, 2] = np.where(zt_ > hc, zb_ + (P[:, :, 2] - zb_) * np.clip((hc - zb_) / (zt_ - zb_), 0, 1), P[:, :, 2]); P[-1] = P[-1].mean(0); P[0] = P[0].mean(0); C.add('Shoe' + S, P.reshape(-1, 3) * m, grid(25, 46), 'White', footw(S), None, 'dark', .022, centre=V(1.9 * s, -.5, -29.9))
    rim = np.vstack([P[2:, 0][:28], P[2:, -1][:28][::-1]]); C.tube('ShoeRim' + S, rim * m, .028, .028, 'Silver', footw(S), 5)
    C.tube('Heel' + S, np.array([(1.90, .92, -29.55), (1.90, 1.02, -29.95), (1.90, 1.12, -30.35), (1.90, 1.17, -30.7), (1.90, 1.19, -31.0)]) * m, [.44, .33, .27, .33, .46], [.46, .32, .19, .155, .175], 'HeelW', 'foot_' + S, 12, side=V(1, 0, 0), line='dark', lw=.02); a = np.linspace(0, 2 * np.pi, 33); z0 = -27.75 + .10 * np.cos(a); ab = np.abs((a + np.pi) % (2 * np.pi) - np.pi); C.tube('Anklet' + S, leg(a, -27.86 + .50 * np.minimum(1, ab / 1.25) ** .9, .035) * m, .075, .022, 'Strap', legw(S), 6, side=V(0, 0, 1), caps=False, line='dark', lw=.012)       # a band round the ankle that dips to a small gold heart, two cords run on into the shoe
    for q in (-1, 1): t_ = np.linspace(0, 1, 16); C.tube(f'AnkStrap{S}{q}', leg(q * 1.45 * t_ ** .8, -27.95 - 1.15 * t_, .03) * m, .026, .018, 'Silver', mixer(S), 5, line='dark', lw=.011)
    H = lambda x, z: leg(np.array([x / .46]), np.array([z]), .06)[0] * m; C.tube('AnkHeart' + S, np.array([H(x * .85, -27.92 + z * .85) for x, z in spline([(0, .13), (.10, .20), (.20, .10), (.12, -.08), (0, -.24), (-.12, -.08), (-.20, .10), (-.10, .20), (0, .13)], 40)]), .038, .03, 'Brass', legw(S), 6, caps=False, line='dark', lw=.012); C.tube('AnkHeartIn' + S, [H(0, -27.80), H(0, -28.02)], [.07, .02], .03, 'Brass', legw(S), 6)
    ys = np.linspace(.9, -2.50, 30)
    t, b_, w_ = np.moveaxis(FT_(ys), -1, 0); so = [np.c_[1.90 + q * (w_ + .035) * (.93 + .055 * sm(-.4, -1.5, ys)), ys, np.minimum(b_ + .13, (t + b_) / 2)] for q in (-1, 1)]; C.tube(f'Sole{S}', np.vstack([so[0], so[1][::-1]]) * m, .016, .016, 'Rim', footw(S), 5)
    gh = np.linspace(.35, 2.9, 160); side_ = lambda a, z, q: (lambda F_: F_[int(np.argmin(np.abs(F_[:, 2] - z)))])(foot(np.full(160, a), q * gh, .055))
    for q in (-1, 1):       # a scroll engraved on either side of the heel
        for k, L in enumerate(([(1.30, -29.42), (1.16, -29.20), (.96, -29.14), (.82, -29.26), (.88, -29.42), (1.00, -29.38), (.98, -29.28)], [(1.16, -29.20), (1.26, -29.10), (1.32, -29.12)])): C.tube(f'HeelScroll{S}{q}{k}', np.array([side_(a, b, q) for a, b in spline(L, 8 * len(L))]) * m, .024, .012, 'Silver', 'foot_' + S, 5)
    gb = np.linspace(-np.pi, np.pi, 91); FB = np.vstack([foot(np.full(91, a), gb, .035) for a in np.linspace(.9, 1.46, 40)]); back_ = lambda x, z: (lambda Q: Q[int(np.argmax(Q[:, 1]))])(FB[np.argsort((FB[:, 0] - 1.90 - x) ** 2 + (FB[:, 2] - z) ** 2)[:6]])      # the engraved lily on the back of the heel cup
    for k, L in enumerate(([(0, -29.46), (0, -29.2), (0, -28.90)], [(0, -29.44), (.20, -29.36), (.36, -29.16), (.28, -28.96), (.13, -29.02), (.18, -29.14)], [(0, -29.44), (-.20, -29.36), (-.36, -29.16), (-.28, -28.96), (-.13, -29.02), (-.18, -29.14)], [(0, -29.2), (.10, -29.0), (.04, -28.86)], [(0, -29.2), (-.10, -29.0), (-.04, -28.86)])): C.tube(f'HeelLily{S}{k}', np.array([back_(a * .82, -29.44 + (b + 29.44) * .66) for a, b in spline(L, 8 * len(L))]) * m, .014, .005, 'Silver', 'foot_' + S, 5)
    for i, q in enumerate((-1, 1)): o = foot(np.array(-1.36), np.array(0.), .10) * m; C.tube(f'ShoeBow{S}{i}', [o, o + V(q * .20, -.02, .03), o + V(q * .54, .05, -.05)], [.03, .10, .14], [.03, .05, .02], 'Black', 'toe_' + S, 8, side=V(0, .5, 1), line='dark', lw=.012)
    C.ball('ShoePearl' + S, foot(np.array(-1.36), np.array(0.), .17) * m, (.16, .10, .10), 'Moon', 'toe_' + S, 12, 8, line='dark', lw=.012)
# garter tracery painted in relief on her right thigh
gw = legw('R'); onl = lambda x, z: leg(np.array([.42 + x * .80 / 1.2]), np.array([-14.35 + (z + 15.2) * .74]), .055)[0] * V(-1, 1, 1)
og = lambda x, z: leg(np.array([.40 + x * .82]), np.array([z]), .06)[0] * V(-1, 1, 1); gq = lambda L: [((x - 298) / 254, -14.55 - (y - 250) / 254) for x, y in L]
# ---------------------------------------------------------------- pearls, scarf
for i, g in list(enumerate(np.linspace(-2.3, 2.3, 13)))[1:-1]: x, y = .97 * math.sin(g) * float(np.interp(abs(g), [.9, 1.53, 1.92], [1, .88, .95])), .36 - .86 * math.cos(g); C.ball(f'Pearl{i}', V(x * .93, y, -1.94 - .46 * math.cos(g) - float(np.interp(abs(g), [.9, 1.53, 1.92], [0, .13, .12]))), .160, 'Pearl', neckw, 14, 10, line='dark', lw=.011)
for k, (x, y, z) in enumerate(((.814, .178, -2.188), (.878, .497, -2.090), (.849, .813, -1.975), (.68, 1.13, -1.96))):      # the pearls that go round the back, where the turn shows them (build.py sets the chest back afterwards)
    for i, s in ((9 + k, 1), (3 - k, -1)): C.parts[:] = [q for q in C.parts if q['name'] != f'Pearl{i}']; C.ball(f'Pearl{i}', V(s * x, y - .19, z + .05), .157, 'Pearl', neckw, 14, 10, line='dark', lw=.011)
def pillow(name, L, o, a, b, n, d, mat, w8, bend=None, uvk=1., lw=.022, m=7, waves=0., back_=.45, line='dark', pinch=None):
    """A puffed piece of cloth: outline L in the plane (a, b) around o, thickness d along n. bend(x, y) lifts it off the plane."""
    Q = spline(list(L) + [L[0]], 6 * len(L)); c = Q.mean(0); K = len(Q); P = []; uv = []; ex = np.abs(Q).max(0)
    for sg in (1, -1):
        for r in np.linspace(1, 0, m):
            q = c + (Q - c) * r; h = d * math.sqrt(1 - r ** 2) * (1 if sg > 0 else back_) * (np.array([pinch(*e) for e in q]) if pinch else 1); q3 = o + np.outer(q[:, 0], a) + np.outer(q[:, 1], b) + np.outer(sg * h * (1 + waves * np.cos(np.arctan2(*(Q - c).T) * 5)) + (np.array([bend(*e) for e in q]) if bend else 0), n); P.append(q3); uv += [(.5 + .5 * e[0] / ex[0] * uvk, .5 + .5 * e[1] / ex[1] * uvk) for e in q]
    P = np.vstack(P); F1 = grid(K, m); F2 = [tuple(i + K * m for i in f)[::-1] for f in F1]; T_ = tris(F1 + F2); fn = np.cross(P[T_[:len(F1) * 2][:, 1]] - P[T_[:len(F1) * 2][:, 0]], P[T_[:len(F1) * 2][:, 2]] - P[T_[:len(F1) * 2][:, 0]]).sum(0); return C.add(name, P, T_ if fn @ n > 0 else T_[:, ::-1], mat, w8, uv, None if mat == 'Scarf' else line, lw, fix=False)
BS = .92; KN = V(1.46, -.46, -2.72); sw = lambda P: shoulderw(np.asarray(P)); fx, fz, fn_ = nrm(V(1, .18, .0)), V(0, -.15, 1), nrm(V(.12, -1, .1))
def leafs(name, L, o, d, mat='Scarf', bend=None, k=1.): pillow(name, [(a * BS, b * BS) for a, b in L], o, fx, fz, fn_, d, mat, sw, bend, k, lw=.012, back_=1.1 if name == 'BowOut' else .5, pinch=(lambda x, y: .14 + .86 * float(sm(.15, .95, abs(x)))) if name in ('BowIn', 'BowOut') else None)
soft = lambda L: [q for a, b in zip(L, L[1:] + L[:1]) for q in (tuple(np.array(a) * .84 + np.array(b) * .16), tuple(np.array(a) * .5 + np.array(b) * .5), tuple(np.array(a) * .16 + np.array(b) * .84))]      # rounded corners
sharp = lambda L: [q for a, b in zip(L, L[1:] + L[:1]) for q in (a, tuple(np.array(a) * .93 + np.array(b) * .07), tuple(np.array(a) * .5 + np.array(b) * .5), tuple(np.array(a) * .07 + np.array(b) * .93))]      # keeps corners
sm_ = lambda L, K=(): [q for i, a in enumerate(L) for q in ([a] if i not in K else [tuple(np.array(a) * .88 + np.array(L[i - 1]) * .12), a, tuple(np.array(a) * .88 + np.array(L[(i + 1) % len(L)]) * .12)])]      # smooth outline that keeps the corners K
def lie(off):      # keeps a hanging tail on the cloth of the breast
    def f(x, y): X, Z = KN[0] + x, KN[2] + y; return KN[1] + .18 * x - .15 * y - torso(tedge(Z, min(X, 1.85), 1), Z, off)[1]
    return f
leafs('BowTailB', sm_([(.06, -.42), (.30, -.58), (.54, -1.05), (.74, -1.60), (.86, -2.14), (.56, -1.95), (.26, -1.45), (.06, -.90)], (4,)), KN, .05, 'ScarfT', bend=lie(.09))
leafs('BowTailA', sm_([(-.10, -.45), (-.34, -.85), (-.56, -1.24), (-.42, -1.75), (-.17, -2.28), (.14, -1.80), (.38, -1.30), (.18, -.72)], (4,)), KN, .05, 'ScarfT', bend=lie(.13))
_b = lambda L: [(a / BS, b / BS) for a, b in L]
leafs('BowIn', sm_(_b([(-.05, .16), (-.38, .18), (-.91, .27), (-1.40, .25), (-1.73, .11), (-1.97, -.07), (-1.88, -.29), (-1.65, -.55), (-1.36, -.90), (-1.04, -1.42), (-.62, -1.05), (-.30, -.76), (-.08, -.50), (.01, -.27)]), (5, 9)), KN, .38, bend=lambda x, y: -.06 + .34 * float(sm(.25, 1.0, abs(x))) + 1.12 * max(0, -y - .20) + float(sm(1.15, .45, abs(x))) * (.18 * float(sm(.10, .4, -y)) + .42 * max(0, -y - .32)) - .15 * max(0, y) + .04 * abs(x))
leafs('BowOut', sm_(_b([(.08, .11), (.23, .48), (.41, .79), (.76, 1.03), (1.20, 1.19), (1.55, 1.28), (1.69, 1.21), (1.65, .59), (1.63, .31), (1.84, -.29), (1.75, -.42), (1.47, -.53), (.94, -.57), (.59, -.44), (.32, -.29), (.12, -.18)]), (6, 8, 9)), KN, .34, bend=lambda x, y: -.12 + .07 * float(sm(.8, .15, x)) + .15 * max(0, x) - .66 * y + .05 * math.sin(x * 3.2 + y * 1.5))
# the knot and what hangs under it, set out from corners measured in five pictures of the turn: a flat band that leans back, two tail ends that close at a seam, and on them a lattice of bronze
unset_ = lambda P: np.asarray(P, float) - V(0, 0, -.05) - V(0, .19, 0) * (1 - .85 * sm(1.2, 2.2, np.abs(np.asarray(P, float)[..., :1])))      # build.py sets the chest back afterwards; these places are the final ones
KB_ = np.array([[(1.005, -.466, -2.655), (1.199, -.385, -2.574), (1.337, -.345, -2.467), (1.401, -.325, -2.485)], [(1.17, -.61, -2.79), (1.33, -.545, -2.74), (1.44, -.485, -2.70), (1.51, -.450, -2.68)], [(1.332, -.695, -2.913), (1.44, -.660, -2.905), (1.54, -.620, -2.88), (1.614, -.585, -2.859)], [(1.339, -.662, -3.028), (1.476, -.560, -3.005), (1.55, -.555, -2.99), (1.616, -.526, -2.981)]])
KB_[2] = KB_[2] * (.42, 1, .42) + KB_[3] * (.58, 0, .58)      # the lower rim turns under only at the very end
def knotband():
    n = nrm(np.cross(KB_[2, 1] - KB_[0, 1], KB_[1, 3] - KB_[1, 0])); n = n * -np.sign(n[1]); g = lambda A, k: np.stack([np.stack([np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(c)), c[:, a]) for a in range(3)], 1) for c in A])
    F_ = g(np.swapaxes(g(KB_, 9), 0, 1), 13); F_ = np.swapaxes(F_, 0, 1); a, b = np.linspace(-1, 1, 9), np.linspace(-1, 1, 13); F_ = F_ + n * (.012 * (1 - a ** 4)[None, :, None] * (1 - b ** 4)[:, None, None]); c_ = F_.mean((0, 1)); m_ = c_ + (F_ - c_) * 1.0 - n * .10; B_ = c_ + (F_ - c_) * .88 - n * .22; K_, M_ = 9, 13
    rim = lambda o: [o + i for i in range(K_)] + [o + i * K_ + K_ - 1 for i in range(1, M_)] + [o + (M_ - 1) * K_ + i for i in range(K_ - 2, -1, -1)] + [o + i * K_ for i in range(M_ - 2, 0, -1)]
    N = K_ * M_; f = grid(K_, M_); q0 = F_.reshape(-1, 3); u, v = q0[f[0][1]] - q0[f[0][0]], q0[f[0][2]] - q0[f[0][0]]; ok = np.cross(u, v) @ n > 0; F = [t if ok else t[::-1] for t in f]; ra, rb, rc = rim(0), rim(N), rim(2 * N)
    for x, y in ((ra, rb), (rb, rc)):
        for i in range(len(x)): q = (x[i], x[(i + 1) % len(x)], y[(i + 1) % len(x)], y[i]); w = np.vstack([q0, m_.reshape(-1, 3), B_.reshape(-1, 3)]); F.append(q if np.cross(w[q[1]] - w[q[0]], w[q[2]] - w[q[0]]) @ (w[q[0]] - c_ + n * .1) > 0 else q[::-1])
    e_ = [F_[i, 0] for i in range(1, 13, 2)] + [F_[12, i] for i in (0, 2, 4, 6, 8)]; C.tube('KnotRim', list(unset_(np.array(e_) + n * .004)), [.003] + [.0065] * 9 + [.003], .0065, 'Black', sw, 6)
    C.add('KnotBand', unset_(np.vstack([q0, m_.reshape(-1, 3), B_.reshape(-1, 3)])), F, 'KnotT', sw, np.tile(np.c_[np.tile(np.arange(9) / 8, 13), np.repeat(1 - np.arange(13) / 12, 9)], (3, 1)), 'dark', .008, fix=False)
knotband()
PLX_ = np.array([(460, 1038), (435, 1222), (350, 1080), (567, 1083), (325, 1212), (540, 1210), (640, 1230), (228, 1215)], float); PL3_ = np.array([(1.401, -.471, -3.028), (1.512, -.782, -3.319), (1.24, -.614, -3.104), (1.603, -.409, -3.107), (1.327, -.897, -3.321), (1.713, -.714, -3.327), (1.858, -.587, -3.364), (1.145, -.969, -3.320)])      # one picture's pixels and where they lie
plb_ = lambda u, v: np.stack([1 + 0 * u, (u - 440) / 200, (v - 1140) / 200, (u - 440) * (v - 1140) / 4e4], -1); PLC_ = np.linalg.lstsq(plb_(*PLX_.T), PL3_, rcond=None)[0]; onpl = lambda L, o=0.: plb_(*np.asarray(L, float).T) @ PLC_ + nrm(V(-.35, -1, .45)) * o
def sheetcut(name, L, o, mat, line, lw):
    L = np.array(L, float); L = np.vstack([a + (b - a) * np.linspace(0, 1, 6, endpoint=False)[:, None] for a, b in zip(L, np.roll(L, -1, 0))]); c = L.mean(0); R_ = np.linspace(1, 0, 6); Q = np.vstack([c + (L - c) * q for q in R_]); K_ = len(L); F = grid(K_, 6) + [(i * K_ + K_ - 1, i * K_, i * K_ + K_, i * K_ + 2 * K_ - 1) for i in range(5)]
    P = onpl(Q, o); T_ = tris(F); s_ = np.cross(P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]]).sum(0) @ V(-.35, -1, .45) > 0; C.add(name, unset_(P), T_ if s_ else T_[:, ::-1], mat, sw, np.c_[(Q[:, 0] - 190) / 500, (1370 - Q[:, 1]) / 350], line, lw, fix=False)
sheetcut('TailTopB', [(455, 1025), (535, 1028), (612, 1147), (690, 1262), (735, 1335), (640, 1365), (420, 1335), (436, 1222)], .040, 'Cloth', None, .010); sheetcut('TailTopA', [(395, 1040), (462, 1025), (436, 1222), (420, 1345), (320, 1365), (262, 1325), (240, 1215), (330, 1085)], .036, 'Cloth', None, .010)
sheetcut('PlaqueA', [(350, 1080), (400, 1090), (455, 1094), (434, 1236), (385, 1283), (318, 1312), (262, 1285), (228, 1240), (232, 1200), (322, 1130)], .092, 'BowPlate', 'dark', .008); sheetcut('PlaqueB', [(455, 1094), (515, 1091), (567, 1083), (578, 1118), (640, 1222), (636, 1262), (596, 1300), (540, 1312), (478, 1278), (434, 1236)], .098, 'BowPlate', 'dark', .008)
onb = lambda x, z: torso(tedge(KN[2] + z, KN[0] + x, 1), KN[2] + z, .19); 
C.tube('KnotSeam', list(unset_(onpl([(461, 1030), (450, 1110), (434, 1230), (424, 1310), (418, 1360)], .112))), [.010, .013, .014, .011, .003], .008, 'Black', sw, 6)
# the glove: a heart cut out over the back of the hand, the embroidery that closes it runs up the wrist
hwL = lambda P: mixw({'forearm_L': np.ones(len(P))}, {'hand_L': np.ones(len(P))}, sm(-.35, .15, (np.asarray(P) - WR) @ FD))
def onhand(b, a, off):
    rx = np.interp(a, [-.12, .10, .40, .75, 1.05, 1.28, 1.38], [.285, .31, .43, .51, .51, .48, .40]); ry = np.interp(a, [-.12, .10, .40, .75, 1.05, 1.28, 1.38], [.285, .28, .30, .30, .25, .19, .08]); return WR + FD * a + Ha * b + Hn * (ry * max(0, 1 - min(1, abs(b) / rx) ** 2.4) ** (1 / 2.4) - .03 * float(sm(.1, .6, a)) + off)
za = np.linspace(.02, .86, 16); wa = np.interp(za, [.02, .12, .24, .38, .55, .72, .86], [.10, .20, .245, .235, .165, .075, .0]); xb = np.linspace(-1, 1, 9); C.add('HeartSkin', np.array([onhand(w * q, a, .022) for a, w in zip(za, wa) for q in xb]), grid(9, 16), 'SkinGlow', hwL, None, None, nor=np.tile(Hn, (144, 1)), fix=False)
for m in (-1, 1):
    for i, (L, w) in list(enumerate((([(0, 1.02), (.09, .80), (.20, .60), (.29, .40), (.30, .20), (.22, .04), (.10, -.02), (.02, .10), (.05, .24), (.13, .22), (.13, .14)], [.010, .030, .036, .038, .038, .036, .032, .030, .028, .022, .010]), ([(.03, .06), (.05, -.10), (.13, -.22), (.10, -.36)], [.030, .034, .028, .006]))))[:1]: C.tube(f'GloveHeart{i}{m}', np.array([onhand(m * b, a, .030) for b, a in spline(L, 8 * len(L))]), w, np.array(w) * .55, 'White', hwL, 6, line='mid', lw=.018)
    for i, L in enumerate(() and ([(.0, .99), (.10, .965), (.26, .945), (.34, .955), (.26, .965)], [(.03, .955), (.14, .925), (.34, .905), (.44, .918)], [(.02, .925), (.10, .885), (.28, .865), (.36, .880)])): C.tube(f'GloveVine{i}{m}', np.array([onarm(u, .10 + m * g, float(np.interp(u, [.86, .90, .97, 1.0], [.375, .350, .300, .295])) + .020, 'L')[0] for g, u in spline(L, 24)]), [.014, .026, .022, .005], [.008, .014, .012, .004], 'White', armw('L'), 6, line='mid', lw=.014)
o = leg(np.array([1.9]), np.array([-27.35]), .10)[0] * V(-1, 1, 1); flower('AnkleR', o, V(-1, .35, .1), .46, False, legw('R'), 5, .4, .3)      # the black flower on her right ankle
