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
    lash = ledge(cv(UP + [(.43, .045), (.52, .0)], lx) + .012, .022); C.add(f'Lash{s}', lash, grid(26, 4), 'Lash', HEAD, morph=dict(blink=ledge(cv(SHUT, lx), .032), joy=ledge(cv(HAPPY, lx), .034)))
q = np.linspace(-1, 1, 21)
def mouth(o, off): return np.vstack([np.c_[q * .15, skin(q * .15, -.894 - o * k * np.sqrt(np.maximum(0, 1 - q * q))) - off, -.894 - o * k * np.sqrt(np.maximum(0, 1 - q * q))] for k in np.linspace(0, 1, 6)])
C.add('MouthHole', mouth(.0, -.02), grid(21, 6), 'MouthIn', HEAD, morph=dict(mouth_open=mouth(.15, .012)))
# jaw underside, ears, neck
kk = [j for j in range(nv) if zz[j] < -.05][::-1]; F_ = FACE_P.reshape(-1, 3); E0 = F_[[j * nu for j in kk] + list(range(1, nu - 1)) + [j * nu + nu - 1 for j in kk[::-1]]]; J = []
for t in np.linspace(0, 1, 8): a = E0 * (1 - t) + np.c_[E0[:, 0] * .4, np.full(len(E0), .0), np.full(len(E0), -1.15)] * t; a[:, 2] += .10 * np.sin(t * np.pi); J.append(a)
C.add('Jaw', np.vstack(J), grid(len(E0), 8), 'JawUnder', HEAD, None, None, 0, centre=V(0, .2, 0))
e_ = E0[E0[:, 2] < -.80]; C.tube('JawSeam', np.array(even(spline(e_[::3], 160), 90)), .015, .015, 'JawUnder', HEAD, 5); e_ = E0[E0[:, 2] < .30]; C.tube('JawLine', np.array(even(spline(e_[::3], 160), 90)), [.004, .012, .008, .0001, .0001, .0001, .0001, .0001, .008, .012, .004], [.004, .012, .008, .0001, .0001, .0001, .0001, .0001, .008, .012, .004], 'JawInk', HEAD, 5)      # the ink of the cheek and jaw, one stroke from temple to temple round the chin
for s in (-1, 1): C.ball(f'Ear{s}', V(s * 1.36, .12, -.02), (.10, .20, .33), 'Skin', HEAD, line='skin', lw=.012); C.ball(f'Stud{s}', V(s * 1.29, .12, -.80), .112, 'Pearl', HEAD, line='dark', lw=.012); C.ball(f'StudHook{s}', V(s * 1.23, .04, -.62), (.016, .016, .085), 'GoldDark', HEAD, 6, 5, line='dark', lw=.008)      # a pearl hangs under the lobe
neckw = W.ladder(V(0, 0, 1), ['chest', ((-2.6, -2.1), 'neck'), ((-1.75, -1.15), 'head')])
a = np.linspace(0, 2 * np.pi, 161); flame = lambda t: float(np.interp(abs(t - 1.5 * np.pi), [0, .05, .14, .32, .55, .72, .86, .93, 1.02, 1.20, 1.34, 1.42, 1.7, 2.4, 9], [.74, .64, .55, .48, .43, .34, .15, .24, .33, .25, .12, .19, .13, .03, 0])); P = []; L_ = [(-3.0, 1.15), (-2.65, .84), (-2.35, .68), (-2.05, .60), (-1.70, .57), (-1.36, .575), (-1.17, .60)]
for i, (z, r) in enumerate(L_): P += [(r * math.cos(t), .30 - .12 * (z + 2.6) / 2 + r * .95 * math.sin(t), z - max(0, i - 3) / 3 * flame(t)) for t in a]
C.add('NeckCloth', P, grid(161, len(L_)), 'Collar', neckw, np.c_[np.tile(a / np.pi / 2, len(L_)), np.repeat([.0, .2, .38, .56, .74, .9, 1.], 161)], 'dark', .02)
C.tube('NeckSkin', [(0, .24, -2.2), (0, .22, -1.7), (0, .16, -1.2), (0, .2, -.5)], [.50, .49, .46, .5], [.50, .48, .46, .5], 'SkinDim', neckw, 24)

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
        front = math.cos(t); lo = np.interp(front, [-1, -.55, -.1, .45, 1], [-.5, -.4, .1, .85, 1.2]); z = lo + (2.66 - lo) * b; r = math.sqrt(max(0, 1 - min(1, max(0, (z - HC[2]) / (HR[2] + .02))) ** 2)); k = 1 - .10 * sm(.2, -1.8, z); k *= 1 - .07 * abs(math.sin(t)) ** 2 * sm(2.1, 1.5, z); P.append((HC[0] + (HR[0] + .03) * r * k * math.sin(t), HC[1] - (HR[1] + .03) * r * k * front, z)); uv.append((t / np.pi / 2 * 3, .55 + .45 * b))
C.add('Cap', P, grid(49, 16), 'Hair', HEAD, uv, 'hair', .014)
def ff(L, hug=.10):       # one smooth curve: on the head above, falling back towards the brow below. Only the depth is computed, so strands stay as drawn
    r = HR + hug; return [V(x, HC[1] - r[1] * math.sqrt(max(.02, 1 - (x / r[0]) ** 2 - (max(0, z - HC[2]) / r[2]) ** 2)) * (1 - .15 * sm(1.25, .15, z)), z) for x, z in L]
