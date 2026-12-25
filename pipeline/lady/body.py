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
t = np.linspace(-1.35, 1.35, 61); z = np.linspace(-2.35, -7.0, 48); T_, Z_ = np.meshgrid(t, z); P = torso(T_, Z_).reshape(-1, 3); C.add('Bust', P, grid(61, 48), 'Bust', shoulderw, uvbox(bb, P[:, 0], P[:, 2]), centre=V(0, .3, -4.5))
# jacket: two fronts that meet below the bust, and a back
VX = lambda z: mono(z, [-2.2, -2.7, -3.3, -4.0, -4.6, -5.1, -5.55, -5.8, -6.6, -8.8], [1.14, 1.24, 1.24, 1.08, .84, .52, .14, .0, -.32, -.40])      # neckline: x of the edge
zj = np.r_[np.linspace(-2.2, -5.7, 34), np.linspace(-5.85, -8.8, 18)]; EDGE = {}
def tedge(z, x, s):   # angle at which the torso surface reaches x
    g = np.linspace(-1.5, 1.5, 241); q = torso(g, np.full(241, z), .07)[:, 0]; return np.interp(x, q, g)
for s, S in ((1, 'L'), (-1, 'R')):
    P = []; n = 32
    for z in zj:
        te = tedge(z, s * VX(np.array([z]))[0], s); q = torso(np.linspace(te, s * np.pi / 2, n), np.full(n, z), .09 if s > 0 else .06); P.append(q)
    P = np.array(P); EDGE[S] = P[:, 0].copy(); Q = P.reshape(-1, 3); C.add('Jacket' + S, Q, grid(n, len(zj)), 'Jacket', shoulderw, uvbox(jb, Q[:, 0], Q[:, 2]), 'dark', .022, centre=V(0, .3, -4.5))
    L = EDGE[S][:33]; C.tube('Lapel' + S, L + V(0, -.02, 0), [.07, .085, .07, .03], [.05, .06, .05, .04], 'White', shoulderw, 8, line='dark', lw=.020)
t = np.linspace(np.pi / 2, 3 * np.pi / 2, 49); T_, Z_ = np.meshgrid(t, zj); P = torso(T_, Z_, .07).reshape(-1, 3); C.add('JacketBack', P, grid(49, len(zj)), 'Jacket', shoulderw, uvbox(jb, 6.8 - P[:, 0], P[:, 2]), 'dark', .022, centre=V(0, .3, -4.5))
for S, s in SG.items():    # raised straps crossing over the hip above each slit
    on_ = lambda x, z: torso(tedge(z, s * x, 1), z, .19)
    for i, L in enumerate(([(1.0, -8.35), (1.0, -8.9), (1.34, -9.3), (1.28, -9.75), (1.72, -10.5)], [(1.9, -8.45), (1.78, -8.95), (2.08, -9.35), (2.02, -9.8), (1.72, -10.5)], [(1.68, -9.2), (1.52, -9.6), (1.70, -10.05), (1.86, -9.6), (1.68, -9.2)], [(2.08, -9.35), (2.42, -9.75), (2.62, -10.4)])): C.tube(f'HipStrap{S}{i}', np.array([on_(a, b) for a, b in spline(L, 9 * len(L))]), .085, .045, 'White', trunk, 7, line='soft', lw=.022)
