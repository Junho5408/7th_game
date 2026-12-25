# face, hair, horns and hat (run inside build.py)
HC, HR = V(0, -.02, 1.02), V(1.60, 1.72, 1.74)                     # skull
nu, nv = 81, 110; ZT, ZB = 2.0, -1.42
zz = np.linspace(0, 1, nv); zz = ZB + (ZT - ZB) * np.interp(zz, [0, .36, .74, 1], [0, (-.35 - ZB) / (ZT - ZB), (.55 - ZB) / (ZT - ZB), 1])
FT = table([(2.0, 1.10, -.90, .15), (1.4, 1.30, -1.22, .15), (.8, 1.39, -1.36, .15), (.45, 1.385, -1.36, .15), (.1, 1.34, -1.31, .15), (-.2, 1.255, -1.34, .15), (-.45, 1.185, -1.375, .12), (-.65, 1.095, -1.335, .12), (-.85, .985, -1.225, .12), (-1.0, .838, -1.160, .10), (-1.12, .682, -1.110, .10), (-1.24, .510, -1.065, .02), (-1.33, .362, -1.030, -.24), (-1.39, .210, -.995, -.56), (-1.42, .040, -.95, -.86)])
u = np.linspace(-1, 1, nu); P = []
for z in zz:
    w, yf, ye = FT(np.array([z]))[0]; t = u * np.pi / 2; n = 2 / mono(np.array([z]), [2.1, .9, .3, -.2, -.6, -.9, -1.2, -1.5], [2.2, 2.8, 3.6, 3.4, 3.0, 2.8, 2.6, 2.3])[0]; s = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** n; c = np.abs(np.cos(t)) ** n; x = w * s; y = ye + (yf - ye) * c; ax = np.abs(x)
    y -= np.exp(-(ax / np.interp(z, [-.45, -.30, .05], [.095, .085, .13])) ** 1.7) * mono(np.array([z]), [-.60, -.53, -.45, -.375, -.325, -.26, -.15, -.03, .10, .25, .45, .62], [0, .035, .125, .228, .272, .240, .180, .120, .068, .020, -.008, 0])[0]
    y -= .044 * np.exp(-(x / .19) ** 2) * (1.35 * np.exp(-((z + .822) / .040) ** 2) + .95 * np.exp(-((z + .947) / .05) ** 2)) - .02 * np.exp(-(x / .2) ** 2) * np.exp(-((z + 1.06) / .05) ** 2)
    y += .080 * np.exp(-(np.abs(ax - .83) / .42) ** 4) * np.interp(z, [-.05, .06, .16, .31, .41, .49], [0, .5, 1, .75, .25, 0]); y -= .045 * np.exp(-(np.abs(ax - .84) / .42) ** 4) * np.exp(-((z - .56) / .095) ** 2)
    P += [(a, b, z) for a, b in zip(x, y)]
