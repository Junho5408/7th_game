# the bob: one smooth bell from the crown to the tips, parted into overlapping locks (run inside build.py by head.py)
_zg = np.linspace(-1.5, 3.499, 201); _ag = np.linspace(20, 180, 161)
_bw = lambda z: mono(z, [-1.5, -1.25, -1.0, -.75, -.5, -.25, 0, .3, .7, 1.1, 1.5, 1.9, 2.3, 2.6, 2.9, 3.1, 3.25, 3.38, 3.46, 3.5], [2.02, 2.26, 2.42, 2.51, 2.55, 2.55, 2.52, 2.46, 2.35, 2.22, 2.09, 1.98, 1.87, 1.76, 1.54, 1.29, 1.03, .68, .36, .12])      # half its width
_bd = lambda z: mono(z, [-1.5, -1.25, -1.0, -.8, -.6, -.35, -.1, .3, .85, 1.4, 1.9, 2.37, 2.84, 3.1, 3.25, 3.38, 3.46, 3.5], [1.60, 1.92, 2.26, 2.58, 2.80, 2.95, 3.02, 3.03, 2.97, 2.86, 2.71, 2.48, 2.08, 1.70, 1.39, 1.02, .69, .42])      # how far back it reaches
_bc = lambda z: np.interp(z, [-1.5, 1.2, 2.2, 3.1, 3.5], [1.02, .98, .66, .30, .30])      # where it is widest
def front(z):
    """The front edge: under the strap down to the ear disc, then behind the ear."""
    return np.interp(z, [-1.5, -1.1, -.5, 0, .45, .8, 1.0, 1.48, 1.77, 2.06, 2.35, 2.6, 3.0, 3.5], [116, 116.5, 116.5, 116, 114, 110.5, 108, 101, 89, 81, 72, 57, 46, 44])
_R = np.zeros((201, 161))
for i_, z_ in enumerate(_zg):
    w_, d_, c_ = float(_bw(z_)), float(_bd(z_)), float(_bc(z_)); q_ = np.linspace(0, np.pi / 2, 200); x_ = w_ * np.sin(q_) ** (2 / 2.25); y_ = c_ + (d_ - c_) * np.cos(q_) ** (2 / 2.25); yf = np.linspace(c_, c_ - 1.6, 80)[1:]; x_ = np.r_[x_, w_ - .16 * (c_ - yf) ** 2]; y_ = np.r_[y_, yf]; a_ = np.degrees(np.arctan2(x_, YC - y_)); o_ = np.argsort(a_); _R[i_] = np.interp(_ag, a_[o_], np.hypot(x_, y_ - YC)[o_])
