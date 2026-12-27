# the bob: one smooth bell from the crown to the tips, parted into overlapping locks (run inside build.py by head.py)
_zg = np.linspace(-1.5, 3.499, 201); _ag = np.linspace(20, 180, 161)
_bw = lambda z: mono(z, [-1.5, -1.25, -1.0, -.75, -.5, -.25, 0, .3, .7, 1.1, 1.5, 1.9, 2.3, 2.6, 2.9, 3.1, 3.25, 3.38, 3.46, 3.5], [2.30, 2.42, 2.50, 2.55, 2.58, 2.58, 2.54, 2.48, 2.39, 2.28, 2.13, 2.01, 1.90, 1.80, 1.60, 1.35, 1.07, .70, .37, .12])      # half its width
_bd = lambda z: mono(z, [-1.5, -1.25, -1.0, -.8, -.6, -.35, -.1, .3, .85, 1.4, 1.9, 2.37, 2.84, 3.1, 3.25, 3.38, 3.46, 3.5], [1.60, 1.86, 2.12, 2.32, 2.47, 2.60, 2.69, 2.75, 2.78, 2.77, 2.74, 2.64, 2.38, 2.08, 1.78, 1.36, .90, .48])      # how far back it reaches
_bc = lambda z: np.interp(z, [-1.5, 1.2, 2.2, 3.1, 3.5], [1.02, .98, .66, .30, .30])      # where it is widest
def front(z):
    """The front edge: under the strap down to the ear disc, then behind the ear."""
    return np.interp(z, [-1.5, -1.1, -.5, 0, .45, .8, 1.0, 1.48, 1.77, 2.06, 2.35, 2.6, 3.0, 3.5], [116, 116.5, 116.5, 116, 114, 110.5, 108, 101, 89, 81, 72, 57, 46, 44])
_R = np.zeros((201, 161))
for i_, z_ in enumerate(_zg):
    w_, d_, c_ = float(_bw(z_)), float(_bd(z_)), float(_bc(z_)); q_ = np.linspace(0, np.pi / 2, 200); x_ = w_ * np.sin(q_) ** (2 / 2.25); y_ = c_ + (d_ - c_) * np.cos(q_) ** (2 / 2.25); yf = np.linspace(c_, c_ - 1.6, 80)[1:]; x_ = np.r_[x_, w_ - .16 * (c_ - yf) ** 2]; y_ = np.r_[y_, yf]; a_ = np.degrees(np.arctan2(x_, YC - y_)); o_ = np.argsort(a_); _R[i_] = np.interp(_ag, a_[o_], np.hypot(x_, y_ - YC)[o_])