# waist: stiff white panel, strap, buckle and its scroll
def around(z0, z1, off, a0, a1, n=60, m=5, dz=lambda t: 0 * t, th=.04): t = np.linspace(a0, a1, n); return np.vstack([torso(t, z + dz(t), off + th * math.sin(np.pi * j / (m - 1)) ** .5) for j, z in enumerate(np.linspace(z0, z1, m))]).reshape(-1, 3), grid(n, m)
P, F = around(-7.12, -8.42, .13, 0, 2 * np.pi, 97, 7); C.add('Waist', P, F, 'White', trunk, None, 'dark', .024)
for z in (-7.16, -8.38): C.tube(f'WaistRim{z}', torso(np.linspace(0, 2 * np.pi, 97), np.full(97, z), .16), .04, .04, 'White', trunk, 6, caps=False, line='soft', lw=.018)
BZ = -7.82; tb0, tb1 = tedge(BZ, -.42, 1), 1.75; P, F = around(BZ + .30, BZ - .30, .21, tb0, tb1, 40, 5); C.add('Belt', P, F, 'Black', trunk, None, 'dark', .024)
for i, x in enumerate((-.22, 1.42, 1.68)): C.ball(f'BeltStud{i}', torso(tedge(BZ, x, 1), BZ, .27), .045, 'Pearl', trunk, 8, 6)
b0 = torso(tedge(BZ, .50, 1), BZ, .32); a = np.linspace(0, 2 * np.pi, 41); C.tube('BuckleRing', b0 + np.c_[.45 * np.cos(a), .05 * np.cos(a), .45 * np.sin(a)], .070, .060, 'Bronze', trunk, 8, caps=False, line='dark', lw=.018)
C.tube('BuckleRing2', b0 + np.c_[.50 + .34 * np.cos(a), .10 - .16 * np.cos(a), .02 + .34 * np.sin(a)], .055, .050, 'Bronze', trunk, 8, caps=False, line='dark', lw=.016); C.tube('BuckleTongue', [b0 + V(-.10, -.02, .40), b0 + V(.12, -.14, .0), b0 + V(.30, -.10, -.34)], [.05, .06, .03], .035, 'Bronze', trunk, 8, line='dark', lw=.014); C.ball('BuckleDisc', b0 + V(-.02, .05, 0), (.34, .06, .34), 'Black', trunk, 16, 8)
def curls(name, o, k, w8, mat='Silver', on=None, r=.045, flip=1, line='dark'):
    """Raised filigree laid on a surface: on(x, z) -> point."""
    A_ = np.linspace(0, 4.6, 18); L = [[(0, -.5), (-.05, -.2), (-.03, .05)] + [(.23 + .20 * (1 - t / 5.4) * math.cos(t + 2.7), .24 + .20 * (1 - t / 5.4) * math.sin(t + 2.7)) for t in A_], [(-.05, -.15), (0, -.3)] + [(.17 - .15 * (1 - t / 5.4) * math.cos(t + 2.2), -.22 + .15 * (1 - t / 5.4) * math.sin(t + 2.2)) for t in A_], [(-.03, .05), (-.16, .25), (-.10, .5)], [(-.05, -.2), (-.22, -.1), (-.28, .08), (-.17, .14)], [(-.05, -.2), (-.25, -.32), (-.20, -.46)]]
    for i, l in enumerate(L): P = spline([on(o[0] + flip * a * k, o[1] + b * k) for a, b in l], 8 * len(l) if len(l) < 9 else 60); C.tube(f'{name}{i}', P, np.array([.6, 1, 1, .5]) * r, np.array([.6, 1, 1, .5]) * r, mat, w8, 7, line=line, lw=.014)
