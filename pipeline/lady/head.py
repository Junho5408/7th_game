# face, hair, horns and hat (run inside build.py)
HC, HR = V(0, -.02, 1.02), V(1.60, 1.72, 1.74)                     # skull
nu, nv = 81, 110; ZT, ZB = 2.0, -1.42
zz = np.linspace(0, 1, nv); zz = ZB + (ZT - ZB) * np.interp(zz, [0, .36, .74, 1], [0, (-.35 - ZB) / (ZT - ZB), (.55 - ZB) / (ZT - ZB), 1])
FT = table([(2.0, 1.10, -.90, .15), (1.4, 1.30, -1.22, .15), (.8, 1.39, -1.36, .15), (.45, 1.385, -1.36, .15), (.1, 1.34, -1.31, .15), (-.2, 1.255, -1.34, .15), (-.45, 1.115, -1.365, .12), (-.65, .965, -1.385, .05), (-.85, .785, -1.39, -.12), (-1.0, .630, -1.345, -.32), (-1.12, .485, -1.29, -.52), (-1.24, .345, -1.24, -.74), (-1.33, .20, -1.20, -.88), (-1.39, .095, -1.14, -.98), (-1.42, .03, -1.08, -1.04)])
u = np.linspace(-1, 1, nu); P = []
for z in zz:
    w, yf, ye = FT(np.array([z]))[0]; t = u * np.pi / 2; n = 2 / mono(np.array([z]), [2.1, .9, .3, -.2, -.6, -.9, -1.2, -1.5], [2.2, 2.8, 3.6, 3.4, 3.0, 2.8, 2.6, 2.3])[0]; s = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** n; c = np.abs(np.cos(t)) ** n; x = w * s; y = ye + (yf - ye) * c; ax = np.abs(x)
    y -= np.exp(-(ax / np.interp(z, [-.45, -.30, .05], [.095, .085, .13])) ** 1.7) * mono(np.array([z]), [-.54, -.45, -.37, -.31, -.26, -.15, -.03, .10, .25, .45], [.02, .12, .225, .255, .24, .165, .10, .05, .02, 0])[0]
    y -= .032 * np.exp(-(x / .19) ** 2) * (np.exp(-((z + .745) / .045) ** 2) + .95 * np.exp(-((z + .865) / .05) ** 2)) - .02 * np.exp(-(x / .2) ** 2) * np.exp(-((z + .98) / .05) ** 2)
    y += .080 * np.exp(-(np.abs(ax - .78) / .42) ** 4) * np.interp(z, [-.05, .06, .16, .31, .41, .49], [0, .5, 1, .75, .25, 0]); y -= .045 * np.exp(-(np.abs(ax - .79) / .42) ** 4) * np.exp(-((z - .56) / .095) ** 2)
    P += [(a, b, z) for a, b in zip(x, y)]
