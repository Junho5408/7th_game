# face, hair, horns and hat (run inside build.py)
HC, HR = V(0, -.02, 1.02), V(1.60, 1.72, 1.74)                     # skull
nu, nv = 81, 110; ZT, ZB = 2.0, -1.42
zz = np.linspace(0, 1, nv); zz = ZB + (ZT - ZB) * np.interp(zz, [0, .36, .74, 1], [0, (-.35 - ZB) / (ZT - ZB), (.55 - ZB) / (ZT - ZB), 1])
FT = table([(2.0, 1.10, -.90, .15), (1.4, 1.30, -1.22, .15), (.8, 1.39, -1.36, .15), (.45, 1.385, -1.36, .15), (.1, 1.34, -1.31, .15), (-.2, 1.26, -1.34, .15), (-.45, 1.13, -1.365, .12), (-.65, .985, -1.385, .05), (-.85, .81, -1.39, -.12), (-1.0, .655, -1.345, -.32), (-1.12, .51, -1.29, -.52), (-1.24, .345, -1.24, -.74), (-1.33, .20, -1.20, -.88), (-1.39, .10, -1.14, -.98), (-1.42, .03, -1.08, -1.04)])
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
UP = [(-.335, -.080), (-.27, -.005), (-.14, .048), (.03, .066), (.19, .054), (.30, .008), (.36, -.035)]; SHUT = [(-.36, -.10), (-.26, -.155), (-.12, -.195), (.05, -.21), (.20, -.185), (.32, -.115), (.42, -.02)]; HAPPY = [(-.36, -.12), (-.24, -.02), (-.08, .045), (.06, .055), (.20, .02), (.32, -.06), (.42, -.14)]
cv = lambda L, x: (lambda q: np.interp(x, q[:, 0], q[:, 1]))(spline(L, 200))
for s in (-1, 1):
    ax = np.linspace(-.40, .57, 38); top = cv([(-.42, .05), (-.27, .155), (-.10, .215), (.08, .215), (.25, .185), (.46, .15), (.60, .13)], ax); on = lambda a, z, off: np.c_[s * (.765 + a), skin(s * (.765 + a), .28 + z) - off, .28 + z]; nz = 11
    def roll(bot, off): return np.vstack([on(ax, top * (1 - k) + bot * k, off if k else .002) for k in np.linspace(0, 1, nz)])
    base = np.vstack([on(ax, top, -.02)] * nz); bl, jo = roll(cv(SHUT + [(.60, .02)], ax) - .03, .016), roll(cv([(-.42, -.2), (0, -.24), (.46, -.16), (.60, -.06)], ax) - .02, .016)
    C.add(f'Lid{s}', base, grid(38, nz), 'Lid', HEAD, uvbox(fb, bl[:, 0], bl[:, 2]), nor=prox(bl), morph=dict(blink=bl, joy=jo), fix=False)
    T = np.linspace(0, 1, 26); lx = np.interp(T, [0, 1], [-.335, .43]); wd = np.interp(T, [0, .25, .6, .88, 1], [.05, .5, 1, .95, .12])
    def ledge(z, thick): return np.concatenate([on(lx, z + a * wd * thick, b) + V(s * d, 0, 0) * wd[:, None] for a, b, d in ((.8, -.02, 0), (1.0, .062, .018), (-.15, .050, .012), (-.7, -.02, 0))])
    lash = ledge(cv(UP + [(.45, .02)], lx) + .012, .024); C.add(f'Lash{s}', lash, grid(26, 4), 'Lash', HEAD, morph=dict(blink=ledge(cv(SHUT, lx), .020), joy=ledge(cv(HAPPY, lx), .024)))