on_ = lambda x, z, o=.245: torso(tedge(z, x, 1), z, o)
P, F = around(BZ + .47, BZ - .47, .17, tedge(BZ, -1.72, 1), tedge(BZ, -.44, 1), 24, 7); C.add('BeltPlate', P, F, 'White', trunk, None, 'dark', .022)
def coil(o, r, a0, turns, tail): t = np.linspace(0, turns * 2 * np.pi, 34); q = r * (1 - .80 * t / t[-1]); return list(tail) + [(o[0] + a * math.cos(a0 + b), o[1] + a * math.sin(a0 + b)) for a, b in zip(q, t)]
for i, (l, w) in enumerate(((coil((.10, -.12), .26, 2.7, 1.35, [(-.62, -.20), (-.42, -.34), (-.28, -.20)]), .078), (coil((.17, .24), .16, 3.6, 1.05, [(-.16, .02), (-.05, .10)]), .066), (coil((-.26, .06), .12, .2, 1.0, []), .056), ([(-.10, .16), (-.20, .32), (-.34, .44)], .060), ([(.34, -.20), (.40, -.02), (.34, .10)], .055), ([(-.05, -.36), (.12, -.44), (.30, -.40)], .055))):      # a cloud of coils: one large, two small, short leaves
    P = spline([on_(-1.06 + a, BZ + b) for a, b in l], 70 if len(l) > 9 else 18); C.tube(f'BeltScroll{i}', P, np.array([.35, 1, 1, .8, .5]) * w, np.array([.35, 1, 1, .8, .5]) * w * .8, 'Silver', trunk, 7, line='dark', lw=.014)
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
armtube('SleeveL', 'L', [(.0, .50), (.05, .70), (.13, .80), (.25, .80), (.36, .78), (.45, .83), (.55, 1.10), (.63, 1.28), (.69, 1.26), (.735, .98), (.765, .60)], 'SleeveL', n=36, m=52, fold=lambda g, u: .035 * np.cos(g * 7 + 2 * u) * sm(.5, .74, u) + .04 * np.sin(u * 60 + g) * np.exp(-((u - .47) / .06) ** 2), squash=.95)
armtube('CuffL', 'L', [(.755, .58), (.765, .68), (.80, 1.02), (.855, 1.34)], 'White', n=120, m=8, fold=lambda g, u: .21 * np.sin(g * 6 + 1.1 * np.sin(g * 6) + .8 * np.sin(g * 2)) * sm(.76, .86, u)); armtube('CuffL2', 'L', [(.80, .60), (.84, .80), (.90, 1.02)], 'White', n=120, m=6, fold=lambda g, u: .22 * np.cos(g * 6 + 2 + 1.3 * np.sin(g * 3)) * sm(.80, .90, u)); armtube('CuffInL2', 'L', [(.90, .99), (.84, .70), (.81, .45)], 'CuffIn', n=120, m=5, fold=lambda g, u: .22 * np.cos(g * 6 + 2 + 1.3 * np.sin(g * 3)) * sm(.80, .90, u), line=None); armtube('CuffInL', 'L', [(.855, 1.31), (.80, .92), (.775, .50)], 'CuffIn', n=120, m=6, fold=lambda g, u: .21 * np.sin(g * 6 + 1.1 * np.sin(g * 6) + .8 * np.sin(g * 2)) * sm(.76, .86, u), line=None); armtube('CuffTieL', 'L', [(.748, .60), (.757, .64), (.768, .60)], 'Silver', n=28, m=5)
armtube('GloveL', 'L', [(.70, .46), (.80, .43), (.90, .35), (.97, .30), (1.0, .295)], 'White', n=20, m=16, line='soft')
# her right: a short puff tied with black flowers, a frill below it, then the black glove
armtube('SleeveR', 'R', [(.0, .50), (.05, .70), (.13, .80), (.24, .93), (.32, 1.16), (.395, 1.18), (.445, .90), (.47, .64)], 'SleeveR', n=36, m=36, fold=lambda g, u: .04 * np.cos(g * 7) * sm(.28, .46, u), v01=(1, .22), squash=.95)
armtube('FrillR', 'R', [(.455, .62), (.48, .80), (.53, 1.18), (.61, 1.58)], 'White', n=120, m=9, fold=lambda g, u: .24 * np.sin(g * 6 + 2 + 1.1 * np.sin(g * 6) + .8 * np.sin(g * 2)) * sm(.47, .59, u)); armtube('FrillInR', 'R', [(.61, 1.55), (.53, 1.08), (.49, .55)], 'CuffIn', n=120, m=7, fold=lambda g, u: .24 * np.sin(g * 6 + 2 + 1.1 * np.sin(g * 6) + .8 * np.sin(g * 2)) * sm(.47, .59, u), line=None); armtube('BandR', 'R', [(.440, .74), (.452, .84), (.478, .84), (.49, .70)], 'Black', n=28, m=6)
armtube('ArmSkinR', 'R', [(.40, .50), (.62, .48)], 'Skin', n=18, m=8, line=None); armtube('GloveR', 'R', [(.535, .505), (.55, .535), (.62, .55), (.72, .52), (.82, .43), (.92, .35), (1.0, .345)], 'Glove', n=24, m=28, uvs=(1, 1), v01=(1.9, .3)); armtube('GloveRimR', 'R', [(.532, .53), (.538, .56), (.546, .53)], 'Black', n=24, m=5)
def onarm(u, g, off, S):   # a point on the arm surface: g = 0 outside, pi/2 in front
    c = arm(np.array([u]))[0]; T = nrm(arm(np.array([min(1, u + .01)]))[0] - arm(np.array([u - .01]))[0]); a1 = nrm(np.cross(T, V(0, 1, 0))); a1 *= np.sign(a1[0]); a2 = nrm(np.cross(T, a1)); a2 *= -np.sign(a2[1]); d = a1 * math.cos(g) + a2 * math.sin(g); m = V(SG[S], 1, 1); return (c + d * off) * m, d * m
