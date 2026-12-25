# face, hair, horns and hat (run inside build.py)
HC, HR = V(0, -.02, 1.02), V(1.60, 1.72, 1.74)                     # skull
nu, nv = 81, 110; ZT, ZB = 2.0, -1.42
zz = np.linspace(0, 1, nv); zz = ZB + (ZT - ZB) * np.interp(zz, [0, .36, .74, 1], [0, (-.35 - ZB) / (ZT - ZB), (.55 - ZB) / (ZT - ZB), 1])
FT = table([(2.0, 1.10, -.90, .15), (1.4, 1.30, -1.22, .15), (.8, 1.39, -1.36, .15), (.45, 1.385, -1.36, .15), (.1, 1.34, -1.31, .15), (-.2, 1.255, -1.34, .15), (-.45, 1.185, -1.375, .12), (-.65, 1.080, -1.335, .12), (-.85, .955, -1.225, .12), (-1.0, .792, -1.160, .10), (-1.12, .626, -1.110, .10), (-1.24, .428, -1.065, .02), (-1.33, .262, -1.030, -.24), (-1.39, .105, -.995, -.56), (-1.42, .012, -.95, -.86)])
u = np.linspace(-1, 1, nu); P = []
for z in zz:
    w, yf, ye = FT(np.array([z]))[0]; t = u * np.pi / 2; n = 2 / mono(np.array([z]), [2.1, .9, .3, -.2, -.6, -.9, -1.2, -1.5], [2.2, 2.8, 3.6, 3.4, 3.0, 2.8, 2.6, 2.3])[0]; s = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** n; c = np.abs(np.cos(t)) ** n; x = w * s; y = ye + (yf - ye) * c; ax = np.abs(x)
    y -= np.exp(-(ax / np.interp(z, [-.45, -.30, .05], [.095, .085, .13])) ** 1.7) * mono(np.array([z]), [-.60, -.53, -.45, -.375, -.325, -.26, -.15, -.03, .10, .25, .45, .62], [0, .035, .125, .228, .272, .240, .180, .120, .068, .020, -.008, 0])[0]
    y -= .034 * np.exp(-(x / .19) ** 2) * (1.35 * np.exp(-((z + .822) / .040) ** 2) + .95 * np.exp(-((z + .947) / .05) ** 2)) - .02 * np.exp(-(x / .2) ** 2) * np.exp(-((z + 1.06) / .05) ** 2)
    y += .080 * np.exp(-(np.abs(ax - .83) / .42) ** 4) * np.interp(z, [-.05, .06, .16, .31, .41, .49], [0, .5, 1, .75, .25, 0]); y -= .045 * np.exp(-(np.abs(ax - .84) / .42) ** 4) * np.exp(-((z - .56) / .095) ** 2)
    P += [(a, b, z) for a, b in zip(x, y)]
P = np.array(P); UF = uvbox(fb, P[:, 0], P[:, 2]); P[:, 2] -= .075 * np.maximum(0, .05 - P[:, 2])      # the lower face runs a little longer; the paint stretches with it
prox = lambda q: np.asarray(q) - V(0, .35, .0); HEAD = 'head'
C.add('Face', P, grid(nu, nv), 'Face', HEAD, UF, 'skin', .021, nor=prox(P), centre=V(0, .5, 0)); FACE_P = P.reshape(nv, nu, 3)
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
def mouth(o, off): return np.vstack([np.c_[q * .15, skin(q * .15, -.944 - o * k * np.sqrt(np.maximum(0, 1 - q * q))) - off, -.944 - o * k * np.sqrt(np.maximum(0, 1 - q * q))] for k in np.linspace(0, 1, 6)])
C.add('MouthHole', mouth(.0, -.02), grid(21, 6), 'MouthIn', HEAD, morph=dict(mouth_open=mouth(.15, .012)))
# jaw underside, ears, neck
kk = [j for j in range(nv) if zz[j] < -.05][::-1]; F_ = FACE_P.reshape(-1, 3); E0 = F_[[j * nu for j in kk] + list(range(1, nu - 1)) + [j * nu + nu - 1 for j in kk[::-1]]]; J = []
for t in np.linspace(0, 1, 8): a = E0 * (1 - t) + np.c_[E0[:, 0] * .4, np.full(len(E0), .0), np.full(len(E0), -1.15)] * t; a[:, 2] += .10 * np.sin(t * np.pi); J.append(a)
C.add('Jaw', np.vstack(J), grid(len(E0), 8), 'Skin', HEAD, None, 'skin', .023, centre=V(0, .2, 0))
for s in (-1, 1): e_ = FACE_P[:, 0 if s < 0 else -1][(zz > -1.33) & (zz < .30)]; C.tube(f'JawLine{s}', e_[::4] + V(s * .004, 0, 0), .013, .013, 'Ink', HEAD, 5)      # the ink of the cheek and jaw, unbroken from the temple to the chin
for s in (-1, 1): C.ball(f'Ear{s}', V(s * 1.36, .12, -.02), (.10, .20, .33), 'Skin', HEAD, line='skin', lw=.012); C.ball(f'Stud{s}', V(s * 1.20, .04, -.80), .112, 'Pearl', HEAD, line='dark', lw=.012); C.ball(f'StudHook{s}', V(s * 1.23, .04, -.62), (.016, .016, .085), 'GoldDark', HEAD, 6, 5, line='dark', lw=.008)      # a pearl hangs under the lobe
neckw = W.ladder(V(0, 0, 1), ['chest', ((-2.6, -2.1), 'neck'), ((-1.75, -1.15), 'head')])
a = np.linspace(0, 2 * np.pi, 65); P = []; L_ = [(-3.0, 1.15), (-2.65, .84), (-2.35, .68), (-2.05, .60), (-1.70, .57), (-1.36, .575), (-1.17, .60)]
for i, (z, r) in enumerate(L_): P += [(r * math.cos(t), .30 - .12 * (z + 2.6) / 2 + r * .95 * math.sin(t), z - max(0, i - 3) / 3 * (.42 * max(0, 1 - abs((t - 1.5 * np.pi) / 1.25)) ** 1.2 + .30 * max(0, 1 - abs(t - 1.5 * np.pi) / 2.4) + .06 * math.sin(t))) for t in a]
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
        front = math.cos(t); lo = np.interp(front, [-1, -.55, -.1, .45, 1], [-.5, -.4, .1, .85, 1.2]); z = lo + (2.66 - lo) * b; r = math.sqrt(max(0, 1 - min(1, max(0, (z - HC[2]) / (HR[2] + .02))) ** 2)); k = 1 - .10 * sm(.2, -1.8, z); k *= 1 - .07 * abs(math.sin(t)) ** 2 * sm(2.1, 1.5, z); P.append((HC[0] + (HR[0] + .03) * r * k * math.sin(t), HC[1] - (HR[1] + .03) * r * k * front, z)); uv.append((t / np.pi / 2 * 3, .55 + .45 * b))