q = np.linspace(-1, 1, 21)
def mouth(o, off): return np.vstack([np.c_[q * .15, skin(q * .15, -.793 - o * k * np.sqrt(np.maximum(0, 1 - q * q))) - off, -.793 - o * k * np.sqrt(np.maximum(0, 1 - q * q))] for k in np.linspace(0, 1, 6)])
C.add('MouthHole', mouth(.0, -.02), grid(21, 6), 'MouthIn', HEAD, morph=dict(mouth_open=mouth(.15, .012)))
# jaw underside, ears, neck
kk = [j for j in range(nv) if zz[j] < -.40][::-1]; F_ = FACE_P.reshape(-1, 3); E0 = F_[[j * nu for j in kk] + list(range(1, nu - 1)) + [j * nu + nu - 1 for j in kk[::-1]]]; J = []
for t in np.linspace(0, 1, 8): a = E0 * (1 - t) + np.c_[E0[:, 0] * .4, np.full(len(E0), .0), np.full(len(E0), -1.15)] * t; a[:, 2] += .10 * np.sin(t * np.pi); J.append(a)
C.add('Jaw', np.vstack(J), grid(len(E0), 8), 'Skin', HEAD, centre=V(0, .2, 0))
for s in (-1, 1): C.ball(f'Ear{s}', V(s * 1.36, .12, -.02), (.10, .20, .33), 'Skin', HEAD, line='skin', lw=.012); C.ball(f'Stud{s}', V(s * 1.40, -.06, -.42), .085, 'Pearl', HEAD, line='soft', lw=.012)
neckw = W.ladder(V(0, 0, 1), ['chest', ((-2.6, -2.1), 'neck'), ((-1.75, -1.15), 'head')])
a = np.linspace(0, 2 * np.pi, 41); P = []; L_ = [(-3.0, 1.15), (-2.65, .84), (-2.35, .68), (-2.0, .60), (-1.6, .57), (-1.42, .575)]
for z, r in L_: P += [(r * math.cos(t), .30 - .12 * (z + 2.6) / 2 + r * .95 * math.sin(t), z - (.10 * math.sin(t) if z > -1.7 else 0)) for t in a]
C.add('NeckCloth', P, grid(41, len(L_)), 'Glove', neckw, np.c_[np.tile(a / np.pi / 2 * 2 + .15, len(L_)), np.repeat([.4, .5, .58, .66, .74, .8], 41)], 'dark', .02)
C.tube('NeckSkin', [(0, .24, -1.7), (0, .18, -1.2), (0, .2, -.5)], [.44, .40, .5], [.42, .40, .5], 'SkinDim', neckw, 24)

# ---------------------------------------------------------------- hair
def onhead(p, off=0.):
    q = (np.asarray(p, float) - HC) / (HR + off); return HC + q / np.linalg.norm(q) * (HR + off)
def outhead(p, s=0):
    q = (np.asarray(p) - HC) / HR ** 2; q[2] *= 1 if p[2] > HC[2] else max(0, 1 - (HC[2] - p[2]) / 1.4); return nrm(q)
CNT = [0]
def lock(name, pts, w, th, out=outhead, prof=None, w8=HEAD, mat='Hair', n=20, hug=None, lw=.014, vs=(1, 0), line='hair', k=8):
    P = spline(pts, n)
    if hug is not None:
        for i, p in enumerate(P):
            if np.linalg.norm((p - HC) / (HR + hug)) < 1 or p[2] > -.1: P[i] = onhead(p, hug) if np.linalg.norm((p - HC) / (HR + hug)) < 1 else p
        for _ in range(2): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    Q, F, uv = strand(P, w, th, out, prof, k=k); CNT[0] += 1; c = CNT[0] % 4; uv = np.c_[c + .06 + uv[:, 0] * .88, vs[0] + (vs[1] - vs[0]) * uv[:, 1]] * V(.25, 1)
    F += [tuple(range(k)), tuple(range((n - 1) * (k + 1), (n - 1) * (k + 1) + k))[::-1]]; return C.add(name, Q, F, mat, w8, uv, line, lw, centre=None)
# skull cap under the hat
aa, bb_ = np.linspace(0, 2 * np.pi, 49), np.linspace(0, 1, 16); P = []; uv = []
for b in bb_:
    for t in aa:
        front = math.cos(t); lo = np.interp(front, [-1, -.2, .45, 1], [-1.9, -1.3, .85, 1.2]); z = lo + (2.66 - lo) * b; r = math.sqrt(max(0, 1 - min(1, max(0, (z - HC[2]) / (HR[2] + .02))) ** 2)); k = 1 - .10 * sm(.2, -1.8, z); P.append((HC[0] + (HR[0] + .03) * r * k * math.sin(t), HC[1] - (HR[1] + .03) * r * k * front, z)); uv.append((t / np.pi / 2 * 3, .55 + .45 * b))