def card(name, L, R, bulge, th, out, mat='HairF', w8=HEAD, uv=0, vs=(1, 0), nu=7, n=26, lw=.014, line='hair'):
    """A lock drawn by its two edges: a gently rounded sheet between them, closed behind. out(p) points away from the head."""
    A, B = spline(L, n), spline(R, n); u = np.linspace(0, 1, nu); O = np.array([out((a + b) / 2) for a, b in zip(A, B)]); wd = np.linalg.norm(B - A, axis=1); k = np.minimum(1, wd / .3)
    F_ = [A * (1 - t) + B * t + O * ((bulge * wd * (1 - (2 * t - 1) ** 2)) + th * .5 * k)[:, None] for t in u]; G_ = [A * (1 - t) + B * t + O * (bulge * wd * (1 - (2 * t - 1) ** 2) * .7 - th * .5 * k)[:, None] for t in u[::-1]]
    P = np.stack(F_ + G_ + [F_[0]], 1).reshape(-1, 3); m = 2 * nu + 1; CNT[0] += 1; c = uv; q = np.r_[u, u[::-1], 0]; v = np.linspace(vs[0], vs[1], n)
    return C.add(name, P, grid(m, n) + [tuple(range(m - 1)), tuple(range((n - 1) * m, (n - 1) * m + m - 1))[::-1]], mat, w8, np.c_[np.tile((c + .06 + q * .88) * .25, n), np.repeat(v, m)], line, lw)
# the fringe: seven locks. Both edges of each are read off the front picture (x, z), and the sheet they hang on (depth by distance from the middle and height) is solved so that their points also fall right in the five side pictures
from scipy.interpolate import RectBivariateSpline as RBS
FRY = RBS([0, .35, .7, 1.05], [-.25, .3, .9, 1.5, 2.1], [[-1.525, -1.819, -1.94, -1.881, -1.6], [-1.512, -1.684, -1.851, -1.842, -1.52], [-1.313, -1.514, -1.709, -1.652, -1.36], [-1.117, -1.422, -1.494, -1.336, -1.13]], kx=2, ky=2)
def front(p): p['uv'] = np.c_[(p['P'][:, 0] + 1.2) / 2.4, np.clip((p['P'][:, 2] + .25) / 2.4, .01, 1)]      # painted straight on from the front
def fringe(n, L, R, k):
    top = 2.08; L, R = ([(e[0][0] * .93, top)] + e for e in (L, R)); z0 = min(L[-1][1], R[-1][1]); T = np.linspace(0, 1, 30); E = []
    for e in (L, R): q = spline(e, 200); zt = top + (e[-1][1] - top) * T; x = np.interp(zt, q[::-1, 1], q[::-1, 0]); o = np.maximum(0, np.abs(x) - 1.05); E.append(np.c_[x, FRY.ev(np.minimum(np.abs(x), 1.05), zt) + .45 * o + 1.2 * o * o - k * np.interp(zt, [1.1, 1.7], [1, .2]), zt])
    front(card('Fringe' + n, E[0], E[1], .05, .022, outhead, mat='Fringe', lw=.013, n=30))
fringe('N1', [(-0.723, 1.111), (-0.749, 0.931), (-0.772, 0.772), (-0.813, 0.534), (-0.853, 0.312), (-.925, .06)], [(-0.557, 1.085), (-0.590, 0.822), (-0.644, 0.615), (-0.712, 0.441), (-0.766, 0.264), (-.925, .06)], 0.02)
fringe('C1', [(-0.557, 1.085), (-0.547, 0.861), (-0.532, 0.631), (-0.513, 0.363), (-0.483, 0.176), (-0.433, -0.058)], [(-0.374, 1.065), (-0.399, 0.846), (-0.406, 0.632), (-0.422, 0.352), (-0.425, 0.140), (-0.433, -0.058)], 0.0)
fringe('C2', [(-0.374, 1.065), (-0.399, 0.846), (-0.412, 0.562), (-0.412, 0.351), (-0.386, 0.164), (-0.370, -0.080)], [(0.020, 1.077), (-0.009, 0.742), (-0.054, 0.456), (-0.113, 0.194), (-0.216, 0.048), (-0.370, -0.080)], 0.012)
fringe('C3', [(0.020, 1.077), (-0.009, 0.742), (-0.054, 0.456), (-0.088, 0.220), (-0.146, 0.071), (-0.214, -0.078)], [(0.361, 1.198), (0.333, 0.848), (0.275, 0.552), (0.235, 0.419), (0.122, 0.224), (-0.015, 0.065), (-0.214, -0.078)], 0.006)
fringe('C4', [(0.361, 1.198), (0.333, 0.848), (0.283, 0.553), (0.252, 0.364), (0.190, 0.131), (0.101, -0.069)], [(0.542, 1.099), (0.492, 0.793), (0.444, 0.572), (0.380, 0.379), (0.281, 0.154), (0.101, -0.069)], 0.0)
fringe('C5', [(0.542, 1.099), (0.492, 0.793), (0.449, 0.530), (0.431, 0.400), (0.383, 0.208), (0.293, -0.002)], [(0.595, 1.108), (0.561, 0.787), (0.523, 0.554), (0.467, 0.348), (0.404, 0.168), (0.293, -0.002)], 0.008)
fringe('P1', [(0.595, 1.108), (0.656, 0.829), (0.738, 0.608), (0.841, 0.389), (0.914, 0.236), (0.986, 0.139)], [(0.761, 1.141), (0.810, 0.884), (0.879, 0.625), (0.924, 0.454), (0.962, 0.282), (0.986, 0.139)], 0.02)
def wing(s, L):      # the pane between the fringe and the side hair: its inner edge lies on the sheet of the fringe, its outer edge under the side hair
    zt = np.linspace(2.08, L[-1][1], 30); q = spline(L, 200); x = np.interp(zt, q[::-1, 1], q[::-1, 0]); a = np.c_[s * x, FRY.ev(np.minimum(x, 1.05), zt) + .012, zt]; o = spline([(.99, -1.02, 2.08), (1.03, -1.34, 1.5), (1.04, -1.35, 1.0), (1.03, -1.28, .6), (1.02, -1.22, .27)], 200)
    b = np.c_[s * np.interp(zt, o[::-1, 2], o[::-1, 0]), np.interp(zt, o[::-1, 2], o[::-1, 1]), zt]; front(card(f'FringeWing{s}', *((b, a) if s < 0 else (a, b)), .02, .04, outhead, mat='Fringe', lw=.013, n=30))
