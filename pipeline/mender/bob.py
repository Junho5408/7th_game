# the bob: one smooth bell from the crown to the tips (run inside build.py by head.py); its locks are listed in locks.py
_zg = np.linspace(-1.5, 3.499, 201); _ag = np.linspace(20, 180, 161)
_bw = lambda z: mono(z, [-1.5, -1.25, -1.0, -.75, -.5, -.25, 0, .3, .7, 1.1, 1.5, 1.9, 2.3, 2.6, 2.9, 3.1, 3.25, 3.38, 3.46, 3.5], [1.80, 2.01, 2.18, 2.30, 2.37, 2.40, 2.39, 2.34, 2.22, 2.09, 1.95, 1.86, 1.78, 1.69, 1.50, 1.29, 1.04, .70, .37, .12])      # half its width
_bd = lambda z: mono(z, [-1.5, -1.25, -1.0, -.8, -.6, -.35, -.1, .3, .85, 1.4, 1.9, 2.37, 2.84, 3.1, 3.25, 3.38, 3.46, 3.5], [1.34, 1.64, 1.94, 2.14, 2.30, 2.43, 2.51, 2.56, 2.57, 2.53, 2.45, 2.32, 2.05, 1.80, 1.54, 1.18, .78, .42])      # how far back it reaches
_bc = lambda z: np.interp(z, [-1.5, 1.2, 2.2, 3.1, 3.5], [1.02, .98, .66, .30, .30])      # where it is widest
def front(z):
    """The front edge: under the strap down to the ear disc, then behind the ear."""
    return np.interp(z, [-1.5, -1.1, -.5, 0, .45, .8, 1.0, 1.48, 1.77, 2.06, 2.35, 2.6, 3.0, 3.5], [116, 116.5, 116.5, 116, 114, 110.5, 108, 101, 89, 81, 72, 57, 46, 44])
_R = np.zeros((201, 161))
for i_, z_ in enumerate(_zg):
    w_, d_, c_ = float(_bw(z_)), float(_bd(z_)), float(_bc(z_)); q_ = np.linspace(0, np.pi / 2, 200); e_ = 2 / (2.25 - .42 * sm(1.4, -.2, z_)); x_ = w_ * np.sin(q_) ** e_; y_ = c_ + (d_ - c_) * np.cos(q_) ** e_; yf = np.linspace(c_, c_ - 1.6, 80)[1:]; x_ = np.r_[x_, w_ - .16 * (c_ - yf) ** 2]; y_ = np.r_[y_, yf]; a_ = np.degrees(np.arctan2(x_, YC - y_)); o_ = np.argsort(a_); _R[i_] = np.interp(_ag, a_[o_], np.hypot(x_, y_ - YC)[o_])
_h = hair(_ag[None], _zg[:, None]); _h = np.hypot(_h[..., 0], _h[..., 1] - YC); _k = sm(-3, 26 - 19 * sm(2.9, 2.2, _zg)[:, None], _ag[None] - front(_zg)[:, None]); _k = _k + (1 - _k) * sm(2.0, .55, _zg)[:, None]; _R = (_h + .02) * (1 - _k) + _R * _k
_R = _R + (.05 * sm(2.6, 1.5, _zg) * sm(-.7, .3, _zg))[:, None] * np.exp(-((_ag - 116) / 26.) ** 2)[None]
for _ in range(2): _R[1:-1] = (_R[:-2] + 2 * _R[1:-1] + _R[2:]) / 4; _R[:, 1:-1] = (_R[:, :-2] + 2 * _R[:, 1:-1] + _R[:, 2:]) / 4
def bob(a, z, off=0.):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); m = np.abs((a + 180) % 360 - 180); i = np.clip((z - _zg[0]) / (_zg[1] - _zg[0]), 0, 199.999); j = np.clip(m - 20, 0, 159.999); i0, j0 = i.astype(int), j.astype(int); u, v = i - i0, j - j0; r = _R[i0, j0] * (1 - u) * (1 - v) + _R[i0 + 1, j0] * u * (1 - v) + _R[i0, j0 + 1] * (1 - u) * v + _R[i0 + 1, j0 + 1] * u * v + off; p = np.radians(a); return np.stack([r * np.sin(p), YC - r * np.cos(p), z], -1)
def surf(a, z, off=0.):
    """The hair's surface all the way round: measured in front, one bell from the ears back."""
    a, z, off = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float), np.asarray(off, float)); k = sm(38, 66, np.abs((a + 180) % 360 - 180))[..., None]; return hair(a, z, off) * (1 - k) + bob(a, z, off) * k