_h = hair(_ag[None], _zg[:, None]); _h = np.hypot(_h[..., 0], _h[..., 1] - YC); _k = sm(-3, 26 - 19 * sm(2.9, 2.2, _zg)[:, None], _ag[None] - front(_zg)[:, None]); _k = _k + (1 - _k) * sm(2.0, .55, _zg)[:, None]; _R = (_h + .02) * (1 - _k) + _R * _k
_R = _R + (.05 * sm(2.6, 1.5, _zg) * sm(-.7, .3, _zg))[:, None] * np.exp(-((_ag - 116) / 26.) ** 2)[None]
for _ in range(2): _R[1:-1] = (_R[:-2] + 2 * _R[1:-1] + _R[2:]) / 4; _R[:, 1:-1] = (_R[:, :-2] + 2 * _R[:, 1:-1] + _R[:, 2:]) / 4
def bob(a, z, off=0.):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); m = np.abs((a + 180) % 360 - 180); i = np.clip((z - _zg[0]) / (_zg[1] - _zg[0]), 0, 199.999); j = np.clip(m - 20, 0, 159.999); i0, j0 = i.astype(int), j.astype(int); u, v = i - i0, j - j0; r = _R[i0, j0] * (1 - u) * (1 - v) + _R[i0 + 1, j0] * u * (1 - v) + _R[i0, j0 + 1] * (1 - u) * v + _R[i0 + 1, j0 + 1] * u * v + off; p = np.radians(a); return np.stack([r * np.sin(p), YC - r * np.cos(p), z], -1)
# One smooth bell that only parts at the hem. Locks: tip (angle, height), where it ends beside its neighbour (angle, height). Measured in the turntable.
def _mir(L): return L + [((360 - t, zt), (360 - n0, z0), 0) for (t, zt), (n0, z0), _ in L[::-1]]
TIP = [(125, -1.24), (138, -1.17), (150, -1.06), (163, -1.0), (180, -.98), (197, -.98), (210, -1.06), (221.5, -1.12), (235, -1.25)]
NOT = [(106, -.62), (129, -.44), (141.5, -.30), (153, -.30), (168, -.42), (191, -.40), (207.5, -.32), (218.5, -.30), (231, -.40), (254, -.62)]
SID = dict(tip=[(.03, -.95), (.34, -1.18), (.64, -1.04), (.88, -1.20)], cut=[(0., -.30), (.19, -.60), (.49, -.42), (.77, -.36), (1., -.50)])      # the lock beside the ear, across its width: it turns in behind the ear
sfr = lambda z: np.interp(z, [-1.4, -1.0, -.4, .1, .6, .95, 1.3, 1.77, 2.06, 2.35, 2.6, 3.0, 3.5], [70, 72, 78, 82, 86, 91, 95, 91, 84, 76, 66, 58, 56])
sbk = lambda z: np.interp(z, [-1.4, -.8, 0, .8, 1.3, 1.9, 2.5, 3.0, 3.5], [121, 122.5, 123.5, 123, 118, 109, 107, 110, 114])
def comb(tip, cut, n=8):
    """Columns across a row of points: place, height of the hem, -1..1 inside its own lock, number of the lock."""
    X, Z, S, K = [], [], [], []
    for k, (t, zt) in enumerate(tip):
        for j, (e, ze) in enumerate((cut[k], cut[k + 1])):
            q = np.linspace(1, 0, n) if j == 0 else np.linspace(0, 1, n)[1:]; X += list(t + (e - t) * q); Z += list(zt + (ze - zt) * (.72 * q ** .85 + .28 * q ** 2.4)); S += list(q * (-1 if j == 0 else 1)); K += [k] * len(q)
    return map(np.array, (X, Z, S, K))
_sh = 72      # the side lock has its own place in the picture
BL = []
_ln = lambda a, z1: [(a, z) for z in np.linspace(3.488, z1, 12)]
for k, (t, zt) in enumerate(TIP):
    (a0, z0), (a1, z1) = NOT[k], NOT[k + 1]; d_ = (0, .05, .12, -.05, .07, -.06, .10, .02, .05)[k]
    BL.append(dict(L=_ln(a0, z0) + [(t, zt)], R=_ln(a1, z1) + [(t, zt)], seed=41 + k, lines=2, band=(2.26 + d_, 2.50 + d_ * 1.2), amp=(1.45, 1.1, 1.6)[k % 3], num=(k, 0)))
for m in (0, 1):
    for k, (t, zt) in enumerate(SID['tip']):
        E_ = [[(80 + 60 * c, z) for z in np.linspace(3.488, z1, 14)] + [(80 + 60 * t, zt)] for c, z1 in SID['cut'][k:k + 2]]; E_ = [[(a - _sh, z) for a, z in e] for e in E_]; E_ = E_ if not m else [[(360 - a, z) for a, z in e] for e in E_[::-1]]
        BL.append(dict(L=E_[0], R=E_[1], seed=71 + k + 9 * m, lines=1, band=(2.20 + .06 * k, 2.42 + .07 * k), amp=1.2, num=(20 + k, m)))