for i, (g, r) in enumerate(((.35, .56), (1.5, .44), (-.9, .44), (2.7, .36))): o, d = onarm(.466, g, .90, 'R'); flower(f'BandF{i}', o, d, r, False, armw('R'), 5, .35, i)
o, d = onarm(.90, .55, .40, 'R'); flower('WristF', o, d, .62, False, armw('R'), 5, .5, .3); armtube('BraceletR', 'R', [(.925, .37), (.932, .42), (.945, .42), (.952, .37)], 'Gold', n=20, m=5)
for i, g in enumerate((.9, 1.35, 1.8)):
    o, d = onarm(.94, g, .41, 'R'); e, _ = onarm(.94, g + .8, .41, 'R'); C.tube(f'Chain{i}', spline([o, (o + e) / 2 + V(0, -.05, -.45 - .12 * i), e], 14), .022, .022, 'Gold', 'forearm_R', 5)
o, d = onarm(.915, 1.5, .39, 'R'); q, _ = onarm(.985, 1.5, .36, 'R')
# ---------------------------------------------------------------- hands
CL = dict(finger1=(2.35, .55), finger2=(2.75, .18), finger3=(2.60, -.20), finger4=(2.10, -.58), thumb=(1.95, .35))      # blades: length, how far they fan out
def fingw(n, S):
    m = V(SG[S], 1, 1); P0 = [R.head[f'{n}a_{S}'], R.head[f'{n}b_{S}'], R.head[f'{n}c_{S}'], R.tail[f'{n}c_{S}']]
    def f(P): u = W.poly(np.asarray(P), P0); w = {'hand_' + S: np.ones(len(P))}; d = nrm(P0[1] - P0[0]); a = (np.asarray(P) - P0[0]) @ d; w = mixw(w, {f'{n}a_{S}': np.ones(len(P))}, sm(-.12, .14, a)); w = mixw(w, {f'{n}b_{S}': np.ones(len(P))}, sm(.72, 1.28, u)); return mixw(w, {f'{n}c_{S}': np.ones(len(P))}, sm(1.72, 2.28, u))
    return f
for S, s in SG.items():
    m = V(s, 1, 1); mat = 'White' if S == 'L' else 'Glove'; ln = 'soft' if S == 'L' else 'dark'; hw = lambda P, S=S: mixw({'forearm_' + S: np.ones(len(P))}, {'hand_' + S: np.ones(len(P))}, sm(-.35, .15, (np.asarray(P) * V(SG[S], 1, 1) - WR) @ FD))
    L = [(-.12, .285, .285), (.10, .31, .28), (.40, .43, .30), (.75, .51, .30), (1.05, .51, .25), (1.28, .48, .19), (1.38, .40, .08)]; cc = np.array([WR + FD * a - Hn * .03 * sm(.1, .6, a) for a, _, _ in L]); C.tube('Palm' + S, spline(cc * m, 18), [b for _, b, _ in L], [c for _, _, c in L], mat, hw, 18, side=Ha * m, p=2.4, line=ln, lw=.018)
    C.tube('Thenar' + S, [(WR + FD * a + Ha * b - Hn * n_) * m for a, b, n_ in ((.02, .06, .10), (.25, .20, .15), (.50, .36, .15), (.80, .50, .13))], [.12, .23, .22, .13], [.10, .19, .18, .12], mat, hw, 12, side=Ha * m, line=None)      # the soft heel of the thumb
    for n, P, r in FING:
        big = 1.14 if S == 'L' else 1.18; c = spline(np.array(P) * m, 24); rr = np.array([r[0] * 1.08, r[0], r[0] * .96, r[1] * 1.02, r[1] * .94, r[2] * .98, r[2] * .95, r[2] * (.84 if S == 'L' else .6), r[2] * .42]) * big; C.tube(f'{n}{S}', c, rr, rr * .97, mat, fingw(n, S), 12, side=Ha * m, line=ln, lw=.016)
        if S == 'R':      # an armoured finger: three scales, each flaring over the next and ending in a thorn, then a long hooked talon; the blade of light grows out of it
            d = nrm(c[-1] - c[-5]); bk = Hn * m; L_ = CL[n][0]; sp = Ha * m * CL[n][1]; r1 = r[1] * big; c0 = c[17]
            tal = spline([c[15] + bk * r1 * .15, c[-3] + bk * r1 * .20, c[-1] + d * .30 + bk * .10, c[-1] + d * .62 + bk * .06], 14); C.tube(f'Talon{n}', tal, [r1 * 1.15, r1 * 1.38, r1 * 1.05, r1 * .55, .006], [r1 * 1.05, r1 * 1.25, r1 * .95, r1 * .50, .006], 'GoldDark', f'{n}c_R', 10, side=Ha * m, line='dark', lw=.013)
            cl = spline([c[-4], c[-1] + d * .15, c[-1] + d * L_ * .35 + bk * .10 + sp * .10, c[-1] + d * L_ * .70 - bk * .20 + sp * .32, c[-1] + d * L_ - bk * 1.05 + sp * .60], 18); C.tube(f'Claw{n}', cl, [r1 * 1.3, r1 * 1.75, r1 * 1.85, r1 * 1.1, .008], [r1 * 1.15, r1 * 1.35, r1 * 1.1, r1 * .6, .008], 'Claw', f'{n}c_R', 8, morph=dict(sheathe=np.tile(c0, (18 * 9, 1))), uv=np.c_[np.tile(np.linspace(0, 1, 9), 18), np.repeat(np.linspace(1, 0, 18), 9)], side=Ha * m, line='dark', lw=.014)
            for j, (q, e, k, hz) in enumerate(((0, 8, 1.18, 2.1), (7, 13, 1.14, 1.9), (12, 18, 1.08, 1.6))):
                C.tube(f'Scale{n}{j}', spline([c[q] + bk * r1 * .10, (c[q] + c[e]) / 2 + bk * r1 * .16, c[e] + bk * r1 * .34], 7), [r1 * k, r1 * k * 1.06, r1 * k * 1.24], [r1 * k * .96, r1 * k, r1 * k * 1.08], 'Black', fingw(n, S), 10, side=Ha * m, line='dark', lw=.012)
                C.tube(f'Thorn{n}{j}', spline([c[q] + bk * r1 * .85, (c[q] + c[e]) / 2 + bk * r1 * 1.16, c[e] + bk * r1 * 1.42, c[e] + (c[e] - c[q]) * .42 + bk * r1 * hz], 9), [r1 * .20, r1 * .52, r1 * .46, .005], [.03, .07, .07, .005], 'Gold', fingw(n, S), 6, side=Ha * m, line='dark', lw=.010)
            if n != 'thumb':
                b_ = Hn * m; C.tube(f'Tendon{n}', spline([WR * m + FD * m * .02 + Ha * m * (np.dot(P[0] - WR, Ha) * .30) + b_ * .28, c[0] - d * .62 + b_ * .30, c[0] - d * .12 + b_ * .27, c[2] + b_ * .20], 14), [.03, .055, .085, .06], [.03, .06, .085, .06], 'Gold', hw, 8, side=Ha * m, line='dark', lw=.011); C.ball(f'KnuckleB{n}', c[1] + b_ * .17, (.125, .125, .105), 'Gold', fingw(n, S), 10, 6, line='dark', lw=.011)