C.add('Cap', P, grid(49, 16), 'Hair', HEAD, uv, 'hair', .014)
def ff(L, hug=.10):       # one smooth curve: on the head above, falling back towards the brow below. Only the depth is computed, so strands stay as drawn
    r = HR + hug; return [V(x, HC[1] - r[1] * math.sqrt(max(.05, 1 - (x / r[0]) ** 2 - (max(0, z - HC[2]) / r[2]) ** 2)) * (1 - .17 * sm(1.1, .1, z)), z) for x, z in L]
FR = [('A', [(.12, 1.36), (-.04, 1.02), (-.16, .70), (-.28, .42), (-.46, .14)], .16), ('A2', [(-.10, 1.36), (-.34, 1.0), (-.50, .72), (-.62, .52), (-.78, .36)], .15), ('B', [(.20, 1.36), (.10, 1.02), (.0, .72), (-.10, .46), (-.24, .20)], .12), ('C', [(.30, 1.36), (.22, 1.06), (.10, .80), (-.02, .58), (-.17, .38)], .085), ('D', [(-.50, 1.34), (-.76, 1.0), (-.92, .72), (-1.0, .50), (-1.02, .22)], .13), ('D2', [(-.42, 1.34), (-.66, 1.02), (-.74, .78), (-.74, .64), (-.70, .50)], .08), ('E', [(-.62, 1.34), (-.84, 1.08), (-1.0, .90), (-1.12, .70), (-1.18, .46)], .075), ('E2', [(.82, 1.34), (1.0, 1.08), (1.12, .90), (1.19, .70), (1.23, .48)], .075), ('F', [(.66, 1.34), (.78, 1.06), (.90, .82), (1.0, .62), (1.10, .42)], .11), ('F2', [(.50, 1.36), (.58, 1.10), (.64, .88), (.76, .70), (.92, .58)], .075), ('F3', [(.40, 1.36), (.40, 1.12), (.38, .90), (.43, .70), (.55, .56)], .07)]
for i, (n, L, w) in enumerate(FR): lock('Bang' + n, ff(L, .07 + .020 * (len(FR) - i)), w, .05, prof=[1.5, 1.3, 1.02, .72, .40, .02], n=26, vs=(.58, .05), lw=.011)
# hair in front of the ears: a wide flat lock each side with a thin one beside it, falling behind the shoulders
for s in (-1, 1):
    R.chain(f'side_{"L" if s > 0 else "R"}', [V(s * 1.55, -.45, -.4), V(s * 1.62, -.25, -2.0), V(s * 1.85, .6, -3.8), V(s * 2.2, 2.0, -6.2), V(s * 2.5, 3.2, -8.8)], 'head', kind='side')
    w8 = W.chain(f'side_{"L" if s > 0 else "R"}', (.0, .7), W.one('head'))
    lock(f'Side{s}', [(s * 1.42, -.62, 1.2), (s * 1.50, -.72, .6), (s * 1.52, -.55, -.5), (s * 1.50, -.20, -1.9), (s * 1.75, .70, -3.4), (s * 2.10, 1.75, -5.6), (s * 2.35, 2.5, -7.8)], .42, .16, lambda p, q, s=s: V(s, -.5, 0), [.8, 1, 1, .95, .85, .7, .02], w8, n=30, lw=.016)
    lock(f'Side2{s}', [(s * 1.22, -.98, 1.2), (s * 1.26, -1.10, .7), (s * 1.22, -1.08, -.2), (s * 1.14, -.92, -1.2), (s * 1.30, -.40, -2.3), (s * 1.5, .2, -3.4)], .11, .06, lambda p, q, s=s: V(s, -1, 0), [.8, 1, 1, .8, .5, .02], w8, n=26, vs=(.9, .1))
    lock(f'SideIn{s}', [(s * 1.32, -.05, .4), (s * 1.20, .05, -.9), (s * 1.12, .25, -2.2), (s * 1.55, 1.15, -3.6), (s * 2.1, 2.2, -6), (s * 2.6, 3.2, -9)], .50, .08, lambda p, q, s=s: V(s * .3, -1, 0), [1, 1, 1, 1, .9, .3], w8, 'HairBlue', n=26, line=None, vs=(1, .35))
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
    for i, (u0, end, w) in enumerate(((.05, .66, .66), (.20, .88, .76), (.37, .74, .74), (.54, 1.0, .84), (.72, .82, .78), (.88, .98, .80), (1.03, .86, .66))):     # outer layer: broad curved locks that part into points
        full = end; end = end * .88; vs_ = np.linspace(0, end, 11); L = [back(s, min(1.08, u0 + (.05 * math.sin(i * 2.1) * math.sin(v / end * 3.1) + .07 * (1 if i % 3 else -1) * max(0, v / end - .6)) * v), v, .05 + .09 * (i % 2)) for v in vs_]
        lock(f'Back{S}{i}', [q for q, _ in L], w, .15, lambda p, q, L=L: L[min(10, int(round(q * 10)))][1], [.45, .74, .84, .92, .98, 1.0, 1.0, .96, .86, .66, .16], bw(min(1, u0)), n=38, lw=.022)
        for j, (du, e, ww) in enumerate(((.0, 1.0, .58), (.065, .84, .34), (-.055, .90, .28))):      # the tip parts into thin strands of different length
            e = min(1.03, full * e + .03 * ((i * 5 + j * 3) % 4 - 1.5)); L = [back(s, min(1.12, u0 + (du - (.14 if i == 0 and j == 2 else 0)) * (.6 + v) ), v, .13 + .05 * j) for v in np.linspace(end * .62, e, 9)]; lock(f'Tip{S}{i}{j}', [q for q, _ in L], ww, .07, lambda p, q, L=L: L[min(8, int(round(q * 8)))][1], [.1, .7, 1, 1, 1, .97, .85, .60, .12], bw(min(1, u0)), n=18, vs=(.45, .05), lw=.016)
    for i, (u0, a, e, w) in enumerate(((.12, .35, .76, .26), (.45, .40, .90, .30), (.80, .38, .92, .30))):     # narrower ones on top
        L = [back(s, u0 + .05 * math.sin(v * 6 + i), v, .22) for v in np.linspace(a, e, 8)]; lock(f'Over{S}{i}', [q for q, _ in L], w, .10, lambda p, q, L=L: L[min(7, int(round(q * 7)))][1], [.05, .8, 1, 1, .9, .7, .4, .02], bw(min(1, u0)), n=24, vs=(.6, .05), lw=.018)
    for i, u0 in enumerate(np.linspace(.08, 1.0, 9)):          # blue inner layer
        end = np.interp(u0, [0, .3, .6, 1], [.66, .80, .93, .95]) - (.0, .13, .03, .17, .05, .10, .0, .14, .04)[i]; L = [back(s, u0, v, -.24) for v in np.linspace(.10, end, 8)]
        lock(f'In{S}{i}', [q for q, _ in L], .60, .06, lambda p, q, L=L: L[min(7, int(round(q * 7)))][1], [.9, 1, 1.05, 1.1, 1.0, .75, .45, .05], bw(u0), 'HairBlue', n=26, lw=.014)