C.add('Cap', P, grid(49, 16), 'Hair', HEAD, uv, 'hair', .014)
def ff(L, hug=.10):       # one smooth curve: on the head above, falling back towards the brow below. Only the depth is computed, so strands stay as drawn
    r = HR + hug; return [V(x, HC[1] - r[1] * math.sqrt(max(.02, 1 - (x / r[0]) ** 2 - (max(0, z - HC[2]) / r[2]) ** 2)) * (1 - .205 * sm(1.25, .15, z)), z) for x, z in L]
def card(name, L, R, bulge, th, out, mat='HairF', w8=HEAD, uv=0, vs=(1, 0), nu=7, n=26, lw=.014, line='hair'):
    """A lock drawn by its two edges: a gently rounded sheet between them, closed behind. out(p) points away from the head."""
    A, B = spline(L, n), spline(R, n); u = np.linspace(0, 1, nu); O = np.array([out((a + b) / 2) for a, b in zip(A, B)]); wd = np.linalg.norm(B - A, axis=1); k = np.minimum(1, wd / .3)
    F_ = [A * (1 - t) + B * t + O * ((bulge * wd * (1 - (2 * t - 1) ** 2)) + th * .5 * k)[:, None] for t in u]; G_ = [A * (1 - t) + B * t + O * (bulge * wd * (1 - (2 * t - 1) ** 2) * .7 - th * .5 * k)[:, None] for t in u[::-1]]
    P = np.stack(F_ + G_ + [F_[0]], 1).reshape(-1, 3); m = 2 * nu + 1; CNT[0] += 1; c = uv; q = np.r_[u, u[::-1], 0]; v = np.linspace(vs[0], vs[1], n)
    return C.add(name, P, grid(m, n) + [tuple(range(m - 1)), tuple(range((n - 1) * m, (n - 1) * m + m - 1))[::-1]], mat, w8, np.c_[np.tile((c + .06 + q * .88) * .25, n), np.repeat(v, m)], line, lw)
# the fringe: the two edges of every lock are read off the still picture (x, z), from the parting under the hat down to its point
T0 = 2.06
def bang(n, L, R, k, col=0):
    L, R = (np.array(sorted(q, key=lambda a: a[1])) for q in (L, R)); z = np.linspace(T0, max(L[0, 1], R[0, 1]), 24); g = .030 + .010 * k; e = lambda q: spline(q[::-1], 200)[::-1]
    l, r = (np.interp(z, e(q)[:, 1], e(q)[:, 0]) for q in (L, R)); card('Bang' + n, ff(list(zip(l, z)), g), ff(list(zip(r, z)), g), .06, .045, outhead, uv=2 * col, vs=(.62, .10), lw=.009, n=30)