wing(-1, [(.56, 2.08), (.66, 1.25), (.765, .80), (.831, .579), (.92, .40), (1.01, .28)]); wing(1, [(.66, 2.08), (.76, 1.35), (.84, 1.0), (.901, .714), (.97, .58), (1.02, .50)])
lx, lz = np.meshgrid(np.linspace(-1, 1, 17), np.linspace(0, 1, 9)); lz = 2.08 - lz * (2.08 - np.interp(lx, [-1, -.86, -.72, -.5, .5, .66, .82, 1], [.60, .60, .80, .90, .99, .92, .72, .66])); front(C.add('FringeLiner', np.c_[lx.ravel(), FRY.ev(np.abs(lx), lz).ravel() + np.interp(np.abs(lx), [.6, .8], [.09, .035]).ravel(), lz.ravel()], grid(17, 9), 'Fringe', HEAD, None, None, 0))      # closes the inside above the gaps
# hair over the ears: it hugs the cheek, then sweeps back behind the shoulder
SF = [(1.02, -.98, 1.74), (1.17, -1.10, .80), (1.23, -.86, .20), (1.33, -.58, -.45), (1.45, -.10, -1.15), (1.52, .70, -1.95), (1.62, 1.62, -3.0), (1.84, 2.18, -4.3), (2.20, 2.62, -6.0), (2.50, 3.05, -7.9)]
SB = [(1.15, .85, 1.74), (1.34, .95, .80), (1.40, 1.0, .20), (1.46, 1.12, -.45), (1.58, 1.38, -1.15), (1.72, 1.82, -1.95), (1.80, 2.28, -3.0), (2.10, 2.85, -4.3), (2.55, 3.55, -6.0), (2.90, 4.25, -7.9)]
for s in (-1, 1):
    R.chain(f'side_{"L" if s > 0 else "R"}', [V(s * 1.55, -.2, -.6), V(s * 1.62, 1.30, -2.1), V(s * 1.88, 2.2, -3.8), V(s * 2.3, 3.0, -6.0), V(s * 2.65, 3.8, -8.4)], 'head', kind='side')
    w8 = W.chain(f'side_{"L" if s > 0 else "R"}', (.1, .8), W.one('head')); m = V(s, 1, 1); up_ = lambda L: [(L[0][0] * .97, L[0][1], L[0][2] + .42)] + L[1:]; a, b = spline(up_(SF), 60) * m, spline(up_(SB), 60) * m; bow = lambda t: a * (1 - t) + b * t + np.c_[np.full(60, s), np.full(60, -.25), np.zeros(60)] * (.12 * (1 - (2 * t - 1) ** 2))
    for i, (t0, t1, e) in enumerate(((.60, 1.04, 58), (.27, .70, 60), (0, .36, 44))):
        l, r = bow(t0)[:e], bow(t1)[:e]; k = sm(.62, 1., np.linspace(0, 1, e))[:, None]; mid = (l + r) / 2; l, r = l * (1 - k) + mid * k, r * (1 - k) + mid * k; off = V(s, -.3, 0) * (.035 * i * sm(.1, -.7, l[:, 2]) - .10 * sm(-.5, .1, l[:, 2]) * (i > 0))[:, None]
        card(f'Side{s}{i}', (l + off)[::4], (r + off)[::4], .09, .09, lambda p, s=s: nrm(V(s, -.35, 0)), w8=w8, uv=(1, 3, 1)[i], vs=(1, .74), n=36, lw=.016)
    # one long ribbon falls past the corner of the eye and bends back under the jaw into the rest, a thin one beside it
    # its two edges are measured on each side for itself, on the finished head; below the horn both are alike
    RF = {1: [(.92, -1.18, 2.00), (.94, -1.43, 1.65), (.97, -1.53, 1.3), (.98, -1.51, 1.1), (.99, -1.48, .9), (.99, -1.46, .7), (.99, -1.44, .5), (.98, -1.41, .3), (.975, -1.38, .1)], -1: [(.92, -1.18, 2.00), (.94, -1.43, 1.65), (.96, -1.53, 1.3), (.99, -1.52, 1.1), (1.01, -1.49, .9), (1.02, -1.46, .7), (1.035, -1.44, .5), (1.04, -1.40, .3), (1.03, -1.36, .1)]}[s] + [(.995, -1.29, -.25), (.985, -1.23, -.5), (.98, -1.16, -.75), (.99, -1.07, -1.0), (1.015, -.94, -1.25), (1.06, -.74, -1.5), (1.17, -.40, -1.75), (1.36, .20, -2.05), (1.70, 1.60, -2.65)]
    RB = {1: [(1.08, -1.05, 2.00), (1.09, -1.35, 1.65), (1.10, -1.45, 1.3), (1.10, -1.43, 1.1), (1.10, -1.40, .9), (1.10, -1.36, .7), (1.10, -1.32, .5), (1.10, -1.28, .3), (1.09, -1.24, .1)], -1: [(1.11, -1.05, 2.00), (1.13, -1.32, 1.65), (1.14, -1.41, 1.3), (1.16, -1.38, 1.1), (1.18, -1.36, .9), (1.20, -1.33, .7), (1.21, -1.31, .5), (1.21, -1.27, .3), (1.20, -1.23, .1)]}[s] + [(1.101, -1.175, -.25), (1.123, -1.128, -.5), (1.143, -1.07, -.75), (1.169, -.987, -1.0), (1.197, -.85, -1.25), (1.226, -.65, -1.5), (1.304, -.317, -1.75), (1.45, .264, -2.05), (1.713, 1.613, -2.65)]
    side_ = lambda e: [V(s * x, y, z) for x, y, z in e]; front(card(f'Side2{s}', side_(RF), side_(RB), .08, .03, lambda p, s=s: nrm(V(s * .6, -.8, 0)), w8=w8, mat='Fringe', n=60, lw=.013))
    a, b = spline(side_(RF), 200), spline(side_(RB), 200); k = b[:, 2] > -.30; a, b = a[k][::4], b[k][::4]; o_ = nrm(V(s * .6, -.8, 0)); u_ = nrm(b - a); t_ = np.linspace(0, 1, len(a))
    for n_, e_, h_ in (('B', b - u_ * .012, np.interp(t_, [0, .3, .75, 1], [.022, .017, .013, .0])), ('F', a + u_ * .008, np.interp(t_, [0, .2, .75, 1], [.004, .009, .010, .0]))): e_ = e_ + o_ * .026; C.add(f'Side2Ink{n_}{s}', np.stack([e_ - u_ * h_[:, None], e_ + u_ * h_[:, None]], 1).reshape(-1, 3), grid(2, len(e_)), 'HairInk', w8, None, None, 0, fix=False)      # both edges of the strand are drawn
    # the hair behind the strand, on to the big sheet; on her left it stops above the eye, whose corner shows behind the strand
    zt = np.linspace(2.00, .24 if s > 0 else -.10, 40); q = spline(side_(RB), 300); e_ = lambda z: np.c_[np.interp(z, q[::-1, 2], q[::-1, 0]) - s * .04, np.interp(z, q[::-1, 2], q[::-1, 1]) - .035, z]; z1 = zt - np.linspace(-.09, .12 * (s > 0), 40); f_ = np.c_[s * np.interp(z1, [0, 1.4, 2.14], [1.15, 1.16, 1.30]), np.interp(z1, [0, 1.4, 2.14], [-1.05, -1.08, -.86]), z1]; e_ = e_(zt)
    P_ = np.stack([e_ * (1 - t) + f_ * t + V(s, -.2, 0) * .05 * 4 * t * (1 - t) for t in np.linspace(0, 1, 6)], 1).reshape(-1, 3); C.add(f'Side2Pane{s}', P_, grid(6, 40), 'HairSide', w8, np.c_[np.tile(np.linspace(.0, .03, 6), 40), (np.interp(P_[:, 2], [-.34, .66, 2.0, 2.2], [-.34, .8, 2.1, 2.3]) + 5.4) / 7.55], None, 0)
    if s > 0: z1 = np.linspace(.36, -.12, 12); P_ = np.stack([np.c_[np.full(12, 1.21 + .04 * t), np.full(12, -1.275 + .275 * t), z1] for t in np.linspace(0, 1, 5)], 1).reshape(-1, 3); C.add('Side2Flap', P_, grid(5, 12), 'HairSide', w8, np.c_[np.tile(np.linspace(.0, .03, 5), 12), (P_[:, 2] + 5.45) / 7.55], None, 0)      # it stands out a little, so that the eye behind the strand shows from half in front, not from the side
    # one smooth sheet from under the hat to the shoulder: every row is a curve from the edge by the cheek, round the side, to the back
    SH = [(2.15, (1.10, -1.12), (1.48, -.62), (1.64, .27), (1.32, 1.20)), (1.6, (1.17, -1.08), (1.65, -.66), (1.82, .29), (1.42, 1.32)), (1.0, (1.21, -1.07), (1.74, -.68), (1.88, .30), (1.46, 1.32)), (.4, (1.23, -1.06), (1.80, -.67), (1.94, .34), (1.54, 1.34)), (-.3, (1.26, -.90), (1.88, -.56), (2.02, .42), (1.62, 1.42)), (-.9, (1.36, -.42), (1.98, -.24), (2.14, .60), (1.72, 1.52)), (-1.5, (1.44, .10), (2.06, .18), (2.24, .92), (1.84, 1.70)), (-2.2, (1.52, .72), (2.12, .80), (2.32, 1.40), (2.02, 2.05)), (-3.2, (1.62, 1.55), (2.14, 1.60), (2.34, 2.05), (2.18, 2.55)), (-4.4, (1.86, 2.25), (2.16, 2.32), (2.32, 2.62), (2.26, 2.92)), (-5.4, (2.12, 2.90), (2.16, 2.92), (2.20, 2.98), (2.18, 3.02))]
    nz_, nu_ = 44, 22; zr = np.array([r[0] for r in SH]); zq = np.linspace(2.15, -5.4, nz_); cols = [[mono(zq, zr[::-1], [r[1 + k][j] for r in SH][::-1]) for j in (0, 1)] for k in range(4)]; OUT_ = []; INN = []
    for i in range(nz_):
        c4 = spline([(cols[k][0][i], cols[k][1][i], 0) for k in range(4)], 60); c4 = even(c4, nu_); tg = nrm(np.gradient(c4, axis=0)); no = np.c_[tg[:, 1], -tg[:, 0], 0 * tg[:, 0]]; e_ = np.minimum(1, np.minimum(np.linspace(0, 1, nu_), np.linspace(1, 0, nu_)) * 9 + .15); OUT_.append((c4 + no * (.05 * e_)[:, None]) * m + V(0, 0, zq[i])); INN.append((c4 - no * (.05 * e_)[:, None]) * m + V(0, 0, zq[i]))
    A_, B_ = np.vstack(OUT_), np.vstack(INN); nP = len(A_); Fs = grid(nu_, nz_) + [tuple(q + nP for q in f[::-1]) for f in grid(nu_, nz_)]; rim = [j * nu_ for j in range(nz_)] + [(nz_ - 1) * nu_ + i for i in range(1, nu_)] + [j * nu_ + nu_ - 1 for j in range(nz_ - 2, -1, -1)] + list(range(nu_ - 2, 0, -1)); Fs += [(rim[i], rim[(i + 1) % len(rim)], rim[(i + 1) % len(rim)] + nP, rim[i] + nP) for i in range(len(rim))]
    uv = np.c_[np.tile(np.linspace(.01, .99, nu_), nz_), np.repeat(np.linspace(1, 0, nz_), nu_)]; C.add(f'SideShell{s}', np.r_[A_, B_], Fs, 'HairSide', w8, np.r_[uv, uv], 'hair', .016)
    lock(f'NapeIn{s}', [(s * .84, .95, -.7), (s * .80, 1.05, -1.6), (s * .85, 1.20, -2.8)], .78, .06, lambda p, q, s=s: V(s * .2, -1, 0), [1, 1, .9], HEAD, 'HairBlue', n=10, line=None, vs=(1, .6))
    lock(f'SideIn{s}', [(s * 1.24, .20, .4), (s * 1.18, .50, -.9), (s * 1.18, .95, -2.2), (s * 1.62, 1.75, -3.6), (s * 2.1, 2.3, -6), (s * 2.6, 3.2, -9)], .50, .08, lambda p, q, s=s: V(s * .3, -1, 0), [1, 1, 1, 1, .8, .03], w8, 'HairBlue', n=26, line=None, vs=(1, .06))