C.tube('HandPlate', [(WR + FD * (.30 - .22 * abs(x) / .36) + Ha * x + Hn * (.315 - .30 * x * x)) * V(-1, 1, 1) for x in np.linspace(-.36, .36, 11)], [.02, .07, .13, .07, .02], [.02, .035, .05, .035, .02], 'Gold', hw, 8, side=FD * V(-1, 1, 1), line='dark', lw=.011)
# ---------------------------------------------------------------- legs
LG = table([(-10.4, 1.36, .12, 1.40, 1.45, 1.75), (-12.0, 1.44, .06, 1.40, 1.42, 1.62), (-13.5, 1.50, .02, 1.32, 1.34, 1.46), (-15.0, 1.56, -.02, 1.27, 1.32, 1.36), (-17.0, 1.61, -.06, 1.13, 1.19, 1.15), (-18.8, 1.65, -.08, .92, 1.00, .87), (-19.7, 1.67, -.08, .84, .95, .74), (-20.6, 1.70, -.03, .81, .81, .86), (-22.0, 1.76, .10, .88, .75, 1.15), (-23.2, 1.81, .20, .86, .70, 1.14), (-24.8, 1.85, .34, .72, .59, .89), (-26.4, 1.87, .48, .51, .46, .58), (-27.6, 1.88, .57, .425, .42, .47), (-28.3, 1.89, .60, .42, .48, .48), (-29.0, 1.89, .55, .42, .60, .50)])
def leg(t, z, off=0.): cx, cy, rx, rf, rb = np.moveaxis(LG(z), -1, 0); s, c = np.sin(t), np.cos(t); return np.stack([cx + (rx + off) * s, cy - np.where(c > 0, rf + off, rb + off) * c, np.broadcast_to(z, np.shape(cx))], -1)
def legw(S):
    def f(P): z = np.asarray(P)[:, 2]; o = np.ones(len(z)); w = mixw({'hips': o}, {'thigh_' + S: o}, sm(-10.3, -11.9, z)); w = mixw(w, {'shin_' + S: o}, sm(-18.8, -20.6, z)); return mixw(w, {'foot_' + S: o}, sm(-27.9, -28.8, z))
    return f