bang('N2', [(-1.23, T0), (-1.43, 1.0), (-1.47, .22)], [(-.73, T0), (-1.00, 1.0), (-1.17, .62), (-1.34, .22)], 0); bang('P2', [(.73, T0), (1.00, 1.0), (1.17, .62), (1.34, .22)], [(1.23, T0), (1.43, 1.0), (1.47, .22)], 0)
bang('N1', [(-.86, T0), (-.94, 1.10), (-.96, .92), (-1.00, .74), (-1.045, .53)], [(-.62, T0), (-.74, 1.10), (-.81, .90), (-.92, .68), (-1.045, .53)], 8, 1); bang('P1', [(.46, T0), (.57, 1.36), (.72, 1.12), (.85, .93), (.97, .70), (1.08, .53)], [(.78, T0), (.94, 1.10), (1.00, .90), (1.055, .70), (1.08, .53)], 8, 1)
bang('M0', [(-.46, T0), (-.63, 1.09), (-.61, .75), (-.565, .42), (-.505, .16), (-.465, .0)], [(.0, T0), (-.05, 1.09), (-.07, .74), (-.13, .46), (-.25, .20), (-.465, .0)], .6); bang('W0', [(-.52, T0), (-.665, 1.09), (-.655, .75), (-.62, .42), (-.565, .06)], [(-.44, T0), (-.56, 1.09), (-.55, .75), (-.575, .42), (-.565, .06)], -1.5)
bang('M1', [(-.10, T0), (-.12, 1.09), (-.085, .74), (-.085, .46), (-.13, .21), (-.24, .02)], [(.34, T0), (.33, 1.02), (.27, .74), (.165, .42), (.01, .20), (-.24, .02)], 2, 1)
bang('M3', [(.32, T0), (.36, 1.04), (.325, .72), (.24, .37), (.13, .06)], [(.44, T0), (.485, 1.04), (.425, .72), (.31, .38), (.13, .06)], 1.2); bang('M4', [(.47, T0), (.53, 1.04), (.495, .66), (.43, .44), (.375, .17)], [(.55, T0), (.59, 1.04), (.54, .68), (.47, .45), (.375, .17)], 1.8)
# hair over the ears: it hugs the cheek, then sweeps back behind the shoulder
SF = [(1.02, -.98, 1.74), (1.17, -1.10, .80), (1.23, -.86, .20), (1.33, -.58, -.45), (1.45, -.10, -1.15), (1.52, .70, -1.95), (1.62, 1.62, -3.0), (1.84, 2.18, -4.3), (2.20, 2.62, -6.0), (2.50, 3.05, -7.9)]
SB = [(1.50, .90, 1.74), (1.74, 1.00, .80), (1.80, 1.05, .20), (1.82, 1.20, -.45), (1.78, 1.45, -1.15), (1.72, 1.82, -1.95), (1.80, 2.28, -3.0), (2.10, 2.85, -4.3), (2.55, 3.55, -6.0), (2.90, 4.25, -7.9)]
for s in (-1, 1):
    R.chain(f'side_{"L" if s > 0 else "R"}', [V(s * 1.55, -.2, -.6), V(s * 1.62, 1.30, -2.1), V(s * 1.88, 2.2, -3.8), V(s * 2.3, 3.0, -6.0), V(s * 2.65, 3.8, -8.4)], 'head', kind='side')
    w8 = W.chain(f'side_{"L" if s > 0 else "R"}', (.1, .8), W.one('head')); m = V(s, 1, 1); up_ = lambda L: [(L[0][0] * .97, L[0][1], L[0][2] + .42)] + L[1:]; a, b = spline(up_(SF), 60) * m, spline(up_(SB), 60) * m; bow = lambda t: a * (1 - t) + b * t + np.c_[np.full(60, s), np.full(60, -.25), np.zeros(60)] * (.12 * (1 - (2 * t - 1) ** 2))
    for i, (t0, t1, e) in enumerate(((.60, 1.04, 58), (.27, .70, 60), (0, .36, 44))):
        l, r = bow(t0)[:e], bow(t1)[:e]; k = sm(.62, 1., np.linspace(0, 1, e))[:, None]; mid = (l + r) / 2; l, r = l * (1 - k) + mid * k, r * (1 - k) + mid * k; off = V(s, -.3, 0) * .035 * i
        card(f'Side{s}{i}', l[::4] + off, r[::4] + off, .09, .09, lambda p, s=s: nrm(V(s, -.35, 0)), w8=w8, uv=(1, 3, 1)[i], vs=(1, .74), n=36, lw=.016)
    # one long ribbon falls past the corner of the eye and bends back under the jaw into the rest, a thin one beside it
    lock(f'Side2{s}', [(s * 1.18, -1.05, 1.4), (s * 1.245, -1.06, .6), (s * 1.27, -1.04, -.1), (s * 1.26, -.98, -.65), (s * 1.25, -.88, -1.15), (s * 1.28, -.66, -1.60), (s * 1.42, -.08, -1.96), (s * 1.62, .75, -2.25), (s * 1.80, 1.50, -2.75)], .115, .05, lambda p, q, s=s: V(s, -.42, 0), [1.3, 1.6, 1.25, .86, .68, .60, .50, .40, .05], w8, 'HairF', n=40, vs=(.30, .06), lw=.013)      # the one lock that crosses the cheek: a slip from the front, a band from the side
    lock(f'Side4{s}', [(s * 1.10, -.20, 2.30), (s * 1.36, -.52, 1.45), (s * 1.72, -.54, .5), (s * 1.79, -.44, -.4), (s * 1.88, .0, -1.3), (s * 1.95, 1.00, -2.1), (s * 2.0, 1.85, -3.0), (s * 2.05, 2.5, -4.3)], .54, .10, lambda p, q, s=s: V(s * .30, -1, 0), [.24, .50, .95, 1, 1.02, .98, .8, .05], w8, 'HairF', n=36, vs=(.36, .03), lw=.014)      # the broad dark panel that frames the face and rests on the shoulder
    lock(f'Side5{s}', [(s * 1.55, .20, 2.10), (s * 1.92, .22, 1.0), (s * 1.98, .26, .2), (s * 1.95, .34, -.6), (s * 2.02, .60, -1.4), (s * 2.06, 1.30, -2.2), (s * 2.12, 2.05, -3.2), (s * 2.15, 2.7, -4.6)], .50, .10, lambda p, q, s=s: V(s * .35, -1, 0), [.5, .7, .75, .9, 1, 1, .8, .05], w8, 'HairF', n=36, vs=(.36, .03), lw=.014)      # a second panel behind it closes the gap to the horn
    gr = np.interp(np.linspace(0, 1, 21), [0, .2, .7, 1], [.005, .010, .010, .002]); C.tube(f'SideGold{s}', spline([(s * 2.20, -.34, -.45), (s * 2.245, -.08, -1.0), (s * 2.24, .28, -1.46), (s * 2.27, .84, -2.02), (s * 2.27, 1.42, -2.55), (s * 2.27, 1.95, -3.2)], 21), gr, gr, 'HornGold', w8, 6)
    lock(f'NapeIn{s}', [(s * .84, .95, -.7), (s * .80, 1.05, -1.6), (s * .85, 1.20, -2.8)], .78, .06, lambda p, q, s=s: V(s * .2, -1, 0), [1, 1, .9], HEAD, 'HairBlue', n=10, line=None, vs=(1, .6))
    lock(f'SideIn{s}', [(s * 1.24, .20, .4), (s * 1.18, .50, -.9), (s * 1.18, .95, -2.2), (s * 1.62, 1.75, -3.6), (s * 2.1, 2.3, -6), (s * 2.6, 3.2, -9)], .50, .08, lambda p, q, s=s: V(s * .3, -1, 0), [1, 1, 1, 1, .8, .03], w8, 'HairBlue', n=26, line=None, vs=(1, .06))