# amber drop at the back of the head
C.ball('DropKnot', V(0, 1.98, .62), (.34, .20, .26), 'Black', HEAD, line='dark', lw=.016); C.ball('DropSet', V(0, 2.16, .62), (.15, .08, .17), 'Pearl', HEAD, line='dark', lw=.014)
for s in (-1, 1): C.tube(f'DropWing{s}', [(0, 2.12, .60), (s * .45, 2.02, .66), (s * .95, 1.75, .92)], [.05, .06, .02], [.04, .04, .02], 'Gold', HEAD, 6, line='dark', lw=.010)
C.tube('DropCord', [(0, 2.05, .35), (0, 2.12, -.35)], .03, .03, 'Gold', HEAD, 6); C.ball('DropBead', V(0, 2.12, -.35), .08, 'Blue', HEAD, line='dark', lw=.012); C.tube('Drop', [(0, 2.13, -.45), (0, 2.14, -.62), (0, 2.14, -.95), (0, 2.14, -1.2), (0, 2.14, -1.35)], [.03, .09, .16, .12, .02], [.03, .08, .13, .10, .02], 'Amber', HEAD, 12, line='dark', lw=.014); C.tube('DropCap', [(0, 2.13, -.42), (0, 2.135, -.60), (0, 2.135, -.72)], [.05, .11, .15], [.05, .10, .12], 'Gold', HEAD, 10, line='dark', lw=.012)
# ---------------------------------------------------------------- horns: a hooked blade that hugs the temple
for s in (-1, 1):
    m = V(s, 1, 1); H = spline(np.array([(2.05, 1.05, 1.15), (2.42, .80, .78), (2.48, .25, .22), (2.20, -.40, -.06), (1.78, -1.04, .0), (1.38, -1.47, .03), (1.16, -1.66, -.04), (1.10, -1.66, -.26)]) * m, 40); w = [.10, .36, .43, .26, .125, .09, .06, .008]; T = nrm(np.gradient(H, axis=0)); side = np.tile(V(0, 0, 1.), (40, 1))
    C.tube(f'Horn{s}', H, w, np.array(w) * .55, 'Black', HEAD, 12, side=side, p=4.5, line='dark', lw=.022, uv=np.c_[np.tile(np.linspace(0, 1, 13), 40) * .5 + .3, np.repeat(np.linspace(.1, .8, 40), 13)])
    C.tube(f'HornSpur{s}', np.array([(2.35, .30, .10), (2.58, .10, -.12), (2.46, -.10, -.36), (2.32, -.25, -.55)]) * m, [.30, .26, .12, .01], [.14, .12, .07, .01], 'Black', HEAD, 8, side=V(0, 1, .3), line='dark', lw=.02); C.tube(f'HornTip{s}', np.array([(2.45, .55, .55), (2.70, .62, .78), (2.86, .72, 1.12)]) * m, [.22, .13, .01], [.12, .08, .01], 'Black', HEAD, 8, line='dark', lw=.02)
    C.tube(f'HornGold{s}', (H[6:36] + (V(s * .23, -.05, .05) * np.interp(np.arange(6, 36), [6, 14, 24, 35], [.55, .98, .56, .2])[:, None])), .022, .022, 'Gold', HEAD, 5)
    a = np.linspace(0, 9, 40); C.tube(f'HornCurl{s}', np.c_[s * (1.98 + .02 * a), .95 + .22 * (1 - a / 11) * np.cos(a), 1.28 + .22 * (1 - a / 11) * np.sin(a)], .055, .055, 'Silver', HEAD, 6, line='dark', lw=.014)