def addlock(k, mat, w8, box, line='lock', lw=.018):
    """One traced lock: a thin leaf on the hair's surface, a little fuller in the middle of every point, its tips turned in."""
    a, z, S, Th, w = locks.lock_grid(k); nt, n = z.shape; kind = k['kind']; mid = np.sqrt(np.clip(1 - (2 * S - 1) ** 2, 0, 1))[None]; Zh = z[-1]; H = np.array([h_[1] for h_ in k['hem']]); wide = np.clip(np.abs(a[:, -1:] - a[:, :1]) / 14, .15, 1)
    cut = [i_ for i_ in range(1, n - 1) if Zh[i_] > Zh[i_ - 1] and Zh[i_] >= Zh[i_ + 1]]; seg = np.r_[0, cut, n - 1]; j_ = np.clip(np.searchsorted(seg, np.arange(n), 'right') - 1, 0, len(seg) - 2); q_ = (np.arange(n) - seg[j_]) / (seg[j_ + 1] - seg[j_]); leaf = np.sqrt(np.clip(4 * q_ * (1 - q_), 0, 1))[None] if len(cut) else mid      # every point is a small leaf of its own
    o = .010 + k['lay'] * (.30 + .70 * sm(2.5, 1.1, z)) + k['bulge'] * mid * wide * sm(3.3, 1.6, z) + .035 * leaf * sm(.35, 1., w) * (kind != 'T')
    if kind == 'B': o = .010 + k['lay'] * (.12 + .30 * sm(.5, -.5, z)) + k['bulge'] * .30 * mid * wide * sm(3.3, 1.6, z) + .022 * leaf * sm(.35, 1., w)      # the locks lie close: seen edge-on they must not stack up into a comb
    if kind == 'S': b_ = surf(a, z); r_ = np.hypot(b_[..., 0], b_[..., 1] - YC); o = o + np.clip(np.interp(z, [-1.3, -.8, 0, .8, 1.4, 1.75, 2.1], [1.72, 1.95, 2.11, 2.00, 1.76, 1.56, 0]) - (.34 * sm(88, 66, np.abs((a + 180) % 360 - 180)) + .32 * sm(93, 112, np.abs((a + 180) % 360 - 180))) * sm(.9, .2, z) - r_, 0, None) * (1 - (k['name'] == 'S3') * sm(.10, .5, S)[None]) + .03 * sm(.8, 1.1, z) * sm(2.3, 1.95, z) * sm(82, 96, np.abs((a + 180) % 360 - 180))      # it lies outside the ear
    if kind == 'S': o = o * (1 - .55 * sm(.45, 1.1, z) * sm(2.2, 1.7, z) * sm(104, 84, np.abs((a + 180) % 360 - 180)))      # smooth past the strap, no shoulder
    if k['name'] == 'S3': o = o - .085 * sm(.45, .95, S)[None] * sm(-.35, .15, z)      # its front edge slips under the fringe
    if k['name'] == 'F2': o = o + .20 * sm(1.3, .2, z)      # it stands off the cheek, forward
    o = o - Th[None] * sm(0, 1, w) ** 1.6; th = (.045 if kind != 'T' else .03) * np.clip(w * 0 + (1 - np.linspace(0, 1, nt)[:, None]) * 7, .08, 1)
    G, I = surf(a, z, o), surf(a, z, o - th - .006); Q = np.concatenate([G, I[:, ::-1]], 1).reshape(-1, 3); T = tris(grid(2 * n, nt, True)); hem = [((nt - 1) * 2 * n + i, (nt - 1) * 2 * n + i + 1, (nt - 1) * 2 * n + 2 * n - 2 - i, (nt - 1) * 2 * n + 2 * n - 1 - i) for i in range(n - 1)]; T = np.vstack([T, tris(hem)])
    k_ = (nt // 2) * 2 * n + n // 2; fn = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]); own = np.where((T == k_).any(1))[0]; T = T if np.sum(fn[own] @ ((Q[k_] - V(0, YC, 0)) * V(1, 1, 0))) >= 0 else T[:, ::-1]
    nh = len(hem) * 2; f2 = np.cross(Q[T[-nh:, 1]] - Q[T[-nh:, 0]], Q[T[-nh:, 2]] - Q[T[-nh:, 0]]); T[-nh:] = T[-nh:] if f2[:, 2].sum() <= 0 else T[-nh:, ::-1]
    ua = a.copy(); ua[:, 0] += .28; ua[:, -1] -= .28; U = np.concatenate([ua, ua[:, ::-1]], 1).ravel(); Z = np.concatenate([z, z[:, ::-1]], 1).ravel(); uv = np.c_[(U - box[0]) / (box[1] - box[0]), (Z - box[2]) / (box[3] - box[2])]
    col = T % (2 * n); cutf = ((col >= n).any(1) & (col < n).any(1)); cutf[-nh:] = True; ix, inv = np.unique(T[cutf], return_inverse=True); T = T.copy(); T[cutf] = inv.reshape(-1, 3) + len(Q); Q = np.vstack([Q, Q[ix]]); Z = np.r_[Z, Z[ix]]; uv = np.vstack([uv, np.tile([3. / (box[1] - box[0]), .07 / (box[3] - box[2])], (len(ix), 1))])      # the cut sides are plain: a drawn edge would show there as dashes
    return C.add(k['name'], Q, T, mat, w8, uv, line, lw * sm(3.1, 1.6, Z) * (1 - .6 * np.concatenate([w, w[:, ::-1]], 1).ravel()[np.r_[np.arange(w.size * 2), ix]] ** 5 * (kind == 'F')) * (sm(1.1, .5, Z) if k['name'] == 'BackS3' else 1) * (.45 if k['name'] in ('BackS1b', 'BackS1c') else 1 if kind != 'B' else .10 * sm(1.2, .2, Z)) * (1 - ((1.0 if kind == 'B' else .5) * sm(-.15, -.65, Z) if kind in 'BS' else 0)), fix=False)
def neckteal(mat, w8, box):
    """The long teal points beside the neck."""
    C.mat('TealDp', (21, 86, 110), (17, 70, 94), thr=-.42, cast=0)
    for s, tx, m_, y_, x_ in ((1, 1.30, 1, 0, 0), (-1, 1.12, 1.22, -.60, .0)):      # the right one fills the gap behind the front lock
        L = [(1.76, .62, 1.55), (1.84, .55, .95), (1.93, .50, .40), (1.96, .40, -.15), (1.84, .22, -.65), (1.62, -.06, -1.12), (tx, -.42, -1.56)]; L = [(x + (x_ * sm(.5, -.1, z) - .06 * (s < 0) * sm(-.1, .5, z)) * sm(-1.2, -.2, z) - .22 * (s > 0) * sm(-1.0, -.3, z), y + y_ * (1 - .5 * sm(.2, .9, z)) * sm(-1.45, -.7, z) + .26 * (s > 0) * sm(-1.6, -.4, z) + .10 * (s > 0) * sm(-.6, -1.4, z), z) for x, y, z in L]; P = np.asarray(even(spline(np.array(L), 60), 40)); q = np.linspace(0, 1, 40); w = .30 * mono(q, [0, .15, .45, .72, .90, 1], [.05, .6, 1, .80, .36, .01]) * (1 + (m_ - 1) * sm(.75, .3, q)); T_ = nrm(np.gradient(P, axis=0)); v = nrm(V(.75, .62, 0)); sd = nrm(v - T_ * (T_ @ v)[:, None]); M = V(s, 1, 1)
        C.tube(f'TealNk{s}', P * M, w, w * .20 + .002, mat, w8, 12, side=sd * M, line='hair', lw=np.repeat(.018 * sm(0, .3, q), 13))
        for i_, (A_, B_, w_) in enumerate((((1.42, 1.05, -.35), (1.08, .80, -1.24), .22), ((1.72, .85, -.30), (1.38, .55, -1.22), .24), ((1.05, 1.35, -.45), (.86, 1.10, -1.14), .20))):      # the shorter points behind it, down to the neck
            A_, B_ = np.array(A_), np.array(B_); q = np.linspace(0, 1, 24)[:, None]; P = (A_ * (1 - q) + B_ * q + V(.10, .02, 0) * np.sin(np.pi * q)) * V(s, 1, 1); q = q[:, 0]; w = w_ * mono(q, [0, .35, .7, .9, 1], [.9, 1, .66, .24, .005]); C.tube(f'TealNkB{s}{i_}', P, w, w * .16 + .002, 'TealDp', w8, 10, side=nrm(V(s * .9, .43, 0)), line='hair', lw=np.repeat(.014 * sm(.1, .4, q), 11))
def flick(name, a, z0, z1, out, turn, w, mat, w8):
    """A loose strand that leaves the bell and turns in again at its tip."""
    q = np.linspace(0, 1, 30); z = z0 + (z1 - z0) * q; P = surf(a + turn * q ** 1.6, z, .03 + out * np.sin(np.pi * np.clip(q, 0, 1) ** 1.35) ** 1.2); r = w * mono(q, [0, .25, .55, .85, 1], [.12, .8, 1, .55, .02]); N = nrm((P - V(0, YC, 0)) * V(1, 1, 0)); T_ = nrm(np.gradient(P, axis=0)); C.tube(name, P, r, r * .28 + .002, mat, w8, 10, side=np.cross(N, T_), caps=False, line='lock', lw=np.repeat(.014 * sm(0, .3, q), 11))