# the long back: black on top, blue below. u: 0 centre .. 1 side
def back(s, u, v, off=0.):
    """A point of the back curtain; v: 0 at the crown, 1 at the lowest tip."""
    th = u * 1.72; K = [(0, onhead(V(s * 1.6 * math.sin(th), 1.7 * math.cos(th), 1.7 - .25 * u), .16)), (.09, V(s * 1.74 * math.sin(th), .0 + 1.86 * math.cos(th), .55)), (.22, V(s * (1.90 * math.sin(th) + .05), .15 + 1.82 * math.cos(th) - .0, -1.5)), (.36, V(s * (.34 + 2.03 * u), 2.55 - .85 * u * u, -3.8)), (.54, V(s * (.74 + 2.43 * u), 4.05 - 1.3 * u * u, -6.6)), (.76, V(s * (1.04 + 3.38 * u), 6.1 - 1.8 * u * u, -10.0)), (1, V(s * (1.28 + 4.57 * u), 7.7 - 2.5 * u * u, -14.2))]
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
    uv = np.array([(.02 + (u_ + .03) * 1.05, 1 - v * e) for v in np.linspace(0, 1, nv_) for u_, e in zip(uu, ee)]); C.add(f'Back{S}', np.r_[A_, B_], F, 'Hair', sheet, np.r_[uv, uv], 'hair', .016)
    # a slim lock hangs free beside the sheet and flicks out at its tip; thin loose ones lie over the seams
    for k, (us, e, w, o) in enumerate(((((.90, .98, 1.04, 1.06, 1.02, .97, 1.05), .98, .34, .05)), ((.80, .86, .92, .95, .93, .90, .84), .90, .20, .10), ((.30, .32, .33, .335, .34, .33, .30), .97, .10, .20), ((.02, .03, .05, .06, .05, .03, -.02), .83, .14, .14))):
        L = [back(s, u_, v, o) for u_, v in zip(us, np.linspace(.0 if k < 2 else .34, e, 7))]; lock(f'Free{S}{k}', [q for q, _ in L], w, .07, lambda p, q, L=L: L[min(6, int(round(q * 6)))][1], [.7, 1, 1.05, 1.1, 1, .8, .03], sheet, 'Hair', n=34, lw=.014)
    for i, u0 in enumerate(np.linspace(.08, .90, 9)):          # blue inner layer
        end = np.interp(u0, [0, .3, .6, 1], [.56, .72, .80, .82]) - (.0, .13, .03, .17, .05, .10, .0, .14, .04)[i]; L = [back(s, u0 * (1 - (.30 + .16 * sm(.6, .8, u0)) * (1 - sm(.27, .50, v))), v, -.24) for v in np.linspace(.10, end, 8)]      # at the neck it stays behind the black: from the side no blue shows by the cheek
        lock(f'In{S}{i}', [q for q, _ in L], .60, .06, lambda p, q, L=L: L[min(7, int(round(q * 7)))][1], [.9, 1, 1.05, 1.1, 1.1, 1.05, .8, .04], (lambda P, a=bw(u0), b=W.chain(f'side_{S}', (.1, .8), W.one('head')), k=.92 * sm(.10, .45, u0): mixw(a(P), b(P), k)), 'HairBlue', n=26, lw=.014)
# two braids run round the back of the head and meet under the cameo
for s, S in ((1, 'L'), (-1, 'R')):
    for b_, (K_, n_) in enumerate((([(.66, .126), (.58, .138), (.46, .154), (.26, .174), (.03, .190)], 5), ([(.68, .156), (.60, .168), (.48, .184), (.28, .204), (.05, .216)], 5))):
        L_ = spline([(a, v * 10) for a, v in K_], 60); q = np.array([back(s, a, v / 10, (.12 + .02 * b_))[0] for a, v in L_]); N_ = np.array([back(s, a, v / 10, 0)[1] for a, v in L_]); q = even(q, 60); l = np.linalg.norm(q[-1] - q[0]) / n_
        for i in range(1, n_):
            k = int((i + .5) / n_ * 59); t_ = nrm(q[min(59, k + 2)] - q[max(0, k - 2)]); nn = N_[k]; sd = nrm(np.cross(nn, t_)); sd = sd * np.sign(sd[2]) * (1 if i % 2 else -1); w = .235 * (.8 + .2 * math.sin(math.pi * (i + 1) / (n_ + 1)))
            C.tube(f'Braid{S}{b_}{i}', [q[k] - t_ * l * .95 + sd * .16, q[k] - t_ * l * .25 + sd * .13 + nn * .02, q[k] + t_ * l * .45 + sd * .02 + nn * .02, q[k] + t_ * l * 1.0 - sd * .12 - nn * .03], [.03, w, w * .85, .01], [.03, .075, .07, .01], 'Hair', HEAD, 8, side=sd, line='hair', lw=.018)