FT_ = table([(1.46, -28.9, -29.40, .05), (1.40, -28.62, -29.60, .26), (1.20, -28.30, -29.80, .42), (.75, -28.0, -29.88, .47), (.25, -28.45, -30.0, .47), (-.30, -29.08, -30.28, .48), (-.80, -29.56, -30.66, .53), (-1.30, -29.92, -30.90, .52), (-1.80, -30.18, -30.98, .41), (-2.25, -30.38, -31.0, .27), (-2.65, -30.60, -31.0, .13), (-2.92, -30.80, -30.98, .02)])
def foot(y, g, k=0.): t, b, w = np.moveaxis(FT_(y), -1, 0); c = (t + b) / 2; h = (t - b) / 2; s, q = np.sin(g), np.cos(g); e = .82; return np.stack([1.90 + (w + k) * np.sign(s) * np.abs(s) ** e, y + 0 * g, np.maximum(c + (h + k) * np.sign(q) * np.abs(q) ** e, -31.)], -1)
def footw(S): return lambda P: mixw(mixw({'shin_' + S: np.ones(len(P))}, {'foot_' + S: np.ones(len(P))}, sm(-27.9, -28.8, np.asarray(P)[:, 2])), {'toe_' + S: np.ones(len(P))}, sm(-1.05, -1.65, np.asarray(P)[:, 1]) * (np.asarray(P)[:, 2] < -29))
for S, s in SG.items():
    m = V(s, 1, 1); t = np.linspace(0, 2 * np.pi, 33); z = np.linspace(-10.4, -28.9, 64); T_, Z_ = np.meshgrid(t, z); C.add('Leg' + S, leg(T_, Z_).reshape(-1, 3) * m, grid(33, 64), 'SkinLeg', legw(S), None, 'skin', .020, centre=V(1.7 * s, 0, -20))
    y = np.linspace(.52, -1.45, 26); g = np.linspace(0, 2 * np.pi, 25); G_, Y_ = np.meshgrid(g, y); C.add('Foot' + S, foot(Y_, G_, np.interp(Y_, [-1.45, -.9, .2, .52], [-.22, -.10, -.06, -.16])).reshape(-1, 3) * m, grid(25, 26), 'Skin', footw(S), None, 'skin', .016, centre=V(1.9 * s, -.5, -29.9))
    y = np.linspace(1.46, -2.92, 46); op = mono(-y, [-1.46, -1.30, -1.12, -.75, 0, .7, 1.05, 1.28, 2.6], [.0, .0, .30, 1.25, 1.62, 1.62, 1.25, .0, .0]); P = np.array([foot(np.full(25, a), np.linspace(o, 2 * np.pi - o, 25), .04) for a, o in zip(y, op)]); hc = np.interp(y, [-.36, -.35, .2, .7, 1.1, 1.46], [9, -29.0, -28.92, -28.90, -28.88, -29.0])[:, None]; zb_ = P[:, :, 2].min(1)[:, None]; zt_ = np.maximum(P[:, :, 2].max(1)[:, None], zb_ + 1e-3); P[:, :, 2] = np.where(zt_ > hc, zb_ + (P[:, :, 2] - zb_) * np.clip((hc - zb_) / (zt_ - zb_), 0, 1), P[:, :, 2]); P[-1] = P[-1].mean(0); P[0] = P[0].mean(0); C.add('Shoe' + S, P.reshape(-1, 3) * m, grid(25, 46), 'White', footw(S), None, 'dark', .022, centre=V(1.9 * s, -.5, -29.9))
    rim = np.vstack([P[2:, 0][:28], P[2:, -1][:28][::-1]]); C.tube('ShoeRim' + S, rim * m, .028, .028, 'Silver', footw(S), 5)
    C.tube('Heel' + S, np.array([(1.90, 1.02, -29.70), (1.90, 1.16, -30.1), (1.90, 1.24, -30.6), (1.90, 1.27, -31.0)]) * m, [.42, .25, .15, .16], [.42, .24, .14, .15], 'White', 'foot_' + S, 12, line='dark', lw=.02); a = np.linspace(0, 2 * np.pi, 33); z0 = -27.75 + .10 * np.cos(a); C.tube('Anklet' + S, leg(a, z0, .035) * m, .034, .034, 'Gold', legw(S), 6, caps=False, line='dark', lw=.012)
    for q in (-1, 1): C.tube(f'AnkStrap{S}{q}', leg(a, -28.12 + q * .30 * np.sin(a), .05) * m, .045, .02, 'Silver', legw(S), 6, caps=False, line='dark', lw=.012)
    o = leg(np.array([0.]), np.array([-27.65]), .08)[0] * m
    for i, (dx, dz) in enumerate(((.20, .20), (-.20, .20), (.13, -.17), (-.13, -.17), (0, -.45))): C.tube(f'AnkF{S}{i}', [o, o + V(dx * .6, -.05, dz * .6), o + V(dx, .02, dz)], [.03, .07, .01], [.02, .03, .01], 'Gold', legw(S), 6, line='dark', lw=.010)
    for i, q in enumerate((-1, 1)): o = foot(np.array(-1.42), np.array(0.), .10) * m; C.tube(f'ShoeBow{S}{i}', [o, o + V(q * .13, -.03, .07), o + V(q * .26, .02, .03)], [.04, .09, .03], [.03, .05, .02], 'Black', 'toe_' + S, 8, side=V(0, .5, 1), line='dark', lw=.012)
    C.ball('ShoePearl' + S, foot(np.array(-1.42), np.array(0.), .15) * m, .07, 'Pearl', 'toe_' + S, 8, 6)
    sh = [leg(np.array([a]), np.array([b]), .012)[0] * m for a, b in ((.05, -19.15), (.30, -19.45), (.36, -19.85), (.18, -20.15))]; C.tube('KneeLine' + S, spline(sh, 14), [.004, .022, .018, .003], .008, 'SkinDim', legw(S), 5)