# ================================================================ hat
HO = V(0, .16, 1.42)
def hat(x, y, h=0.):
    """Flat hat plan (x, y seen from above, h up) -> model. The brim tips up at her left and at the front."""
    x, y, h = np.broadcast_arrays(*map(lambda q: np.asarray(q, float), (x, y, h))); r = np.hypot(x / 6.5, y / 5.2); g = np.arctan2(x, -y); c = np.cos(g); drop = (.75 - .75 * c + .15 * c * c) * np.maximum(0, (r - .27) / .73) ** 1.35
    n = nrm(V(-.145, .10, 1)); return HO + np.stack([x, y, .145 * x + .42 * np.cos(2 * g) * np.maximum(0, r - .3) ** 2 - 1.75 * np.maximum(0, r - .62) * np.maximum(0, c) ** 2 - drop], -1) + n * h[..., None]
ra = np.array([.285, .33, .40, .48, .56, .64, .72, .80, .87, .93, .97, 1.0]); ta = np.linspace(0, 2 * np.pi, 97); X = (ra[:, None] * 6.5 * np.sin(ta)).ravel(); Y = (-(ra[:, None] ** .93) * 5.2 * np.cos(ta)).ravel()
C.add('BrimTop', hat(X, Y, .05), grid(97, 12, flip=True), 'Brim', HEAD, uvbox(nb, X, -Y), 'dark', .035, nor=np.tile(nrm(V(-.145, .1, 1)), (len(X), 1)) * .75 + np.c_[np.sin(np.tile(ta, 12)), -np.cos(np.tile(ta, 12)), np.zeros(len(X))] * .15, fix=False)
C.add('BrimUnder', hat(X, Y, -.03), grid(97, 12), 'Under', HEAD, uvbox(ub, X, -Y), 'dark', .03, nor=np.tile(V(0, 0, -1.), (len(X), 1)), fix=False)
EDG = np.c_[6.5 * np.sin(ta), -5.2 * np.cos(ta)]; C.tube('BrimEdge', hat(EDG[:, 0], EDG[:, 1], .01), .055, .055, 'White', HEAD, 6, caps=False)
prof = [(1.95, -.10), (1.94, .12), (1.92, .34), (1.90, .52), (1.87, .60), (1.80, .82), (1.65, 1.12), (1.42, 1.40), (1.08, 1.66), (.65, 1.84), (.25, 1.90), (.0, 1.90)]; th = np.linspace(0, 2 * np.pi, 65); P = []; uv = []; Lp = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]
for (r, h), l in zip(prof, Lp): P.append(hat(r * np.sin(th) * 1.0, -r * np.cos(th) * 1.02, h)); uv += [(t / np.pi / 2, np.interp(l, [0, Lp[3], Lp[-1]], [.02, .40, 1])) for t in th]
C.add('Crown', np.vstack(P), grid(65, len(prof)), 'Crown', HEAD, uv, 'dark', .035)
def flower(name, o, n, r, blue, w8=HEAD, petals=5, open_=.42, spin=0., line='dark', floor=None):
    """An anemone: cupped petals around a pearl heart with a ring of seeds. n: where it looks."""
    n = nrm(n); a = nrm(np.cross(n, V(.2, .1, 1.))); b = np.cross(n, a); o = V(*o); nu_, nv_ = 9, 6
    for i in range(petals):
        g = spin + 2 * np.pi * i / petals + .18 * math.sin(i * 2.3); d = a * math.cos(g) + b * math.sin(g); e = -a * math.sin(g) + b * math.cos(g); P = []; uv = []; ph = i * 1.7
        for v in np.linspace(0, 1, nv_):
            for u in np.linspace(-1, 1, nu_): wd = r * .50 * (.22 + .86 * math.sin(min(1, v * 1.02) * 1.9) ** 1.1) * (1 - .55 * max(0, v - .72) / .28) ; rad = r * (.10 + .95 * v * (1 - .16 * u * u * v - .05 * math.cos(u * 6 + ph) * v)); lift = r * (open_ * v ** 1.6 + .16 * u * u * v + .05 * math.sin(u * 5 + ph) * v + .035 * (i % 2)); P.append(o + d * rad + e * u * wd + n * lift); uv.append((.5 + .5 * u, v))
        P = np.array(P)
        if floor: P[:, 2] = np.maximum(P[:, 2], floor(P))
        C.add(f'{name}P{i}', P, grid(nu_, nv_), 'PetalBlue' if blue else 'PetalBlack', w8, uv, line, .016, fix=False)
    C.ball(name + 'Heart', o + n * r * .16, r * .20, 'Pearl', w8, 12, 8, line='soft', lw=.012)
    for i in range(12): g = 2 * np.pi * i / 12; C.ball(f'{name}S{i}', o + (a * math.cos(g) + b * math.sin(g)) * r * .27 + n * r * .16, r * .035, 'Pearl', w8, 6, 5)