# amber drop at the back of the head; it hangs a little below the brim
add_ = C.add; C.add = lambda name, P, *a, **k: add_(name, (np.asarray(P) - V(0, 2.16, .14)) * V(1.22, 1, 1.22) + V(0, 2.20, -.42), *a, **k)
C.ball('DropSet', V(0, 2.16, .14), (.33, .09, .40), 'Bronze', HEAD, line='dark', lw=.014); g_ = np.linspace(-1, 1, 11); GX, GZ = np.meshgrid(g_, g_); K_ = np.sqrt(np.maximum(1e-9, 1 - np.minimum(1, .5 * (GX ** 2 + GZ ** 2)))); QX, QZ = GX * np.sqrt(1 - GZ ** 2 / 2), GZ * np.sqrt(1 - GX ** 2 / 2)
C.add('DropCameo', np.c_[-.225 * QX.ravel(), 2.24 + .05 * np.sqrt(np.maximum(0, 1 - np.minimum(1, QX ** 2 + QZ ** 2))).ravel(), .14 + .295 * QZ.ravel()], grid(11, 11), 'Cameo', HEAD, np.c_[.5 + .5 * QX.ravel(), .5 + .5 * QZ.ravel()], None, centre=V(0, 1.8, .14)); a = np.linspace(0, 2 * np.pi, 33); C.tube('DropRim', np.c_[.245 * np.cos(a), 2.24 + 0 * a, .14 + .315 * np.sin(a)], .035, .035, 'Bronze', HEAD, 6, caps=False, line='dark', lw=.010)
for i in range(12): a = 2 * np.pi * (i + .5) / 12; C.ball(f'DropLeaf{i}', V(.325 * math.cos(a), 2.18, .14 + .40 * math.sin(a)), (.085, .05, .085), 'Bronze', HEAD, 8, 6, line='dark', lw=.011)
C.tube('DropTop', [(0, 2.18, .56), (0, 2.18, .64), (0, 2.18, .74)], [.05, .06, .005], [.03, .04, .005], 'Bronze', HEAD, 8, line='dark', lw=.010)
C.tube('DropCord', [(0, 2.14, -.18), (0, 2.14, -.40)], .03, .03, 'Gold', HEAD, 6); C.ball('DropBead', V(0, 2.14, -.32), .08, 'Blue', HEAD, line='dark', lw=.012); C.tube('Drop', [(0, 2.16, z) for z in np.linspace(-.72, -1.46, 15)], .165 * np.sin(np.linspace(.62, 3.12, 15)) ** .8, .14 * np.sin(np.linspace(.62, 3.12, 15)) ** .8, 'Amber', HEAD, 16, line='dark', lw=.014); C.tube('DropCap', [(0, 2.16, z) for z in (-.42, -.50, -.62, -.76, -.80)], [.03, .055, .10, .145, .15], [.03, .05, .09, .125, .13], 'Silver', HEAD, 14, line='dark', lw=.012)
C.add = add_
# ---------------------------------------------------------------- horns: an angular blade bent twice, its ridge drawn in gold that flares into a star at each bend
def horn(s):
    dn = 1. if s < 0 else 0; m = V(s, 1, 1)
    K = np.array([(1.50, .16, .98 - .06 * dn), (2.04, .44, .80 - .04 * dn), (2.64, 1.02, .24), (2.62, .52, -.13), (2.36, -.24, -.29), (1.86, -.54, -.12), (1.50, -.80, .01), (1.39, -.94, -.10), (1.20, -1.17, -.165), (.95, -1.44, -.255)]) * m
    wd = [.20, .235, .285, .265, .275, .200, .190, .095, .070, .003]; n = 49; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; t = np.sort(np.r_[np.linspace(0, L[-1], n - 6), L[2], L[4], L[2] - .06, L[2] + .06, L[4] - .06, L[4] + .06]); H = np.stack([np.interp(t, L, K[:, q]) for q in range(3)], 1); W_ = np.interp(t, L, wd)
    for _ in range(1): H[1:-1] = (H[:-2] + 2 * H[1:-1] + H[2:]) / 4
    T = np.gradient(H, axis=0)
    for _ in range(1): T[1:-1] = (T[:-2] + 2 * T[1:-1] + T[2:]) / 4
    T = nrm(T); f_ = sm(L[2] * .9, L[4], t)[:, None]; z = nrm(V(-s * .25, -.55, .80) * (1 - f_) + V(0, 0, 1.) * f_); up = nrm(z - T * np.sum(z * T, 1, keepdims=True)); o = np.cross(T, up); o *= np.sign(np.sum(o * V(s, -.6, 0), 1, keepdims=True))
    rd = np.interp(t, L, [.30, .30, .25, .30, .42, .48, .60, .60, .5, .5])       # how high the ridge runs on the face of the blade
    pt = lambda a, b, off=0.: H + up * (W_ * a)[:, None] + o * (W_ * b + off * np.clip(W_ / .10, 0, 1))[:, None]; bend = lambda q: np.exp(-((t - L[q]) / .13) ** 2)
    rise = sm(L[3], L[2], t); chip = 1 + rise * (.05 * np.sin(t * 7.) + .05 * np.sin(t * 13.)) + .22 * np.exp(-((t - L[2]) / .09) ** 2) + .30 * np.exp(-((t - L[4]) / .07) ** 2) - sum(.13 * np.exp(-((t - q * L[2]) / .05) ** 2) for q in (.62, .90, 1.32)); ring = [pt(1., .04), pt(rd, .60), pt(-.68 + .10 * rise, .46), pt(-1. * chip, .0), pt(-.5, -.40), pt(.55, -.40)]; P = np.stack(ring + ring[:1], 1).reshape(-1, 3)
    C.add(f'Horn{s}', P, grid(7, n) + [tuple(range(6)), tuple(range((n - 1) * 7, (n - 1) * 7 + 6))[::-1]], 'Horn', HEAD, line='dark', lw=.020)
    def facet(name, a, b, mat, i0=0, i1=n): q = np.stack([a, b], 1)[i0:i1]; out = np.repeat(o[i0:i1], 2, 0); C.add(name + str(s), q.reshape(-1, 3), grid(2, i1 - i0, flip=s < 0), mat, HEAD, None, None, nor=out, fix=False); C.add(name + 'b' + str(s), q.reshape(-1, 3), grid(2, i1 - i0, flip=s > 0), mat, HEAD, None, None, nor=out, fix=False)
    C.tube(f'HornPoint{s}', [H[-4], H[-1], H[-1] + T[-1] * .045], [.028, .026, .001], [.028, .026, .001], 'Ink2', HEAD, 6)
    k5 = int(np.argmin(np.abs(t - L[5]))); k7 = int(np.argmin(np.abs(t - L[8])))
    k3 = int(np.argmin(np.abs(t - L[3]))); facet('HornTop', pt(.96, .09, .010), pt(rd + .02, .61, .010), 'HornTop', k3); facet('HornPlate', pt(.96, .09, .010), pt(rd + .02, .61, .010), 'HornFace', 0, k3 + 1); k6 = int(np.argmin(np.abs(t - L[6]))) + 1; facet('HornFace', pt(rd - .02, .61, .010), pt(-.64 + .10 * rise, .48, .010), 'HornFace', 0, k6 + 1); facet('HornFore', pt(rd - .02, .61, .010), pt(-.64, .48, .010), 'HornTip', k6); facet('HornCrest', pt(.97, .10, .016), pt(rd + .03, .60, .016), 'HornLight', k5 + 2, k6 + 2)
    g = pt(rd, .62, .012); r = .015 + .040 * bend(4) + .045 * bend(2); e = np.minimum(1, (t[-1] - t) / .5) * np.minimum(1, .3 + t / .5); e = e * np.clip((t[k6] - t) / .25, .15, 1); C.tube(f'HornGold{s}', g[1:k6 + 1], (r * e)[1:k6 + 1], (r * e)[1:k6 + 1] * .6, 'HornGold', HEAD, 6)
    for q, l in ((4, .34), (2, .42)):       # the star: a point runs down over the face from the bend, a shorter one up
        i = int(np.argmin(np.abs(t - L[q]))); a = g[i]; b = pt(-.64, .50, .012)[i]; C.tube(f'HornStar{q}{s}', [a + up[i] * .05, a, a * .74 + b * .26, a * .40 + b * .60], [.012, .066, .030, .003], [.008, .030, .012, .003], 'HornGold', HEAD, 6, side=T[i])
        if q == 2:       # fine cracks run from the upper star over the plate towards the hair
            for j, (di, m_) in enumerate(((-2, .80), (3, .85))): c = pt(.80, .16, .014)[i + di]; C.tube(f'HornVein{j}{s}', [a, a * .55 + c * .45 + T[i] * .05, a * (1 - m_) + c * m_], [.034, .020, .003], [.012, .010, .003], 'HornGold', HEAD, 5)
    for j, q in ():       # grooves cut across the plate, and a chip in the rim beside each
        i = int(np.argmin(np.abs(t - q * L[2]))); C.tube(f'HornCut{j}{s}', [pt(.90, .14, .012)[i], pt(.30, .40, .012)[min(n - 1, i + 1)], pt(rd + .10, .57, .012)[i + 2]], [.020, .013, .003], [.006, .006, .003], 'HornTip', HEAD, 5)
    i = int(np.argmin(np.abs(t - L[4]))); q0, q1, q2 = pt(rd - .10, .60, .013), pt(-.30, .55, .013), pt(-.62, .49, .013); C.tube(f'HornGleam{s}', [q0[i + 1], q1[i + 1], q2[i]], [.050, .032, .006], [.004, .004, .004], 'HornTop', HEAD, 4, side=T[i])
    c = pt(.94, .10, .014)[k3]; a = g[k3]; C.tube(f'HornSeam{s}', [a, a * .5 + c * .5, c], [.013, .009, .006], [.010, .008, .006], 'HornGold', HEAD, 5)