# the long back: black on top, blue below. u: 0 centre .. 1 side
def back(s, u, v, off=0.):
    """A point of the back curtain; v: 0 at the crown, 1 at the lowest tip."""
    th = u * 1.72; K = [(0, onhead(V(s * 1.6 * math.sin(th), 1.7 * math.cos(th), 1.7 - .25 * u), .16)), (.09, V(s * 1.74 * math.sin(th), .0 + 1.86 * math.cos(th), .55)), (.22, V(s * (1.90 * math.sin(th) + .05), .15 + 1.82 * math.cos(th) - .0, -1.5)), (.36, V(s * (.10 + 2.12 * u), 2.55 - .85 * u * u, -3.8)), (.54, V(s * (.52 + 2.30 * u), 4.05 - 1.3 * u * u, -6.6)), (.76, V(s * (1.02 + 2.55 * u), 6.1 - 1.8 * u * u, -10.0)), (1, V(s * (1.22 + 3.35 * u), 7.7 - 2.5 * u * u, -14.2))]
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
    for k, (us, e, w, o) in enumerate(((((.90, .98, 1.06, 1.16, 1.24, 1.30, 1.48), .98, .26, .05)), ((.80, .86, .92, .95, .93, .90, .84), .90, .20, .10), ((.30, .32, .33, .335, .34, .33, .30), .97, .10, .20), ((.02, .03, .05, .06, .05, .03, -.02), .83, .14, .14))):
        L = [back(s, u_, v, o) for u_, v in zip(us, np.linspace(.0 if k < 2 else .34, e, 7))]; lock(f'Free{S}{k}', [q for q, _ in L], w, .07, lambda p, q, L=L: L[min(6, int(round(q * 6)))][1], [.7, 1, 1.05, 1.1, 1, .8, .03], sheet, 'Hair', n=34, lw=.014)
    for i, u0 in enumerate(np.linspace(.21, .90, 9)):          # blue inner layer
        end = np.interp(u0, [0, .3, .6, 1], [.56, .72, .80, .82]) - (.0, .13, .03, .17, .05, .10, .0, .14, .04)[i]; L = [back(s, u0 * (1 - (.30 + .16 * sm(.6, .8, u0)) * (1 - sm(.27, .50, v))), v, -.24) for v in np.linspace(.10, end, 8)]      # at the neck it stays behind the black: from the side no blue shows by the cheek
        lock(f'In{S}{i}', [q for q, _ in L], .60, .06, lambda p, q, L=L: L[min(7, int(round(q * 7)))][1], [.9, 1, 1.05, 1.1, 1.1, 1.05, .8, .04], (lambda P, a=bw(u0), b=W.chain(f'side_{S}', (.1, .8), W.one('head')), k=.92 * sm(.10, .45, u0): mixw(a(P), b(P), k)), 'HairBlue', n=26, lw=.014)