gather = lambda c, z: c + (180 - c) * (.10 + .20 * sm(56, 22, np.abs(c - 180))) * sm(.7, -1.15, z)
def sang(c, z, m=0): f_ = sfr(z) + m * 9 * sm(1.3, .2, z); return np.where(c < .25, f_ + 0 * c, f_ + (sbk(z) - f_) * (c - .25) / .75)      # her right lock begins further back: there a broad one lies before it
def shell(name, X, Z, S, ang, off, mat, w8, tex=None, m=0, nt=46, line='hair', lw=.024, shift=0, thick=.05, uvc=None):
    x0, x1, y0, y1 = tex or (0, 360, 0, 1); n = len(X); t = np.linspace(0, 1, nt); t = .5 * t + .5 * (1 - (1 - t) ** 2); z = 3.488 + (Z[None] - 3.488) * t[:, None]; a = ang(X[None], z); o = off(X[None], z, S[None], t[:, None])
    th = thick * np.clip((1 - t[:, None]) * 9, .04, 1) * sm(3.49, 3.2, z); G, I = bob(a, z, o), bob(a, z, o - th - .006); Q = np.concatenate([G, I[:, ::-1]], 1).reshape(-1, 3); u_ = a if uvc is None else 0 * a + uvc(X[None]); A_ = np.concatenate([u_, u_[:, ::-1]], 1).ravel(); H = np.concatenate([z, z[:, ::-1]], 1).ravel()
    F = grid(2 * n, nt, True); T = tris(F); hem = [((nt - 1) * 2 * n + i, (nt - 1) * 2 * n + i + 1, (nt - 1) * 2 * n + 2 * n - 2 - i, (nt - 1) * 2 * n + 2 * n - 1 - i) for i in range(n - 1)]; T = np.vstack([T, tris(hem)])
    A_ = A_ - shift
    if m: Q = Q * V(-1, 1, 1); A_ = 360 - A_
    k_ = (nt // 2) * 2 * n + n // 2; fn = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]); own = np.where((T == k_).any(1))[0]; T = T if np.sum(fn[own] @ ((Q[k_] - V(0, YC, 0)) * V(1, 1, 0))) >= 0 else T[:, ::-1]
    nh = len(hem) * 2; f2 = np.cross(Q[T[-nh:, 1]] - Q[T[-nh:, 0]], Q[T[-nh:, 2]] - Q[T[-nh:, 0]]); T[-nh:] = T[-nh:] if f2[:, 2].sum() <= 0 else T[-nh:, ::-1]
    return C.add(name, Q, T, mat, w8, np.c_[(A_ - x0) / (x1 - x0), (arc(H) - y0) / (y1 - y0)], line, lw * (.35 + .65 * sm(3.49, 3.36, H)), fix=False)
def boblocks(mat, tex, w8):
    C.mat('HairSm', (98, 104, 134), (88, 95, 124), cast=0)
    C.mat('TealFr', (19, 76, 100), (15, 62, 84), thr=-.6, cast=0)
    # the bell round the back; every lock swells a little, more towards its point
    X, Z, S, K = comb(TIP, NOT); up = np.array([.0, .03, .0, .025, .045, .02, .0, .03, .0])[K]
    shell('BackA', X, Z, S, gather, lambda c, z, s, t: (-.20 + .04 * sm(26, 54, np.abs(c - 180))) * sm(-.35, -1.25, z) + (.012 + .075 * sm(1.4, -.5, z)) * np.sqrt(1 - .96 * s * s) + up[None] * sm(.6, -.4, z), mat, w8, tex)
    # shorter points between them, one layer further in
    tp = [((a + b) / 2 + (1.5 if i % 2 else -1.5), -1.00 - .07 * (i % 2) - .07 * abs(i - 2.5)) for i, ((a, z), (b, _)) in enumerate(zip(NOT[2:-2], NOT[3:-1]))]; ct = [(140, -.9)] + [((p[0] + q[0]) / 2, max(p[1], q[1]) + .34) for p, q in zip(tp, tp[1:])] + [(221, -.9)]; X, Z, S, K = comb(tp, ct, 6)
    shell('BackB', X, Z, S, gather, lambda c, z, s, t: -.075 + .05 * np.sqrt(1 - .96 * s * s) * sm(.4, -.4, z) - .05 * sm(1.0, 3.4, z) - .16 * sm(-.5, -1.4, z), 'TealFr', w8, None, nt=26, lw=.014, thick=.03)
    # the lock beside the ear: it comes from the crown, lies over the strap and falls to the jaw
    X, Z, S, K = comb(SID['tip'], SID['cut'], 9); over = lambda c, z, m: np.clip(np.interp(z, [-1.3, -.8, 0, .8, 1.4, 1.75, 2.1], [1.80, 2.06, 2.24, 2.18, 2.02, 1.88, 1.0]) - (lambda q_: np.hypot(q_[..., 0], q_[..., 1] - YC))(bob(sang(c, z, m), z)), 0, None)      # it lies outside the ear
    for m in (0, 1):
        shell(f'BackS{m}', X, Z, S, lambda c, z, m=m: sang(c, z, m), lambda c, z, s, t, m=m: over(c, z, m) + .02 + .10 * sm(2.9, 2.1, z) + (.05 * sm(2.9, 1.9, z) + .04 * sm(.6, -.5, z)) * np.sqrt(np.clip(1 - (2 * c - 1) ** 4, 0, 1)) - .16 * np.clip(1 - c / .27, 0, 1) ** 1.4 * sm(2.0, .1, z) - .34 * sm(-.30, -1.30, z) ** 1.3 + .10 * sm(1.5, -.4, z) * (np.sqrt(1 - .96 * s * s) - .4), mat, w8, tex, m, shift=_sh, lw=.024, thick=.09, uvc=lambda c: 85 + 50 * c)
        for i, (c0, z0, zt) in enumerate(((.19, -.58, 2.3), (.49, -.40, 2.75), (.77, -.34, 1.9), (.34, -.95, 1.0), (.64, -.85, .7))):      # partings and strands on it
            c = np.full(30, c0); q = np.linspace(0, 1, 30); z = zt + (z0 - zt) * q; s = np.full(30, 1. if i < 3 else 0.); o = over(c, z, m) + .02 + .10 * sm(2.9, 2.1, z) + (.05 * sm(2.9, 1.9, z) + .04 * sm(.6, -.5, z)) * np.sqrt(np.clip(1 - (2 * c - 1) ** 4, 0, 1)) - .16 * np.clip(1 - c / .27, 0, 1) ** 1.4 * sm(2.0, .1, z) - .34 * sm(-.30, -1.30, z) ** 1.3 + .10 * sm(1.5, -.4, z) * (np.sqrt(1 - .96 * s * s) - .4)
            C.tube(f'BackSL{i}{m}', bob(sang(c, z, m), z, o + .006) * V(-1 if m else 1, 1, 1), (.034 if i < 3 else .020) * np.interp(q, [0, .6, 1], [.05, .7, 1] if i < 3 else [.05, 1, .1]), .010, 'HairSm' if i < 3 else 'HairLn', w8, 6)
    # over the partings lie narrower locks, each with a swing of its own: they come out of the bell and gather at the nape
    for i, (t, w, z0, zt, up_) in enumerate(((147, 8., -.02, -1.12, .06), (171, 9., .12, -.98, .075), (202, 8.5, .06, -1.02, .065))):
        X, Z, S, K = comb([(t + (180 - t) * .10, zt)], [(t - w, z0), (t + w, z0)], 9); shell(f'BackO{i}', X, Z, S, gather, lambda c, z, s, t, up_=up_: (-.20 + .04 * sm(26, 54, np.abs(c - 180))) * sm(-.35, -1.25, z) + (.012 + .075 * sm(1.4, -.5, z)) * np.sqrt(1 - .96 * s * s) - .10 + (.10 + up_) * sm(.55, -.25, z), mat, w8, tex, nt=40, lw=.022)
    # the dark parting between two locks: thin at the crown, widest where they separate
    for i, (a_, z0) in enumerate(NOT[1:-1]):
        q = np.linspace(0, 1, 30); z = 3.20 - .25 * (i % 2) + (z0 + .01 - 3.20 + .25 * (i % 2)) * q; C.tube(f'BobLn{i}', bob(gather(a_, z), z, .012 + .012 * sm(1.4, -.5, z)), .036 * np.interp(q, [0, .6, 1], [.08, .7, 1]), .010, 'HairSm', w8, 6)
    for i, (t, zt) in enumerate(TIP):
        for j, (f, a0, a1) in enumerate(((-.35, .9, .30), (.30, .55, .16))):
            q = np.linspace(0, 1, 26); n_ = NOT[i] if f < 0 else NOT[i + 1]; c_ = t + (n_[0] - t) * abs(f); z = a0 + (zt + a1 - a0) * q; s_ = abs(f); C.tube(f'BobSt{i}{j}', bob(gather(c_ + (t - c_) * q ** 3, z), z, (.012 + .075 * sm(1.4, -.5, z)) * math.sqrt(1 - s_ * s_) + (-.20 + .04 * sm(26, 54, np.abs(c_ - 180))) * sm(-.35, -1.25, z) + [.0, .03, .0, .025, .045, .02, .0, .03, .0][i] * sm(.6, -.4, z) + .004), .017 * np.interp(q, [0, .6, 1], [.05, 1, .1]), .006, 'HairLn', w8, 5)
    # beside the neck: a long teal lock that sweeps in to the jaw, a short one behind it, and thin silver strands whose points curl in
    for i, (L_, w0, fl, mt) in enumerate((([(1.90, .86, .35), (1.94, .76, -.25), (1.84, .60, -.75), (1.64, .38, -1.18), (1.32, .12, -1.56)], .24, .30, 'TealFr'), ([(1.70, .84, .1), (1.72, .80, -.45), (1.52, .72, -.90), (1.22, .66, -1.16)], .13, .30, 'TealFr'), ([(2.30, .86, .55), (2.46, .80, -.15), (2.54, .74, -.66), (2.44, .68, -1.02), (2.16, .60, -1.34)], .17, .42, 'HairS'), ([(2.32, 1.0, .5), (2.50, .96, -.15), (2.58, .90, -.62), (2.48, .84, -.98), (2.20, .78, -1.28)], .17, .42, 'HairS'), ([(2.14, .76, .3), (2.28, .70, -.25), (2.30, .62, -.74), (2.12, .54, -1.10), (1.84, .46, -1.30)], .12, .42, 'HairS'))):
        P = np.asarray(even(spline(np.array(L_), 60), 44)); q = np.linspace(0, 1, 44); w_ = w0 * mono(q, [0, .15, .45, .70, .88, 1], [.05, .6, 1, .74, .34, .01]); T_ = nrm(np.gradient(P, axis=0)); sd = V(1, .20, 0) - T_ * (T_ @ V(1, .20, 0))[:, None]; sd = nrm(sd); n_ = np.cross(sd, T_); n_ = n_ * np.sign(-n_[:, 1:2])
        for s_ in (1, -1) if i < 2 else ():
            M = V(s_, 1, 1); C.tube(f'BobFr{i}{s_}', P * M, w_, w_ * fl, mt, w8, 12, side=sd * M, line='hair', lw=np.repeat(.020 * sm(0, .3, q), 13))
            if i < 2: C.tube(f'BobFs{i}{s_}', ((P + sd * (w_ * .15)[:, None] + n_ * (w_ * fl + .003)[:, None]) * M)[8:38], .015 * np.interp(np.linspace(0, 1, 30), [0, .6, 1], [.1, 1, .1]), .006, 'TealInk', w8, 5)
    C.mat('TealInk', (18, 60, 82), (16, 54, 76), cast=0)