P = np.array(P); UF = uvbox(fb, P[:, 0], P[:, 2]); P[:, 2] -= .075 * np.maximum(0, .05 - P[:, 2])      # the lower face runs a little longer; the paint stretches with it
prox = lambda q: np.asarray(q) - V(0, .35, .0); HEAD = 'head'
C.add('Face', P, grid(nu, nv), 'Face', HEAD, UF, 'skin', .027, nor=prox(P), centre=V(0, .5, 0)); FACE_P = P.reshape(nv, nu, 3)
def skin(x, z):
    """Depth of the face surface at (x, z)."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); z = np.where(z < .05, (z + .00375) / 1.075, z); o = []
    for a, b in zip(x.ravel(), z.ravel()):
        j = int(np.clip(np.searchsorted(zz, b) - 1, 0, nv - 2)); k = (b - zz[j]) / (zz[j + 1] - zz[j]); o.append(np.interp(a, FACE_P[j, :, 0], FACE_P[j, :, 1]) * (1 - k) + np.interp(a, FACE_P[j + 1, :, 0], FACE_P[j + 1, :, 1]) * k)
    return np.array(o).reshape(x.shape)
# lids: a patch of skin rolls down over the eye; the lash is a real ledge
UP = [(-.330, -.010), (-.27, .078), (-.14, .130), (.03, .146), (.19, .142), (.31, .108), (.375, .040)]; SHUT = [(-.36, -.10), (-.26, -.155), (-.12, -.195), (.05, -.21), (.20, -.185), (.32, -.115), (.42, -.02)]; HAPPY = [(-.36, -.12), (-.24, -.02), (-.08, .045), (.06, .055), (.20, .02), (.32, -.06), (.42, -.14)]
UP, SHUT, HAPPY = [[(x * .90, z) for x, z in L] for L in (UP, SHUT, HAPPY)]
cv = lambda L, x: (lambda q: np.interp(x, q[:, 0], q[:, 1]))(spline(L, 200))
for s in (-1, 1):
    ax = np.linspace(-.40, .57, 38); top = cv([(-.42, .07), (-.27, .175), (-.10, .235), (.08, .240), (.25, .225), (.46, .20), (.60, .17)], ax); on = lambda a, z, off: np.c_[s * (.815 + a), skin(s * (.815 + a), .365 + z) - off, .365 + z]; nz = 11
    def roll(bot, off): return np.vstack([on(ax, top * (1 - k) + bot * k, off if k else .002) for k in np.linspace(0, 1, nz)])
    base = np.vstack([on(ax, top, -.02)] * nz); low = np.interp(ax, [-.42, -.2, 0, .20, .30, .42, .50, .57], [-.20, -.22, -.25, -.27, -.29, -.29, -.24, -.18]); bl = jo = roll(low, .016)      # the patch reaches past the lower lashes
    C.add(f'Lid{s}', base, grid(38, nz), 'Lid', HEAD, uvbox(fb, bl[:, 0], bl[:, 2]), nor=prox(bl), morph=dict(blink=bl, joy=jo), fix=False)
    T = np.linspace(0, 1, 26); lx = np.interp(T, [0, 1], [-.30, .50]); wd = np.interp(T, [0, .25, .6, .80, .9, 1], [.05, .35, .8, 1.3, .8, .05])
    far = lambda a: sm(.26, .38, a); onl = lambda a, z, off: (lambda q: q + np.c_[0 * a, far(a) * (np.minimum(q[:, 1], -1.20) - q[:, 1]), 0 * a])(on(a, z, off))      # past the corner of the eye the lash stands clear of the lock beside it
    def ledge(z, thick): return np.concatenate([onl(lx, z + a * wd * thick, b) + V(s * d, 0, 0) * wd[:, None] for a, b, d in ((.8, -.02, 0), (1.0, .062, .018), (-.15, .050, .012), (-.7, -.02, 0))])
    lash = ledge(np.interp(lx, [-.30, 0, .30, .50], [.10, .15, .11, .085]), .010); lash[:, 1] += .055      # open, the lash is painted; the ledge waits inside
    C.add(f'Lash{s}', lash, grid(26, 4), 'Lash', HEAD, morph=dict(blink=ledge(cv(SHUT, lx), .032), joy=ledge(cv(HAPPY, lx), .034)))
q = np.linspace(-1, 1, 21)
def mouth(o, off): return np.vstack([np.c_[q * .15, skin(q * .15, -.894 - o * k * np.sqrt(np.maximum(0, 1 - q * q))) - off, -.894 - o * k * np.sqrt(np.maximum(0, 1 - q * q))] for k in np.linspace(0, 1, 6)])
C.add('MouthHole', mouth(.0, -.02), grid(21, 6), 'MouthIn', HEAD, morph=dict(mouth_open=mouth(.15, .012)))
# jaw underside, ears, neck
kk = [j for j in range(nv) if zz[j] < -.05][::-1]; F_ = FACE_P.reshape(-1, 3); E0 = F_[[j * nu for j in kk] + list(range(1, nu - 1)) + [j * nu + nu - 1 for j in kk[::-1]]]; J = []
for t in np.linspace(0, 1, 8): a = E0 * (1 - t) + np.c_[E0[:, 0] * .4, np.full(len(E0), .0), np.full(len(E0), -1.15)] * t; a[:, 2] += .10 * np.sin(t * np.pi); J.append(a)
C.add('Jaw', np.vstack(J), grid(len(E0), 8), 'JawUnder', HEAD, None, None, 0, centre=V(0, .2, 0))
e_ = E0[E0[:, 2] < -.80]; C.tube('JawSeam', np.array(even(spline(e_[::3], 160), 90)), .015, .015, 'JawUnder', HEAD, 5); e_ = E0[E0[:, 2] < .30]; e_ = np.array(even(spline(e_[::3], 160), 90)); r_ = np.interp(np.linspace(0, 1, 90), [0, .1, .2, .27], [.004, .012, .008, .005]); [C.tube(f'JawLine{k}', q[:25], r_[:25], r_[:25], 'JawInk', HEAD, 5) for k, q in enumerate((e_, e_[::-1]))]      # the ink of the cheek and jaw, one stroke from temple to temple round the chin
for s in (-1, 1): C.ball(f'Ear{s}', V(s * 1.36, .12, -.02), (.10, .20, .33), 'Skin', HEAD, line='skin', lw=.012); s < 0 and C.ball(f'Stud{s}', V(s * 1.35, .10, -.92), .118, 'Pearl', HEAD, line='dark', lw=.012); C.ball(f'StudHook{s}', V(s * 1.23, .04, -.62), (.016, .016, .085), 'GoldDark', HEAD, 6, 5, line='dark', lw=.008)      # a pearl hangs under the lobe
neckw = W.ladder(V(0, 0, 1), ['chest', ((-2.6, -2.1), 'neck'), ((-1.75, -1.15), 'head')])
# the collar: its upper edge as an outline (degrees from the front, height), each side with one small hooked tongue; the rows below fall back into an even ring
ED = np.array([(0, -1.845), (4, -1.755), (9, -1.64), (17, -1.54), (26, -1.465), (34, -1.42), (41, -1.37), (49, -1.31), (42, -1.45), (34.5, -1.585), (42, -1.49), (54, -1.40), (72, -1.28), (90, -1.17), (120, -1.12), (180, -1.18)]); se_ = np.linspace(0, 1, len(ED)); sq = np.linspace(0, 1, 91); fe, ze = np.interp(sq, se_, ED[:, 0]), np.interp(sq, se_, ED[:, 1]); f0 = np.interp(sq, se_, [0, 5, 10, 20, 30, 35, 39, 41, 43, 45, 49, 60, 75, 90, 120, 180]); fe, ze, f0 = np.r_[-fe[::-1], fe[1:]], np.r_[ze[::-1], ze[1:]], np.r_[-f0[::-1], f0[1:]]; P = []; UV_ = []
for z, k in ((-3.0, 0), (-2.65, 0), (-2.35, 0), (-2.05, 0), (0, .35), (0, .7), (0, 1)):
    zz_ = z if z else -2.05 + (ze + 2.05) * k; fi = f0 + (fe - f0) * k ** 3; r = np.interp(zz_, [-3.0, -2.65, -2.35, -2.05, -1.70, -1.36, -1.17], [1.15, .84, .68, .60, .575, .58, .60]); zz_ = zz_ + 0 * fi; kd_ = sm(-2.6, -2.1, zz_); P.append(np.c_[r * np.sin(np.radians(fi)), .30 + .315 * kd_ - .06 * (zz_ + 2.6) - r * (.985 + .525 * kd_) * np.cos(np.radians(fi)) + .20 * sm(-1.5, -2.1, zz_) * sm(95, 145, np.abs(fi)) - .13 * kd_ * (.6 + .4 * k) * np.interp(np.abs(fi), [18, 48, 80, 115], [0, 1, 1, 0]), zz_]); UV_.append(np.c_[(.5 + fi / 361), np.clip((zz_ + 3.0) / 2.0, 0, 1)])
C.add('NeckCloth', np.vstack(P), grid(len(fe), 7), 'Collar', neckw, np.vstack(UV_), 'dark', np.r_[np.zeros(6 * len(fe)), np.full(len(fe), .012)])      # only its upper edge is inked: lower down the line shell showed through the hollows
C.tube('NeckSkin', [(0, .52, -2.2), (0, .55, -1.7), (0, .57, -1.2), (0, .32, -.5)], [.545, .545, .520, .5], [.73, .74, .70, .58], 'SkinDim', neckw, 24)

# ---------------------------------------------------------------- hair
def onhead(p, off=0.):
    q = (np.asarray(p, float) - HC) / (HR + off); return HC + q / np.linalg.norm(q) * (HR + off)
def outhead(p, s=0):
    q = (np.asarray(p) - HC) / HR ** 2; q[2] *= 1 if p[2] > HC[2] else max(0, 1 - (HC[2] - p[2]) / 1.4); return nrm(q)
CNT = [0]
def lock(name, pts, w, th, out=outhead, prof=None, w8=HEAD, mat='Hair', n=20, hug=None, lw=.014, vs=(1, 0), line='hair', k=8, cut=0):
    P = spline(pts, n)
    if hug is not None:
        for i, p in enumerate(P):
            if np.linalg.norm((p - HC) / (HR + hug)) < 1 or p[2] > -.1: P[i] = onhead(p, hug) if np.linalg.norm((p - HC) / (HR + hug)) < 1 else p
        for _ in range(2): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    Q, F, uv = strand(P, w, th, out, prof, k=k); CNT[0] += 1
    if cut: T_ = nrm(P[-1] - P[-3]); B_ = nrm(np.cross(T_, out(P[-1], 1.))); K_ = sm(.72, 1., np.repeat(np.linspace(0, 1, n), k + 1)); Q = Q + T_ * (((Q - np.repeat(P, k + 1, 0)) @ B_) * K_ * cut)[:, None]      # the end is cut aslant
    c = (CNT[0] % 2 * 2 if mat == 'HairF' else CNT[0] % 4); uv = np.c_[c + .06 + uv[:, 0] * .88, vs[0] + (vs[1] - vs[0]) * uv[:, 1]] * V(.25, 1)
    F += [tuple(range(k)), tuple(range((n - 1) * (k + 1), (n - 1) * (k + 1) + k))[::-1]]; return C.add(name, Q, F, mat, w8, uv, line, lw, centre=None)
# skull cap under the hat
aa, bb_ = np.linspace(0, 2 * np.pi, 49), np.linspace(0, 1, 16); P = []; uv = []
for b in bb_:
    for t in aa:
        front = math.cos(t); lo = np.interp(front, [-1, -.55, -.1, .45, .70, .80, .92, 1], [-.5, -.4, .1, .85, 1.2, 1.7, 1.7, 1.26]); z = lo + (2.66 - lo) * b; r = math.sqrt(max(0, 1 - min(1, max(0, (z - HC[2]) / (HR[2] + .02))) ** 2)); k = 1 - .10 * sm(.2, -1.8, z); k *= 1 - .07 * abs(math.sin(t)) ** 2 * sm(2.1, 1.5, z); P.append((HC[0] + (HR[0] + .03) * r * k * math.sin(t), HC[1] - (HR[1] + .03) * r * k * front, z)); uv.append((t / np.pi / 2 * 3, .55 + .45 * b))
C.add('Cap', P, grid(49, 16), 'Hair', HEAD, uv, 'hair', .014)
def ff(L, hug=.10):       # one smooth curve: on the head above, falling back towards the brow below. Only the depth is computed, so strands stay as drawn
    r = HR + hug; return [V(x, HC[1] - r[1] * math.sqrt(max(.02, 1 - (x / r[0]) ** 2 - (max(0, z - HC[2]) / r[2]) ** 2)) * (1 - .15 * sm(1.25, .15, z)), z) for x, z in L]
def card(name, L, R, bulge, th, out, mat='HairF', w8=HEAD, uv=0, vs=(1, 0), nu=7, n=26, lw=.014, line='hair'):
    """A lock drawn by its two edges: a gently rounded sheet between them, closed behind. out(p) points away from the head."""
    A, B = spline(L, n), spline(R, n); u = np.linspace(0, 1, nu); O = np.array([out((a + b) / 2) for a, b in zip(A, B)]); wd = np.linalg.norm(B - A, axis=1); k = np.minimum(1, wd / .3)
    F_ = [A * (1 - t) + B * t + O * ((bulge * wd * (1 - (2 * t - 1) ** 2)) + th * .5 * k)[:, None] for t in u]; G_ = [A * (1 - t) + B * t + O * (bulge * wd * (1 - (2 * t - 1) ** 2) * .7 - th * .5 * k)[:, None] for t in u[::-1]]
    P = np.stack(F_ + G_ + [F_[0]], 1).reshape(-1, 3); m = 2 * nu + 1; CNT[0] += 1; c = uv; q = np.r_[u, u[::-1], 0]; v = np.linspace(vs[0], vs[1], n)
    return C.add(name, P, grid(m, n) + [tuple(range(m - 1)), tuple(range((n - 1) * m, (n - 1) * m + m - 1))[::-1]], mat, w8, np.c_[np.tile((c + .06 + q * .88) * .25, n), np.repeat(v, m)], line, lw)
# the fringe: seven locks. Everything here is read off a full turn of the head: both edges of each lock from the front, the sheet they hang on (depth by x and height) from matching the same edges in neighbouring pictures
from scipy.interpolate import RectBivariateSpline as RBS
FRY = RBS([-1.1, -0.85, -0.6, -0.35, -0.1, 0.15, 0.4, 0.65, 0.88, 1.1], [-0.12, 0.15, 0.45, 0.75, 1.1, 1.45, 1.8, 2.17], np.array([[-1.113, -1.201, -1.291, -1.377, -1.458, -1.533, -1.603, -1.673], [-1.354, -1.457, -1.556, -1.622, -1.668, -1.712, -1.756, -1.802], [-1.525, -1.657, -1.765, -1.809, -1.818, -1.838, -1.861, -1.883], [-1.597, -1.725, -1.843, -1.909, -1.925, -1.927, -1.924, -1.92], [-1.659, -1.773, -1.875, -1.945, -1.968, -1.957, -1.938, -1.918], [-1.666, -1.756, -1.838, -1.9, -1.927, -1.924, -1.906, -1.884], [-1.608, -1.672, -1.738, -1.811, -1.841, -1.831, -1.821, -1.815], [-1.51, -1.549, -1.591, -1.64, -1.671, -1.686, -1.699, -1.713], [-1.398, -1.417, -1.45, -1.502, -1.538, -1.558, -1.572, -1.584], [-1.276, -1.303, -1.345, -1.393, -1.418, -1.422, -1.422, -1.422]]) + [0, 0, 0, 0, 0, .02, .06, .18], kx=2, ky=2)
def front(p): p['uv'] = np.c_[(p['P'][:, 0] + 1.2) / 2.4, np.clip((p['P'][:, 2] + .25) / 2.4, .01, 1)]      # painted straight on from the front
def fringe(n, L, R, k, tip=0):      # k lays a lock over its neighbour, tip lets its point hang back
    top = 2.08; L, R = ([(e[0][0] * .95, top)] + e for e in (L, R)); T = np.linspace(0, 1, 34); E = []
    for e in (L, R): q = spline(e, 200); zt = top + (e[-1][1] - top) * T; x = np.interp(zt, q[::-1, 1], q[::-1, 0]); E.append(np.c_[x, FRY.ev(x, zt) - k * np.interp(zt, [1.1, 1.7], [1, .2]) + tip * np.interp(zt, [.0, .45], [1, 0]), zt])
    front(card('Fringe' + n, E[0], E[1], .05, .022, outhead, mat='Fringe', lw=.008, n=34))
fringe('N1', [(-0.815, 0.955), (-0.846, 0.818), (-0.872, 0.657), (-0.892, 0.519), (-0.912, 0.35), (-0.932, 0.217), (-0.972, 0.022)], [(-0.645, 1.102), (-0.658, 0.936), (-0.706, 0.699), (-0.744, 0.568), (-0.8, 0.4), (-0.832, 0.279), (-0.889, 0.157), (-0.972, 0.022)], 0.02, 0.0)
fringe('C1', [(-0.645, 1.102), (-0.621, 0.936), (-0.597, 0.811), (-0.598, 0.639), (-0.599, 0.401), (-0.582, 0.24), (-0.553, 0.102), (-0.513, -0.067)], [(-0.400, 1.124), (-0.436, 0.965), (-0.466, 0.758), (-0.484, 0.52), (-0.510, 0.282), (-0.523, 0.162), (-0.518, 0.042), (-0.513, -0.067)], 0, -0.04)
fringe('C2', [(-0.424, 1.124), (-0.454, 0.935), (-0.478, 0.758), (-0.496, 0.521), (-0.467, 0.342), (-0.445, 0.193), (-0.44, 0.042), (-0.435, -0.079)], [(-0.027, 1.158), (-0.022, 0.875), (-0.045, 0.58), (-0.069, 0.432), (-0.111, 0.283), (-0.2, 0.134), (-0.272, 0.043), (-0.356, -0.03), (-0.435, -0.079)], 0.012, 0)
fringe('C3', [(-0.027, 1.158), (-0.022, 0.875), (-0.045, 0.58), (-0.063, 0.432), (-0.099, 0.313), (-0.117, 0.194), (-0.159, 0.074), (-0.201, -0.005), (-0.255, -0.072)], [(0.346, 1.172), (0.328, 0.935), (0.292, 0.758), (0.248, 0.58), (0.200, 0.431), (0.121, 0.283), (0.014, 0.134), (-0.093, 0.014), (-0.177, -0.047), (-0.255, -0.072)], 0.006, 0.01)
fringe('C4', [(0.346, 1.172), (0.328, 0.935), (0.304, 0.758), (0.269, 0.538), (0.246, 0.402), (0.222, 0.283), (0.181, 0.115), (0.086, -0.046)], [(0.538, 1.145), (0.490, 0.877), (0.422, 0.669), (0.395, 0.58), (0.360, 0.431), (0.312, 0.282), (0.24, 0.133), (0.157, 0.014), (0.086, -0.046)], -.02, 0.085)
fringe('C5', [(0.538, 1.145), (0.49, 0.877), (0.478, 0.699), (0.443, 0.52), (0.419, 0.401), (0.395, 0.282), (0.354, 0.15), (0.3, 0.031)], [(0.58, 1.215), (0.578, 1.16), (0.572, 1.05), (0.562, 0.937), (0.538, 0.758), (0.515, 0.591), (0.467, 0.401), (0.431, 0.281), (0.384, 0.192), (0.3, 0.031)], 0.030, 0.045)
fringe('P1', [(0.560, 1.26), (0.580, 1.20), (0.645, 1.105), (0.701, 1.016), (0.738, 0.878), (0.781, 0.699), (0.825, 0.549), (0.874, 0.429), (0.943, 0.277), (1.004, 0.186), (1.054, 0.144)], [(0.774, 1.333), (0.811, 1.118), (0.841, 0.939), (0.873, 0.789), (0.91, 0.639), (0.948, 0.489), (0.998, 0.337), (1.029, 0.216), (1.054, 0.144)], -0.01, 0.03)
def wing(s, L):      # the pane between the fringe and the strand by the temple: its inner edge lies on the sheet of the fringe, its outer edge under the strand
    zt = np.linspace(2.08, L[-1][1], 30); q = spline(L, 200); x = s * np.interp(zt, q[::-1, 1], q[::-1, 0]); a = np.c_[x - s * .03 * sm(.80, 1.0, zt), FRY.ev(x, zt) + .012, zt]; o = spline([(s * abs(p[0]), p[1], p[2]) for p in (RF[s][:9])], 200)
    b = np.c_[np.interp(zt, o[::-1, 2], o[::-1, 0]) + s * .03, np.interp(zt, o[::-1, 2], o[::-1, 1]) + .025, zt]; front(card(f'FringeWing{s}', *((b, a) if s < 0 else (a, b)), .02, .02, outhead, mat='Fringe', lw=.006, n=30))
# the strand that falls past the corner of the eye and bends back under the jaw: front and rear edge, each side for itself
RF = {1: [(1.00, -1.33, 2.02), (1.03, -1.46, 1.65), (1.05, -1.49, 1.3), (1.058, -1.46, 1.0), (1.06, -1.43, .8), (1.062, -1.41, .58), (1.058, -1.37, .28), (1.055, -1.33, .03), (1.045, -1.28, -.45), (1.052, -1.24, -.70), (1.056, -1.19, -.95), (1.073, -1.12, -1.2), (1.105, -.98, -1.47), (1.15, -.77, -1.75), (1.24, -.50, -1.96)],
      -1: [(1.05, -1.30, 2.02), (1.08, -1.44, 1.65), (1.105, -1.47, 1.3), (1.12, -1.45, 1.03), (1.128, -1.43, .8), (1.131, -1.41, .58), (1.132, -1.38, .28), (1.134, -1.34, .03), (1.134, -1.26, -.46), (1.133, -1.23, -.70), (1.126, -1.20, -.98), (1.126, -1.14, -1.24), (1.130, -1.03, -1.50), (1.147, -.82, -1.78), (1.20, -.52, -1.98)]}
RB = {1: [(1.10, -1.25, 2.02), (1.13, -1.39, 1.65), (1.148, -1.42, 1.3), (1.15, -1.39, 1.0), (1.152, -1.36, .8), (1.152, -1.32, .58), (1.150, -1.27, .28), (1.135, -1.24, .03), (1.131, -1.21, -.45), (1.133, -1.17, -.70), (1.148, -1.11, -.95), (1.168, -1.03, -1.2), (1.20, -.89, -1.47), (1.255, -.65, -1.75), (1.32, -.36, -1.96)],
      -1: [(1.15, -1.20, 2.02), (1.20, -1.35, 1.65), (1.24, -1.38, 1.3), (1.27, -1.37, 1.03), (1.29, -1.34, .8), (1.301, -1.30, .58), (1.304, -1.24, .28), (1.301, -1.20, .03), (1.291, -1.16, -.46), (1.28, -1.13, -.70), (1.272, -1.09, -.98), (1.268, -1.03, -1.24), (1.273, -.92, -1.50), (1.285, -.69, -1.78), (1.33, -.36, -1.98)]}
for q_ in (RF, RB):
    for s in q_: q_[s] += [(1.42, .02, -2.22), (1.72, 1.60, -2.80)]; q_[s] = [(x, y, z + (-.09 if q_ is RF else .03) * float(sm(-1.05, -1.7, z))) for x, y, z in q_[s]]      # where it turns back it lies flat and shows its breadth
wing(-1, [(0.62, 2.08), (0.7, 1.5), (0.815, 0.955), (0.872, 0.657), (0.942, 0.489), (1.0, 0.337), (1.091, 0.135), (1.123, 0.049)]); wing(1, [(0.7, 2.08), (0.774, 1.333), (0.841, 0.939), (0.885, 0.771), (0.953, 0.669), (1.027, 0.579), (1.064, 0.537)])
lx, lz = np.meshgrid(np.linspace(-1, 1, 17), np.linspace(0, 1, 9)); lz = 2.08 - lz * (2.08 - np.interp(lx, [-1, -.86, -.72, -.5, .42, .5, .70, .82, 1], [.70, .72, .98, 1.10, 1.20, 1.7, 1.7, 1.20, .90])); front(C.add('FringeLiner', np.c_[lx.ravel(), FRY.ev(lx, lz).ravel() + .045, lz.ravel()], grid(17, 9), 'Fringe', HEAD, None, None, 0))      # closes the inside above the gaps
# hair over the ears: it hugs the cheek, then sweeps back behind the shoulder
SF = [(1.02, -.98, 1.74), (1.17, -1.10, .80), (1.23, -.86, .20), (1.33, -.58, -.45), (1.44, -.30, -1.15), (1.50, .46, -1.95), (1.62, 1.55, -3.0), (1.84, 2.18, -4.3), (2.20, 2.62, -6.0), (2.50, 3.05, -7.9)]
SB = [(1.15, .85, 1.74), (1.34, .95, .80), (1.40, 1.0, .20), (1.46, 1.12, -.45), (1.58, 1.38, -1.15), (1.72, 1.82, -1.95), (1.80, 2.28, -3.0), (2.10, 2.85, -4.3), (2.55, 3.55, -6.0), (2.90, 4.25, -7.9)]
for s in (-1, 1):
    R.chain(f'side_{"L" if s > 0 else "R"}', [V(s * 1.55, -.2, -.6), V(s * 1.62, 1.30, -2.1), V(s * 1.88, 2.2, -3.8), V(s * 2.3, 3.0, -6.0), V(s * 2.65, 3.8, -8.4)], 'head', kind='side')
    w8 = W.chain(f'side_{"L" if s > 0 else "R"}', (.1, .8), W.one('head')); m = V(s, 1, 1); up_ = lambda L: [(L[0][0] * .97, L[0][1], L[0][2] + .42)] + L[1:]; a, b = spline(up_(SF), 60) * m, spline(up_(SB), 60) * m; bow = lambda t: a * (1 - t) + b * t + np.c_[np.full(60, s), np.full(60, -.25), np.zeros(60)] * (.12 * (1 - (2 * t - 1) ** 2))
    # one long ribbon falls past the corner of the eye and bends back under the jaw into the rest, a thin one beside it
    side_ = lambda e: [V(s * x, y, z) for x, y, z in e]; front(card(f'Side2{s}', side_(RF[s]), side_(RB[s]), .06, .02, lambda p, s=s: nrm(V(s * .6, -.8, 0)), w8=w8, mat='Strand', n=60, lw=.011))
    a, b = spline(side_(RF[s]), 200), spline(side_(RB[s]), 200); k = b[:, 2] > -.30; a, b = a[k][::4], b[k][::4]; o_ = nrm(V(s * .6, -.8, 0)); u_ = nrm(b - a); t_ = np.linspace(0, 1, len(a))
    for n_, e_, h_ in (('B', b - u_ * .012, np.interp(t_, [0, .3, .75, 1], [.014, .012, .010, .0])), ('F', a + u_ * .008, np.interp(t_, [0, .2, .75, 1], [.004, .009, .010, .0]))): e_ = e_ + o_ * .026; C.add(f'Side2Ink{n_}{s}', np.stack([e_ - u_ * h_[:, None], e_ + u_ * h_[:, None]], 1).reshape(-1, 3), grid(2, len(e_)), 'HairInk', w8, None, None, 0, fix=False)      # both edges of the strand are drawn
    # one smooth sheet from under the hat to the shoulder: every row is a curve from the edge by the cheek, round the side, to the back
    # five places in every row, measured on the turn: the edge by the cheek (each side its own), the gold thread, the seam in front of the clasp, the widest place, the back
    c0 = {1: [(1.03, -1.30), (1.105, -1.455), (1.12, -1.44), (1.125, -1.395), (1.170, -1.295), (1.177, -1.18), (1.200, -1.02), (1.215, -.92), (1.236, -.80), (1.32, -.45), (1.42, .08)], -1: [(1.05, -1.20), (1.17, -1.335), (1.21, -1.345), (1.255, -1.315), (1.295, -1.24), (1.33, -1.16), (1.39, -1.0), (1.41, -.87), (1.42, -.76), (1.42, -.37), (1.56, .17)]}[s]
    SH = [(2.15, (1.115, -1.17), (1.55, -.62), (1.73, .45), (1.40, 1.35)), (1.6, (1.315, -1.275), (1.675, -.47), (1.92, .62), (1.50, 1.45)), (1.3, (1.385, -1.24), (1.77, -.43), (1.95, .60), (1.55, 1.45)), (.9, (1.435, -1.18), (1.835, -.345), (1.96, .50), (1.58, 1.42)), (.4, (1.47, -1.09), (1.868, -.25), (1.98, .32), (1.60, 1.42)), (.03, (1.50, -1.0), (1.89, -.17), (2.0, .40), (1.62, 1.45)), (-.45, (1.526, -.83), (1.92, -.04), (2.02, .52), (1.64, 1.46)), (-.7, (1.532, -.72), (1.93, .02), (2.02, .60), (1.67, 1.48)), (-.95, (1.54, -.60), (1.94, .12), (2.03, .74), (1.72, 1.54)), (-1.5, (1.59, -.24), (1.96, .42), (2.05, 1.02), (1.80, 1.76)), (-2.0, (1.66, .25), (1.98, .82), (2.11, 1.36), (1.95, 2.02))]
    if s < 0: g1 = {-.45: (1.68, -.61), -.7: (1.73, -.47), -.95: (1.74, -.32), -1.5: (1.76, .13), -2.0: (1.79, .72)}; SH = [(r[0], g1.get(r[0], r[1])) + r[2:] for r in SH]      # on her right the thread lies further back
    dy = lambda z: .42 * sm(-.5, -1.9, z)
    SH = [r[:3] + tuple((x - .05 - .13 * float(sm(-.9, -2., r[0])), y + (.16 * float(sm(-.1, -.6, r[0])) - .40 * float(sm(-.9, -2., r[0])) if s < 0 else 0)) for x, y in r[3:]) for r in SH]      # from behind the hair falls straight, it does not flare over the shoulders
    SH = [(r[0], c) + r[1:] for r, c in zip(SH, c0)] + [(-3.2, (1.62, 1.55), (1.86, 1.52), (2.14, 1.60), (2.34, 2.05), (2.18, 2.55)), (-4.4, (1.86, 2.25), (2.0, 2.26), (2.16, 2.32), (2.32, 2.62), (2.26, 2.92)), (-5.4, (2.12, 2.90), (2.14, 2.91), (2.16, 2.92), (2.20, 2.98), (2.18, 3.02))]
    SH[-3:] = [(r_[0],) + tuple((x + ((0, -.12, -.30, -.46, -.62) if s > 0 else (.10, -.04, -.18, -.26, -.26))[k_], y + ((.45, .46, .46, .44, .44)[k_] if s > 0 else .08)) for k_, (x, y) in enumerate(r_[1:])) for r_ in SH[-3:]]      # and tucks in behind the shoulder
    SH = [r[:2] + ((r[2], (r[3][0], r[3][1] + dy(r[0]))) + r[4:] if s > 0 else (r[2], (r[3][0], max(r[3][1] - .6 * dy(r[0]), r[2][1] + .26)), (r[4][0], r[4][1] - .6 * dy(r[0]))) + r[5:]) for r in SH]      # below the horns the sheets sweep in, as the outline does at 150 and 330 degrees
    nz_, nu_ = 50, 26; zr = np.array([r[0] for r in SH]); zq = np.linspace(2.15, -5.4, nz_); cols = [[mono(zq, zr[::-1], [r[1 + k][j] for r in SH][::-1]) for j in (0, 1)] for k in range(5)]; OUT_ = []; INN = []; UU = []
    for i in range(nz_):
        c4 = spline([(cols[k][0][i], cols[k][1][i], 0) for k in range(5)], 90); c4 = even(c4, nu_); dd_ = np.array([cols[1][0][i] - cols[0][0][i], cols[1][1][i] - cols[0][1][i]]); g_ = min(.6, max(.05, np.linalg.norm(dd_) * 1.02 / np.linalg.norm(np.diff(c4, axis=0), axis=1).sum())); UU.append(np.interp(np.linspace(0, 1, nu_), [0, g_, 1], [.01, np.interp((zq[i] + 5.4) / 7.55, [.22, .36, .52, .70, .85, 1], [.50, .40, .30, .225, .205, .20]), .99]))
        if s < 0 and zq[i] > -.20: UU[-1] = .27 + UU[-1] * .72      # there it shows only below the horn; the painted gold thread is led along the measured one
        tg = nrm(np.gradient(c4, axis=0)); no = np.c_[tg[:, 1], -tg[:, 0], 0 * tg[:, 0]]; e_ = np.minimum(1, np.minimum(np.linspace(0, 1, nu_), np.linspace(1, 0, nu_)) * 9 + .15); OUT_.append(c4 * m + V(0, 0, zq[i])); INN.append((c4 - no * (.07 * e_)[:, None]) * m + V(0, 0, zq[i]))
    A_, B_ = np.vstack(OUT_), np.vstack(INN); nP = len(A_); Fs = grid(nu_, nz_) + [tuple(q + nP for q in f[::-1]) for f in grid(nu_, nz_)]; rim = [j * nu_ for j in range(nz_)] + [(nz_ - 1) * nu_ + i for i in range(1, nu_)] + [j * nu_ + nu_ - 1 for j in range(nz_ - 2, -1, -1)] + list(range(nu_ - 2, 0, -1)); Fs += [(rim[i], rim[(i + 1) % len(rim)], rim[(i + 1) % len(rim)] + nP, rim[i] + nP) for i in range(len(rim))]
    uv = np.c_[np.concatenate(UU), np.repeat(np.linspace(1, 0, nz_), nu_)]; C.add(f'SideShell{s}', np.r_[A_, B_], Fs, 'HairSide', w8, np.r_[uv, np.c_[0 * uv[:, 0] + .05, .30 + .4 * uv[:, 1]]], 'hair', .009)      # the inside is plain: seen past the cheek it is one dark lock
    lock(f'NapeIn{s}', [(s * .84, .95, -.7), (s * .80, 1.05, -1.6), (s * .85, 1.20, -2.8)], .78, .06, lambda p, q, s=s: V(s * .2, -1, 0), [1, 1, .9], HEAD, ('InnerR' if s < 0 else 'InnerL'), n=10, line=None, vs=(1, .6))
    lock(f'SideIn{s}', [(s * 1.24, .20, .4), (s * 1.18, .50, -.9), (s * 1.18, .95, -2.2), (s * 1.62, 1.75, -3.6), (s * 2.1, 2.3, -6), (s * 2.6, 3.2, -9)], .50, .08, lambda p, q, s=s: V(s * .3, -1, 0), [1, 1, 1, 1, .8, .03], w8, ('InnerR' if s < 0 else 'InnerL'), n=26, line=None, vs=(1, .06))
# the long back: black on top, blue below. u: 0 centre .. 1 side
def back(s, u, v, off=0.):
    """A point of the back curtain; v: 0 at the crown, 1 at the lowest tip."""
    th = u * 1.72; ue = u - (.21 * float(sm(.45, 1.08, u)) if s < 0 else 0); te = ue * 1.72      # on her right the curtain stays behind the sheet by the cheek
    K = [(0, onhead(V(s * 1.6 * math.sin(th), 1.7 * math.cos(th), 1.7 - .25 * u), .16)), (.09, V(s * 1.74 * math.sin(th), .0 + 1.86 * math.cos(te), .55)), (.22, V(s * (1.99 * math.sin(th) + .05), .15 + 1.82 * math.cos(te), -1.5)), (.36, V(s * (.10 + 2.36 * u), 2.55 - (1.20 if s > 0 else 1.40) * ue * ue, -3.8)), (.54, V(s * (.48 + 2.28 * u), 4.05 - (1.2 if s > 0 else 1.45) * ue * ue, -6.6)), (.76, V(s * (1.02 + 2.55 * u), 6.1 - 1.8 * u * u, -10.0)), (1, V(s * (1.22 + 3.35 * u), 7.7 - 2.5 * u * u, -14.2))]
    q = V(*[mono(np.array([v]), [k[0] for k in K], [k[1][j] for k in K])[0] for j in range(3)]); a = th * .9 * (1 - .72 * sm(.15, .60, v)); n = nrm(V(s * math.sin(a), math.cos(a), .15)); return q + n * off, n      # the long part fans out flat, so it stays broad from behind
for s, S in ((1, 'L'), (-1, 'R')):
    for c, uc in enumerate((.12, .5, .88)): R.chain(f'back{c}_{S}', [back(s, uc, v)[0] for v in (.18, .32, .46, .60, .74, .88, 1.0)], 'head', kind='back')
    def bw(uc, S=S):
        c = np.clip(np.interp(uc, [.12, .5, .88], [0, 1, 2]), 0, 2); i = min(int(c), 1); f = c - i; a, b = (W.chain(f'back{k}_{S}', (.0, .9), W.one('head')) for k in (i, i + 1)); return lambda P: mixw(a(P), b(P), f)
    GU = np.linspace(-.05, 1.08, 40); GQ = np.array([[back(s, u, v)[0] for u in GU] for v in np.linspace(0, 1, 40)]).reshape(-1, 3); GU = np.tile(GU, 40)
    def sheet(P, S=S, GQ=GQ, GU=GU):      # each point follows the chains by its own place, so neighbouring bands move as one sheet
        P = np.asarray(P, float).reshape(-1, 3); c = np.clip(np.interp([GU[np.argmin(((GQ - p) ** 2).sum(1))] for p in P], [.12, .5, .88], [0, 1, 2]), 0, 2); W_ = {}
        for k in range(3):
            for n, w in W.chain(f'back{k}_{S}', (.0, .9), W.one('head'))(P).items(): W_[n] = W_.get(n, 0) + w * np.maximum(0, 1 - abs(c - k))
        return W_
    # one broad sheet per side, parted in the middle. Its lower edge is drawn as an outline (u, v): short ragged points by the parting, a step down to a long blunt cut, and a few narrow slits
    MK = [(-.03, .55), (.02, .69), (.05, .61), (.11, .79), (.165, .70), (.18, .845), (.29, .905), (.39, .955), (.41, .815), (.43, .925), (.53, .955), (.61, .915), (.63, .80), (.65, .885), (.76, .915), (.86, .82)]
    if s < 0: MK = [(-.03, .57), (.03, .71), (.065, .63), (.14, .80), (.20, .71), (.215, .88), (.33, .935), (.45, .965), (.47, .775), (.49, .905), (.59, .945), (.68, .925), (.70, .81), (.72, .87), (.79, .90), (.86, .81)]
    ku, ke = np.array(MK).T; uu = np.unique(np.r_[ku, np.linspace(-.03, .86, 40)]); ee = np.interp(uu, ku, ke); nv_ = 40; GR = ku[1:-1][(ke[1:-1] < ke[2:]) & (ke[1:-1] < ke[:-2])]
    def shell(d, th):
        P = []
        for v in np.linspace(0, 1, nv_):
            for u_, e in zip(uu, ee):
                w = v * e; g = sum(np.exp(-((u_ - q) / .012) ** 2) for q in GR) * sm(.22, .60, w); ed_ = sm(-.03, .02, u_) * sm(.86, .80, u_); P.append(back(s, u_ + (1 - u_) * .085 * sm(.24, .60, w) + .07 * u_ * sm(.40, .8, w) - .05 * sm(.74, .86, w) * u_ + .07 * sm(.86, 1., w) * u_, w, d + .34 * sm(.80, 1., w) + .10 * ed_ - .07 * g - th * (.35 + .65 * ed_) * (1 - .6 * sm(.9, 1., v)))[0])
        return np.array(P)
    A_, B_ = shell(.05, 0), shell(.05, .13); nU, nP = len(uu), len(A_); F = grid(nU, nv_) + [tuple(q + nP for q in f[::-1]) for f in grid(nU, nv_)]
    rim = [j * nU for j in range(nv_)] + [(nv_ - 1) * nU + i for i in range(1, nU)] + [j * nU + nU - 1 for j in range(nv_ - 2, -1, -1)]; F += [(rim[i], rim[i + 1], rim[i + 1] + nP, rim[i] + nP) for i in range(len(rim) - 1)]
    uv = np.array([(.02 + (u_ + .03) * 1.05, 1 - v * e) for v in np.linspace(0, 1, nv_) for u_, e in zip(uu, ee)]); C.add(f'Back{S}', np.r_[A_, B_], F, 'HairBack', sheet, np.r_[uv, uv], 'hair', .016)
    # a slim lock hangs free beside the sheet and flicks out at its tip; thin loose ones lie over the seams
    for k, (us, e, w, o) in enumerate(((((.90, .97, 1.0, 1.02, 1.08, 1.16, 1.30), .98, .085, .05)), ((.72, .76, .80, .82, .81, .80, .78), .90, .12, .10), ((.30, .32, .33, .335, .34, .33, .30), .97, .10, .20), ((.02, .03, .05, .06, .05, .03, -.02), .83, .14, .14))):
        L = [back(s, u_, v, o) for u_, v in zip(us, np.linspace(.0 if k < 2 else .34, e, 7))]; L = [(q + V(.17 * float(sm(.2, -.6, q[2]) * sm(-3.0, -1.7, q[2])), .36 * float(sm(-.9, -2.6, q[2])) + .20 * float(sm(.2, -.7, q[2]) * sm(-2.2, -1.2, q[2])), .0), n_) for q, n_ in L] if k == 0 and s > 0 else L; lock(f'Free{S}{k}', [q for q, _ in L], w, .07, lambda p, q, L=L: L[min(6, int(round(q * 6)))][1], [.7, 1, 1.05, 1.1, 1, .8, .03], sheet, 'Hair', n=34, lw=.007)
    for i, u0 in enumerate(np.linspace(.21, .90, 9)):          # blue inner layer
        end = np.interp(u0, [0, .3, .6, 1], [.56, .72, .80, .82]) - (.0, .13, .03, .17, .05, .10, .0, .14, .04)[i]; L = [back(s, u0 * (1 - (.30 + .16 * sm(.6, .8, u0)) * (1 - sm(.27, .50, v))), v, -.24) for v in np.linspace(.10, end, 8)]      # at the neck it stays behind the black: from the side no blue shows by the cheek
        lock(f'In{S}{i}', [q for q, _ in L], .60, .06, lambda p, q, L=L: L[min(7, int(round(q * 7)))][1], [.9, 1, 1.05, 1.1, 1.1, 1.05, .8, .04], (lambda P, a=bw(u0), b=W.chain(f'side_{S}', (.1, .8), W.one('head')), k=.92 * sm(.10, .45, u0): mixw(a(P), b(P), k)), 'HairBlue', n=26, lw=.014)
# the back of the head: one sheet combed into two plaits that meet under the brooch, raised where the plait lies
def backflat(a, off=0., zs=None):
    s = 1 if a >= 0 else -1; u = abs(a) / 1.85 / 1.72; T_ = [back(s, u, v, 0) for v in np.linspace(0, .30, 26)]; z = np.array([q[0][2] for q in T_]); o = np.argsort(z); return lambda zq: (V(*[np.interp(zq, z[o], np.array([q[0][j] for q in T_])[o]) for j in range(3)]), nrm(V(*[np.interp(zq, z[o], np.array([q[1][j] for q in T_])[o]) for j in range(3)])))
AX, RW = np.linspace(-2.75, 2.75, 281), np.linspace(0, 1, 60); P = np.zeros((60, 281, 3)); UVP = np.zeros((60, 281, 2))
for i, a_ in enumerate(AX):
    f = backflat(a_); zl = float(np.interp(abs(a_), PLA[:, 0], PLA[:, 1]))
    for j, r in enumerate(RW): z = 1.95 + (zl - 1.95) * r; q, n = f(z); P[j, i] = q + n * (((.17 + .13 * plait_h(a_, z)) * (1 - .12 * sm(-.4, -.9, z)) * (1 - .93 * sm(1.15, 1.75, abs(a_))) + .14 * sm(1.1, 1.7, abs(a_)) * (1 - sm(1.95, 2.35, abs(a_)))) * (1 - sm(.985, 1, r)) - .06 * sm(.985, 1, r)); UVP[j, i] = ((a_ + 3.2) / 6.4, (z + 2.6) / 4.8)
C.add('PlaitSheet', P.reshape(-1, 3), grid(281, 60), 'PlaitT', HEAD, UVP.reshape(-1, 2), 'hair', .006, centre=V(0, .2, 0))
# the brooch and its amber drop
BO = V(0, 0, -.226); n_ = len(BRO)
BY = lambda z: np.interp(z, [-1.36, -1.05, -.80, -.44, -.20, .01, .325, .55, .74], [2.19, 2.235, 2.27, 2.295, 2.30, 2.29, 2.215, 2.14, 2.075])      # how it stands off the hair, from its outline at 90 and 270 degrees
be = np.array(BRO + BRO[:1]); ek = np.minimum(.98, 1 / np.hypot(be[:, 0] / .415, be[:, 1] / .59)); P = []; bu = []; bl = []
def bdrop(x, z): q = np.clip((np.abs(x) - .415 * np.sqrt(np.maximum(0, 1 - (z / .59) ** 2))) / .19, 0, 1.15); return .21 * q ** 1.15 * np.interp(z, [-1.0, -.78, -.50], [.05, .25, 1])      # the carved lobes fold back towards the head
for k, t in enumerate([0, .35, .6, .8, .93, 1, 1.05, 1.2, 1.4, 1.6, 1.8, 1.93, 2, 2, 2]):
    r_ = ek * t if t <= 1 else ek + (1 - ek) * (t - 1); x, z = be[:, 0] * r_, be[:, 1] * r_; f_ = np.clip(t - 1, 0, 1)
    P.append(np.c_[-x, BY(z + BO[2]) - bdrop(x, z) + (.095 * math.sqrt(1 - t * t) if t < 1 else .030 * math.sin(math.pi * f_) ** .6) - (.05 if k == 13 else .09 if k == 14 else 0) * np.where(z < -.76, .35, 1), z + BO[2]] * (V(1, 1, 1) if k < 14 else V(.97, 1, 1))); bu.append(np.c_[.5 + x / 1.2, (1.2 + z) / 2.2]); bl += [.011 if t > 1.9 else 0.] * (n_ + 1)
C.add('Brooch', np.vstack(P), grid(n_ + 1, 15), 'BroochT', HEAD, np.vstack(bu), 'dark', np.array(bl), centre=V(0, .8, BO[2]))
bk = np.array([(x * .90, z * .90) for x, z in BRO + BRO[:1] if True]); bk[:, 1] = np.maximum(bk[:, 1], -.66); C.add('BroochBack', np.vstack([np.c_[-bk[:, 0], BY(bk[:, 1] + BO[2]) - bdrop(bk[:, 0], bk[:, 1]) - .05 - .06 * (bk[:, 1] < -.66), bk[:, 1] + BO[2]], np.c_[-bk[:, 0], np.interp(bk[:, 1], [-.66, -.36], [2.05, 1.75]), bk[:, 1] + BO[2]]]), grid(len(bk), 2), 'BroochIn', HEAD, None, None, 0, centre=V(0, 2, BO[2]))      # hair is pinned up under it: no daylight between
DY = 2.19; C.ball('DropBead', V(0, DY, -1.4375), (.065, .053, .065), 'BeadW', HEAD, line='dark', lw=.012); ca = np.linspace(0, 2 * np.pi, 49); C.add('DropCap', np.vstack([np.c_[r_ * np.cos(ca), DY + .14 * (-1.4375 - z) + .70 * r_ * np.sin(ca), z + zz * (1 - 2 * np.abs(np.cos(2 * ca)))] for z, r_, zz in ((-1.48, .010, 0), (-1.58, .028, 0), (-1.70, .055, 0), (-1.82, .082, .012), (-1.915, .092, .085))]), grid(49, 5), 'CapSilver', HEAD, np.c_[np.tile(.5 - (np.pi / 2 - ca + np.pi) % (2 * np.pi) / 2 / np.pi + .5, 5), np.repeat([1, .75, .5, .25, 0], 49)], 'dark', .010, centre=V(0, DY + .03, -1.7))      # its lower rim is cut in points
t_ = np.sin(np.pi / 2 * np.linspace(0, 1, 17)); r_ = .006 + .170 * np.where(t_ < .68, np.sin(np.pi / 2 * np.minimum(1, t_ / .68)) ** .68, np.sqrt(np.maximum(0, 1 - (np.maximum(0, t_ - .68) / .32) ** 2))); AX = (1, .62); C.tube('Drop', [(0, DY + .14 * (.40 + .74 * t), -1.84 - .74 * t) for t in t_], r_ * AX[0], r_ * AX[1], 'Amber', HEAD, 16, line='dark', lw=.014)


def horn(s):
    """Set out from points measured in six pictures at once (camera and points solved together). Each station: u along the horn, then upper edge, gold crest, face, lower edge (the outer knob at u .30), thickness inwards."""
    ST = [(-.10, (1.78, -.10, 1.00), (2.02, .02, 1.10), (2.02, .12, 1.12), (1.92, .24, 1.10), 1), (.00, (1.95, -.06, .80), (2.17, .03, .92), (2.16, .14, .93), (2.06, .28, .92), 1), (.13, (2.00, -.05, .55), (2.285, .145, .716), (2.25, .28, .74), (2.17, .42, .76), 1), (.24, (2.04, .03, .36), (2.41, .255, .57), (2.44, .42, .55), (2.42, .60, .53), 1),
          (.30, (2.065, .04, .25), (2.555, .21, .415), (2.70, .46, .36), (2.735, .77, .29), 1), (.36, (2.06, -.04, .13), (2.52, .17, .30), (2.69, .43, .19), (2.80, .73, .14), 1), (.44, (2.00, -.20, .00), (2.42, .01, .05), (2.64, .38, -.03), (2.69, .52, -.15), .9), (.53, (1.97, -.28, -.14), (2.334, -.17, -.097), (2.40, -.17, -.32), (2.34, -.12, -.36), .8),
          (.62, (1.83, -.60, -.13), (2.10, -.62, -.25), (2.24, -.70, -.53), (2.20, -.66, -.625), .7), (.72, (1.63, -.82, -.08), (1.82, -.95, -.18), (2.01, -.98, -.42), (1.92, -.91, -.475), .5), (.82, (1.45, -1.11, -.034), (1.53, -1.18, -.105), (1.52, -1.14, -.305), (1.40, -1.06, -.355), .3), (.91, (1.15, -1.45, -.24), (1.20, -1.52, -.275), (1.12, -1.42, -.385), (1.06, -1.32, -.395), .12), (1.0,) + ((.885, -1.76, -.440),) * 4 + (0,)]
    U = np.array([q[0] for q in ST]); R_ = np.array([[*q[1:5], np.array(q[1]) + np.array((-.07, .08, -.06)) * q[5], np.array(q[4]) + np.array((-.32, .06, .09)) * q[5]] for q in ST]); u = np.sort(np.unique(np.r_[U, np.linspace(0, 1, 49)])); n = len(u)
    G = np.stack([[np.interp(u, U, R_[:, k, a]) for a in range(3)] for k in range(6)], 0).transpose(2, 0, 1)
    G[1:-1] = (G[:-2] + 2 * G[1:-1] + G[2:]) / 4; at = lambda c, w: np.exp(-((u - c) / w) ** 2)[:, None]; G[:, 3] += at(.62, .018) * V(.02, .0, -.05) + at(.302, .024) * V(.06, .05, .05) + at(.345, .026) * V(.03, .045, .005) + at(.405, .03) * V(.03, .05, .0)      # the corners stay hard, with chips beside them
    # the inner face, from the upper edge to the crest, swells in lobes with a groove between each two
    a_, b_ = G[:, 0], G[:, 1]; nn = nrm(np.cross(np.gradient((a_ + b_) / 2, axis=0), b_ - a_)); nn = nn * np.sign(np.sum(nn * ((a_ + b_) / 2 - G[:, 3:5].mean(1)), 1, keepdims=True)); GV = [0, .155, .366, .478, .62, 1]; h_ = np.array([max(0, np.sin(np.pi * (q - GV[k]) / (GV[k + 1] - GV[k]))) ** .6 * (0, .075, .045, .022, 0)[k] - .025 * (0 < k < 4) * np.exp(-(min(q - GV[k], GV[k + 1] - q) / .02) ** 2) for q in u for k in [min(4, max(0, int(np.searchsorted(GV, q, 'right')) - 1))]])[:, None]
    mid = [a_ + (b_ - a_) * f + nn * h_ * g for f, g in ((.30, 1.), (.55, .9), (.80, .35))]; G[:, 0] = a_ + nn * h_ * .75
    G = np.stack([G[:, 0], *mid, G[:, 1], G[:, 2], G[:, 3], G[:, 5], G[:, 4], G[:, 0]], 1) * V(s, 1, 1); K_ = 10; C.add(f'Horn{s}', G.reshape(-1, 3), grid(K_, n) + [tuple(range(K_ - 1)), tuple(range((n - 1) * K_, (n - 1) * K_ + K_ - 1))[::-1]], 'HornT', HEAD, np.c_[np.repeat(u, K_), np.tile(np.array([0, .30, .55, .80, 1, 2, 3, 4, 5, 6]) / 6, n)], line='dark', lw=.013)
for s in (-1, 1): horn(s)
def slab(name, L, side, out, w, crown, cell, mat='ClaspT', k=16, lw=.010):
    """A leaf or band of beaten metal along L: w its half width, crown how far its spine stands up, cell its place (0-1, 0-1) in the picture."""
    L = even(spline(L, 60), k); T = nrm(np.gradient(L, axis=0)); N = nrm(np.tile(out, (k, 1)) - T * (T @ out)[:, None]); B = np.cross(T, N); B = B * np.sign(np.sum(B * side, 1, keepdims=True)); w = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(w)), w); U = np.linspace(-1, 1, 7); A_ = []; Z_ = []
    for i in range(k):
        for u in U: q = L[i] + B[i] * w[i] * u; A_.append(q + N[i] * crown * (w[i] / max(w)) * (1 - abs(u) ** 1.5)); Z_.append(q - N[i] * (.012 + .02 * (1 - u * u)))
    uv = np.c_[np.tile((U + 1) / 2, k), np.repeat(np.linspace(0, 1, k), 7)] * .46 + .02 + np.array(cell) * .5; n_ = 7 * k; F = grid(7, k); rim = [i * 7 for i in range(k)] + [(k - 1) * 7 + i for i in range(1, 7)] + [i * 7 + 6 for i in range(k - 2, -1, -1)] + list(range(5, 0, -1))
    F = list(F) + [tuple(q + n_ for q in f[::-1]) for f in F]; Q = np.vstack([A_, Z_]); f0 = F[len(F) // 4]; good = np.cross(Q[f0[1]] - Q[f0[0]], Q[f0[2]] - Q[f0[0]]) @ N[k // 2] > 0; F += [(rim[i], rim[(i + 1) % len(rim)], rim[(i + 1) % len(rim)] + n_, rim[i] + n_) for i in range(len(rim))]
    if (good := bool(good)): F[-len(rim):] = [f[::-1] for f in F[-len(rim):]]
    T_ = tris(F); C.add(name, Q, T_ if good else T_[:, ::-1], mat, HEAD, np.r_[uv, uv], 'dark', lw, fix=False)
def clasp(s):
    """The silver clasp that holds the horn in the hair: an arched band, a rolled scroll at each end, leaves standing up behind it and feathers hanging below."""
    # one relief: the outlines and the picture are those of the turn seen from her left, the depth of twenty-two of its corners was found by matching three views
    from scipy.interpolate import RBFInterpolator; from scipy.spatial import Delaunay
    K_ = np.array([(1068, 105, 1.843), (1107, 88, 1.849), (1097, 468, 1.950), (1040, 440, 1.882), (1195, 342, 1.999), (1247, 475, 2.120), (1373, 352, 2.064), (1145, 580, 2.035), (1033, 590, 1.949), (930, 600, 1.813), (1035, 460, 1.881), (1015, 735, 1.896), (970, 770, 1.830), (1075, 905, 1.948), (1500, 390, 2.094), (1485, 262, 1.998), (1625, 385, 2.033), (1660, 458, 2.025), (1715, 640, 2.038), (1390, 300, 2.024), (1118, 330, 1.924), (1335, 320, 2.021)])
    dep = RBFInterpolator(K_[:, :2] / 400, K_[:, 2], kernel='linear', smoothing=.02); bx = (8.4, 17.4, -9.4, -.6)
    for (n_, L), up in zip(claspskin(True).items(), (-.02, -.015, .022, .024, .030, .032, .040, .040)):
        L = np.array(L); m_ = np.stack([L, np.roll(L, -1, 0)]); e_ = np.vstack([a + (b - a) * np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / .20)), endpoint=False)[:, None] for a, b in zip(*m_)])
        def inside(q): x, y = q.T; c = np.zeros(len(q), int); [np.add.at(c, np.where(((a[1] > y) != (b[1] > y)) & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] + 1e-12) + a[0]))[0], 1) for a, b in zip(*m_)]; return c % 2 == 1
        gx, gy = np.meshgrid(np.arange(9, 17.4, .22), np.arange(-9.3, -.6, .22)); q = np.c_[gx.ravel(), gy.ravel()]; q = q[inside(q)]; q = q[np.min(np.linalg.norm(q[:, None] - e_[None], axis=2), 1) > .12]; al = np.vstack([e_, q]); T_ = Delaunay(al).simplices; T_ = T_[inside(al[T_].mean(1))]
        c_ = al[T_]; ar = (c_[:, 1, 0] - c_[:, 0, 0]) * (c_[:, 2, 1] - c_[:, 0, 1]) - (c_[:, 1, 1] - c_[:, 0, 1]) * (c_[:, 2, 0] - c_[:, 0, 0]); T_ = np.where((ar > 0)[:, None], T_, T_[:, ::-1])[np.abs(ar) > 1e-5]; X_, Y_ = al[:, 0] * 100, -al[:, 1] * 100; ne = len(e_); rim = np.r_[np.ones(ne), np.zeros(len(q))]
        def at(x): return np.c_[s * x, -1.3434873 + .00135 * X_ - .0892561 * x - 4.57e-5 * X_ * x, 1.6434951 - .0013362 * Y_ - .0348423 * x + 4.61e-5 * Y_ * x]
        x = dep(np.c_[X_, Y_] / 400) + up; A1, B_ = at(x - .016 * rim), at(x - .075); n0 = len(al); sg = np.sign(np.sum((e_ - np.roll(e_, 1, 0))[:, 0] * (e_ + np.roll(e_, 1, 0))[:, 1])); rr = [(a, (a + 1) % ne) for a in range(ne)]; Fr = [(a, b, b + n0) for a, b in rr] + [(a, b + n0, a + n0) for a, b in rr]; Fr = np.array(Fr) if sg > 0 else np.array(Fr)[:, ::-1]
        F_ = np.vstack([T_, T_[:, ::-1] + n0, Fr]); F_ = F_ if s > 0 else F_[:, ::-1]; uv = uvbox(bx, al[:, 0], al[:, 1]); C.add(f'Clasp{n_}{s}', np.vstack([A1, B_]), F_, 'ClaspT', HEAD, np.r_[uv, uv], 'dark', .0035, fix=False)
for s in (-1, 1): clasp(s)
# the far corner of the jaw turns away from the light
def jawshade(s, k, mat, d):
    out = []
    for row in FACE_P[(zz < -.80) & (zz > -1.425)]:
        h = row[nu // 2:] if s > 0 else row[:nu // 2 + 1][::-1]; z = row[0, 2]; ye = h[-1, 1] + .006; yy = np.linspace(ye - .001 - (lambda a, b: a * b / (a ** 4 + b ** 4 + 1e-9) ** .25)(k * np.clip((-.86 - z) / .52, 0, 1) ** .8, .74 * (ye - h[:, 1].min())), ye, 6); od = np.argsort(h[:, 1]); out.append(np.c_[np.interp(yy, h[od, 1], h[od, 0]) + s * d, yy, np.full(6, z - .002)])
    C.add(f'JawShade{mat}{s}', np.vstack(out), grid(6, len(out)), mat, HEAD, None, None, centre=V(0, -.3, -1))
# and the head lays its shadow on the top of the neck, in the same tone as the underside of the jaw
for q in range(5):
    gn = np.linspace(-1.9, 1.9, 33); zn = np.linspace(0, 1, 6); G_, Z_ = np.meshgrid(gn, zn); zb = -1.50 + .014 * q + .17 * (1 - np.cos(G_)); zb = zb + (-1.06 - zb) * sm(.55 + .03 * q, 1.25, np.abs(G_)); z_ = zb + (-1.05 - zb) * Z_; rn = np.interp(z_, [-1.7, -1.2], [.49, .46]) + .004 + .0025 * q; yn = np.interp(z_, [-1.7, -1.2], [.22, .16])
    C.add(f'NeckShade{q}', np.c_[(rn * np.sin(G_)).ravel(), (yn - rn * np.cos(G_)).ravel(), z_.ravel()], grid(33, 6), f'NeckS{q}', neckw, None, None, centre=V(0, .2, -1.3))
for s in (-1, 1): [jawshade(s, .90 - .055 * q, f'Jaw{q}', .003 + .0015 * q) for q in range(7)]

# ================================================================ hat
HF = [('HatA', V(-2.24, -.95, 1.76), nrm(V(-.47, -.64, .60)), 1.34), ('HatB', V(-.75, -1.80, 2.09), nrm(V(-.27, -.82, .51)), .87), ('HatC', V(-2.38, -.08, 1.38), nrm(V(-.83, .24, .50)), .78), ('HatD', V(-1.71, 2.07, 1.11), nrm(V(-.54, .72, .43)), .90), ('HatF', V(-.83, -.90, 3.10), nrm(V(-.35, -.50, .80)), .66)]      # place, direction and size of the five flowers: each ring of pearls was found in space from the turn
def seat(P):      # the felt gives way under a flower
    P = np.array(P, float)
    for _, o, n, r in HF: d = P - o; h = d @ n; q = np.linalg.norm(d - np.outer(h, n), axis=1) / r; near = (q < 1.2) & (np.abs(h) < 1.2); lim = -.05 + .24 * r * np.clip((q - .25) / .8, 0, 1) ** 1.4; P -= np.outer(np.where(near, np.maximum(0, h - lim) * np.clip((1.2 - q) / .5, 0, 1) * np.clip((1.2 - h) / .6, 0, 1), 0), n)
    return P
ta = np.linspace(0, 360, 145); sb = np.array([0, .05, .12, .2, .3, .4, .5, .6, .7, .79, .87, .93, .97, 1.]); su = np.r_[-.35, -.15, sb]; lift = lambda P, h: P + nrm(V(-.15, .10, 1)) * h
P = np.vstack([lift(HT.brim(ta, q), .03 if q < 1 else .005) for q in sb]); r_ = np.radians(np.tile(ta, len(sb)))
C.add('BrimTop', P, grid(145, len(sb), flip=True), 'Brim', HEAD, uvbox(nb, P[:, 0], -P[:, 1]), 'dark', .011, nor=np.tile(nrm(V(-.145, .1, 1)), (len(P), 1)) * .75 + np.c_[np.sin(r_), -np.cos(r_), 0 * r_] * .15, fix=False)
P = np.vstack([lift(HT.brim(ta, q), -.03 if q < 1 else -.012) for q in su]); C.add('BrimUnder', P, grid(145, len(su)), 'Under', HEAD, uvbox(ub, P[:, 0], -P[:, 1]), None, 0, nor=np.tile(V(0, 0, -1.), (len(P), 1)), fix=False)
C.tube('BrimEdge', HT.rim(-ta) + V(0, 0, .010), .022, .026, 'BrimLip', HEAD, 6, caps=False)
r_ = np.radians(ta); o_ = np.c_[np.sin(r_), -np.cos(r_), 0 * r_]
up_ = np.cross(HT.brim(ta, 1.) - HT.brim(ta, .86), HT.brim(ta + 1, 1.) - HT.brim(ta - 1, 1.)); up_ = up_ / np.linalg.norm(up_, axis=1, keepdims=True) * np.sign(up_[:, 2:])
for n_, k_, z0, z1, sg in (('BrimInkA', .012, .031, .046, 1), ('BrimInkB', .014, -.027, -.011, -1)):      # its ink is two low walls: one above the lip where the brim is seen from below, one under it where it is seen from above (the shader reads that from their normals)
    C.add(n_, np.vstack([HT.rim(ta) + o_ * k_ + V(0, 0, z) for z in (z0, z1)]), grid(145, 2), 'BrimLine', HEAD, np.c_[np.zeros(290), np.repeat([.02, .98] if sg > 0 else [.98, .02], 145)], None, 0, nor=np.vstack([up_, up_]) * sg, fix=False)
P = np.vstack([HT.ring(HT.BAND, ta) + V(0, 0, .02), .5 * (HT.ring(HT.BAND, ta) + HT.ring(HT.TOP, ta)) * V(1, 1, 1), HT.ring(HT.TOP, ta), .985 * (HT.ring(HT.TOP, ta) - V(*HT.TOP[:3])) + V(*HT.TOP[:3])]); Q_ = seat(P); Q_[:145, 2] = np.maximum(Q_[:145, 2], P[:145, 2] + .05 * (Q_[:145, 2] < P[:145, 2] - .01)); C.add('CrownBand', Q_, grid(145, 4), 'HatBand', HEAD, np.c_[np.tile(ta / 360, 4), np.repeat([0, .5, 1, 1.], 145)], 'dark', .018)
kd = np.linspace(0, 1, 28); P = np.vstack([HT.dome(ta, q) for q in kd]); cb = A.CBOX; P = np.where(np.repeat(kd, 145)[:, None] == 0, V(*HT.TOP[:3]) + (P - V(*HT.TOP[:3])) * .99, P); C.add('Crown', seat(P), grid(145, 28), 'Crown', HEAD, uvbox(cb, P[:, 0], -P[:, 1]), 'dark', np.where(np.min([np.linalg.norm(P - o, axis=1) / r for _, o, n, r in HF], axis=0) < .6, 0, .016))
def flat(q, c, d, e, n): p = np.asarray(q['P'], float) - c; q['P'] = c + np.outer(p @ d, d) * .70 + np.outer(p @ e, e) * 1.02 + np.outer(p @ n, n) * .70      # the pearls of the big flower are pressed flat
def flower(name, o, n, r, blue, w8=HEAD, petals=5, open_=.30, spin=0., line='dark', floor=None):
    """An open flower: five toothed petals round a flat grey eye with a ring of small pearls. n: where it looks."""
    n = nrm(n); a = nrm(np.cross(n, V(.2, .1, 1.))); b = np.cross(n, a); o = V(*o); nu_, nv_ = 17, 8
    G_ = [spin + 2 * np.pi * i / petals + .05 * math.sin(i * 2.3) for i in range(petals)]
    if name == 'HatA': G_ = list(np.radians([298, 366, 98, 167, 232]))
    tip = 0 if name == 'HatA' else int(np.argmax([(a * math.cos(g) + b * math.sin(g)) @ V(.6, 0, -.8) for g in G_])) if name == 'HipA' else -1      # one petal shows its bright blue side
    for i in range(petals):
        g = G_[i]; d = a * math.cos(g) + b * math.sin(g); e = -a * math.sin(g) + b * math.cos(g); n_ = n; P = []
        if i == tip and name == 'HatA': f_ = 1.02 * math.atan2(n[0] * np.sign(e[0]), abs(e[0])); e, n_ = e * math.cos(f_) + n * math.sin(f_), n * math.cos(f_) - e * math.sin(f_)      # the blue petal stands across: from her right it is seen on its edge
        uv = []; ph = i * 1.7
        for v in np.linspace(0, 1, nv_):
            wr = math.sqrt(max(.38 if i == tip else .12, 1 - .90 * max(0, (v - .55) / .45) ** 2.4))      # how far the rim has drawn in; the curl of the edges goes with it, or the tip would look bitten off
            for u in np.linspace(-1, 1, nu_): wd = r * (.20 + (.310 if name == 'HatA' and i == 2 else .250 if name == 'HatA' and i != tip else .238 if name == 'HatA' else .285) * sm(0, .66, v) + .012 * math.sin(ph)) * wr * (1 + .25 * sm(0, .5, u * np.sign(e[2])) * (name == 'HatA' and i == 2)); rad = r * (.20 + .80 * v * (1 - (.20 if i == tip else .07) * u * u * v - v ** 5 * (.2 if i == tip else .3 if name == 'HatA' else 1) * (.075 * abs(math.sin(u * 3.1 + ph)) ** 1.5 + .022 * math.sin(u * 8 + ph * 2)))); lf = r * (open_ * v ** 1.5 * (1 + .25 * math.sin(ph * 2.1)) + .15 * (u * wr) ** 2 * v + .012 * math.sin(u * 4 + ph) * v + .03 * (i % 2) + (.13 * v if i == tip and name == 'HatA' else 0)); lift = u * np.sign(e[2]) > 0 and name == 'HatA' and i == 2; e2 = nrm(e + .27 * nrm(V(0, 0, 1) - d * d[2]) * np.sign(e[2])) if lift else e; P.append(o + d * rad + e2 * u * wd + (V(0, .22, 0) * (.3 + abs(u)) * v if lift else 0) + (n * r * open_ * v ** 1.5 + n_ * (lf - r * open_ * v ** 1.5)) ); uv.append((.5 - .5 * u if blue else .5 + .5 * u, v))
        P = np.array(P)
        if name == 'HatA' and i == 2:      # the low petal: root and rim were found in space from four pictures of the turn
            s_ = .5 - .5 * np.linspace(-1, 1, nu_); at = lambda K, L: np.stack([np.interp(s_, K, np.array(L)[:, k]) for k in range(3)], 1)
            rt = at([0, .5, 1], [(-1.95, -1.12, 1.60), (-2.17, -.91, 1.55), (-2.39, -.75, 1.535)]); rm = at([0, .06, .13, .26, .42, .58, .72, .82, .87, .95, 1], [(-2.22, -1.86, 1.37), (-2.33, -1.98, 1.31), (-2.50, -2.06, 1.245), (-2.74, -2.04, 1.175), (-2.90, -1.96, 1.115), (-3.03, -1.87, 1.09), (-3.12, -1.66, 1.13), (-3.17, -1.48, 1.18), (-3.14, -1.42, 1.23), (-3.23, -1.18, 1.375), (-3.02, -1.10, 1.42)])
            P = np.vstack([rt + (rm - rt) * v ** .9 + V(-.03, -.03, .19) * math.sin(math.pi * v ** 1.15) * (1 - .7 * (2 * s_[:, None] - 1) ** 2) for v in np.linspace(0, 1, nv_)])
        if floor:
            P[:, 2] = np.maximum(P[:, 2], floor(P)); D = (clear(P) - P).reshape(nv_, nu_, 3)
            for _ in range(24 if name.startswith('Hat') else 0): Q = np.pad(D, ((1, 1), (1, 1), (0, 0)), mode='edge'); D = (Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:]) / 4      # it bends away as a whole, no bite in its rim
            P = P + D.reshape(-1, 3)
        C.add(f'{name}P{i}', P, grid(nu_, nv_), 'PetalTip' if i == tip else 'PetalNavy' if name in ('HipR', 'HipS') else 'PetalVein' if name == 'HatA' and i == 1 else 'PetalLow' if name == 'HatA' and i == 2 else 'PetalPlain' if name == 'HatA' and i == 3 else 'PetalBlue' if blue else 'PetalBlack', w8, uv, line, .014, fix=False)
    k_ = np.linspace(0, 2 * np.pi, 13 if name == 'HatA' else 17); D_ = np.cos(k_)[:, None] * a + np.sin(k_)[:, None] * b; C.add(name + 'Heart', np.vstack([o + n * r * (.10 if name != 'HatA' else .155) + D_ * r * (.225 if name != 'HatA' else .245), np.tile(o + n * r * (.115 if name != 'HatA' else .170), (len(k_), 1))]), grid(len(k_), 2), 'Eye', w8, None, 'soft' if name != 'HatA' else 'dark', .010, centre=o - n * r)
    if name.startswith('Hat') and name != 'HatA': C.add(name + 'Cup', np.vstack([o + n * r * .08 + D_ * r * .24, np.tile(o + n * r * .02, (17, 1))]), grid(17, 2), 'PetalNavy', w8, np.r_[np.tile([.5, .1], (17, 1)), np.tile([.5, .4], (17, 1))], None, 0, fix=False)      # from behind the heart is closed
    for i in range(0 if name in ('HatC', 'HatF') else 16): q = 2 * np.pi * i / 16; C.ball(f'{name}S{i}', o + (a * math.cos(q) + b * math.sin(q)) * r * (.270 if blue else .250) + n * r * .112, r * (.047 if blue else .038), 'Bead', w8, 8, 6, line='dark', lw=.006); name == 'HatA' and flat(C.parts[-1], o + (a * math.cos(q) + b * math.sin(q)) * r * .270 + n * r * .112, a * math.cos(q) + b * math.sin(q), b * math.cos(q) - a * math.sin(q), n)
def over(P):      # the brim under a point
    d = np.degrees(np.arctan2(P[:, 0] - HT.BAND[0], -(P[:, 1] - HT.BAND[1]))); lo, hi = HT.ring(HT.BAND, d), HT.rim(d); c = V(*HT.BAND[:3]); r = np.hypot(*(P[:, :2] - c[:2]).T); a, b = np.hypot(*(lo - c)[:, :2].T), np.hypot(*(hi - c)[:, :2].T); return np.where(r < a, -9, HT.brim(d, np.clip((r - a) / (b - a), 0, 1))[:, 2] + .06)
_h = np.vstack([HT.ring(HT.BAND, ta), .5 * (HT.ring(HT.BAND, ta) + HT.ring(HT.TOP, ta))] + [HT.dome(ta, q) for q in np.linspace(0, 1, 24)]); _g = _h.reshape(26, 145, 3); _n = nrm(np.cross(np.gradient(_g, axis=1), np.gradient(_g, axis=0))).reshape(-1, 3); _n *= np.sign(np.sum(_n * (_h - V(-.2, .4, 1.1)), 1))[:, None]
_h = seat(_h); from scipy.spatial import cKDTree; _t = cKDTree(_h)
def clear(P):      # and nothing of a petal sinks into the crown
    for _ in range(3): i = _t.query(P)[1]; g = np.sum((P - _h[i]) * _n[i], 1); P = P + _n[i] * np.maximum(0, .05 - g)[:, None]
    return P
for (k_, o_, n_, r_), sp_, op_ in zip(HF, (0, -1.57, -1.0, -1.57, -1.57), (.30, .30, .30, .30, .55)): flower(k_, o_, n_, r_, k_ == 'HatA', open_=op_, spin=sp_, floor=over)
for n_, m_, L_ in (('HatTipA', 'TipBlue', [(-.431, 3.004), (-.521, 2.948), (-.508, 2.80), (-.500, 2.60), (-.470, 2.68), (-.445, 2.80)]), ('HatTipB', 'TipSky', [(-.431, 3.004), (-.452, 3.052), (-.521, 2.948), (-.470, 2.930)]), ('HatTipC', 'TipGold', [(-.521, 2.948), (-.530, 2.94), (-.518, 2.80), (-.505, 2.60), (-.508, 2.80)])): T_ = np.vstack([q['P'] for q in C.parts if q['name'] == 'HatAP0']); at_ = lambda y, z: np.sort(T_[np.argsort(np.hypot(T_[:, 1] - y, (T_[:, 2] - z) * .6))[:5], 0])[0]; P_ = np.array([(at_(y, z) - .015, y, z) for y, z in L_]); C.add(n_, P_, [(0, i, i + 1) for i in range(1, len(L_) - 1)], m_, HEAD, None, None, 0, centre=V(5, -.5, 2.8))      # from her right the inside of the blue petal shows along its edge