# the back of the head: one sheet combed into two plaits that meet under the brooch, raised where the plait lies
def backflat(a, off=0., zs=None):
    s = 1 if a >= 0 else -1; u = abs(a) / 1.85 / 1.72; T_ = [back(s, u, v, 0) for v in np.linspace(0, .30, 26)]; z = np.array([q[0][2] for q in T_]); o = np.argsort(z); return lambda zq: (V(*[np.interp(zq, z[o], np.array([q[0][j] for q in T_])[o]) for j in range(3)]), nrm(V(*[np.interp(zq, z[o], np.array([q[1][j] for q in T_])[o]) for j in range(3)])))
AX, RW = np.linspace(-2.75, 2.75, 97), np.linspace(0, 1, 52); P = np.zeros((52, 97, 3)); UVP = np.zeros((52, 97, 2))
for i, a_ in enumerate(AX):
    f = backflat(a_); zl = float(np.interp(abs(a_), PLA[:, 0], PLA[:, 1])) - .39 * float(np.interp(abs(a_), [0, 2.7], [.80, 1.0])) - .07 * abs(math.sin(a_ * 4.6))
    for j, r in enumerate(RW): z = 1.95 + (zl - 1.95) * r; q, n = f(z); P[j, i] = q + n * (((.21 + .11 * plait_h(a_, z)) * (1 - .75 * sm(2.35, 2.75, abs(a_))) + .13 * sm(1.1, 1.7, abs(a_)) * (1 - sm(2.35, 2.75, abs(a_)))) * (1 - sm(.985, 1, r)) - .06 * sm(.985, 1, r)); UVP[j, i] = ((a_ + 3.2) / 6.4, (z + 2.6) / 4.8)