_h = hair(_ag[None], _zg[:, None]); _h = np.hypot(_h[..., 0], _h[..., 1] - YC); _k = sm(-3, 26 - 19 * sm(2.9, 2.2, _zg)[:, None], _ag[None] - front(_zg)[:, None]); _k = _k + (1 - _k) * sm(2.0, .55, _zg)[:, None]; _R = (_h + .02) * (1 - _k) + _R * _k
_R = _R + (.08 * sm(2.6, 1.5, _zg) * sm(-.7, .3, _zg))[:, None] * np.exp(-((_ag - 116) / 26.) ** 2)[None]
for _ in range(2): _R[1:-1] = (_R[:-2] + 2 * _R[1:-1] + _R[2:]) / 4; _R[:, 1:-1] = (_R[:, :-2] + 2 * _R[:, 1:-1] + _R[:, 2:]) / 4
def bob(a, z, off=0.):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); m = np.abs((a + 180) % 360 - 180); i = np.clip((z - _zg[0]) / (_zg[1] - _zg[0]), 0, 199.999); j = np.clip(m - 20, 0, 159.999); i0, j0 = i.astype(int), j.astype(int); u, v = i - i0, j - j0; r = _R[i0, j0] * (1 - u) * (1 - v) + _R[i0 + 1, j0] * u * (1 - v) + _R[i0, j0 + 1] * (1 - u) * v + _R[i0 + 1, j0 + 1] * u * v + off; p = np.radians(a); return np.stack([r * np.sin(p), YC - r * np.cos(p), z], -1)
# the locks of one side: share of the way from the front edge to the middle of the back, tip (angle, height), where it leaves its neighbour
LK = [(0., .20, 117, -1.28, -.50), (.20, .42, 139, -1.30, .10), (.42, .64, 160, -1.16, .22), (.64, .86, 174, -1.14, .30), (.86, 1.14, 180, -1.0, .10)]
def lockat(k, t, m_=0):
    """Edges and height of lock k; t: 0 at the crown ... 1 at the tip."""
    f0, f1, at_, zt, z0 = LK[k]; da_, dz_ = ((0, 1.5, -2, -2, -4), (0, -1.5, 2, 1, -4))[m_][k], ((0, .04, -.05, .03, -.10), (0, -.05, .05, -.06, -.10))[m_][k]; at_, zt, z0 = at_ + da_, zt + dz_, z0 + dz_ * .5; z = 3.488 + (zt - 3.488) * t; g = front(z); wp = lambda f: f + .055 * np.sin(np.pi * np.clip(f, 0, 1)) * (sm(.9, -.6, z) - .8 * np.exp(-((z - 1.2) / 1.0) ** 2)); a, b = g + (180 - g) * wp(f0), (g + (180 - g) * wp(f1) if f1 < 1 else 360 - (g + (180 - g) * wp(f0))); s = np.clip((z0 - z) / (z0 - zt), 0, 1); m, h = (a + b) / 2, (b - a) / 2; m = m + (at_ - m) * s ** 1.5; h = (h + .9 * sm(.35, -.25, z)) * np.clip(1 - s ** 1.35, 0, 1) ** .92; return m - h, m + h, z
BL = []
for k in range(len(LK)):
    for m in ((0,) if k == len(LK) - 1 else (0, 1)):
        a, b, z = lockat(k, np.linspace(0, 1, 26), m); a = a - 5 * (k == 0); L, R_ = list(zip(a, z)), list(zip(b, z)); L, R_ = (L, R_) if not m else ([(360 - q, z_) for q, z_ in R_], [(360 - q, z_) for q, z_ in L]); d_ = (0, .13, -.09, .09, -.12, .06, .03)[k]; BL.append(dict(L=L, R=R_, seed=41 + k + 50 * m, lines=1, band=(2.26 + d_, 2.50 + d_ * 1.2), amp=(1.45, 1.1, 1.6)[k % 3], num=(k, m)))