# garter tracery painted in relief on her right thigh
gw = legw('R'); onl = lambda x, z: leg(np.array([.42 + x * .80 / 1.2]), np.array([-14.35 + (z + 15.2) * .74]), .055)[0] * V(-1, 1, 1)
for i, L in enumerate(([(0, -15.72), (-.30, -15.35), (-.42, -15.05), (-.24, -14.86), (0, -15.06), (.24, -14.86), (.42, -15.05), (.30, -15.35), (0, -15.72)], [(-1.05, -15.02), (-.78, -14.92), (-.60, -14.50), (-.34, -14.62), (0, -14.80), (.34, -14.62), (.60, -14.50), (.78, -14.92), (1.05, -15.02)], [(-1.05, -15.24), (-.74, -15.28), (-.50, -15.62), (-.16, -15.98), (0, -16.95), (.16, -15.98), (.50, -15.62), (.74, -15.28), (1.05, -15.24)])): C.tube(f'Garter{i}', np.array([onl(a, b) for a, b in spline(L, 12 * len(L))]), .070, .022, 'White', gw, 6, side=V(0, 0, 1), line='soft', lw=.014)
for i, z in enumerate((-14.23, -14.40)): C.tube(f'GarterBand{i}', leg(np.linspace(1.10, 2 * np.pi - .26, 40), np.full(40, z), .045) * V(-1, 1, 1), .055, .018, 'White', gw, 6, side=V(0, 0, 1), line='soft', lw=.014)
# ---------------------------------------------------------------- pearls, scarf
for i, g in enumerate(np.linspace(-2.05, 2.05, 17)): x, y = 1.02 * math.sin(g), .36 - .88 * math.cos(g); C.ball(f'Pearl{i}', V(x * .93, y, -1.72 - .36 * math.cos(g) - .06), .150, 'Pearl', neckw, 10, 7, line='soft', lw=.014)
def pillow(name, L, o, a, b, n, d, mat, w8, bend=None, uvk=1., lw=.022, m=7, waves=0., back_=.45):
    """A puffed piece of cloth: outline L in the plane (a, b) around o, thickness d along n. bend(x, y) lifts it off the plane."""
    Q = spline(list(L) + [L[0]], 6 * len(L)); c = Q.mean(0); K = len(Q); P = []; uv = []; ex = np.abs(Q).max(0)
    for sg in (1, -1):
        for r in np.linspace(1, 0, m):
            q = c + (Q - c) * r; h = d * math.sqrt(1 - r ** 2) * (1 if sg > 0 else back_); q3 = o + np.outer(q[:, 0], a) + np.outer(q[:, 1], b) + np.outer(sg * h * (1 + waves * np.cos(np.arctan2(*(Q - c).T) * 5)) + (np.array([bend(*e) for e in q]) if bend else 0), n); P.append(q3); uv += [(.5 + .5 * e[0] / ex[0] * uvk, .5 + .5 * e[1] / ex[1] * uvk) for e in q]
    P = np.vstack(P); F1 = grid(K, m); F2 = [tuple(i + K * m for i in f)[::-1] for f in F1]; T_ = tris(F1 + F2); fn = np.cross(P[T_[:len(F1) * 2][:, 1]] - P[T_[:len(F1) * 2][:, 0]], P[T_[:len(F1) * 2][:, 2]] - P[T_[:len(F1) * 2][:, 0]]).sum(0); return C.add(name, P, T_ if fn @ n > 0 else T_[:, ::-1], mat, w8, uv, 'dark', lw, fix=False)