over = lambda P: hat(P[:, 0] - HO[0], P[:, 1] - HO[1], .10)[:, 2]; at = lambda x, y, h: hat(np.array(x), np.array(y), np.array(h))
flower('HatA', at(-1.75, -1.35, .55), V(-.55, -.80, .22), 1.12, True, spin=.3, floor=over); flower('HatB', at(-.60, -1.98, .55), V(-.15, -1, .20), .74, False, spin=.8, floor=over); flower('HatC', at(-2.05, .05, .55), V(-1, -.1, .15), .66, False, floor=over); flower('HatD', at(-1.55, 1.55, .5), V(-.75, .7, .12), .68, False, spin=.5, floor=over); flower('HatE', at(-1.95, -.75, 1.35), V(-.85, -.45, .5), .60, False, open_=.6, spin=.2, floor=over)
flower('HatF', at(-1.10, -1.25, 1.35), V(-.10, -.85, .50), .66, False, open_=.75, spin=.5, floor=over)
o = at(-2.15, -1.45, 1.0); C.tube('HatStem', [o, o + V(-.10, -.05, .45), o + V(-.02, -.08, .85)], .03, .03, 'Black', HEAD, 6)
for i in range(5): g = 2 * np.pi * i / 5; q = V(math.cos(g), math.sin(g), 0); b = o + V(-.02, -.08, .80); C.tube(f'HatBud{i}', [b, b + q * .13 + V(0, 0, .13), b + q * .17 + V(0, 0, .28), b + q * .09 + V(0, 0, .40)], [.05, .12, .13, .04], [.03, .05, .04, .02], 'Blue', HEAD, 8, side=np.cross(q, V(0, 0, 1)), line='dark', lw=.012)