P = np.array(P); prox = lambda q: np.asarray(q) - V(0, .35, .0); HEAD = 'head'
C.add('Face', P, grid(nu, nv), 'Face', HEAD, uvbox(fb, P[:, 0], P[:, 2]), 'skin', .012, nor=prox(P), centre=V(0, .5, 0)); FACE_P = P.reshape(nv, nu, 3)
def skin(x, z):
    """Depth of the face surface at (x, z)."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); o = []
    for a, b in zip(x.ravel(), z.ravel()):
        j = int(np.clip(np.searchsorted(zz, b) - 1, 0, nv - 2)); k = (b - zz[j]) / (zz[j + 1] - zz[j]); o.append(np.interp(a, FACE_P[j, :, 0], FACE_P[j, :, 1]) * (1 - k) + np.interp(a, FACE_P[j + 1, :, 0], FACE_P[j + 1, :, 1]) * k)
    return np.array(o).reshape(x.shape)
# lids: a patch of skin rolls down over the eye; the lash is a real ledge
UP = [(-.330, -.078), (-.27, -.010), (-.14, .040), (.03, .062), (.19, .056), (.31, .020), (.375, -.025)]; SHUT = [(-.36, -.10), (-.26, -.155), (-.12, -.195), (.05, -.21), (.20, -.185), (.32, -.115), (.42, -.02)]; HAPPY = [(-.36, -.12), (-.24, -.02), (-.08, .045), (.06, .055), (.20, .02), (.32, -.06), (.42, -.14)]
UP, SHUT, HAPPY = [[(x * .90, z) for x, z in L] for L in (UP, SHUT, HAPPY)]
cv = lambda L, x: (lambda q: np.interp(x, q[:, 0], q[:, 1]))(spline(L, 200))
for s in (-1, 1):
    ax = np.linspace(-.40, .57, 38); top = cv([(-.42, .05), (-.27, .155), (-.10, .215), (.08, .215), (.25, .185), (.46, .15), (.60, .13)], ax); on = lambda a, z, off: np.c_[s * (.765 + a), skin(s * (.765 + a), .28 + z) - off, .28 + z]; nz = 11
    def roll(bot, off): return np.vstack([on(ax, top * (1 - k) + bot * k, off if k else .002) for k in np.linspace(0, 1, nz)])
    base = np.vstack([on(ax, top, -.02)] * nz); bl, jo = roll(cv(SHUT + [(.60, .02)], ax) - .03, .016), roll(cv([(-.42, -.2), (0, -.24), (.46, -.16), (.60, -.06)], ax) - .02, .016)
    C.add(f'Lid{s}', base, grid(38, nz), 'Lid', HEAD, uvbox(fb, bl[:, 0], bl[:, 2]), nor=prox(bl), morph=dict(blink=bl, joy=jo), fix=False)
    T = np.linspace(0, 1, 26); lx = np.interp(T, [0, 1], [-.30, .39]); wd = np.interp(T, [0, .25, .6, .88, 1], [.05, .5, 1, .95, .12])
    def ledge(z, thick): return np.concatenate([on(lx, z + a * wd * thick, b) + V(s * d, 0, 0) * wd[:, None] for a, b, d in ((.8, -.02, 0), (1.0, .062, .018), (-.15, .050, .012), (-.7, -.02, 0))])
    lash = ledge(cv(UP + [(.41, .03)], lx) + .014, .038); C.add(f'Lash{s}', lash, grid(26, 4), 'Lash', HEAD, morph=dict(blink=ledge(cv(SHUT, lx), .032), joy=ledge(cv(HAPPY, lx), .034)))
q = np.linspace(-1, 1, 21)
def mouth(o, off): return np.vstack([np.c_[q * .15, skin(q * .15, -.793 - o * k * np.sqrt(np.maximum(0, 1 - q * q))) - off, -.793 - o * k * np.sqrt(np.maximum(0, 1 - q * q))] for k in np.linspace(0, 1, 6)])
C.add('MouthHole', mouth(.0, -.02), grid(21, 6), 'MouthIn', HEAD, morph=dict(mouth_open=mouth(.15, .012)))
# jaw underside, ears, neck
kk = [j for j in range(nv) if zz[j] < -.05][::-1]; F_ = FACE_P.reshape(-1, 3); E0 = F_[[j * nu for j in kk] + list(range(1, nu - 1)) + [j * nu + nu - 1 for j in kk[::-1]]]; J = []
for t in np.linspace(0, 1, 8): a = E0 * (1 - t) + np.c_[E0[:, 0] * .4, np.full(len(E0), .0), np.full(len(E0), -1.15)] * t; a[:, 2] += .10 * np.sin(t * np.pi); J.append(a)
C.add('Jaw', np.vstack(J), grid(len(E0), 8), 'Skin', HEAD, centre=V(0, .2, 0))
for s in (-1, 1): C.ball(f'Ear{s}', V(s * 1.36, .12, -.02), (.10, .20, .33), 'Skin', HEAD, line='skin', lw=.012); C.ball(f'Stud{s}', V(s * 1.40, -.06, -.42), .085, 'Pearl', HEAD, line='soft', lw=.012)
neckw = W.ladder(V(0, 0, 1), ['chest', ((-2.6, -2.1), 'neck'), ((-1.75, -1.15), 'head')])
a = np.linspace(0, 2 * np.pi, 65); P = []; L_ = [(-3.0, 1.15), (-2.65, .84), (-2.35, .68), (-2.05, .60), (-1.70, .57), (-1.36, .575), (-1.17, .60)]
for i, (z, r) in enumerate(L_): P += [(r * math.cos(t), .30 - .12 * (z + 2.6) / 2 + r * .95 * math.sin(t), z - max(0, i - 3) / 3 * (.36 * max(0, 1 - abs((t - 1.5 * np.pi) / .95)) ** 1.2 + .06 * math.sin(t))) for t in a]
C.add('NeckCloth', P, grid(65, len(L_)), 'Collar', neckw, np.c_[np.tile(a / np.pi / 2, len(L_)), np.repeat([.0, .2, .38, .56, .74, .9, 1.], 65)], 'dark', .02)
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
        front = math.cos(t); lo = np.interp(front, [-1, -.55, -.1, .45, 1], [-.5, -.4, .1, .85, 1.2]); z = lo + (2.66 - lo) * b; r = math.sqrt(max(0, 1 - min(1, max(0, (z - HC[2]) / (HR[2] + .02))) ** 2)); k = 1 - .10 * sm(.2, -1.8, z); P.append((HC[0] + (HR[0] + .03) * r * k * math.sin(t), HC[1] - (HR[1] + .03) * r * k * front, z)); uv.append((t / np.pi / 2 * 3, .55 + .45 * b))
C.add('Cap', P, grid(49, 16), 'Hair', HEAD, uv, 'hair', .014)
def ff(L, hug=.10):       # one smooth curve: on the head above, falling back towards the brow below. Only the depth is computed, so strands stay as drawn
    r = HR + hug; return [V(x, HC[1] - r[1] * math.sqrt(max(.02, 1 - (x / r[0]) ** 2 - (max(0, z - HC[2]) / r[2]) ** 2)) * (1 - .205 * sm(1.25, .15, z)), z) for x, z in L]
def card(name, L, R, bulge, th, out, mat='HairF', w8=HEAD, uv=0, vs=(1, 0), nu=7, n=26, lw=.014, line='hair'):
    """A lock drawn by its two edges: a gently rounded sheet between them, closed behind. out(p) points away from the head."""
    A, B = spline(L, n), spline(R, n); u = np.linspace(0, 1, nu); O = np.array([out((a + b) / 2) for a, b in zip(A, B)]); wd = np.linalg.norm(B - A, axis=1); k = np.minimum(1, wd / .3)
    F_ = [A * (1 - t) + B * t + O * ((bulge * wd * (1 - (2 * t - 1) ** 2)) + th * .5 * k)[:, None] for t in u]; G_ = [A * (1 - t) + B * t + O * (bulge * wd * (1 - (2 * t - 1) ** 2) * .7 - th * .5 * k)[:, None] for t in u[::-1]]
    P = np.stack(F_ + G_ + [F_[0]], 1).reshape(-1, 3); m = 2 * nu + 1; CNT[0] += 1; c = uv; q = np.r_[u, u[::-1], 0]; v = np.linspace(vs[0], vs[1], n)
    return C.add(name, P, grid(m, n) + [tuple(range(m - 1)), tuple(range((n - 1) * m, (n - 1) * m + m - 1))[::-1]], mat, w8, np.c_[np.tile((c + .06 + q * .88) * .25, n), np.repeat(v, m)], line, lw)
# the fringe, drawn as it stands in the close-up of the film: edges (x, z), the depth follows the head
T0 = 1.74
FR = [('N2', [(-0.82, T0), (-0.98, 1.0), (-1.06, 0.62), (-1.1, 0.12)], [(-1.24, T0), (-1.36, 1.0), (-1.36, 0.62), (-1.1, 0.12)], 0),
      ('N1', [(-0.52, T0), (-0.78, 0.98), (-0.9, 0.62), (-1.02, 0.32)], [(-0.8, T0), (-0.98, 0.98), (-1.04, 0.62), (-1.02, 0.32)], 1),
      ('N0', [(-0.5, T0), (-0.68, 1.0), (-0.78, 0.72), (-0.9, 0.46)], [(-0.66, T0), (-0.78, 1.0), (-0.86, 0.72), (-0.9, 0.46)], 1.5),
      ('P2', [(0.76, T0), (0.98, 1.0), (1.08, 0.62), (1.15, 0.1)], [(1.2, T0), (1.34, 1.0), (1.36, 0.62), (1.15, 0.1)], 0),
      ('P1', [(0.6, T0), (0.74, 1.0), (0.84, 0.74), (1.0, 0.42)], [(0.84, T0), (0.92, 1.0), (0.97, 0.74), (1.0, 0.42)], 1),
      ('P0', [(0.58, T0), (0.64, 1.12), (0.71, 0.86), (0.86, 0.56)], [(0.68, T0), (0.71, 1.12), (0.77, 0.86), (0.86, 0.56)], 1.5),
      ('M1', [(-0.42, T0), (-0.62, 1.0), (-0.72, 0.56), (-0.67, 0.282), (-0.73, 0.10)], [(-0.02, T0), (-0.26, 1.0), (-0.42, 0.56), (-0.55, 0.282), (-0.73, 0.10)], 0.6),
      ('M4', [(0.1, T0), (0.02, 0.98), (-0.06, 0.6), (-0.016, 0.339), (-0.07, 0.19)], [(0.52, T0), (0.4, 1.0), (0.22, 0.62), (0.096, 0.339), (-0.07, 0.19)], 1.2),
      ('M5', [(0.24, T0), (0.21, 1.0), (0.13, 0.68), (0.18, 0.448), (0.1, 0.21)], [(0.53, T0), (0.46, 1.08), (0.33, 0.72), (0.276, 0.448), (0.1, 0.21)], 1.8),
      ('M5b', [(0.42, T0), (0.36, 1.06), (0.29, 0.78), (0.285, 0.571), (0.21, 0.36)], [(0.55, T0), (0.49, 1.1), (0.40, 0.8), (0.345, 0.571), (0.21, 0.36)], 2.2),
      ('M2', [(-0.28, T0), (-0.46, 0.98), (-0.58, 0.52), (-0.505, 0.24), (-0.54, 0.0)], [(0.16, T0), (-0.06, 0.98), (-0.22, 0.52), (-0.375, 0.24), (-0.54, 0.0)], 2),
      ('M3', [(-0.06, T0), (-0.21, 0.95), (-0.33, 0.52), (-0.27, 0.30), (-0.31, 0.08)], [(0.34, T0), (0.17, 0.98), (-0.03, 0.54), (-0.16, 0.30), (-0.31, 0.08)], 2.8),
      ('M6', [(0.34, T0), (0.28, 1.06), (0.08, 0.72), (-0.023, 0.546), (-0.19, 0.35)], [(0.5, T0), (0.42, 1.06), (0.17, 0.72), (0.013, 0.546), (-0.19, 0.35)], 3.6)]
def gap(n, a, b):      # the long locks of the middle narrow early, so the skin shows between their points
    if n[0] != 'M': return a, b
    k = [1, .88, .60, .50, 1]; return [((q[0] + r[0]) / 2 + (q[0] - r[0]) / 2 * e, q[1]) for q, r, e in zip(a, b, k)], [((q[0] + r[0]) / 2 - (q[0] - r[0]) / 2 * e, r[1]) for q, r, e in zip(a, b, k)]
for n, a, b, k in [(n, *gap(n, a, b), k) for n, a, b, k in FR]: card('Bang' + n, ff(a, .045 + .020 * k), ff(b, .045 + .020 * k), .09, .05, outhead, uv=2 * (int(k * 10) % 2), vs=(.62, .10), lw=.011)
# hair over the ears: it hugs the cheek, then sweeps back behind the shoulder
SF = [(1.02, -.98, 1.74), (1.17, -1.10, .80), (1.23, -.86, .20), (1.33, -.58, -.45), (1.45, -.10, -1.15), (1.52, .70, -1.95), (1.62, 1.62, -3.0), (1.84, 2.18, -4.3), (2.20, 2.62, -6.0), (2.50, 3.05, -7.9)]
SB = [(1.50, .90, 1.74), (1.74, 1.00, .80), (1.80, 1.05, .20), (1.82, 1.20, -.45), (1.78, 1.45, -1.15), (1.72, 1.82, -1.95), (1.80, 2.28, -3.0), (2.10, 2.85, -4.3), (2.55, 3.55, -6.0), (2.90, 4.25, -7.9)]
for s in (-1, 1):
    R.chain(f'side_{"L" if s > 0 else "R"}', [V(s * 1.55, -.2, -.6), V(s * 1.62, 1.30, -2.1), V(s * 1.88, 2.2, -3.8), V(s * 2.3, 3.0, -6.0), V(s * 2.65, 3.8, -8.4)], 'head', kind='side')
    w8 = W.chain(f'side_{"L" if s > 0 else "R"}', (.1, .8), W.one('head')); m = V(s, 1, 1); up_ = lambda L: [(L[0][0] * .97, L[0][1], L[0][2] + .42)] + L[1:]; a, b = spline(up_(SF), 60) * m, spline(up_(SB), 60) * m; bow = lambda t: a * (1 - t) + b * t + np.c_[np.full(60, s), np.full(60, -.25), np.zeros(60)] * (.12 * (1 - (2 * t - 1) ** 2))
    for i, (t0, t1, e) in enumerate(((.60, 1.04, 58), (.27, .70, 60), (0, .36, 44))):
        l, r = bow(t0)[:e], bow(t1)[:e]; k = sm(.62, 1., np.linspace(0, 1, e))[:, None]; mid = (l + r) / 2; l, r = l * (1 - k) + mid * k, r * (1 - k) + mid * k; off = V(s, -.3, 0) * .035 * i
        card(f'Side{s}{i}', l[::4] + off, r[::4] + off, .09, .09, lambda p, s=s: nrm(V(s, -.35, 0)), w8=w8, uv=(1, 3, 1)[i], vs=(1, .74), n=36, lw=.016)
    lock(f'Side2{s}', [(s * 1.02, -1.22, 1.2), (s * 1.08, -1.30, .7), (s * 1.10, -1.26, .0), (s * 1.12, -1.17, -.55), (s * 1.12, -1.10, -.95), (s * 1.13, -1.02, -1.3), (s * 1.15, -.95, -1.62)], .085, .04, lambda p, q, s=s: V(s, -1, 0), [.9, 1, 1, 1, .95, .75, .12], w8, 'HairF', n=26, cut=.5, vs=(.9, .1), lw=.012)
    lock(f'Side3{s}', [(s * 1.16, -1.05, .9), (s * 1.24, -1.12, .2), (s * 1.27, -.92, -.4), (s * 1.30, -.72, -.9), (s * 1.38, -.5, -1.3)], .045, .03, lambda p, q, s=s: V(s, -1, 0), [.9, 1, 1, .7, .02], w8, 'HairF', n=22, vs=(.9, .1), lw=.011)
    lock(f'NapeIn{s}', [(s * .84, .95, -.7), (s * .80, 1.05, -1.6), (s * .85, 1.20, -2.8)], .78, .06, lambda p, q, s=s: V(s * .2, -1, 0), [1, 1, .9], HEAD, 'HairBlue', n=10, line=None, vs=(1, .6))
    lock(f'SideIn{s}', [(s * 1.24, .20, .4), (s * 1.18, .50, -.9), (s * 1.18, .95, -2.2), (s * 1.62, 1.75, -3.6), (s * 2.1, 2.3, -6), (s * 2.6, 3.2, -9)], .50, .08, lambda p, q, s=s: V(s * .3, -1, 0), [1, 1, 1, 1, .9, .3], w8, 'HairBlue', n=26, line=None, vs=(1, .35))
# the long back: black on top, blue below. u: 0 centre .. 1 side
def back(s, u, v, off=0.):
    """A point of the back curtain; v: 0 at the crown, 1 at the lowest tip."""
    th = u * 1.72; K = [(0, onhead(V(s * 1.6 * math.sin(th), 1.7 * math.cos(th), 1.7 - .25 * u), .16)), (.09, V(s * 1.74 * math.sin(th), .0 + 1.86 * math.cos(th), .55)), (.22, V(s * (1.90 * math.sin(th) + .05), .15 + 1.82 * math.cos(th) - .0, -1.5)), (.36, V(s * (.60 + 1.77 * u), 2.55 - .85 * u * u, -3.8)), (.54, V(s * (.98 + 2.19 * u), 4.05 - 1.3 * u * u, -6.6)), (.76, V(s * (1.16 + 3.26 * u), 6.1 - 1.8 * u * u, -10.0)), (1, V(s * (1.28 + 4.57 * u), 7.7 - 2.5 * u * u, -14.2))]
    q = V(*[mono(np.array([v]), [k[0] for k in K], [k[1][j] for k in K])[0] for j in range(3)]); a = th * .9 * (1 - .72 * sm(.15, .60, v)); n = nrm(V(s * math.sin(a), math.cos(a), .15)); return q + n * off, n      # the long part fans out flat, so it stays broad from behind
for s, S in ((1, 'L'), (-1, 'R')):
    for c, uc in enumerate((.12, .5, .88)): R.chain(f'back{c}_{S}', [back(s, uc, v)[0] for v in (.18, .32, .46, .60, .74, .88, 1.0)], 'head', kind='back')
    def bw(uc, S=S):
        c = np.clip(np.interp(uc, [.12, .5, .88], [0, 1, 2]), 0, 2); i = min(int(c), 1); f = c - i; a, b = (W.chain(f'back{k}_{S}', (.0, .9), W.one('head')) for k in (i, i + 1)); return lambda P: mixw(a(P), b(P), f)
    rg = np.random.default_rng(11)
    for i, (u0, end, w) in enumerate(((.05, .66, .66), (.20, .88, .76), (.37, .74, .74), (.54, 1.0, .84), (.72, .82, .78), (.80, .98, .74), (.90, .86, .50))):     # outer layer: broad curved locks that part into points
        full = end; end = end * .88; vs_ = np.linspace(0, end, 11); L = [back(s, min(1.08, u0 + (.05 * math.sin(i * 2.1) * math.sin(v / end * 3.1) + .07 * (1 if i % 3 else -1) * max(0, v / end - .6)) * v), v, .05 + .09 * (i % 2)) for v in vs_]
        lock(f'Back{S}{i}', [q for q, _ in L], w * 1.18, .15, lambda p, q, L=L: L[min(10, int(round(q * 10)))][1], [.45, .74, .84, .92, .98, 1.0, 1.02, 1.02, .98, .86, .38], bw(min(1, u0)), n=38, lw=.022, vs=(.62, 0) if i > 3 else (1, 0), cut=(.9, -.7, 1.1, .8, -.9, 1., -.8)[i] * 1.1)
        for j, (du, e, ww) in enumerate(((.0, 1.0, .56), (.075, .90, .44), (-.06, .95, .40))):      # below it a second, narrower lock with a cut end
            e = min(1.03, full * e + .05 * ((i * 5 + j * 3) % 4 - 1.3)); L = [back(s, max(.02, min(1.12, u0 + du * (.6 + v) + .06 * (1 if (i + j) % 2 else -1) * sm(end * .75, e, v))), v, .13 + .05 * j) for v in np.linspace(end * .62, e, 9)]; lock(f'Tip{S}{i}{j}', [q for q, _ in L], ww * 1.35, .07, lambda p, q, L=L: L[min(8, int(round(q * 8)))][1], [.1, .7, 1, 1, 1.02, 1.02, .98, .84, .34], bw(min(1, u0)), n=22, vs=(.45, .05), lw=.018, cut=(1.3, -1.1)[(i + j) % 2])
    for i, (u0, a, e, w) in enumerate(((.12, .35, .76, .26), (.45, .40, .90, .30), (.80, .38, .92, .30))):     # narrower ones on top
        L = [back(s, u0 + .05 * math.sin(v * 6 + i), v, .22) for v in np.linspace(a, e, 8)]; lock(f'Over{S}{i}', [q for q, _ in L], w, .10, lambda p, q, L=L: L[min(7, int(round(q * 7)))][1], [.05, .8, 1, 1, 1, .95, .82, .30], bw(min(1, u0)), n=24, vs=(.6, .05), lw=.018, cut=(1.2, -1.1, 1.)[i])
    for i, u0 in enumerate(np.linspace(.08, .90, 9)):          # blue inner layer
        end = np.interp(u0, [0, .3, .6, 1], [.60, .78, .90, .91]) - (.0, .13, .03, .17, .05, .10, .0, .14, .04)[i]; L = [back(s, u0 * (1 - .30 * (1 - sm(.24, .46, v))), v, -.24) for v in np.linspace(.10, end, 8)]      # at the neck it stays behind the black: from the side no blue shows by the cheek
        lock(f'In{S}{i}', [q for q, _ in L], .60, .06, lambda p, q, L=L: L[min(7, int(round(q * 7)))][1], [.9, 1, 1.05, 1.1, 1.08, 1.0, .85, .35], bw(u0), 'HairBlue', n=26, lw=.014)
# amber drop at the back of the head
for s in (-1, 1):       # a dark bow of hair behind a pearl set in silver, the amber hanging from it
    for k, (x1, z1, x2, z2, w) in enumerate(((.55, .34, 1.15, .02, .20), (.50, .02, .95, -.38, .15))): C.tube(f'DropWing{s}{k}', [(s * .05, 2.10, .12 - .1 * k), (s * x1, 2.10, z1), (s * x2, 1.86, z2)], [.08, w, .01], [.06, .08, .02], 'Black', HEAD, 8, side=V(0, 0, 1), line='dark', lw=.014)
C.ball('DropSet', V(0, 2.16, .10), (.31, .10, .31), 'Silver', HEAD, line='dark', lw=.014); C.ball('DropPearl', V(0, 2.22, .12), (.23, .12, .23), 'Pearl', HEAD, line='dark', lw=.010)
C.tube('DropCord', [(0, 2.14, -.18), (0, 2.14, -.40)], .03, .03, 'Gold', HEAD, 6); C.ball('DropBead', V(0, 2.14, -.32), .08, 'Blue', HEAD, line='dark', lw=.012); C.tube('Drop', [(0, 2.15, -.55), (0, 2.16, -.72), (0, 2.16, -1.05), (0, 2.16, -1.3), (0, 2.16, -1.45)], [.03, .09, .16, .12, .02], [.03, .08, .13, .10, .02], 'Amber', HEAD, 12, line='dark', lw=.014); C.tube('DropCap', [(0, 2.15, -.52), (0, 2.155, -.70), (0, 2.155, -.82)], [.05, .11, .15], [.05, .10, .12], 'Gold', HEAD, 10, line='dark', lw=.012)
# ---------------------------------------------------------------- horns: a hooked blade that hugs the temple
for s in (-1, 1):
    m = V(s, 1, 1); dn = .72 if s < 0 else 0; H = np.array([(1.80, 1.05, 1.36 - dn), (2.16, .95, 1.08 - dn * .8), (2.42, .66, .66 - dn * .35), (2.42, .22, .20), (2.22, -.26, -.10), (1.88, -.74, -.07), (1.52, -1.10, -.05), (1.29, -1.31, -.17), (1.03, -1.43, -.48)]); H[:, 0] = np.where(H[:, 0] > 1, 1 + (H[:, 0] - 1) * .72, H[:, 0]); H[:, 1] = (H[:, 1] + 1.4) * .72 - 1.4; H[:, 2] = np.where(H[:, 2] > .2, .2 + (H[:, 2] - .2) * .80, H[:, 2]); H = even(H, 40); H[1:-1] = (H[:-2] + 2 * H[1:-1] + H[2:]) / 4; H = H * m; w = [.14, .27, .37, .41, .34, .245, .18, .10, .004]; side = np.tile(V(0, 0, 1.), (40, 1))
    T = nrm(np.gradient(H, axis=0)); up = nrm(side - T * np.sum(side * T, 1, keepdims=True)); o = np.cross(T, up); o *= np.sign(np.sum(o * V(s, -.6, 0), 1, keepdims=True)); W_ = np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, 9), w); sec = [(1, .05), (.45, .42), (-.10, .62), (-.70, .30), (-1, 0), (-.6, -.35), (.5, -.35)]    # a ridge runs along the outer face
    P = np.stack([H + up * (W_ * a)[:, None] + o * (W_ * b)[:, None] for a, b in sec + sec[:1]], 1).reshape(-1, 3); C.add(f'Horn{s}', P, grid(8, 40) + [tuple(range(7)), tuple(range(39 * 8, 39 * 8 + 7))[::-1]], 'Black', HEAD, line='dark', lw=.020)
    g = H + up * (W_ * -.10)[:, None] + o * (W_ * .66)[:, None]; C.tube(f'HornGold{s}', g[3:37], [.010, .018, .016, .006], [.010, .018, .016, .006], 'Gold', HEAD, 5)
    spur = np.array([(1.97, -.25, .02), (2.10, -.36, -.16), (2.05, -.48, -.34), (1.92, -.62, -.46)]) * m; tip = np.array([(2.02, .0, .44 - dn * .35), (2.24, .08, .64 - dn * .5), (2.38, .18, .90 - dn * .65)]) * m
    C.tube(f'HornSpur{s}', spur, [.26, .24, .12, .01], [.13, .13, .07, .01], 'Black', HEAD, 6, side=V(0, 1, .3), line='dark', lw=.018); C.tube(f'HornTip{s}', tip, [.30, .19, .01], [.14, .11, .01], 'Black', HEAD, 6, line='dark', lw=.018)
    q = np.stack([H + up * (W_ * a)[:, None] + o * (W_ * b + .012)[:, None] for a, b in ((.95, .08), (.72, .26), (.45, .42), (.20, .53))], 1)[4:32].reshape(-1, 3); C.add(f'HornBevel{s}', q, grid(4, 28), 'HornLight', HEAD, None, None, centre=V(0, 0, .2))      # the upper face catches the light
    C.tube(f'HornBarb{s}', [H[33], H[34] + V(-s * .04, -.03, .08), H[34] + V(-s * .13, -.08, .11)], [.07, .045, .006], [.06, .04, .006], 'Black', HEAD, 6, line='dark', lw=.014)      # the point ends in two
    for n_, q, i in (('A', spur[:3], 21), ('B', tip[:3] * V(1, 1, 1), 14)): C.tube(f'HornVein{n_}{s}', [g[i], (g[i] + q[1]) / 2 + o[i] * .16, q[1] + o[i] * .17, q[2] + o[i] * .06], [.015, .014, .010, .003], [.015, .014, .010, .003], 'Gold', HEAD, 5)
    a = np.linspace(0, 9, 40); 0 and C.tube(f'HornCurl{s}', np.c_[s * (1.74 + .02 * a), .36 + .22 * (1 - a / 11) * np.cos(a), 1.08 - dn * .8 + .22 * (1 - a / 11) * np.sin(a)], .055, .055, 'Silver', HEAD, 6, line='dark', lw=.014)

# ================================================================ hat
HO = V(0, .16, 1.42)
def hat(x, y, h=0.):
    """Flat hat plan (x, y seen from above, h up) -> model. The brim tips up at her left and at the front."""
    x, y, h = np.broadcast_arrays(*map(lambda q: np.asarray(q, float), (x, y, h))); r = np.hypot(x / 6.5, y / 5.2); y = y * (1 - np.where(y < 0, .16, .07) * sm(.35, .9, r)); g = np.arctan2(x, -y); c = np.cos(g); drop = (.52 - .60 * c + .20 * c * c) * np.maximum(0, (r - .27) / .73) ** 1.35
    n = nrm(V(-.150, .10, 1)); q = np.stack([x, y, .150 * x + .42 * np.cos(2 * g) * np.maximum(0, r - .3) ** 2 + (.42 * sm(.35, .74, r) - 2.9 * np.maximum(0, r - .74)) * np.maximum(0, c) ** 2 - drop], -1) + n * h[..., None]; a = math.radians(6.4); return HO + np.stack([q[..., 0], q[..., 1] * math.cos(a) + q[..., 2] * math.sin(a), q[..., 2] * math.cos(a) - q[..., 1] * math.sin(a)], -1)      # the whole hat leans back
ra = np.array([.235, .33, .40, .48, .56, .64, .72, .80, .87, .93, .97, 1.0]); ta = np.linspace(0, 2 * np.pi, 97); X = (ra[:, None] * 6.5 * np.sin(ta)).ravel(); Y = (-(ra[:, None] ** .93) * 5.2 * np.cos(ta)).ravel()
C.add('BrimTop', hat(X, Y, .05), grid(97, 12, flip=True), 'Brim', HEAD, uvbox(nb, X, -Y), 'dark', .035, nor=np.tile(nrm(V(-.145, .1, 1)), (len(X), 1)) * .75 + np.c_[np.sin(np.tile(ta, 12)), -np.cos(np.tile(ta, 12)), np.zeros(len(X))] * .15, fix=False)
C.add('BrimUnder', hat(X, Y, -.03), grid(97, 12), 'Under', HEAD, uvbox(ub, X, -Y), 'dark', .03, nor=np.tile(V(0, 0, -1.), (len(X), 1)), fix=False)
EDG = np.c_[6.5 * np.sin(ta), -5.2 * np.cos(ta)]; C.tube('BrimEdge', hat(EDG[:, 0], EDG[:, 1], .01), .055, .055, 'White', HEAD, 6, caps=False)
prof = [(1.95, .0), (1.94, .12), (1.92, .34), (1.90, .52), (1.87, .60), (1.80, .82), (1.65, 1.12), (1.42, 1.40), (1.08, 1.66), (.65, 1.84), (.25, 1.90), (.0, 1.90)]; th = np.linspace(0, 2 * np.pi, 65); P = []; uv = []; Lp = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]
for (r, h), l in zip(prof, Lp): P.append(hat(r * np.sin(th) * 1.0, -r * np.cos(th) * 1.02, h)); uv += [(t / np.pi / 2, np.interp(l, [0, Lp[3], Lp[-1]], [.02, .40, 1])) for t in th]
C.add('Crown', np.vstack(P), grid(65, len(prof)), 'Crown', HEAD, uv, 'dark', .035)
def flower(name, o, n, r, blue, w8=HEAD, petals=5, open_=.42, spin=0., line='dark', floor=None):
    """An anemone: cupped petals around a pearl heart with a ring of seeds. n: where it looks."""
    n = nrm(n); a = nrm(np.cross(n, V(.2, .1, 1.))); b = np.cross(n, a); o = V(*o); nu_, nv_ = 9, 8; slim = (5 / petals) ** .75
    for i in range(petals):
        g = spin + 2 * np.pi * i / petals + .18 * math.sin(i * 2.3); d = a * math.cos(g) + b * math.sin(g); e = -a * math.sin(g) + b * math.cos(g); P = []; uv = []; ph = i * 1.7
        for v in np.linspace(0, 1, nv_):
            for u in np.linspace(-1, 1, nu_): wd = r * .60 * slim * (.20 + .86 * math.sin(min(1, v * 1.02) * 1.9) ** 1.1) * math.sqrt(max(.02, 1 - max(0, (v - .40) / .60) ** 2.0)); rad = r * (.10 + .95 * v * (1 - .12 * u * u * v - .05 * math.exp(-(u / .20) ** 2) * v - .02 * math.cos(u * 9 + ph) * v)); lift = r * (open_ * v ** 1.6 + .16 * u * u * v + .05 * math.sin(u * 5 + ph) * v + .035 * (i % 2)); P.append(o + d * rad + e * u * wd + n * lift); uv.append((.5 + .5 * u, v))
        P = np.array(P)
        if floor: P[:, 2] = np.maximum(P[:, 2], floor(P))
        C.add(f'{name}P{i}', P, grid(nu_, nv_), 'PetalBlue' if blue else 'PetalBlack', w8, uv, line, .016, fix=False)
    C.ball(name + 'Heart', o + n * r * .16, r * .135, 'Pearl', w8, 12, 8, line='soft', lw=.012)
    for i in range(12): g = 2 * np.pi * i / 12; C.ball(f'{name}S{i}', o + (a * math.cos(g) + b * math.sin(g)) * r * .20 + n * r * .16, r * .035, 'Pearl', w8, 6, 5)
over = lambda P: hat(P[:, 0] - HO[0], P[:, 1] - HO[1], .10)[:, 2]; at = lambda x, y, h: hat(np.array(x), np.array(y), np.array(h))
flower('HatA', at(-1.75, -1.35, .55), V(-.55, -.80, .22), 1.16, True, petals=8, spin=.3, floor=over); flower('HatB', at(-.60, -1.98, .55), V(-.15, -1, .20), .74, False, spin=.8, floor=over); flower('HatC', at(-2.05, .05, .55), V(-1, -.1, .15), .66, False, floor=over); flower('HatD', at(-1.55, 1.55, .5), V(-.75, .7, .12), .68, False, spin=.5, floor=over); flower('HatE', at(-1.95, -.75, 1.35), V(-.85, -.45, .5), .60, False, open_=.6, spin=.2, floor=over)
flower('HatF', at(-1.10, -1.25, 1.35), V(-.10, -.85, .50), .66, False, open_=.75, spin=.5, floor=over)
o = at(-2.15, -1.45, 1.0); C.tube('HatStem', [o, o + V(-.10, -.05, .45), o + V(-.02, -.08, .85)], .03, .03, 'Black', HEAD, 6)
for i in range(5): g = 2 * np.pi * i / 5; q = V(math.cos(g), math.sin(g), 0); b = o + V(-.02, -.08, .80); C.tube(f'HatBud{i}', [b, b + q * .13 + V(0, 0, .13), b + q * .17 + V(0, 0, .28), b + q * .09 + V(0, 0, .40)], [.05, .12, .13, .04], [.03, .05, .04, .02], 'Blue', HEAD, 8, side=np.cross(q, V(0, 0, 1)), line='dark', lw=.012)
