# skeleton of the limbs, robe, sleeves, sash, skirt, legs, hands (run inside build.py)
S0, EL, WR = V(2.45, 1.0, -3.45), V(3.75, 1.32, -7.8), V(5.30, .62, -12.15); HK = .80; fa = nrm(V(.10, -.16, -1)); hb = V(0, -1, 0); hb = nrm(hb - fa * (hb @ fa)); hn = np.cross(fa, hb); hn = hn * np.sign(hn[0]); HF = np.stack([fa, hb, hn]); HIPJ, KNEE, ANK, BALL = V(1.35, .10, -11.3), V(1.75, .35, -20.6), V(1.84, .55, -28.1), V(1.95, -1.55, -29.55)
for S, s in SG.items():
    m = V(s, 1, 1); R.bone('clavicle_' + S, V(.4, .7, -2.7) * m, S0 * m, 'chest'); R.bone('upperarm_' + S, S0 * m, EL * m, 'clavicle_' + S); R.bone('cap_' + S, S0 * m, (S0 * .6 + EL * .4) * m, 'clavicle_' + S); R.bone('forearm_' + S, EL * m, WR * m, 'upperarm_' + S); R.bone('hand_' + S, WR * m, (WR + fa) * m, 'forearm_' + S); hand.bones(R, S, WR, HF, HK)
    R.bone('thigh_' + S, HIPJ * m, KNEE * m, 'hips'); R.bone('shin_' + S, KNEE * m, ANK * m, 'thigh_' + S); R.bone('foot_' + S, ANK * m, BALL * m, 'shin_' + S); R.bone('toe_' + S, BALL * m, V(1.95, -3.0, -29.7) * m, 'foot_' + S)
C.extras['grip'] = [(WR + V(.98, 0, -.42 * 1.1) * HK @ HF).tolist()]
trunk = W.ladder(V(0, 0, 1), ['hips', ((-8.4, -7.2), 'spine'), ((-6.6, -5.2), 'chest')])
def armw(S, soft=.8):
    m = V(SG[S], 1, 1); d1, d2 = nrm(EL - S0), nrm(WR - EL)
    def f(P):
        Q = np.asarray(P) * m; a = (Q - S0) @ d1; b = (Q - EL) @ nrm(d1 + d2); h = (Q - WR) @ d2; ou = np.clip((Q - S0) @ nrm(V(.86, 0, .51)), 0, 1); k1, k2, k3, k0 = np.clip((a + .35 - .30 * ou) / (1.9 + .6 * ou), 0, 1), sm(-soft, soft, b), sm(-.25, .35, h), sm(-1.2, .2, a) * sm(1.3, 2.2, Q[:, 0]); o = np.ones(len(Q)); w = {'chest': o * (1 - k0), 'clavicle_' + S: k0 * sm(.5, 0, k1), 'cap_' + S: k0 * (1 - sm(.5, 0, k1) - sm(.5, 1, k1)), 'upperarm_' + S: k0 * sm(.5, 1, k1)}; w = mixw(w, {'forearm_' + S: o}, k2); return mixw(w, {'hand_' + S: o}, k3)
    return f
def robew(P):
    P = np.asarray(P); w = trunk(P)
    for S in SG: k = sm(1.5, 2.4, P[:, 0] * SG[S]) * sm(-4.6, -3.2, P[:, 2]); o = np.ones(len(P)); w = mixw(w, {'clavicle_' + S: o}, k * .7); w = mixw(w, {'cap_' + S: o}, .4 * k)
    return w
def legw(S):
    def f(P): z = np.asarray(P)[:, 2]; o = np.ones(len(z)); w = mixw({'hips': o}, {'thigh_' + S: o}, sm(-10.2, -12.4, z)); w = mixw(w, {'shin_' + S: o}, sm(-19.7, -21.5, z)); return mixw(w, {'foot_' + S: o}, sm(-27.5, -28.6, z))
    return f