for s in (-1, 1): horn(s)
def clasp(s):
    """The silver clasp that holds the horn in the hair: a band across its root, a scroll at each end and pointed leaves behind."""
    dn = .08 if s < 0 else 0; o = V(s * 2.16, .36, .86 - dn * .5); a = nrm(V(s * .05, .86, .50)); b = nrm(V(-s * .45, -.45, .80)); b = nrm(b - a * (a @ b)); n = np.cross(a, b); n = n * np.sign(n @ V(s, 0, 0)); f = lambda x, y, z=0.: o + (a * x + b * y) * .80 + n * z
    C.tube(f'ClaspBand{s}', [f(-.26, .0, .05), f(-.10, .10, .13), f(.08, .11, .13), f(.25, .03, .05)], [.07, .10, .10, .07], [.045, .055, .055, .045], 'Pewter', HEAD, 8, side=b, line='dark', lw=.012)
    for q in (-1, 1):
        g = np.linspace(0, 1.35 * 2 * np.pi, 26); r = .20 * (1 - .74 * g / g[-1]); x0, y0 = q * .33, -.02; C.tube(f'ClaspScroll{s}{q}', np.array([f(x0 + q * r_ * math.cos(g_ + .6), y0 - r_ * math.sin(g_ + .6), .06 + .05 * g_ / g[-1]) for g_, r_ in zip(g, r)]), np.linspace(.050, .034, 26), np.linspace(.050, .040, 26), 'Pewter', HEAD, 7, line='dark', lw=.010)
        for j, (x1, y1, x2, y2, w) in enumerate(((.34, -.24, .26, -.50, .07), (.50, -.16, .60, -.30, .045))): C.tube(f'ClaspTail{s}{q}{j}', [f(q * .30, -.08, .02), f(q * x1, y1, .03), f(q * x2, y2, .0)], [.03, w, .003], [.02, .025, .003], 'Pewter', HEAD, 6, side=n, line='dark', lw=.008)
    for j, (x1, y1, w) in enumerate(((-.22, .46, .115), (.04, .40, .10), (-.40, .30, .07))): C.tube(f'ClaspLeaf{s}{j}', [f(x1 * .4, .04, .03), f(x1 * .85, y1 * .55, .06), f(x1, y1, .0)], [.03, w, .003], [.02, .028, .003], 'Pewter', HEAD, 6, side=a, line='dark', lw=.008)