C.add('PlaitSheet', P.reshape(-1, 3), grid(97, 52), 'PlaitT', HEAD, UVP.reshape(-1, 2), 'hair', .014, centre=V(0, .2, 0))
# the brooch and its amber drop
BO = V(0, 2.25, -.42); n_ = len(BRO); rr = np.r_[np.linspace(0, .9, 8), .97, 1, 1]; P = np.array([BO + V(-x * r, (.10 * math.sqrt(max(0, 1 - r ** 4)) if k < 10 else -.10), y * r) for k, r in enumerate(rr) for x, y in BRO + BRO[:1]]); C.add('Brooch', P, grid(n_ + 1, 11), 'BroochT', HEAD, [(.5 + x * r / 1.2, .5 + y * r / 2.2) for r in rr for x, y in BRO + BRO[:1]], 'dark', .012, centre=BO - V(0, .8, 0))
DY = 2.27; C.ball('DropBead', V(0, DY, -1.50), .065, 'Pearl', HEAD, line='dark', lw=.012); C.tube('DropCap', [(0, DY, z) for z in (-1.55, -1.70, -1.86, -1.98, -2.08)], [.012, .035, .065, .095, .05], [.012, .035, .065, .095, .05], 'Silver', HEAD, 14, line='dark', lw=.012)
t_ = np.linspace(0, 1, 17); r_ = .008 + .172 * np.sin(np.pi * t_ ** 1.35) ** .62; C.tube('Drop', [(0, DY, -1.96 - .74 * t) for t in t_], r_, r_ * .85, 'Amber', HEAD, 16, line='dark', lw=.014)
C.ball('AmberCore', V(.01, DY + .075, -2.36), (.105, .09, .20), 'AmberDark', HEAD, 12, 8); C.ball('AmberGleam', V(-.035, DY + .13, -2.27), (.042, .05, .085), 'AmberLight', HEAD, 8, 6); C.ball('AmberRim', V(.03, DY + .10, -2.56), (.075, .04, .035), 'AmberLight', HEAD, 8, 6)

def horn(s):
    """Set out from points measured in six pictures at once (camera and points solved together). Each station: u along the horn, then upper edge, gold crest, face, lower edge (the outer knob at u .30), thickness inwards."""
    ST = [(-.10, (1.62, -.24, 1.02), (1.86, -.10, 1.34), (1.84, .06, 1.38), (1.70, .20, 1.34), 1), (.00, (1.86, -.33, .74), (2.10, -.12, 1.08), (2.11, .03, 1.12), (2.00, .14, 1.10), 1), (.13, (2.00, -.27, .57), (2.34, -.07, .82), (2.40, .03, .80), (2.33, .09, .85), 1), (.24, (1.98, -.30, .38), (2.50, -.03, .60), (2.66, .19, .50), (2.83, .42, .44), 1),
          (.30, (1.99, -.31, .28), (2.54, -.02, .50), (2.71, .20, .33), (2.88, .43, .30), 1), (.36, (2.03, -.42, .14), (2.53, -.17, .26), (2.73, .05, .11), (2.77, .11, -.02), 1), (.44, (2.10, -.55, .07), (2.43, -.36, .05), (2.59, -.25, -.12), (2.61, -.17, -.26), .9), (.53, (2.05, -.67, -.03), (2.29, -.58, -.11), (2.42, -.54, -.28), (2.42, -.47, -.44), .8),
          (.62, (1.93, -.78, -.10), (2.10, -.80, -.21), (2.25, -.78, -.41), (2.23, -.71, -.63), .7), (.72, (1.70, -.94, -.05), (1.80, -1.02, -.12), (1.93, -1.03, -.32), (1.89, -.97, -.51), .5), (.82, (1.41, -1.15, .00), (1.46, -1.25, -.04), (1.54, -1.27, -.21), (1.50, -1.20, -.37), .3), (.91, (1.10, -1.44, -.23), (1.13, -1.50, -.25), (1.17, -1.52, -.34), (1.14, -1.46, -.43), .12), (1.0,) + ((.81, -1.74, -.47),) * 4 + (0,)]
    U = np.array([q[0] for q in ST]); R_ = np.array([[*q[1:5], np.array(q[1]) + np.array((-.34, .10, -.10)) * q[5], np.array(q[4]) + np.array((-.46, .06, .12)) * q[5]] for q in ST]); u = np.sort(np.unique(np.r_[U, np.linspace(0, 1, 49)])); n = len(u)
    G = np.stack([[np.interp(u, U, R_[:, k, a]) for a in range(3)] for k in range(6)], 0).transpose(2, 0, 1)
    G[1:-1] = (G[:-2] + 2 * G[1:-1] + G[2:]) / 4; at = lambda c, w: np.exp(-((u - c) / w) ** 2)[:, None]; G[:, 3] += at(.62, .018) * V(.02, .0, -.05) + at(.335, .02) * V(.05, .06, -.01) - at(.40, .03) * V(.05, .0, -.03)      # the corners stay hard, with chips beside them
    G = G[:, [0, 1, 2, 3, 5, 4, 0]] * V(s, 1, 1); C.add(f'Horn{s}', G.reshape(-1, 3), grid(7, n) + [tuple(range(6)), tuple(range((n - 1) * 7, (n - 1) * 7 + 6))[::-1]], 'HornT', HEAD, np.c_[np.repeat(u, 7), np.tile(np.arange(7) / 6, n)], line='dark', lw=.018)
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
    o = V(s * 1.95, -.10, 1.13); a = nrm(V(0, .62, .36)); b = V(-s * .30, 0, 1.); b = nrm(b - a * (a @ b)); n = np.cross(a, b); n = n * np.sign(n @ V(s, 0, 0)); f = lambda x, y, z=0.: o + a * x + b * y + n * z
    for i, (L, w, c) in enumerate((([(-.20, .04, .10), (-.19, .20, .19), (-.14, .36, .21), (-.05, .52, .18)], [.05, .125, .10, .002], .04), ([(-.08, .12, .08), (.0, .27, .17), (.11, .34, .17), (.26, .36, .12)], [.05, .10, .075, .002], .035))): slab(f'ClaspLeaf{s}{i}', [f(*q) for q in L], a, n, w, c, (1, 0))
    for q in (-1, 1):      # leaves that wrap round under each scroll and flick off its lower side
        nf = nrm(n + V(0, -.45, -.10)) if q < 0 else n; af = nrm(a - nf * (a @ nf)); bf = np.cross(nf, af); bf = bf * np.sign(bf @ b)
        for i, (t0, t1, r0, r1, w, z) in enumerate(((150, 250, .135, .37, .105, .015), (190, 300, .120, .35, .110, .050), (255, 350, .105, .26, .080, .080))): t = np.radians(np.linspace(t0, t1, 7)); r = r0 + (r1 - r0) * np.linspace(0, 1, 7) ** 2.2; slab(f'ClaspFeather{s}{q}{i}', [f(q * .36, 0, 0) + af * (-q * k * math.cos(x)) + bf * k * math.sin(x) + nf * (z + .02 - .05 * g) for x, k, g in zip(t, r, np.linspace(0, 1, 7))], np.cross(nf, af), nf, [w * .5, w * .95, w, w * .75, w * .35, .002], .03, (1, 1), lw=.006)
    slab(f'ClaspBand{s}', [f(-.31, .02, .10), f(-.17, .10, .17), f(.0, .17, .21), f(.17, .10, .17), f(.31, .02, .10)], b, n, [.07, .085, .10, .085, .07], .015, (0, 1), k=20)
    for q in (-1, 1):      # the scrolls: a low dome with the spiral painted on it, thick at the rim
        nf = nrm(n + V(0, -.75, -.10)) if q < 0 else n; af = nrm(a - nf * (a @ nf)); bf = np.cross(nf, af); bf = bf * np.sign(bf @ b); fs = lambda x, y, z: f(q * .36, 0, .06) + af * x + bf * y + nf * (z - .06); rr = [0, .35, .7, .94, 1., .92]; hh = [.165, .160, .148, .130, .095, .03]; g = np.linspace(0, 2 * np.pi, 25); R0 = .155; x0, y0 = q * .36, .0; Q = np.array([fs(R0 * r * math.cos(t), R0 * r * math.sin(t), z) for r, z in zip(rr, hh) for t in g]); C.add(f'ClaspScroll{s}{q}', Q, grid(25, 6), 'ClaspT', HEAD, np.array([(.25 + q * .23 * min(r, .86) * math.cos(t), .25 + .23 * min(r, .86) * math.sin(t)) for r in rr[:5] + [.86] for t in g]), 'dark', .012, centre=f(x0, y0, .02))