def hull(name, rows, mat, w, s=1, n=36, m=40, p=2.1, line='robe', lw=.018, uv=None, caps=(0, 0), fold=None, **k):
    """A sleeve or a leg from what the pictures show: (outer x, z, inner x, z, front y, back y) down its length."""
    R_ = np.array(rows, float); q = np.linspace(0, len(R_) - 1, m); R_ = np.stack([mono(q, np.arange(len(R_)), R_[:, j]) for j in range(6)], 1); t = np.linspace(0, 2 * np.pi, n + 1); e = 2 / p; a = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e; b = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e; G = []
    for i, r in enumerate(R_):
        c = V((r[0] + r[2]) / 2, (r[4] + r[5]) / 2, (r[1] + r[3]) / 2); h = V((r[0] - r[2]) / 2, 0, (r[1] - r[3]) / 2); d = V(0, (r[4] - r[5]) / 2, 0); f = 1 if fold is None else 1 + fold(t, i / (m - 1)); G.append(c + np.outer(a * f, h) + np.outer(b * f, d))
    G = np.array(G); g0 = [G[0].mean(0) + (G[0] - G[0].mean(0)) * .02] if caps[0] else []; g1 = [G[-1].mean(0) + (G[-1] - G[-1].mean(0)) * .02] if caps[1] else []; v = np.linspace(1, 0, m); v = np.r_[[1] * len(g0), v, [0] * len(g1)]; G2 = np.array(g0 + list(G) + g1); UV = np.c_[np.tile(t / 2 / np.pi, len(G2)), np.repeat(v, n + 1)] if uv is None else uv(G2)
    lw = np.asarray(lw); lw = np.repeat(np.r_[[lw.flat[0]] * len(g0), lw, [lw.flat[-1]] * len(g1)], n + 1) if lw.size > 1 else lw; C.add(name, G2.reshape(-1, 3) * V(s, 1, 1), grid(n + 1, len(G2)), mat, w, UV, line, lw, **k); return G