for s in (-1, 1): clasp(s)
# the far corner of the jaw turns away from the light
def jawshade(s, k, mat, d):
    out = []
    for row in FACE_P[(zz < -.80) & (zz > -1.425)]:
        h = row[nu // 2:] if s > 0 else row[:nu // 2 + 1][::-1]; z = row[0, 2]; ye = h[-1, 1]; yy = np.linspace(ye - .001 - min(k * np.clip((-.86 - z) / .52, 0, 1) ** .8, .72 * (ye - h[:, 1].min())), ye, 6); od = np.argsort(h[:, 1]); out.append(np.c_[np.interp(yy, h[od, 1], h[od, 0]) + s * d, yy, np.full(6, z - .002)])
    C.add(f'JawShade{mat}{s}', np.vstack(out), grid(6, len(out)), mat, HEAD, None, None, centre=V(0, -.3, -1))
for s in (-1, 1): [jawshade(s, .90 - .055 * q, f'Jaw{q}', .003 + .0015 * q) for q in range(7)]

# ================================================================ hat
HO = V(0, .16, 1.54)
def hat(x, y, h=0.):
    """Flat hat plan (x, y seen from above, h up) -> model. The brim tips up at her left and at the front."""
    x, y, h = np.broadcast_arrays(*map(lambda q: np.asarray(q, float), (x, y, h))); r = np.hypot(x / 6.5, y / 5.2); y = y * (1 - np.where(y < 0, .05, .04) * sm(.35, .9, r)); g = np.arctan2(x, -y); c = np.cos(g); drop = (.52 - .60 * c + .20 * c * c) * np.maximum(0, (r - .27) / .73) ** 1.35
    n = nrm(V(-.150, .10, 1)); q = np.stack([x, y, .20 + (.165 + .10 * sm(.1, .8, r) * np.maximum(0, c)) * x + sm(.35, .8, r) * (.12 * np.minimum(0, c) + .98 * np.maximum(0, c) - .76 * np.maximum(0, c) ** 2) + .20 * np.cos(2 * g) * np.maximum(0, r - .3) ** 2 + (.22 * sm(.35, .74, r) - 4.7 * (np.sqrt(np.maximum(0, r - .70) ** 2 + .006) - .0775)) * np.maximum(0, c) ** 2 - drop], -1) + n * h[..., None]; a = math.radians(3.2); return HO + np.stack([q[..., 0], q[..., 1] * math.cos(a) + q[..., 2] * math.sin(a), q[..., 2] * math.cos(a) - q[..., 1] * math.sin(a)], -1)      # the whole hat leans back
ra = np.array([.235, .33, .40, .48, .56, .64, .72, .80, .87, .93, .97, 1.0]); ta = np.linspace(0, 2 * np.pi, 97); X = (ra[:, None] * 6.5 * np.sin(ta)).ravel(); Y = (-(ra[:, None] ** .93) * 5.2 * np.cos(ta)).ravel()
C.add('BrimTop', hat(X, Y, .05), grid(97, 12, flip=True), 'Brim', HEAD, uvbox(nb, X, -Y), 'soft', .026, nor=np.tile(nrm(V(-.145, .1, 1)), (len(X), 1)) * .75 + np.c_[np.sin(np.tile(ta, 12)), -np.cos(np.tile(ta, 12)), np.zeros(len(X))] * .15, fix=False)
C.add('BrimUnder', hat(X, Y, -.03), grid(97, 12), 'Under', HEAD, uvbox(ub, X, -Y), 'dark', .03, nor=np.tile(V(0, 0, -1.), (len(X), 1)), fix=False)
EDG = np.c_[-6.5 * np.sin(ta), 5.2 * np.cos(ta)]; C.tube('BrimEdge', hat(EDG[:, 0], EDG[:, 1], .01), .055, .055, 'White', HEAD, 6, caps=False)
prof = [(1.95, .0), (1.94, .12), (1.92, .34), (1.89, .74), (1.87, .80), (1.82, 1.0), (1.69, 1.20), (1.46, 1.52), (1.11, 1.80), (.67, 1.99), (.25, 2.05), (.0, 2.05)]; th = np.linspace(0, 2 * np.pi, 65); P = []; uv = []; Lp = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]
for (r, h), l in zip(prof, Lp): P.append(hat(r * np.sin(th) * 1.0, -r * np.cos(th) * 1.02, h)); uv += [(t / np.pi / 2, np.interp(l, [0, Lp[3], Lp[-1]], [.02, .40, 1])) for t in th]
C.add('Crown', np.vstack(P), grid(65, len(prof)), 'Crown', HEAD, uv, 'dark', .035)
def flower(name, o, n, r, blue, w8=HEAD, petals=5, open_=.42, spin=0., line='dark', floor=None):
    """An anemone: cupped petals around a pearl heart with a ring of seeds. n: where it looks."""
    n = nrm(n); a = nrm(np.cross(n, V(.2, .1, 1.))); b = np.cross(n, a); o = V(*o); nu_, nv_ = 9, 8; slim = (5 / petals) ** .75
    for i in range(petals):
        g = spin + 2 * np.pi * i / petals + .07 * math.sin(i * 2.3); d = a * math.cos(g) + b * math.sin(g); e = -a * math.sin(g) + b * math.cos(g); P = []; uv = []; ph = i * 1.7
        for v in np.linspace(0, 1, nv_):
            for u in np.linspace(-1, 1, nu_): wd = r * .47 * slim * (.18 + .82 * sm(0, .66, v)) * math.sqrt(max(.03, 1 - max(0, (v - .62) / .38) ** 2.4)); rad = r * (.10 + .95 * v * (1 - .12 * u * u * v - .06 * math.exp(-(u / .16) ** 2) * v - .025 * math.cos(u * 6.5 + ph) * v * v)); lift = r * (open_ * v ** 1.6 + .16 * u * u * v + .05 * math.sin(u * 5 + ph) * v + .035 * (i % 2)); P.append(o + d * rad + e * u * wd + n * lift); uv.append((.5 + .5 * u, v))
        P = np.array(P)
        if floor: P[:, 2] = np.maximum(P[:, 2], floor(P))
        C.add(f'{name}P{i}', P, grid(nu_, nv_), 'PetalNavy' if name in ('HipR', 'HipS') else 'PetalBlue' if blue else 'PetalBlack', w8, uv, line, .016, fix=False)
    C.ball(name + 'Heart', o + n * r * .17, r * .205, 'Moon', w8, 14, 9, line='soft', lw=.012)
    for i in range(16 if blue else 0): g = 2 * np.pi * i / 16; C.ball(f'{name}S{i}', o + (a * math.cos(g) + b * math.sin(g)) * r * .275 + n * r * .16, r * .046, 'Pearl', w8, 6, 5)