for s in (-1, 1): clasp(s)
# the far corner of the jaw turns away from the light
def jawshade(s, k, mat, d):
    out = []
    for row in FACE_P[(zz < -.80) & (zz > -1.425)]:
        h = row[nu // 2:] if s > 0 else row[:nu // 2 + 1][::-1]; z = row[0, 2]; ye = h[-1, 1] + .006; yy = np.linspace(ye - .001 - (lambda a, b: a * b / (a ** 4 + b ** 4 + 1e-9) ** .25)(k * np.clip((-.86 - z) / .52, 0, 1) ** .8, .74 * (ye - h[:, 1].min())), ye, 6); od = np.argsort(h[:, 1]); out.append(np.c_[np.interp(yy, h[od, 1], h[od, 0]) + s * d, yy, np.full(6, z - .002)])
    C.add(f'JawShade{mat}{s}', np.vstack(out), grid(6, len(out)), mat, HEAD, None, None, centre=V(0, -.3, -1))
# and the head lays its shadow on the top of the neck, in the same tone as the underside of the jaw
for q in range(5):
    gn = np.linspace(-1.9, 1.9, 33); zn = np.linspace(0, 1, 6); G_, Z_ = np.meshgrid(gn, zn); zb = -1.80 + .035 * q + .30 * (1 - np.cos(G_)); z_ = zb + (-1.05 - zb) * Z_; rn = np.interp(z_, [-1.7, -1.2], [.49, .46]) + .004 + .0025 * q; yn = np.interp(z_, [-1.7, -1.2], [.22, .16])
    C.add(f'NeckShade{q}', np.c_[(rn * np.sin(G_)).ravel(), (yn - rn * np.cos(G_)).ravel(), z_.ravel()], grid(33, 6), f'NeckS{q}', neckw, None, None, centre=V(0, .2, -1.3))
for s in (-1, 1): [jawshade(s, .90 - .055 * q, f'Jaw{q}', .003 + .0015 * q) for q in range(7)]

# ================================================================ hat
HO = V(0, .16, 1.24)
def hat(x, y, h=0.):
    """Flat hat plan (x, y seen from above, h up) -> model. The brim tips up at her left and at the front."""
    x, y, h = np.broadcast_arrays(*map(lambda q: np.asarray(q, float), (x, y, h))); r = np.hypot(x / 6.5, y / 5.2); y = y * (1 - np.where(y < 0, .05, .04) * sm(.35, .9, r)); g = np.arctan2(x, -y); c = np.cos(g); drop = (.52 - .60 * c + .20 * c * c) * np.maximum(0, (r - .27) / .73) ** 1.35
    n = nrm(V(-.150, .10, 1)); q = np.stack([x, y, .20 + (.165 + .10 * sm(.1, .8, r) * np.maximum(0, c)) * x + sm(.35, .8, r) * (.12 * np.minimum(0, c) + .90 * np.maximum(0, c) - 0.84 * np.maximum(0, c) ** 2) + .20 * np.cos(2 * g) * np.maximum(0, r - .3) ** 2 + (.18 * sm(.35, .74, r) - 3.35 * (np.sqrt(np.maximum(0, r - .70) ** 2 + .006) - .0775)) * np.maximum(0, c) ** 2 - drop], -1) + n * h[..., None]; a = math.radians(3.2); return HO + np.stack([q[..., 0], q[..., 1] * math.cos(a) + q[..., 2] * math.sin(a), q[..., 2] * math.cos(a) - q[..., 1] * math.sin(a)], -1)      # the whole hat leans back
ra = np.array([.235, .33, .40, .48, .56, .64, .72, .80, .87, .93, .97, 1.0]); ta = np.linspace(0, 2 * np.pi, 97); X = (ra[:, None] * 6.5 * np.sin(ta)).ravel(); Y = (-(ra[:, None] ** .93) * 5.2 * np.cos(ta)).ravel()
C.add('BrimTop', hat(X, Y, .05), grid(97, 12, flip=True), 'Brim', HEAD, uvbox(nb, X, -Y), 'soft', .026, nor=np.tile(nrm(V(-.145, .1, 1)), (len(X), 1)) * .75 + np.c_[np.sin(np.tile(ta, 12)), -np.cos(np.tile(ta, 12)), np.zeros(len(X))] * .15, fix=False)
C.add('BrimUnder', hat(X, Y, -.03), grid(97, 12), 'Under', HEAD, uvbox(ub, X, -Y), 'dark', .03, nor=np.tile(V(0, 0, -1.), (len(X), 1)), fix=False)
EDG = np.c_[-6.5 * np.sin(ta), 5.2 * np.cos(ta)]; C.tube('BrimEdge', hat(EDG[:, 0], EDG[:, 1], .01), .055, .055, 'White', HEAD, 6, caps=False)
prof = [(1.95, .0), (1.94, .12), (1.93, .28), (1.90, .60), (1.885, .66), (1.84, .92), (1.74, 1.20), (1.62, 1.38), (1.45, 1.56), (1.24, 1.72), (.98, 1.86), (.67, 1.97), (.33, 2.03), (.0, 2.05)]; th = np.linspace(0, 2 * np.pi, 129); P = []; uv = []; Lp = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]
for (r, h), l in zip(prof, Lp): P.append(hat(r * np.sin(th) * 1.0, -r * np.cos(th) * 1.02, h)); uv += [(t / np.pi / 2, np.interp(l, [0, Lp[3], Lp[-1]], [.02, .40, 1])) for t in th]
C.add('Crown', np.vstack(P), grid(129, len(prof)), 'Crown', HEAD, uv, 'dark', .035)
def flower(name, o, n, r, blue, w8=HEAD, petals=5, open_=.42, spin=0., line='dark', floor=None):
    """An anemone: cupped petals around a pearl heart with a ring of seeds. n: where it looks."""
    n = nrm(n); a = nrm(np.cross(n, V(.2, .1, 1.))); b = np.cross(n, a); o = V(*o); nu_, nv_ = 13, 8; slim = (5 / petals) ** .75
    up_ = {'HatA': V(0, 0, 1), 'HipA': V(.6, 0, -.8)}.get(name); G_ = [spin + 2 * np.pi * i / petals + .07 * math.sin(i * 2.3) for i in range(petals)]; tip = int(np.argmax([(a * math.cos(g) + b * math.sin(g)) @ up_ for g in G_])) if up_ is not None else -1      # one petal shows its bright blue side
    for i in range(petals):
        g = spin + 2 * np.pi * i / petals + .07 * math.sin(i * 2.3); d = a * math.cos(g) + b * math.sin(g); e = -a * math.sin(g) + b * math.cos(g); P = []; uv = []; ph = i * 1.7
        for v in np.linspace(0, 1, nv_):
            for u in np.linspace(-1, 1, nu_): wd = r * .72 * math.tan(math.pi / petals) * (.24 + .76 * sm(0, .62, v)) * math.sqrt(max(.02, 1 - max(0, (v - .58) / .42) ** 2.6)); rad = r * (.10 + .97 * v * (1 - .06 * u * u * v - .050 * math.cos(u * 6.5 + ph) * v ** 3 - .022 * math.cos(u * 13 + ph) * v ** 3)); lift = r * (open_ * v ** 1.6 + .16 * u * u * v + .05 * math.sin(u * 5 + ph) * v + .035 * (i % 2)); P.append(o + d * rad + e * u * wd + n * lift); uv.append((.5 + .5 * u, v))
        P = np.array(P)
        if floor: P[:, 2] = np.maximum(P[:, 2], floor(P))
        if blue: C.add(f'{name}B{i}', P - n * r * .025, grid(nu_, nv_), 'Black', w8, None, None, fix=False)
        C.add(f'{name}P{i}', P, grid(nu_, nv_), 'PetalTip' if i == tip else 'PetalNavy' if name in ('HipR', 'HipS') else 'PetalBlue' if blue else 'PetalBlack', w8, uv, line, .016, fix=False)
    C.ball(name + 'Heart', o + n * r * .17, r * (.180 if blue else .190), 'Moon', w8, 14, 9, line='soft', lw=.012)
    for i in range(16 if blue else 12): g = 2 * np.pi * i / (16 if blue else 12); C.ball(f'{name}S{i}', o + (a * math.cos(g) + b * math.sin(g)) * r * (.275 if blue else .285) + n * r * .16, r * (.046 if blue else .046), 'Pearl', w8, 6, 5)
over = lambda P: hat(P[:, 0] - HO[0], P[:, 1] - HO[1], .10)[:, 2]; at = lambda x, y, h: hat(np.array(x), np.array(y), np.array(h))
flower('HatA', at(-1.98, -1.22, .80), V(-.62, -.74, .16), 1.20, True, petals=6, spin=.3, floor=over); flower('HatB', at(-.60, -1.98, .70), V(-.15, -1, .20), .74, False, spin=.8, floor=over); flower('HatC', at(-2.10, -.32, .42), V(-1, -.1, .15), .66, False, floor=over); flower('HatD', at(-1.55, 1.55, .32), V(-.75, .7, .12), .68, False, spin=.5, floor=over);
flower('HatF', at(-.50, -1.34, 1.70), V(-.16, -.62, .80), .58, False, open_=.70, spin=.5, floor=over)