C.mat('Robe', shade=(210, 204, 216), thr=-.02, soft=.03, tex=cached('robe', 1), cast=.35); C.mat('RobeP', (243, 241, 242), (206, 200, 210), thr=-.02, cast=.35); C.mat('Seam', (168, 160, 172), (150, 142, 154), cast=0); C.mat('RobeIn', (190, 184, 194), (176, 170, 182), cast=0); C.mat('RedC', (146, 34, 48), (98, 18, 32), thr=-.05, cast=.3); C.mat('WhiteC', (238, 236, 238), (200, 194, 204), thr=-.05, cast=.3)
C.mat('Sash', shade=(170, 168, 178), thr=-.1, tex=cached('sash'), cast=.1); C.mat('Cord', (168, 28, 42), (108, 12, 26), thr=.05, spec=((226, 92, 100), .94), cast=.15); C.mat('Jade', (238, 241, 239), (198, 206, 206), thr=.05, spec=((255, 255, 255), .92), cast=.2); C.mat('Gold', (212, 172, 92), (150, 108, 46), thr=.05, spec=((255, 236, 176), .9), cast=.1)
C.mat('Dress', shade=(206, 200, 214), thr=-.10, soft=.05, tex=cached('dress'), cast=.25, q=92); C.mat('DressIn', (186, 182, 190), (170, 165, 176), cast=0); C.mat('Panel', shade=(170, 168, 178), thr=-.2, tex=cached('fabric', 3, (47, 46, 49), 4), cast=.2); C.mat('Trouser', shade=(170, 168, 178), thr=-.12, tex=cached('fabric', 5, (41, 40, 43), 12), cast=.1); C.mat('Boot', shade=(168, 166, 176), thr=-.1, tex=cached('leather', 'boot'), cast=.1); C.mat('Bracer', shade=(168, 166, 176), thr=-.1, tex=cached('leather', 'bracer'), cast=.1); C.mat('Black', (38, 37, 40), (24, 23, 26), thr=-.05, spec=((84, 83, 90), .965), cast=.1); C.mat('Hand', shade=(232, 192, 182), thr=.0, soft=.04, tex=hand.picture(A.SKIN, (226, 184, 174), (252, 222, 218), (206, 154, 146)), cast=.5)
# ---------------------------------------------------------------- robe
t = np.linspace(-180, 180, 73); z = np.r_[-1.75, -1.95, np.linspace(-2.15, -8.3, 34)]; T_, Z_ = np.meshgrid(t, z); IN_ = lambda P: sm(.05, -.10, np.abs(P[..., 0]) - np.interp(-P[..., 2], [1.6, 1.9, 2.36, 3.08, 3.9], [1.02, 1.0, .86, .5, .02])) * sm(.3, -.1, P[..., 1]); P_ = torso(T_, Z_); P_[..., 1] += .16 * IN_(P_); C.add('RobeBody', P_.reshape(-1, 3), grid(73, 36), 'Robe', robew, np.c_[(T_.ravel() + 180) / 360, (Z_.ravel() + 8.4) / 6.8], 'robe', .018 * sm(-1.9, -2.3, Z_.ravel()), centre=V(0, .3, -5))
def onrobe(x, z, off=0.):
    """A front-view point on the robe."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); g = np.linspace(-90, 90, 181); return np.array([(lambda P: V(a, np.interp(a, P[:, 0], P[:, 1]) - off, b))(torso(g, np.full(181, b))) for a, b in zip(x.ravel(), z.ravel())]).reshape(x.shape + (3,))
# collars: strips between two lines that run from the back of her neck over the shoulder and across the front. (x, y, z) for her left side
CL_ = dict(skin=[(0, 1.10, -1.24), (.44, 1.0, -1.25), (.69, .60, -1.29), (.70, .20, -1.42), (.52, -.12, -1.78), (.26, -.52, -2.16), (-.02, -.84, -2.46), (-.22, -1.0, -2.70)], white=[(0, 1.17, -1.36), (.50, 1.06, -1.37), (.80, .61, -1.43), (.83, .18, -1.62), (.66, -.22, -1.98), (.34, -.72, -2.42), (.02, -1.06, -2.80), (-.24, -1.26, -3.14)], red=[(0, 1.25, -1.56), (.60, 1.13, -1.58), (.93, .62, -1.67), (1.00, .10, -1.92), (.88, -.40, -2.38), (.52, -1.08, -3.10), (.10, -1.62, -3.84), (-.16, -1.84, -4.26)])
def strip(name, La, Lb, off, mat, s, line, n=130, k=13, th=.07, lw=.018):
    """A flat collar between two lines, laid on the robe wherever it crosses the front."""
    A0, B0 = [even(spline(np.array(q), 160), n) for q in (La, Lb)]; f = np.linspace(0, 1, k); G = A0[:, None] * (1 - f[None, :, None]) + B0[:, None] * f[None, :, None]; q = onrobe(G[..., 0], np.minimum(G[..., 2], -1.72), 0); g = np.linspace(0, 1, n)[:, None]; j = sm(.42, .62, g); G[..., 1] = G[..., 1] * (1 - j) + np.minimum(G[..., 1], q[..., 1]) * j; o = nrm(G * V(1, 1, 0) - V(0, .5, 0)); o[..., 0] *= 1; top = G + o * off * (1 - j[..., None]) - V(0, 1, 0) * off * j[..., None]; bot = top - o * th * (1 - j[..., None]) + V(0, 1, 0) * th * j[..., None]
    S_ = np.concatenate([bot[:, :1], top, bot[:, -1:]], 1); C.add(name, S_.reshape(-1, 3) * V(s, 1, 1), grid(k + 2, n), mat, robew, None, line, lw, centre=V(0, .5, -3)); return top
for s in (-1, 1):
    up = .035 if s > 0 else 0
    strip(f'ColWhite{s}', CL_['skin'], CL_['white'], .035 + up, 'WhiteC', s, 'robe'); strip(f'ColRed{s}', CL_['white'], CL_['red'], .075 + up, 'RedC', s, 'red')
    e = [(0, 1.27, -1.52), (.58, 1.14, -1.54), (.89, .62, -1.62), (.95, .10, -1.86), (.82, -.42, -2.32), (.47, -1.10, -3.05), (.10, -1.62, -3.82), (-.34, -1.9, -4.60), (-.80, -1.95, -5.4), (-1.12, -1.9, -6.02)]; w = [(0, 1.44, -1.98), (.80, 1.28, -2.0), (1.28, .62, -2.10), (1.34, .0, -2.32), (1.20, -.60, -2.82), (.84, -1.3, -3.56), (.42, -1.85, -4.32), (-.02, -2.0, -5.06), (-.42, -2.0, -5.7), (-.60, -2.0, -6.04)]
    if s < 0: e, w = e[:-2], w[:-2]
    strip(f'RobeEdge{s}', e, w, .14 + up, 'RobeP', s, 'robe', 60)
# ---------------------------------------------------------------- sleeves
aL, aR = armw('L'), armw('R'); fd = lambda t, q: .020 * np.sin(q * 15 + 2 * np.cos(t)) * sm(.25, .5, q)
SHO = [(1.30, -1.98, .9, -4.6, -.35, 1.75), (2.0, -2.40, 1.55, -5.1, -.30, 1.86), (2.72, -2.66, 2.0, -5.35, -.18, 1.94)]
ZS = [(3.08, -2.98, 2.16, -5.45, -.08, 1.98), (3.40, -3.9, 2.18, -5.7, .02, 2.04), (3.72, -5.1, 2.22, -6.1, .12, 2.10), (4.04, -6.36, 2.36, -6.98, .22, 2.16)]
C.mat('SleeveT', shade=(210, 204, 216), thr=-.02, soft=.03, tex=cached('sleeve'), cast=.35)
G = hull('SleeveR', SHO + ZS, 'SleeveT', aR, -1, fold=lambda t, q: .5 * fd(t, q)); ringG = G[-1]; C.tube('SleeveRHem', ringG * V(-1, 1, 1), .030, .030, 'RobeP', aR, 6, caps=False, line='robe', lw=.010); hull('SleeveRIn', [(a * .5 + c * .5 + (a - c) * .47, b, a * .5 + c * .5 - (a - c) * .47, d, e + .05, f - .05) for a, b, c, d, e, f in ZS], 'RobeIn', aR, -1, line=None, m=16); C.parts[-1]['T'] = C.parts[-1]['T'][:, ::-1]
ZL = [(3.10, -3.0, 2.16, -5.45, -.08, 1.98), (3.62, -4.3, 2.26, -6.0, .0, 2.04), (4.10, -5.9, 2.46, -7.4, .04, 2.14), (4.72, -7.7, 2.78, -9.2, -.02, 2.32), (5.52, -9.6, 3.24, -11.2, -.20, 2.64), (6.42, -11.66, 3.92, -13.62, -.42, 2.98)]
R.chain('sleeve', [V(3.0, 1.35, -8.6), V(3.35, 1.45, -10.4), V(3.85, 1.6, -12.2), V(4.1, 1.7, -13.7)], 'forearm_L', kind='lock')
def slw(P):
    P = np.asarray(P); w = aL(P); d = nrm(WR - EL); a = (P - EL) @ d; c = EL + np.outer(a, d); un = (c - P) @ nrm(V(.93, 0, .36)); w = {b: v for b, v in w.items() if b != 'hand_L'}; w['forearm_L'] = w.get('forearm_L', 0) + (1 - sum(w.values())); return mixw(w, W.chain('sleeve')(P), sm(1.0, 4.0, a) * sm(-.4, 1.5, un) * .85)
for s, w_ in ((1, 'L'), (-1, 'R')): r_ = SHO[2]; g = hull('tmp', [r_, r_], 'RobeP', 'chest', s, m=2)[0]; C.parts.pop(); C.tube('ShoSeam' + w_, V(0, .8, -3.9) + (g - V(r_[0] * .5 + r_[2] * .5, .8, -3.9)) * 1.008 * V(1, 1, 1) + V(r_[0] * .5 + r_[2] * .5, 0, 0), .014, .014, 'Seam', armw(w_), 5, caps=False); C.parts[-1]['P'] *= V(s, 1, 1); C.parts[-1]['W'] = armw(w_)(C.parts[-1]['P'])
G = hull('SleeveL', SHO + ZL, 'SleeveT', slw, 1, m=54, fold=fd); C.tube('SleeveLHem', G[-1], .032, .032, 'RobeP', slw, 6, caps=False, line='robe', lw=.010); j = 47; sq = G[j].mean(0); C.tube('SleeveLSeam', sq + (G[j] - sq) * 1.004, .012, .012, 'Seam', slw, 5, caps=False); 
hull('SleeveLIn', [(a - .05, b, c + .05, d, e + .05, f - .05) for a, b, c, d, e, f in ZL[1:]], 'RobeIn', slw, 1, m=26, line=None); C.parts[-1]['T'] = C.parts[-1]['T'][:, ::-1]
# ---------------------------------------------------------------- arms and hands
dA = nrm(WR - EL)
for S, s in SG.items():
    w8 = armw(S); hw = lambda P, S=S: mixw({'forearm_' + S: np.ones(len(P))}, {'hand_' + S: np.ones(len(P))}, sm(-.45, .15, (np.asarray(P) * V(SG[S], 1, 1) - WR) @ fa)); cl = [S0 + (EL - S0) * .3, S0 * .4 + EL * .6, EL, EL + (WR - EL) * .3, EL + (WR - EL) * .7, WR, WR + fa * .15]; C.tube('Arm' + S, spline(np.array(cl), 30) * V(s, 1, 1), [.74, .64, .54, .47, .40, .33, .33], [.66, .58, .52, .48, .38, .32, .32], 'Skin', w8, 22, side=V(0, 1, 0), line='skin', lw=.014); hand.add(C, S, WR, HF, HK, 'Hand', hw, 'skin')
br = [(4.20, -7.35, 2.88, -7.75, .52, 2.02), (4.42, -7.95, 2.98, -8.40, .46, 2.04), (4.58, -8.55, 3.22, -9.0, .42, 1.96), (4.80, -9.2, 3.52, -9.6, .36, 1.82), (5.06, -10.1, 3.96, -10.45, .24, 1.60), (5.34, -11.1, 4.44, -11.4, .08, 1.36), (5.52, -11.62, 4.64, -11.85, .02, 1.28)]
hull('Bracer', br, 'Bracer', armw('R'), -1, line='black', lw=.016, caps=(1, 0), fold=lambda t, q: .030 * np.sin(q * 40 + np.sin(t)) * sm(.20, .10, q))
hull('BracerB', [(5.54, -11.60, 4.60, -11.86, -.02, 1.32), (5.64, -11.95, 4.78, -12.15, -.06, 1.20), (5.72, -12.34, 4.86, -12.46, -.12, 1.16)], 'Black', armw('R'), -1, m=10, line='black', lw=.014)
for i, (a, off) in enumerate((((4.62, -8.42, 3.14, -8.92, .36, 2.02), .03), ((5.50, -11.50, 4.56, -11.75, -.02, 1.36), .03))): g = hull('tmp', [a, a], 'Silver', 'chest', -1, m=2); C.parts.pop(); C.tube(f'BracerRim{i}', g[0] * V(-1, 1, 1), .040, .040, 'Silver', armw('R'), 8, caps=False, line='dark', lw=.008)
hull('GloveL', [(a, b, c, d, e, f) for a, b, c, d, e, f in br[2:]], 'Black', armw('L'), 1, line='black', lw=.012)      # the dark cuff that shows inside the wide sleeve
# ---------------------------------------------------------------- sash, cords, knot, ring, tassel
SA = table([(-6.02, 1.90, -2.02, 1.58), (-6.3, 1.86, -2.05, 1.54), (-6.9, 1.79, -2.04, 1.46), (-7.5, 1.79, -2.04, 1.45), (-8.0, 1.86, -2.05, 1.52), (-8.22, 1.88, -2.06, 1.55)]); sash = lambda t, z, off=0.: sup(t, z, SA, 2.3, off + .075)
t = np.linspace(-180, 180, 73); v = np.array([-.03, 0, .06, .2, .35, .5, .65, .8, .94, 1, 1.03]); of = np.array([-.10, -.01, .02, .02, .0, .01, .0, .02, .02, -.01, -.10]); T_, V_ = np.meshgrid(t, v); zt = -6.04 - .24 * sm(20, 110, np.abs(T_)); C.add('Sash', sash(T_, zt + (-8.16 - zt) * V_, of[:, None]).reshape(-1, 3), grid(73, 11), 'Sash', trunk, np.c_[(T_.ravel() + 180) / 360 * 2 % 1.0001, 1 - np.clip(V_.ravel(), 0, 1)], 'black', .018, centre=V(0, -.2, -7))
for i, z_ in enumerate((-7.10, -7.52)): C.tube(f'Cord{i}', sash(np.linspace(-180, 180, 73), z_, .04), .065, .065, 'Cord', trunk, 8, caps=False, line='red', lw=.010)
fr = lambda L, off: np.array([V(x, float(sash(0, np.clip(z, -8.2, -6.05))[1]) + .10 * x * x - off, z) for x, z in L])
C.tube('Knot', fr([(.20 * (1 + .55 * math.cos(3 * a)) * math.cos(a) * 1.25, -7.28 + .20 * (1 + .55 * math.cos(3 * a)) * math.sin(a) * 1.25) for a in np.linspace(0, 2 * np.pi, 61)], .20), .062, .062, 'Cord', 'hips', 8, caps=False, line='red', lw=.009); C.ball('KnotC', fr([(0, -7.28)], .24)[0], .12, 'Cord', 'hips', 12, 8, line='red', lw=.009)
for s in (-1, 1):
    C.tube(f'Loop{s}', fr([(s * (.36 + .20 * math.cos(a)), -7.08 + .15 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 25)], .14), .058, .058, 'Cord', 'hips', 8, caps=False, line='red', lw=.009); C.tube(f'Bow{s}', fr(spline(np.array([(s * .12, -7.42), (s * .42, -7.72), (s * .74, -8.12), (s * .80, -8.40), (s * .58, -8.50), (s * .40, -8.26), (s * .28, -7.86), (s * .10, -7.46)]), 34), .14), .055, .055, 'Cord', 'hips', 8, line='red', lw=.009)
yF = -2.36; R.chain('charm', [V(0, yF, -7.9), V(0, yF - .03, -9.4), V(0, yF - .05, -10.7), V(0, yF - .05, -11.95)], 'hips', kind='charm'); cw = W.chain('charm', (.1, .6), W.one('hips')); C.tube('CharmC', [(0, yF + .02, -7.3), (0, yF, -8.0), (0, yF, -8.2)], .045, .045, 'Cord', cw, 7, line='red', lw=.007)
a = np.linspace(0, 2 * np.pi, 37); C.add('Ring', np.array([(math.sin(q) * r, yF - .02 + h, -8.75 + math.cos(q) * r) for r, h in ((.27, -.06), (.31, -.10), (.44, -.12), (.57, -.10), (.63, -.04), (.63, .03), (.57, .09), (.31, .09), (.27, .05), (.27, -.06)) for q in a]), grid(37, 10), 'Jade', cw, None, 'robe', .014, centre=V(0, yF, -8.75)); f_ = C.parts[-1]; P = f_['P']; c = V(0, yF - .02, -8.75); d = P - c; r_ = nrm(d * V(1, 0, 1)) * .45; T = f_['T']; fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = np.where((np.sum(fn * (P[T].mean(1) - c - r_[T[:, 0]]), 1) < 0)[:, None], T[:, ::-1], T); f_['T'] = T; f_['N'] = nrm(P - c - r_)
C.tube('CharmD', [(0, yF - .02, -9.36), (0, yF - .04, -10.2)], .035, .035, 'Cord', cw, 7); C.ball('Bead0', V(0, yF - .04, -9.66), .135, 'Cord', cw, 14, 9, line='red', lw=.009); C.ball('Bead1', V(0, yF - .04, -9.96), .10, 'Gold', cw, 14, 9, line='dark', lw=.008); zs = np.linspace(-10.10, -11.92, 12); C.tube('Tassel', [(0, yF - .05, q) for q in zs], np.interp(zs, [-11.92, -11.2, -10.3, -10.1], [.27, .22, .13, .08]), np.interp(zs, [-11.92, -11.2, -10.3, -10.1], [.24, .19, .12, .08]), 'Cord', cw, 16, line='red', lw=.012); [C.tube(f'TasselL{i}', [(math.sin(q) * r, yF - .05 - math.cos(q) * r2, z_) for z_, r, r2 in ((-10.5, .15, .14), (-11.2, .225, .195), (-11.88, .275, .245))], .010, .010, 'RedD', cw, 4) for i, q in enumerate((-1.1, -.55, 0, .5, 1.05))]; C.mat('RedD', (98, 10, 24), (80, 8, 20), cast=0)
# ---------------------------------------------------------------- front panel and overskirt
PN = lambda z: np.interp(-z, [7.8, 8.6, 10, 12.4, 14.6, 16.7], [-1.98, -2.0, -2.02, -2.06, -2.02, -1.94]); R.chain('panel', [V(0, PN(q), q) for q in (-8.3, -10.4, -12.5, -14.6, -16.7)], 'hips', kind='coat', deg=0.); zs = np.linspace(-7.9, -16.7, 26); pw = np.interp(-zs, [7.9, 9, 12, 16.7], [.95, .92, .88, .84]); xs = np.linspace(-1, 1, 9)
P1 = np.array([(x * w, PN(q) + .16 * x * x, q) for q, w in zip(zs, pw) for x in xs]); C.tube('Panel', [(0, PN(q) + .05, q) for q in zs], pw, .055, 'Panel', W.chain('panel', (.1, .9), W.one('hips')), 18, side=V(1, 0, 0), p=5, line='black', lw=.018)
R.chain('panelb', [V(0, .05 + PN(q) + .15, q) for q in (-8.3, -10.6, -13., -15.4, -17.4)], 'hips', kind='coat', deg=0.); C.tube('PanelB', [(0, PN(q) + .22, q) for q in np.linspace(-7.9, -17.4, 26)], [1.05, 1.0, .9, .7], .045, 'Black', W.chain('panelb', (.1, .9), W.one('hips')), 18, side=V(1, 0, 0), p=5, line='black', lw=.014)
CDEG = [34, 62, 92, 124, 156, 188 - 4, 204, 236, 268, 298, 326]; ZC = [-8.6, -12.2, -16.2, -20.2, -24.2]
for i, d in enumerate(CDEG): R.chain(f'skirt{i}', [skirt(d, z_) for z_ in ZC], 'hips', kind='coat', deg=float(d))
def skw(deg):
    deg = np.asarray(deg, float).ravel()
    def f(P):
        z = np.asarray(P)[:, 2]; u = np.interp(-z, [-q for q in ZC], np.arange(5)); o = np.ones(len(P)); out = {}; x = np.interp(deg, CDEG, np.arange(len(CDEG))); i = np.minimum(x.astype(int), len(CDEG) - 2); q = x - i; q = q * q * (3 - 2 * q)
        for c in range(len(CDEG)):
            k = np.where(i == c, 1 - q, 0) + np.where(i + 1 == c, q, 0)
            if k.any():
                for n, w in W.along(u, R.chains[f'skirt{c}']['bones']).items(): out[n] = out.get(n, 0) + w * k
        return mixw({'hips': o}, out, sm(-8.4, -10.4, z))
    return f
nd, nz = 121, 40; zu = np.linspace(0, 1, nz); D0 = np.linspace(0, 1, nd); T_ = np.zeros((nz, nd)); Z_ = np.zeros((nz, nd)); tb = np.linspace(0, 360, 721)
for j, v_ in enumerate(zu):
    zg = -7.95 + (-24.3 + 7.95) * v_; e = float(edge_deg(zg)[0]); th = e + (360 - 2 * e) * D0; T_[j] = th; Z_[j] = -7.95 + (HEM(th) + 7.95) * v_
uvD = np.c_[(T_.ravel() - 20) / 320, (Z_.ravel() + 24.9) / 17.2]; P = skirt(T_, Z_); C.add('Dress', P.reshape(-1, 3), grid(nd, nz), 'Dress', skw(T_), uvD, 'robe', .022, centre=V(0, .9, -16)); C.add('DressIn', skirt(T_, Z_, -.07).reshape(-1, 3), grid(nd, nz), 'DressIn', skw(T_), None, None, 0, centre=V(0, .9, -16)); C.parts[-1]['T'] = C.parts[-1]['T'][:, ::-1]
for nm, L, d in (('L', P[:, 0], T_[:, 0]), ('R', P[:, -1], T_[:, -1]), ('H', P[-1], T_[-1])): C.tube('DressE' + nm, L, .040, .040, 'RobeP', skw(np.repeat(d, 7)), 6, line='robe', lw=.010)
# ---------------------------------------------------------------- trousers, boots
for S, s in SG.items():
    lg = legw(S); K = lambda L, z: [np.interp(-z, [-q[0] for q in L], [q[i] for q in L]) for i in range(1, len(L[0]))]
    TRO = [(-9.4, 2.0, .02, -1.25, 1.25), (-11.4, 2.35, .04, -1.05, 1.55), (-14.6, 2.52, .16, -.75, 1.45), (-16.8, 2.56, .36, -.62, 1.42), (-19.2, 2.74, .64, -.62, 1.52), (-20.5, 2.86, .68, -.66, 1.62), (-21.2, 2.92, .56, -.68, 1.68), (-21.62, 2.72, .82, -.52, 1.52), (-21.75, 2.55, 1.0, -.38, 1.36)]
    hull('Trouser' + S, [(o, z, i, z, f, b) for z, o, i, f, b in TRO], 'Trouser', lg, s, line='black', lw=.018, m=46, caps=(1, 0), fold=lambda t, q: .035 * np.sin(5 * t + 2) * sm(.66, .9, q) + .02 * np.sin(q * 60 + 2 * np.sin(2 * t)) * sm(.6, .85, q))
    BO = [(-21.55, 2.62, .90, -.42, 1.40), (-21.62, 2.70, .84, -.50, 1.48), (-22.5, 2.72, .82, -.54, 1.52), (-24.5, 2.58, 1.04, -.50, 1.50), (-26.0, 2.42, 1.18, -.40, 1.34), (-27.0, 2.38, 1.20, -.36, 1.26), (-27.35, 2.46, 1.14, -.42, 1.32), (-27.7, 2.36, 1.24, -.36, 1.30), (-28.3, 2.40, 1.24, -.62, 1.46), (-28.9, 2.48, 1.20, -.90, 1.62)]
    hull('Boot' + S, [(o, z, i, z, f, b) for z, o, i, f, b in BO], 'Boot', lg, s, line='black', lw=.018, m=52, caps=(1, 0), fold=lambda t, q: .022 * np.sin(q * 70 + 1.6 * np.sin(t)) * sm(.70, .78, q) * sm(.98, .9, q))
    fw = lambda P, S=S: mixw({'foot_' + S: np.ones(len(P))}, {'toe_' + S: np.ones(len(P))}, sm(-1.1, -2.0, np.asarray(P)[:, 1]))
    FT_ = [(1.70, 1.30, 2.34, -28.60, -29.35), (1.60, 1.18, 2.46, -28.05, -29.36), (1.0, 1.12, 2.54, -27.75, -29.40), (.2, 1.12, 2.56, -27.70, -29.52), (-.5, 1.08, 2.60, -27.95, -29.74), (-1.1, 1.02, 2.68, -28.36, -29.82), (-1.7, 1.02, 2.74, -28.74, -29.82), (-2.3, 1.12, 2.68, -29.02, -29.82), (-2.8, 1.34, 2.50, -29.28, -29.80), (-3.06, 1.62, 2.26, -29.50, -29.78), (-3.12, 1.80, 2.10, -29.58, -29.74)]; F0 = np.array(FT_); q = np.linspace(0, 10, 46); Fq = np.stack([mono(q, np.arange(11), F0[:, i]) for i in range(5)], 1); t = np.linspace(0, 2 * np.pi, 33); G = []
    for y, x0, x1, zt, zb in Fq: a, b = np.cos(t), np.sin(t); zz_ = (zt + zb) / 2; pu = np.where(b > 0, 2.0, 3.6); cx = (x0 + x1) / 2 + .06 * (y < 0) * 0; G.append(np.stack([cx + (x1 - x0) / 2 * np.sign(a) * np.abs(a) ** (2 / pu), y + 0 * t, zb + .30 * (zt - zb) + np.where(b > 0, .70 * (zt - zb), .30 * (zt - zb)) * np.sign(b) * np.abs(b) ** (2 / pu)], -1))
    G = np.array(G); m = V(s, 1, 1)
    for nm, k0, mat, ln in (('Foot', slice(0, 33), 'Black', 'black'), ('ToeCap', slice(31, 46), 'Silver', 'dark')):
        g = G[k0]; c = g.mean(1, keepdims=True); g = c + (g - c) * (1.035 if nm == 'ToeCap' else 1); g = np.concatenate([g, g[-1:].mean(1, keepdims=True) + (g[-1:] - g[-1:].mean(1, keepdims=True)) * .03]) if nm == 'ToeCap' else np.concatenate([g[:1].mean(1, keepdims=True) + (g[:1] - g[:1].mean(1, keepdims=True)) * .03, g]); C.add(nm + S, g.reshape(-1, 3) * m, grid(33, len(g)), mat, fw, None, ln, .018)
    ys = np.r_[1.72, Fq[4:, 0], -3.20]; xo = [np.interp(-ys, -Fq[:, 0], Fq[:, i]) + e for i, e in ((1, -.05), (2, .05))]; c = (xo[0] + xo[1]) / 2; hwd = (xo[1] - xo[0]) / 2; hwd[-1] *= .75; ol = np.vstack([np.c_[c + hwd, ys], np.c_[c - hwd, ys][::-1]]); zb = lambda y: np.interp(-y, [-1.8, -.4, .5, 1.2, 3.3], [-29.36, -29.42, -29.66, -29.80, -29.74]); L = [(1, .03), (1.0, -.02), (1.0, -.17), (.93, -.19)]; ctr = ol.mean(0); C.add('Sole' + S, np.concatenate([np.c_[ctr + (ol - ctr) * k, zb(ol[:, 1]) + h] for k, h in L] + [np.c_[np.tile(ctr, (len(ol), 1)) * [1, 0] + np.c_[0 * ol[:, 1], ol[:, 1]], zb(ol[:, 1]) - .19]]) * m, grid(len(ol), 5, True), 'Black', fw, None, 'black', .014, centre=V(1.85 * s, -.7, -29.7))
    hz_ = [(-29.40, 1.24, 2.42, .42, 1.70), (-29.55, 1.26, 2.40, .44, 1.68), (-29.95, 1.30, 2.36, .50, 1.62), (-30.0, 1.32, 2.34, .52, 1.60)]; hull('Heel' + S, [(o, z, i, z, f, b) for z, i, o, f, b in hz_], 'Black', fw, s, p=4.5, m=8, line='black', lw=.014, caps=(0, 1))
# ---------------------------------------------------------------- the sword in her right hand, the sheath in her left
import sword; mr = V(-1, 1, 1); GP = lambda m: (WR + V(.98, 0, -.42 * 1.1) * HK @ HF) * m
def held(m, sg): z = nrm(hb * m) * sg; y = nrm(hn * m); return np.stack([np.cross(y, z), y, z], 1)
GR, GL = GP(mr), GP(V(1, 1, 1)); BR, BL = held(mr, 1), held(V(1, 1, 1), -1); R.bone('sword', GR, GR + BR[:, 2] * 2, 'hand_R'); R.bone('scabbard', GL, GL + BL[:, 2] * 2, 'hand_L'); C.extras['sword'] = [GR.tolist(), BR.T.tolist()]; C.extras['scabbard'] = [GL.tolist(), BL.T.tolist()]
if '--nosword' not in sys.argv:
    sword.mats(C, cached); pr = GR + BR @ V(.60, 0, -1.45); R.chain('stas', [pr + V(0, 0, -q) for q in (.05, 1.3, 2.7, 5.0)], 'sword', kind='charm'); sword.build(C, GR, BR, 'sword', W.chain('stas', (.05, .5), W.one('sword')))
    pl = GL + BL @ V(-.83, 0, -1.0); R.chain('ctas', [pl + V(0, 0, -q) for q in (.05, 1.1, 2.3, 4.25)], 'scabbard', kind='charm'); sword.sheath(C, GL, BL, 'scabbard', W.chain('ctas', (.05, .5), W.one('scabbard')))