over = lambda P: hat(P[:, 0] - HO[0], P[:, 1] - HO[1], .10)[:, 2]; at = lambda x, y, h: hat(np.array(x), np.array(y), np.array(h))
flower('HatA', at(-1.75, -1.35, .55), V(-.55, -.80, .22), 1.30, True, petals=8, spin=.3, floor=over); flower('HatB', at(-.60, -1.98, .55), V(-.15, -1, .20), .74, False, spin=.8, floor=over); flower('HatC', at(-2.05, .05, .55), V(-1, -.1, .15), .66, False, floor=over); flower('HatD', at(-1.55, 1.55, .5), V(-.75, .7, .12), .68, False, spin=.5, floor=over); flower('HatE', at(-1.95, -.75, 1.35), V(-.85, -.45, .5), .60, False, open_=.6, spin=.2, floor=over)
flower('HatF', at(-1.10, -1.25, 1.35), V(-.10, -.85, .50), .66, False, open_=.75, spin=.5, floor=over)
o = at(-2.15, -1.45, 1.0); C.tube('HatStem', [o, o + V(-.10, -.05, .45), o + V(-.02, -.08, .85)], .03, .03, 'Horn', HEAD, 6)
for i in range(5): g = 2 * np.pi * i / 5; q = V(math.cos(g), math.sin(g), 0); b = o + V(-.02, -.08, .80); C.tube(f'HatBud{i}', [b, b + q * .13 + V(0, 0, .13), b + q * .17 + V(0, 0, .28), b + q * .09 + V(0, 0, .40)], [.05, .12, .13, .04], [.03, .05, .04, .02], 'Blue', HEAD, 8, side=np.cross(q, V(0, 0, 1)), line='dark', lw=.012)