BS = .92; KN = V(1.34, -1.66, -2.88); sw = lambda P: shoulderw(np.asarray(P)); fx, fz, fn_ = nrm(V(1, .18, .0)), V(0, -.15, 1), nrm(V(.12, -1, .1))
def leafs(name, L, o, d, mat='Scarf', bend=None, k=1.): pillow(name, [(a * BS, b * BS) for a, b in L], o, fx, fz, fn_, d, mat, sw, bend, k, lw=.020)
soft = lambda L: [q for a, b in zip(L, L[1:] + L[:1]) for q in (tuple(np.array(a) * .84 + np.array(b) * .16), tuple(np.array(a) * .5 + np.array(b) * .5), tuple(np.array(a) * .16 + np.array(b) * .84))]      # rounded corners
sharp = lambda L: [q for a, b in zip(L, L[1:] + L[:1]) for q in (a, tuple(np.array(a) * .93 + np.array(b) * .07), tuple(np.array(a) * .5 + np.array(b) * .5), tuple(np.array(a) * .07 + np.array(b) * .93))]      # keeps corners
leafs('BowIn', soft([(-.06, .20), (-.70, .40), (-1.40, .38), (-1.95, .10), (-1.62, -.62), (-1.10, -1.42), (-.62, -1.05), (-.06, -.20)]), KN, .34, bend=lambda x, y: -.08 - .05 * x * x)
leafs('BowOut', soft([(.06, .20), (.42, .84), (1.10, 1.50), (1.68, 1.22), (1.98, .62), (2.24, -.02), (1.45, -.34), (.62, -.34), (.06, -.18)]), KN, .36, bend=lambda x, y: -.03 - .10 * max(0, x) - .34 * x * x - .34 * max(0, y))
leafs('BowTailA', sharp([(-.14, .0), (.10, .0), (.44, -.95), (.40, -1.75), (.02, -2.55), (-.42, -1.60), (-.44, -.75)]), KN + V(-.02, .02, -.08), .06, bend=lambda x, y: .16 * sm(0, -1.0, y) - .10 * sm(-1.0, -2.4, y))
leafs('BowTailB', sharp([(-.02, .02), (.18, .02), (.80, -.80), (1.12, -1.62), (1.02, -2.45), (.56, -1.85), (.18, -.95)]), KN + V(.06, .06, -.06), .06, bend=lambda x, y: .34 * sm(0, -1.5, y) - .05 * max(0, x))
C.ball('BowKnot', KN + V(0, -.10, 0), (.19, .15, .27), 'Scarf', sw, 12, 8, line='dark', lw=.02)
C.tube('BowPin', [KN + V(-.05, -.28, -.18), KN + V(.05, -.30, -.42)], [.10, .05], .05, 'Gold', sw, 8, line='dark', lw=.012); curls('GloveScroll', (0, 0), 1., armw('L'), 'Silver', lambda x, z: onarm(.885 - z * .10, .35 + x * 1.5, .37 - .3 * max(0, .85 - (.885 - z * .10)) * 0, 'L')[0], .028); C.ball('BowGem', KN + V(0, -.32, -.16), .08, 'Silver', sw, 8, 6, line='dark', lw=.012)
o = leg(np.array([.25]), np.array([-27.60]), .16)[0] * V(-1, 1, 1); flower('AnkleR', o, V(-.25, -1, .1), .46, False, legw('R'), 5, .4, .3)      # the black flower on her right ankle