def boblocks(mat, tex, w8):
    x0, x1, y0, y1 = tex; ns, nt = 13, 56; s = np.linspace(-1, 1, ns); t = np.linspace(0, 1, nt); t = .55 * t + .45 * (1 - (1 - t) ** 2)
    for k in range(len(LK)):
        for m in ((0,) if k == len(LK) - 1 else (0, 1)):
            a, b, z = lockat(k, t, m); ph = (a + b)[:, None] / 2 + (b - a)[:, None] / 2 * s; zz_ = np.repeat(z[:, None], ns, 1); lo = np.maximum(sm(.10 + .30 * (k == 0), -.65 + .40 * (k == 0), z), .35 * (k == 0) * sm(2.9, 2.2, z))[:, None]; wd = np.clip((b - a) / 8, 0, 1)[:, None]; up = .010 + (.045 * (k % 2 or 1.2 * (k == 0)) + .02) * lo + (.012 + .060 * lo) * np.sqrt(1 - s ** 2) * wd + .13 * (k == 0) * (sm(2.7, 1.7, z) * sm(-.7, .2, z))[:, None] * (1 - s ** 2) ** .35 * wd; tk = .10 * np.clip((-.55 - z) / .6, 0, 1)[:, None] ** 2; G = bob(ph, zz_, up - tk); I = bob(ph[:, ::-1], zz_, (.010 + (.045 * (k % 2 or 1.2 * (k == 0)) + .02) * lo) * (1 - wd) + ((.045 * (k % 2) + .02) * lo - .045 - .012 - .30 * (k == 0) * lo * np.clip(1 - np.abs(s) ** 3, 0, 1) * np.clip((b - a) / np.max(b - a), 0, 1)[:, None] ** 1.6) * wd - .006 - tk)
            Q = np.concatenate([G, I], 1).reshape(-1, 3); H = np.c_[np.concatenate([ph, ph[:, ::-1]], 1).ravel(), np.repeat(z, 2 * ns)]
            if m: Q = Q * V(-1, 1, 1); H[:, 0] = 360 - H[:, 0]
            T = tris(grid(2 * ns, nt, True)); c = np.repeat((G.mean(1) + I.mean(1)) / 2, 2 * ns, 0) * (V(-1, 1, 1) if m else 1); fn = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]); T = T if np.sum(fn * (Q[T].mean(1) - c[T[:, 0]])) >= 0 else T[:, ::-1]
            C.add(f'Back{k}_{m}', Q, T, mat, w8, np.c_[(H[:, 0] - x0) / (x1 - x0), (arc(H[:, 1]) - y0) / (y1 - y0)], 'hair', .020 * (.35 + .65 * sm(3.49, 3.36, H[:, 1])), fix=False)
            if 0:      # the strands on the side that is seen from the front
                for j, (u_, i0, i1_) in enumerate(((-.70, 14, 53), (-.38, 20, 52), (-.02, 25, 50))): r_ = I[i0:i1_, int(round((1 - u_) / 2 * (ns - 1)))]; c_ = G[i0:i1_].mean(1); C.tube(f'BobIn{m}{j}', (r_ + nrm(r_ - c_) * .010) * (V(-1, 1, 1) if m else 1), .026 * np.interp(np.linspace(0, 1, i1_ - i0), [0, .5, .8, 1], [.08, .7, 1.1, .1]), .008, 'HairGap', w8, 5)
            for j, (u_, a0, a1, w_) in enumerate(((-.08, .56 + .03 * (k % 3), .97, .021),) + (((-.52, .62, .90, .014), (.42, .66, .93, .013)) if k < 2 else ())):      # strands that run down to the point
                tt = np.linspace(a0, a1, 30); a, b, z = lockat(k, tt, m); lo = np.maximum(sm(.10 + .30 * (k == 0), -.65 + .40 * (k == 0), z), .35 * (k == 0) * sm(2.9, 2.2, z)); wd = np.clip((b - a) / 8, 0, 1); p_ = (a + b) / 2 + (b - a) / 2 * u_; o_ = .010 + (.045 * (k % 2 or 1.2 * (k == 0)) + .02) * lo + (.012 + .060 * lo) * math.sqrt(1 - u_ ** 2) * wd + .13 * (k == 0) * sm(2.7, 1.7, z) * sm(-.7, .2, z) * (1 - u_ ** 2) ** .35 * wd - .10 * np.clip((-.55 - z) / .6, 0, 1) ** 2 + .003; C.tube(f'BobLn{k}{m}{j}', bob(p_, z, o_) * (V(-1, 1, 1) if m else 1), w_ * np.interp(np.linspace(0, 1, 30), [0, .5, .8, 1], [.1, .8, 1.2, .1]), .006, 'HairLn', w8, 5)
    # thin loose loops at the outer edge: they leave the side, swing out and come back in at the tip
    for i, (a_, z1_, zt, ot, w0) in enumerate(((116, .95, -1.10, .13, .046),)):
        q = np.linspace(0, 1, 34); z = z1_ + (zt - z1_) * q; P = bob(a_ + 3 * np.sin(np.pi * q) * (-1) ** i, z, -.03 + (ot + .03) * np.sin(np.pi * np.clip(q * 1.12, 0, 1)) ** .8 - .10 * sm(.75, 1, q)); w_ = w0 * np.interp(q, [0, .2, .55, .85, 1], [.05, .7, 1, .7, .04]); ou = nrm(P * V(1, 1, 0) - V(0, YC, 0)); sd = nrm(np.cross(nrm(np.gradient(P, axis=0)), ou))
        for s_ in (1, -1): M = V(s_, 1, 1); C.tube(f'BobLoop{i}{s_}', P * M, w_, w_ * .7, 'HairLo', w8, 8, side=sd * M, line='hair', lw=.014)
    C.mat('TealFr', (30, 99, 123), (24, 86, 110), thr=-.6, cast=0)
    # what is seen of the side from the front: three hanging strands, one inside the other, each with its own point
    for i, (a_, of_, z1_, zt, w0, tuck) in enumerate(((113, -.19, 1.9, -1.14, .30, .12), (113.5, -.50, .9, -1.50, .19, .05), (109, -.68, .7, -1.16, .17, .08), (111, -.56, 1.5, -1.02, .13, .10))):
        q = np.linspace(0, 1, 40); z = z1_ + (zt - z1_) * q; P = bob(a_ + 1.5 * q, z, of_ + .05 * np.sin(np.pi * q) - tuck * sm(.72, 1, q) ** 1.3); w_ = w0 * np.interp(q, [0, .15, .45, .70, .88, 1], [.10, .62, 1, .92, .52, .02]); ou = nrm(P * V(1, 1, 0) - V(0, YC, 0)); T_ = nrm(np.gradient(P, axis=0)); sd = nrm(ou - T_ * np.sum(ou * T_, 1)[:, None])
        for s_ in (1, -1): M = V(s_, 1, 1); C.tube(f'BobFr{i}{s_}', P * M, w_, w_ * .32, ('HairS', 'TealFr', 'TealFr', 'HairS')[i], w8, 12, side=sd * M, line='hair', lw=np.repeat(.014 * sm(0, .3, q), 13)); n_ = np.cross(sd, T_); n_ = n_ * np.sign(-n_[:, 1:2]); C.tube(f'BobFs{i}{s_}', ((P + sd * (w_ * -.15)[:, None] + n_ * (w_ * .32)[:, None]) * M)[8:34], .014 * np.interp(np.linspace(0, 1, 26), [0, .6, 1], [.1, 1, .1]), .006, 'HairLn' if i in (0, 3) else 'TealInk', w8, 5)
    # free strands over the sides, each with its own point turned in
    for i, (a0, a1, zt, w0, up) in enumerate(((117, 116, -1.46, .17, .06), (124, 125, -1.60, .16, .05), (133, 131, -1.44, .15, .04), (145, 143, -1.52, .14, .03))):
        q = np.linspace(0, 1, 36); z = .55 + (zt - .55) * q; P = bob(a0 + (a1 - a0) * q, z, -.14 + (up + .14) * sm(.05, .42, q) - (.24 + .16 * (i == 0)) * np.clip((-.62 - z) / .6, 0, 1.2) ** 1.6); w_ = w0 * np.interp(q, [0, .30, .55, .78, .92, 1], [.004, .05, .55, 1, .55, .02]); T_ = nrm(np.gradient(P, axis=0)); ou = nrm(P * V(1, 1, 0) - V(0, YC, 0)); sd = nrm(np.cross(T_, ou))
        for s_ in (1, -1): M = V(s_, 1, 1); C.tube(f'BobSt{i}{s_}', P * M, w_, w_ * .40, 'HairS', w8, 12, side=sd * M, line='hair', lw=np.repeat(.015 * sm(.38, .62, q), 13)); C.tube(f'BobSl{i}{s_}', ((P + sd * (w_ * .15)[:, None] + np.cross(sd, T_) * (w_ * .41)[:, None] * np.sign(np.sum(np.cross(sd, T_) * ou, 1))[:, None]) * M)[20:32], .010 * np.interp(np.linspace(0, 1, 12), [0, .6, 1], [.1, 1, .1]), .006, 'HairLn', w8, 5)
