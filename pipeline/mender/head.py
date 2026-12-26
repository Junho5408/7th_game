# face, ears, hair and goggles (run inside build.py)
HEAD = 'head'; fb = (-1.6, 1.6, -1.6, 1.6)
nu, nv = 89, 116; ZT, ZB = 1.9, -1.372
FT = table([(1.9, 1.36, -1.30, .30, 2), (1.6, 1.42, -1.42, .30, 2), (1.2, 1.46, -1.56, .22, 2.3), (.8, 1.48, -1.62, .16, 2.7), (.4, 1.47, -1.585, .13, 2.85), (.1, 1.43, -1.575, .13, 2.85), (-.2, 1.33, -1.585, .15, 2.75), (-.4, 1.21, -1.60, .16, 2.65), (-.6, 1.085, -1.63, .10, 2.5), (-.76, .980, -1.62, -.02, 2.35), (-.94, .795, -1.575, -.22, 2.15), (-1.03, .675, -1.55, -.36, 2), (-1.12, .545, -1.52, -.55, 2), (-1.21, .405, -1.49, -.82, 2.05), (-1.30, .262, -1.45, -1.08, 2.1), (-1.345, .145, -1.405, -1.22, 2.1), (-1.372, .03, -1.34, -1.30, 2)])
NOSE = table([(.55, 0, .12), (.35, .03, .12), (.2, .055, .11), (.1, .10, .11), (0, .185, .115), (-.09, .295, .13), (-.165, .365, .14), (-.215, .355, .145), (-.28, .30, .14), (-.34, .235, .13), (-.41, .165, .12), (-.5, .085, .11), (-.6, .03, .1), (-.7, 0, .1)])
zz = np.linspace(0, 1, nv); zz = ZB + (ZT - ZB) * np.interp(zz, [0, .30, .72, 1], [0, (-.55 - ZB) / (ZT - ZB), (.55 - ZB) / (ZT - ZB), 1]); u = np.linspace(-1, 1, nu); P = []
for z in zz:
    w, yf, ye, pw = FT(np.array([z]))[0]; t = u * np.pi / 2; n = 2 / pw; s = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** n; c = np.abs(np.cos(t)) ** n; x = w * s; y = ye + (yf - ye) * c; ax = np.abs(x); d, sg = NOSE(np.array([z]))[0]; y -= d * np.exp(-(ax / sg) ** 1.7)
    y -= np.exp(-(x / .22) ** 2) * (.045 * np.exp(-((z + .60) / .055) ** 2) + .035 * np.exp(-((z + .755) / .05) ** 2)) - .02 * np.exp(-(x / .2) ** 2) * np.exp(-((z + .86) / .05) ** 2)      # lips and the dip under them
    y += .055 * np.exp(-(np.abs(ax - .86) / .44) ** 4) * np.interp(z, [-.02, .1, .25, .45, .60, .70], [0, .6, 1, .9, .35, 0]); y -= .035 * np.exp(-(np.abs(ax - .85) / .44) ** 4) * np.exp(-((z - .80) / .09) ** 2)      # the eyes lie a little deeper, under a brow
    P += [(a, b, z) for a, b in zip(x, y)]
P = np.array(P); FACE_P = P.reshape(nv, nu, 3); prox = lambda q: np.asarray(q) - V(0, .35, 0)
def uvbox(b, x, y): return np.c_[(np.asarray(x) - b[0]) / (b[1] - b[0]), (np.asarray(y) - b[2]) / (b[3] - b[2])]
C.add('Face', P, grid(nu, nv), 'Face', HEAD, uvbox(fb, P[:, 0], P[:, 2]), 'skin', .018, nor=prox(P), centre=V(0, .5, 0))
def skin(x, z):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); o = []
    for a, b in zip(x.ravel(), z.ravel()):
        j = int(np.clip(np.searchsorted(zz, b) - 1, 0, nv - 2)); k = (b - zz[j]) / (zz[j + 1] - zz[j]); o.append(np.interp(a, FACE_P[j, :, 0], FACE_P[j, :, 1]) * (1 - k) + np.interp(a, FACE_P[j + 1, :, 0], FACE_P[j + 1, :, 1]) * k)
    return np.array(o).reshape(x.shape)
# lids and lashes: the eye itself is painted; to blink, a patch of skin rolls down over it and a real lash comes out
X0 = .755; cv = lambda L, x: (lambda q: np.interp(x, q[:, 0], q[:, 1]))(spline(L, 200))
SHUT = [(.40, .30), (.52, .235), (.66, .195), (.80, .185), (.95, .20), (1.10, .245), (1.24, .315), (1.35, .40)]; HAPPY = [(.43, .20), (.55, .285), (.68, .335), (.82, .35), (.96, .325), (1.10, .27), (1.24, .19), (1.34, .15)]
for s in (-1, 1):
    ax = np.linspace(.30, 1.47, 44); top = cv([(.28, .50), (.42, .70), (.58, .83), (.80, .885), (1.0, .875), (1.2, .81), (1.36, .72), (1.48, .60)], ax); low = np.interp(ax, [.28, .45, .6, .75, .95, 1.1, 1.25, 1.40, 1.48], [.34, .10, .055, .035, .045, .10, .16, .30, .42]); on = lambda a, z, off: np.c_[s * a, skin(s * a, z) - off, z]; nz = 12
    roll = lambda a_, b_, off, n: np.vstack([on(ax, a_ * (1 - k) + b_ * k, off + .020 * math.sin(math.pi * k) + .030 * k) for k in np.linspace(0, 1, n)]); c0, c1 = cv(SHUT, ax), cv(HAPPY, ax)      # both lids run to the line of the lash, so that no iris is left beside it
    bl = roll(top, c0, .016, nz); jy = roll(top, c1, .016, nz); M_ = dict(blink=bl, joy=jy); M_['wink' if s > 0 else 'winkR'] = jy
    b2 = roll(low, c0, .014, 5); j2 = roll(low, c1, .014, 5); M2 = dict(blink=b2, joy=j2); M2['wink' if s > 0 else 'winkR'] = j2; C.add(f'Lid2{s}', np.vstack([on(ax, low, .040)] * 5), grid(44, 5), 'Lid', HEAD, uvbox(fb, b2[:, 0], b2[:, 2]), nor=prox(b2), morph=M2, fix=False)
    C.add(f'Lid{s}', np.vstack([on(ax, top, .062)] * nz), grid(44, nz), 'Lid', HEAD, uvbox(fb, bl[:, 0], bl[:, 2]), nor=prox(bl), morph=M_, fix=False)
    lx = np.linspace(.42, 1.35, 30); wd = np.interp(np.linspace(0, 1, 30), [0, .2, .5, .8, .92, 1], [.05, .7, 1.0, 1.0, .7, .05])
    ledge = lambda z, th: np.concatenate([on(lx, z + a * wd * th, b) for a, b in ((.9, -.02), (1.0, .060), (-.6, .058), (-1.0, -.02))]); lash = np.concatenate([on(lx, np.interp(lx, ax, top), .066)] * 4)
    J_ = ledge(cv(HAPPY, lx), .036); M_ = dict(blink=ledge(cv(SHUT, lx), .034), joy=J_); M_['wink' if s > 0 else 'winkR'] = J_; C.add(f'Lash{s}', lash, grid(30, 4), 'Lash', HEAD, morph=M_)
    # brows: thin strips that the face can lower and lift
    bx = np.linspace(.36, 1.12, 20); bz = cv([(.33, .955), (.50, 1.00), (.70, 1.055), (.90, 1.10), (1.12, 1.125)], bx); bw = np.interp(np.linspace(0, 1, 20), [0, .10, .32, .6, 1], [.10, .72, 1, .75, .06]) * .033; br = lambda dz, dx=0.: np.vstack([on(bx + dx, bz + dz + bw, .012), on(bx + dx, bz + dz - bw, .012)])
    C.add(f'Brow{s}', br(0), grid(20, 2), 'Brow', HEAD, nor=prox(br(0)), morph=dict(angry=br(np.linspace(-.24, .02, 20)), lift=br(.10)))
# the mouth opens in three shapes: a laugh, a small round one, a grin
q = np.linspace(-1, 1, 25)
def mshape(w, z0, up, dn, off, n=8):      # up: how the upper edge is bent, dn: depth of the lower edge
    return np.vstack([np.c_[q * w, skin(q * w, z0 + up * q * q - dn * k * np.sqrt(np.maximum(0, 1 - q * q)) ** .8) - off, z0 + up * q * q - dn * k * np.sqrt(np.maximum(0, 1 - q * q)) ** .8] for k in np.linspace(0, 1, n)])
rest = mshape(.05, -.70, 0, .0, -.05); zM = -.64
C.add('MouthHole', rest, grid(25, 8), 'MouthIn', HEAD, None, None, 0, nor=prox(rest), morph=dict(laugh=mshape(.375, zM + .01, .035, .40, .012), oh=mshape(.14, zM + .06, -.06, .26, .012), grin=mshape(.37, zM - .02, .09, .20, .012)))
def tongue(w, z0, dn, off): return np.vstack([np.c_[q * w, skin(q * w, z0 + dn * k * (1 - q * q)) - off, z0 + dn * k * (1 - q * q)] for k in np.linspace(-1, 1, 5)])
C.add('Tongue', tongue(.04, -.72, .0, -.06), grid(25, 5), 'Tongue', HEAD, None, None, 0, nor=prox(tongue(.04, -.72, .0, -.06)), morph=dict(laugh=tongue(.235, zM - .275, .085, .018), oh=tongue(.085, zM - .13, .05, .018)))
tr = mshape(.05, -.70, 0, .0, -.06, 8); C.add('Teeth', tr, grid(25, 8), 'Teeth', HEAD, None, None, 0, nor=prox(tr), morph=dict(laugh=mshape(.335, zM + .008, .025, .075, .020, 8), grin=mshape(.355, zM - .022, .088, .185, .034, 8)))
tl = lambda w, z0, up, dn, off: np.vstack([np.c_[q * w, skin(q * w, z) - off, z] for d_ in (.006, -.006) for z in [z0 + up * q * q - dn * np.sqrt(np.maximum(0, 1 - q * q)) ** .8 + d_ * (1 - q ** 4)]]); C.mat('ToothL', (186, 176, 186), (170, 160, 172), cast=0, thr=-1); C.add('ToothL', tl(.05, -.70, 0, 0, -.06), grid(25, 2), 'ToothL', HEAD, None, None, 0, nor=prox(tl(.05, -.70, 0, 0, -.06)), morph=dict(grin=tl(.345, zM - .022, .088, .098, .040)), fix=False)
ln = lambda w, z0, up, dn, off, th: np.vstack([np.c_[a * w, skin(a * w, z) - off, z] for th_ in (1, -1) for a, z in [(np.r_[q, q[::-1]], np.r_[z0 + up * q * q, z0 + up * q * q - dn * np.sqrt(np.maximum(0, 1 - q * q)) ** .8] + th_ * th * np.r_[np.ones(25), -np.ones(25)])]])
C.add('MouthLine', ln(.05, -.70, 0, 0, -.06, .002), grid(50, 2), 'Lash', HEAD, None, None, 0, morph=dict(laugh=ln(.375, zM + .01, .035, .40, .022, .010), oh=ln(.14, zM + .06, -.06, .26, .022, .009), grin=ln(.37, zM - .02, .09, .20, .022, .009)))
# under the jaw, neck
kk = [j for j in range(nv) if zz[j] < .25][::-1]; F_ = FACE_P.reshape(-1, 3); E0 = F_[[j * nu for j in kk] + list(range(1, nu - 1)) + [j * nu + nu - 1 for j in kk[::-1]]]; J = []
for t in np.linspace(0, 1, 9): a = E0 * (1 - t) + np.c_[E0[:, 0] * .30, np.maximum(E0[:, 1], -.25) * .2 + .05, np.full(len(E0), -1.05)] * t; a[:, 2] += .12 * np.sin(t * np.pi); J.append(a)
C.add('Jaw', np.vstack(J), grid(len(E0), 9), 'JawUnder', HEAD, None, None, 0, centre=V(0, .2, 0))
jl = [j for j in range(nv) if zz[j] < -.80][::-1]; JL = np.vstack([FACE_P[jl, 0], FACE_P[jl[::-1], -1]]) * V(1.0, 1, 1) + V(0, .05, -.012); jq = np.linspace(-1, 1, len(JL)); C.tube('JawInk', JL, np.interp(np.abs(jq), [0, .5, 1], [.012, .009, .003]), np.interp(np.abs(jq), [0, .5, 1], [.012, .009, .003]), 'JawLine', HEAD, 6)
neckw = W.ladder(V(0, 0, 1), ['chest', ((-2.6, -2.1), 'neck'), ((-1.75, -1.15), 'head')])
_nk = [(.42, 1.1), (.46, .74), (.54, .56), (.63, .47), (.87, .47), (.96, .60), (1.04, .76), (1.08, 1.1)]; _np = A.sheet(512, 512, (0, 1, 0, 1), A.SKIN, [('poly', [(x_ + d_, y_) for x_, y_ in _nk], (231, 168, 146), .004, 1.) for d_ in (-1, 0)]); C.mat('NeckT', shade=(250, 226, 214), thr=-.82, cast=0, tex=_np.done())
C.tube('NeckSkin', [(0, .42, -2.7), (0, .34, -2.1), (0, .22, -1.5), (0, .22, -.9), (0, .25, -.3)], [.60, .58, .565, .56, .6], [.60, .60, .60, .62, .6], 'NeckT', neckw, 28, line='skin', lw=.014)
# ears: a thin shell standing off the head, drawn in the side view
eo = spline([(1531, 640), (1545, 626), (1563, 624), (1578, 638), (1586, 666), (1581, 694), (1561, 717), (1541, 731), (1524, 729), (1516, 712), (1517, 680), (1522, 656), (1531, 640)], 64)[:-1]; ey, ez = hy(1546 + (eo[:, 0] - 1540) * 1.12), hz(eo[:, 1]); ec = np.array([ey.mean(), ez.mean()])
for s in (-1, 1):
    pt = lambda y, z, lift: np.stack([s * (1.375 + (y - .12) * .54 + lift * .88), y - lift * .50, z], -1); R_ = []
    for k, l in ((0, .02), (.35, .03), (.62, .055), (.84, .10), (.95, .11), (1.0, .075), (1.0, 0), (.9, -.05)): R_.append(pt(ec[0] + (ey - ec[0]) * k, ec[1] + (ez - ec[1]) * k, l))
    G_ = np.array(R_); Y_ = np.concatenate([ec[0] + (ey - ec[0]) * k for k in (0, .35, .62, .84, .95, 1, 1, .9)]); Z_ = np.concatenate([ec[1] + (ez - ec[1]) * k for k in (0, .35, .62, .84, .95, 1, 1, .9)]); C.add(f'Ear{s}', G_.reshape(-1, 3), grid(len(ey), 8, True), 'Ear', HEAD, np.c_[((Y_ * HP + 1500 - 1546) / 1.12 + 1540 - 1505) / 93, (-(826 - (Z_ + 1.36) * HP) + 740) / 128], 'skin', .016, centre=V(s * 1.2, .5, 0))

# ================================================================ hair
def lockmesh(name, L, R, mat, off=0., th=.07, nu=9, nv=30, tex=None, w8=HEAD, lw=.012, tuck=.10, line='hair', slide=None, roll=False):
    """A lock lying on the hair's surface between two edges; its middle stands a little higher, its tip tucks in."""
    nv += 10; ww = np.linspace(0, 1, nv); ww = np.clip((ww ** 1.7 * .5 + ww * .5) * (nv * 8 - 1), 0, nv * 8 - 1).astype(int) if L[0][1] > 3.2 else np.arange(nv) * 8; A, B = spline(L, nv * 8)[ww], spline(R, nv * 8)[ww]; o0 = off; s = np.linspace(0, 1, nu); t = np.linspace(0, 1, nv)[:, None]; ph = A[:, :1] * (1 - s) + B[:, :1] * s; z = A[:, 1:] * (1 - s) + B[:, 1:] * s
    wide = np.clip(np.abs(B[:, :1] - A[:, :1]) / 8, .12, 1); h = th * np.sqrt(np.maximum(0, 1 - (2 * s - 1) ** 2)) * wide * (sm(0, .12, t) if not roll else .22 + .78 * sm(.38, .66, t)); off = off(ph, z) if callable(o0) else off; o = off + h - tuck * sm(.72, 1.0, t) ** 2; rl = (lambda a, z_: .03 * sm(124, 104, np.minimum(a % 360, 360 - a % 360)) * sm(1.35, .3, z_) + .07 * sm(111, 103, np.minimum(a % 360, 360 - a % 360)) * np.exp(-((z_ - 1.2) / .42) ** 4)) if roll else (lambda a, z_: 0 * a); G = hair(ph, z, o - rl(ph, z)); I = hair(ph[:, ::-1], z[:, ::-1], (off[:, ::-1] if callable(o0) else off) - .035 * wide - tuck * sm(.72, 1.0, t) ** 2 - rl(ph[:, ::-1], z[:, ::-1])); Q = np.concatenate([G, I], 1).reshape(-1, 3); H = np.c_[np.concatenate([ph, ph[:, ::-1]], 1).ravel(), np.concatenate([z, z[:, ::-1]], 1).ravel()]
    if slide is not None: Q = slide(Q)
    F = grid(2 * nu, nv, True); x0, x1, y0, y1 = tex; uv = np.c_[(H[:, 0] - x0) / (x1 - x0), (arc(H[:, 1]) - y0) / (y1 - y0)]; n = 2 * nu
    T = tris(F); fn = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]); c = np.repeat((G.mean(1) + I.mean(1)) / 2, n, 0)[T[:, 0]]; T = T if np.sum(fn * (Q[T].mean(1) - c)) >= 0 else T[:, ::-1]
    return C.add(name, Q, T, mat, w8, uv, line, lw * (.3 + .7 * sm(3.49, 3.36, H[:, 1])) * (.45 + .55 * sm(.9, -.1, H[:, 1]) if roll else 1), fix=False)
FL = []      # the fringe and the hair beside the face, back to front; edges in pixels of the head sheet
up_ = lambda L: [(L[0][0], 3.488), (L[0][0], 3.36), (L[0][0], (3.36 + L[0][1]) / 2)] + list(L) if L[0][1] < 3.2 else list(L)      # every strand starts at the root of the curl
def F(L, R, view=(fp, fp), **k): FL.append(dict(L=up_(view[0](L)), R=up_(view[1](R)), **k))
TOP = 330
# beside the face: her left read in the side view, her right mirrored
S4 = ([(1405, 372), (1462, 440), (1500, 520), (1506, 600), (1500, 660), (1482, 752)], [(1440, 360), (1510, 440), (1536, 520), (1533, 600), (1524, 670), (1482, 752)])
S3 = ([(1400, 380), (1430, 440), (1446, 520), (1455, 600), (1453, 690), (1437, 771)], [(1425, 372), (1490, 440), (1518, 520), (1522, 600), (1500, 700), (1437, 771)])
S2 = ([(1396, 380), (1412, 440), (1424, 530), (1434, 610), (1440, 670), (1416, 738)], [(1415, 374), (1462, 440), (1490, 530), (1496, 610), (1476, 690), (1416, 738)])
S1 = ([(1385, 385), (1362, 440), (1366, 530), (1386, 600), (1398, 650), (1397, 699)], [(1405, 378), (1440, 440), (1458, 530), (1462, 600), (1440, 660), (1397, 699)])
for i, (a, b) in enumerate((S4, S3, S2, S1)):
    for m in (1, -1): A_, B_ = up_(sp(a)), up_(sp(b)); FL.append(dict(L=A_ if m > 0 else mir(B_), R=B_ if m > 0 else mir(A_), seed=20 + i * 2 + (m < 0), lines=2))
# over the eyes
F([(388, 330), (392, 400), (394, 455), (412, 497), (441, 548), (474, 600)], [(455, 340), (470, 400), (480, 455), (482, 520), (480, 565), (474, 600)], seed=31, lines=3)
F([(254, 330), (248, 400), (246, 455), (243, 505), (226, 540), (214, 593)], [(300, 330), (285, 400), (272, 455), (255, 505), (236, 545), (214, 593)][::1], seed=37, lines=1)
F([(196, 340), (178, 400), (166, 460), (161, 520), (162, 565), (165, 604)], [(262, 330), (254, 400), (249, 455), (243, 505), (211, 558), (165, 604)], seed=32, lines=3)
F([(262, 330), (254, 400), (248, 460), (250, 520), (262, 575), (296, 623)], [(300, 330), (290, 400), (284, 470), (286, 530), (292, 580), (296, 623)], seed=33, lines=1)
F([(330, 330), (345, 400), (352, 470), (353, 540), (348, 590), (339, 626)], [(388, 330), (392, 400), (391, 455), (382, 520), (364, 575), (339, 626)], seed=34, lines=1)
F([(270, 320), (260, 400), (256, 470), (260, 530), (280, 590), (319, 620)], [(372, 320), (384, 400), (383, 470), (372, 530), (353, 585), (319, 620)], seed=35, lines=1, marks=[(fp([(281, 400), (283, 450), (296, 500), (317, 549)]), .7), (fp([(358, 440), (346, 500), (330, 556)]), .6), (fp([(312, 400), (318, 460), (330, 520)]), .4), (fp([(268, 505), (285, 550), (311, 600)]), .5), (fp([(352, 530), (340, 575), (326, 606)]), .4)])
BL = []      # behind the ears: from the crown down, her left first
def Bk(a0, a1, b0, b1, tip, zt, seed, wide=1.0, **k):
    """a: the angles of the two edges under the crown, b: where they are widest; tip: angle of the point."""
    side_ = lambda a_, b_: [(a_, 3.488), (a_ + (b_ - a_) * .35, 2.95), (a_ + (b_ - a_) * .75, 2.2), (b_, 1.2), (b_ + (tip - b_) * .08, .55), (b_ + (tip - b_) * .26, 0), (b_ + (tip - b_) * .48, -.45), (b_ + (tip - b_) * .74, -.80), (tip, zt)]; L, R = side_(a0, b0), side_(a1, b1); BL.append(dict(L=L, R=R, seed=seed, **k))
def Sw(L, R, seed, **k):
    A_, B_ = sp(L), sp(R); BL.append(dict(L=A_, R=B_, seed=seed, **k)); BL.append(dict(L=[(360 - p, z) for p, z in B_], R=[(360 - p, z) for p, z in A_], seed=seed + 50, **k))
Sw([(1480, 293), (1452, 320), (1462, 390), (1512, 470), (1572, 550), (1608, 620), (1622, 700), (1600, 800)], [(1520, 293), (1555, 322), (1610, 400), (1655, 480), (1680, 550), (1695, 640), (1680, 730), (1600, 800)], seed=71, lines=3)
def Two(*a, seed, **k):
    Bk(*a, seed=seed, **k); a0, a1, b0, b1, tip, zt = a; Bk(360 - a1, 360 - a0, 360 - b1, 360 - b0, 360 - tip, zt, seed + 50, **k)
Two(144, 172, 141, 170, 171, -1.10, seed=41, lines=1); Two(100, 128, 109, 134, 136, -1.06, seed=42, lines=1); Two(122, 150, 126, 153, 156, -1.14, seed=43, lines=1); Bk(160, 200, 160, 200, 182, -1.18, 44, lines=1)
NF = len(BL)
for c_, tp, zt, sd in ():
    for m in (0, 1): f_ = (lambda a: a) if not m else (lambda a: 360 - a); A_, B_ = [[(f_(c_ + d_ * w_), z_) for w_, z_ in ((.02, .30), (.45, .05), (.95, -.25), (.95, -.50))] + [(f_(tp), zt)] for d_ in (-5, 5)]; BL.append(dict(L=B_ if m else A_, R=A_ if m else B_, seed=sd + 50 * m, lines=1))
for i_, k in enumerate(BL[:NF]): d_ = (0, .16, -.10, .08, -.16)[i_ % 5]; k.update(band=(2.26 + d_, 2.50 + d_ * 1.2), amp=(1.45, 1.1, 1.6)[i_ % 3])
for k in BL[NF:]: k.update(band=None)
IL = []      # the teal hair underneath
def In(b0, b1, tip, zt, seed, zt0=1.1, **k):
    for m in (0, 1): f = (lambda a: a) if not m else (lambda a: 360 - a); A_, B_ = [(f(b0), zt0), (f(b0), .4), (f(b0), -.3), (f(b0 + (tip - b0) * .3), -.8), (f(tip), zt)], [(f(b1), zt0), (f(b1), .4), (f(b1), -.3), (f(b1 + (tip - b1) * .3), -.8), (f(tip), zt)]; IL.append(dict(L=B_ if m else A_, R=A_ if m else B_, seed=seed + 50 * m, band=None, **k))
In(150, 184, 170, -1.12, 61); 
for m in (): f = (lambda L: L) if not m else (lambda L: [(360 - a, z) for a, z in L]); A_, B_ = f(sp([(1545, 575), (1588, 640), (1580, 700), (1560, 745), (1586, 798)])), f(sp([(1604, 575), (1632, 640), (1636, 710), (1630, 760), (1586, 798)])); IL.append(dict(L=B_ if m else A_, R=A_ if m else B_, seed=63 + 50 * m, band=None))
[k.update(band=(1.70 + d_, 1.92 + d_ * 1.3), amp=a_) for i_, k in enumerate(FL) for d_, a_ in [((0, .10, -.08, .05, -.12)[i_ % 5], (1., .7, 1.2)[i_ % 3])]]; bf, tf = cached('hairpic', FL, key='F'); bk_, tk_ = cached('hairpic', BL, True, key='B'); bi, ti = cached('teal', IL)
C.mat('HairLo', (166, 175, 197), (136, 148, 180), thr=-.30, cast=.1)
# the ends of the bob swing: five chains round the back, one beside each cheek
HC = [(104, 'A_L'), (142, 'B_L'), (180, 'C'), (218, 'B_R'), (256, 'A_R')]
for a_, n_ in HC: R.chain('hair' + n_, [hair(a_, .85, -.05), hair(a_, -.15, -.05), hair(a_, -1.15, -.20)], 'head', kind='lock', deg=a_)
for s in (-1, 1): R.chain(f'cheek_{"L" if s > 0 else "R"}', [hair(s * 76, .70, -.05), hair(s * 76, -.10, -.05), hair(s * 76, -.95, -.05)], 'head', kind='lock', deg=s * 76)
def bobw(amt=1.):
    def f(P):
        P = np.asarray(P); a = np.degrees(np.arctan2(P[:, 0], YC - P[:, 1])) % 360; o = np.ones(len(P)); w = {'head': 0 * o}; A_ = [c_[0] for c_ in HC]; k = sm(.85, -.10, P[:, 2]) * amt
        for i, (a0, n_) in enumerate(HC):
            t = np.interp(a, [A_[i] - 38, a0, A_[i] + 38], [0, 1, 0]); t = np.where((i == 0) & (a < a0), 1, t); t = np.where((i == 4) & (a > a0), 1, t)
            for b_, v_ in W.chain('hair' + n_)(P).items(): w[b_] = w.get(b_, 0) + v_ * t * k
        w['head'] = 1 - k; return w
    return f
tealw = lambda P: mixw({'head': np.ones(len(P))}, bobw(.9)(P), .08 + .92 * sm(.9, 1.9, np.asarray(P)[:, 1]))      # the under-hair keeps still beside the ear
def cheekw(s, amt=.85):
    return lambda P: mixw({'head': np.ones(len(P))}, W.chain(f'cheek_{"L" if s > 0 else "R"}')(P), sm(.70, -.25, np.asarray(P)[:, 2]) * amt)
C.mat('Lock', shade=(240, 242, 248), thr=-.10, soft=.05, tex=tf, cast=0); C.mat('LockB', shade=(206, 212, 228), thr=-.05, soft=.05, tex=tk_, cast=.25); C.mat('LockT', shade=(170, 188, 206), thr=0, soft=.05, tex=ti, cast=0)
for i, k in enumerate(FL): lockmesh(f'Fringe{i}', k['L'], k['R'], 'Lock', off=.012 * (i % 3) + (.0 if i < 8 else .06), th=.05 if i < 8 else .06, tex=bf, tuck=.05, w8=cheekw(1 if i % 2 == 0 else -1) if i < 8 else HEAD, nu=11 if i in (0, 1, 13) else 9, nv=42)
for i, k in enumerate(BL): lockmesh(f'Back{i}', k['L'], k['R'], 'LockB', off=(lambda a, z: -.05 + .05 * sm(88, 108, np.minimum(a % 360, 360 - a % 360)) + .20 * sm(3.2, 2.5, z) * sm(.0, 1.05, z) * sm(98, 111, np.minimum(a % 360, 360 - a % 360))) if i < 2 else [.05, .05, 0, 0, .03, .03, .015, .015, .045, .055, .055, *[.055] * 10][i], th=.09 if i < 11 else .07, tex=bk_, nu=13, nv=44, tuck=.12, roll=True, w8=bobw())
# the bob's front edge turns in behind the ear: a broad lock seen from the front
for s in (-1, 1):
    E_ = spline(sp([(1572, 572), (1584, 592), (1598, 616), (1610, 650), (1620, 690), (1620, 740), (1600, 800)]), 34); E_ = hair(E_[:, 0], E_[:, 1], -.07); k = np.interp(np.linspace(0, 1, 34), [0, .25, .5, .72, .88, 1], [.02, .50, .74, .84, .64, .02]); u_ = np.linspace(0, 1, 9); G = E_[:, None] + (V(-1, 0, 0) * k[:, None])[:, None] * u_[:, None] + (V(0, -1, 0) * (.16 * k)[:, None])[:, None] * np.sin(np.pi * u_)[:, None]; Bk2 = G[:, ::-1] + V(0, .06, 0); Q = np.concatenate([G, Bk2, G[:, :1]], 1); n_ = Q.shape[1]; P = Q.reshape(-1, 3) * V(s, 1, 1); T = tris(grid(n_, 34)); c = np.repeat((G.mean(1) + V(0, .03, 0)), n_, 0) * V(s, 1, 1); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T if np.sum(fn * (P[T].mean(1) - c[T[:, 0]])) >= 0 else T[:, ::-1]
    U_ = np.concatenate([u_, u_[::-1], u_[:1]]); ph = 168 + 22 * np.tile(U_, 34); z = np.repeat(np.linspace(.7, -1.05, 34), n_); 0 and C.add(f'Flap{s}', P, T, 'HairLo', bobw(), None, 'hair', .016, fix=False)
eardip = lambda a, z: sm(134, 112, np.minimum(a % 360, 360 - a % 360)) * sm(-.75, -.25, z) * sm(1.7, 1.1, z)      # room for the ear
for i, k in enumerate(IL): lockmesh(f'Teal{i}', k['L'], k['R'], 'LockT', line=None, off=(lambda a, z, o=[-.16, -.16][i]: o - .30 * np.exp(-((z + .35) / .5) ** 2) * (o < -.4) - (1.18 + o) * eardip(a, z)), w8=tealw, th=.10, tex=bi, tuck=.05)
C.mat('TealS', A.TA, A.TD, thr=-.35, cast=.3)
for s in (-1, 1):      # the long points beside the neck
    for i, (L_, w_, d_) in enumerate((([(1.84, .10, .62), (1.93, .06, .05), (1.92, .02, -.45), (1.74, -.06, -1.02), (1.30, -.14, -1.54)], [.002, .05, .16, .19, .004], .06), ([(1.50, .56, .50), (1.76, .56, -.25), (1.62, .48, -.74), (1.22, .42, -1.16)], [.004, .16, .19, .004], .07),)):
        q_ = spline(np.array(L_), 24) + V(0, .78 + .12 * (i == 0), 0); C.tube(f'TealPt{i}{s}', q_ * V(s, 1, 1), np.interp(np.linspace(0, 1, 24), np.linspace(0, 1, len(w_)), w_), d_ * np.interp(np.linspace(0, 1, 24), [0, .45, .7, 1], [.02, 1, 1, .05]), 'TealS', bobw(.35), 12, side=V(s * .94, -.30, .15), line='hair', lw=.012); wq_ = np.interp(np.linspace(0, 1, 24), np.linspace(0, 1, len(w_)), w_); sd_ = nrm(V(s * .94, -.30, .15)); Tq = nrm(np.gradient(q_ * V(s, 1, 1), axis=0)); sd_ = nrm(sd_ - Tq * (Tq @ sd_)[:, None]); nq_ = np.cross(sd_, Tq); [C.tube(f'TealSt{i}{s}{j_}{g_ > 0}', (q_ * V(s, 1, 1) + sd_ * (wq_ * a_)[:, None] + nq_ * g_ * d_ * math.sqrt(1 - a_ * a_))[5:21], np.interp(np.linspace(0, 1, 16), [0, .5, 1], [.002, .013, .002]), .007, 'TealD', bobw(.35), 5) for j_, a_ in enumerate((.35, -.30)) for g_ in (-1, 1)]
    for i, (L_, w_, d_) in enumerate((([(1.98, 1.72, .95), (2.26, 1.62, .30), (2.56, 1.42, -.30), (2.58, 1.30, -.66), (2.34, 1.20, -1.08)], [.02, .20, .27, .20, .003], .065), ([(1.90, 1.50, .70), (2.12, 1.40, .10), (2.36, 1.20, -.42), (2.36, 1.10, -.82), (2.10, 1.02, -1.26)], [.02, .18, .25, .18, .003], .065), ([(1.80, 1.34, .55), (1.96, 1.24, -.05), (2.14, 1.16, -.50), (2.12, 1.08, -.86), (1.88, 1.00, -1.16)], [.004, .11, .17, .13, .003], .06))):      # and the silver ones before them, each with its own point
        q_ = spline(np.array(L_), 28); wq_ = np.interp(np.linspace(0, 1, 28), np.linspace(0, 1, 5), w_); sd_ = nrm(V(s * .94, -.30, .15)); C.tube(f'FrLk{i}{s}', q_ * V(s, 1, 1), wq_, d_ * np.interp(np.linspace(0, 1, 28), [0, .1, .7, 1], [.1, 1, 1, .05]), 'HairLo', bobw(.9), 12, side=sd_, line='hair', lw=.013); C.tube(f'FrLn{i}{s}', (q_ * V(s, 1, 1) + sd_ * (wq_ * .3 * s)[:, None] + V(0, -d_ * .97, 0))[4:24], np.interp(np.linspace(0, 1, 20), [0, .5, 1], [.002, .010, .002]), .006, 'HairLn', bobw(.9), 5) if i == 0 else None
# one closed cap underneath, so that no gap opens between the locks
ph, zc = np.meshgrid(np.linspace(-180, 180, 73), np.r_[3.499, 3.47, 3.40, 3.28, np.linspace(3.1, .55, 26)]); g_ = hair(ph, zc, -.12 * sm(3.499, 3.28, zc)); keep = [[min(abs(ph[j, i]), abs(ph[j, i + 1])) > 125 or zc[j + 1, i] > (1.95 if abs(ph[j, i]) < 52 else 1.35) for i in range(72)] for j in range(29)]; C.add('CapIn', g_.reshape(-1, 3), grid(73, 30, keep=keep), 'HairIn', HEAD, None, None, 0, centre=V(0, .3, 1))
ph, zv = np.meshgrid(np.linspace(97, 263, 167), np.linspace(0, 1, 18)); pa = np.array([97, 109, 121, 135, 149, 160, 172, 180]); pz = np.array([-1.0, -1.36, -1.08, -1.34, -.98, -1.12, -.94, -1.04]); zb_ = np.interp(np.minimum(ph[0], 360 - ph[0]), pa, pz); zc = 1.2 + (zb_ - 1.2) * zv; ao_ = np.minimum(ph, 360 - ph); Q_ = hair(ph, zc, -.34 - .62 * sm(132, 100, ao_) * sm(1.5, .7, zc) - .16 * sm(-.3, -1.1, zc)).reshape(-1, 3); T_ = tris(grid(167, 18)); fn = np.cross(Q_[T_[:, 1]] - Q_[T_[:, 0]], Q_[T_[:, 2]] - Q_[T_[:, 0]]); T_ = T_ if np.sum(fn * (Q_[T_].mean(1) - V(0, .3, 0))) >= 0 else T_[:, ::-1]      # the under-hair as one curtain with a jagged hem
C.mat('TealE', (28, 94, 118), (24, 86, 110), cast=0); ph, zc = np.meshgrid(np.linspace(74, 118, 23), np.linspace(1.75, .10, 14)); Qf = hair(ph, zc, -.26); Qf[..., 0] = np.minimum(Qf[..., 0], 1.50 + .55 * sm(1.0, 1.7, zc)); Qf = Qf.reshape(-1, 3)
for s in (-1, 1): T_f = tris(grid(23, 14)); q3 = Qf * V(s, 1, 1); fn = np.cross(q3[T_f[:, 1]] - q3[T_f[:, 0]], q3[T_f[:, 2]] - q3[T_f[:, 0]]); T_f = T_f if np.sum(fn * (q3[T_f].mean(1) - V(0, .3, 1))) >= 0 else T_f[:, ::-1]; C.add(f'TealEar{s}', q3, T_f, 'TealE', HEAD, None, None, 0, fix=False)
C.mat('TealC', (32, 104, 128), (26, 90, 114), thr=-.95, cast=0); C.add('TealOut', Q_, T_, 'TealC', tealw, None, None, 0, fix=False); C.add('TealIn', Q_ + 0., T_[:, ::-1], 'TealD', tealw, None, None, 0, fix=False)
# the curl on the crown
C.mat('CurlS', (180, 190, 212), (150, 160, 190), thr=-.15, cast=0)
C.mat('HairLn', (122, 134, 168), (104, 116, 150), cast=0); ph_t = np.linspace(97, 263, 167)
lathe0 = [(0, .30), (.035, .20), (.055, .10), (.06, 0)]; t_ = np.linspace(0, 2 * np.pi, 25); C.add('CrownDot', np.array([(r * math.cos(t), YC + r * math.sin(t), 3.455 + h) for h, r in lathe0 for t in t_]), grid(25, 4), 'HairIn', HEAD, None, None, 0, centre=V(0, YC, 2))
q = np.linspace(0, 1, 34); K_ = spline([(.02, 3.20), (-.09, 3.44), (-.21, 3.69), (-.19, 3.97), (-.02, 4.17), (.23, 4.28), (.48, 4.29), (.72, 4.18)], 34); dg = nrm(V(.74, .67, 0)); Cq = np.outer(K_[:, 0], dg) + np.c_[0 * q, 0 * q - .06, K_[:, 1]]; w_ = np.interp(q, [0, .18, .34, .48, .62, .76, .9, 1], [.03, .055, .125, .165, .13, .072, .025, .002])
Cq = Cq[0] + (Cq - Cq[0]) * 1.14; w_ = w_ * 1.1; C.tube('Curl', Cq, w_, w_ * .85, 'CurlS', HEAD, 16, side=nrm(np.gradient(Cq, axis=0)) @ np.array([[0, 0, 0], [0, 0, 0], [0, 0, 0]]) + np.cross(nrm(np.gradient(Cq, axis=0)), V(-dg[1], dg[0], 0)), line='dark', lw=np.repeat(np.interp(q, [0, .72, .9, 1], [.030, .028, .010, .004]), 17))
cv_ = nrm(np.gradient(nrm(np.gradient(Cq, axis=0)), axis=0)); C.mat('CurlD', (136, 146, 178), (120, 130, 164), cast=0); [C.tube(f'CurlSh{g_ > 0}', (Cq + cv_ * (w_ * .42)[:, None] + V(dg[1], -dg[0], 0) * g_ * (w_ * .60)[:, None])[4:27], (w_ * .46)[4:27] * np.interp(np.arange(23), [0, 4, 17, 22], [.1, 1, 1, .05]), (w_ * .24)[4:27] * np.interp(np.arange(23), [0, 4, 17, 22], [.1, 1, 1, .05]), 'CurlD', HEAD, 8, side=cv_[4:27]) for g_ in (-1, 1)]
nq = nrm(np.gradient(Cq, axis=0)); bn = V(dg[1], -dg[0], 0); wq = np.cross(nq, bn)
for a_, k_ in ((.30, .010),):
    for s in (): r_ = slice(7, 18); C.tube(f'CurlLn{a_ > 0}{s}', Cq[r_] + wq[r_] * (w_[r_] * a_)[:, None] + bn * s * (w_[r_] * .85 * math.sqrt(1 - a_ * a_))[:, None], k_, .006, 'HairLn', HEAD, 5)
# two free locks on each side: they widen, taper and turn in at the tip
for s in ():
    for i, (L_, w0) in enumerate(([hair(p0, z_, o_) for z_, o_ in zip((.74, .50, .15, -.35, -.82, zt), (-.24, -.08, .02, .02, -.05, -.22))], [.004, w1_, w1_ * 1.25, w1_ * 1.05, w1_ * .62, .003]) for p0, zt, w1_ in ((120, -1.16, .22), (107, -1.24, .20))):
        q_ = spline(np.array(L_), 40); w1 = np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, 6), w0); T_ = nrm(np.gradient(q_, axis=0)); sd = nrm(np.cross(T_, V(.85, -.50, 0))); ou = nrm(np.cross(sd, T_)); ou = ou * np.sign(np.sum(ou * V(.85, -.5, 0), 1, keepdims=True))
        C.tube(f'SideLk{i}{s}', q_ * V(s, 1, 1), w1, w1 * .42, 'HairLo', bobw(), 14, side=sd * V(s, 1, 1), line='hair', lw=.016)
        for a_, r_ in ((.25, slice(6, 34)), (-.40, slice(10, 28))): C.tube(f'SideLn{i}{s}{a_ > 0}', (q_[r_] + sd[r_] * (w1[r_] * a_)[:, None] + ou[r_] * (w1[r_] * .42 * math.sqrt(1 - a_ * a_))[:, None]) * V(s, 1, 1), .009, .006, 'HairLn', bobw(), 5)
# the nape: many fine tips in two tones, one layer over the other
for i, (p_, zt_) in enumerate(zip(np.linspace(143, 217, 9), (-1.10, -1.28, -1.00, -1.17, -1.04, -1.20, -.98, -1.25, -1.08))):
    z_ = np.linspace(-.45, zt_, 11); C.tube(f'NapeLk{i}', hair(p_ + (180 - p_) * .10 * np.linspace(0, 1, 11) ** 2, z_, -.20 - .16 * sm(-.3, -1.1, z_) - .03 * (i % 2)), np.interp(np.linspace(0, 1, 11), [0, .5, .8, 1], [.08, .19, .125, .002]), np.interp(np.linspace(0, 1, 11), [0, .8, 1], [.04, .04, .004]), 'TealC' if i % 2 else 'TealS', bobw(.9), 8, line='hair', lw=.010)
# strands in the teal hair, and the parting lines round the crown
for i, p_ in enumerate(np.arange(106, 256, 7.5)):
    z_ = np.linspace(.75 - .25 * (i % 3), float(np.interp(p_, ph_t, zb_)) + .24, 16); ao = min(p_, 360 - p_) * np.ones(16); C.tube(f'TealLn{i}', hair(p_ + 2.5 * np.sin(np.linspace(0, 1.6, 16) + i), z_, -.325 - .62 * sm(132, 100, ao) * sm(1.5, .7, z_) - .16 * sm(-.3, -1.1, z_)), np.interp(np.linspace(0, 1, 16), [0, .5, 1], [.002, .012, .003]), .006, 'TealD', tealw, 5)
for i, p_ in enumerate((38, 66, 92, 118, 146, 170, 197, 222, 249, 276, 303, 326)):
    z_ = np.linspace(3.462 - .02 * (i % 3), 2.55 + .22 * (i % 3), 18); C.tube(f'CrownLn{i}', hair(p_ + 3 * np.sin(np.linspace(0, 2, 18) + i), z_, .036), np.interp(np.linspace(0, 1, 18), [0, .3, 1], [.003, .013, .002]), .008, 'HairLn', HEAD, 5)
# ================================================================ goggles
C.mat('GogL', (90, 66, 50), (62, 46, 36), thr=-.55, cast=0, spec=((130, 98, 74), .965)); C.mat('GogD', (48, 34, 27), (40, 28, 23), cast=0); C.mat('StitchP', (138, 104, 78), (112, 82, 60), cast=0)
def lay(P, off):
    P = np.asarray(P, float); return hair(np.degrees(np.arctan2(P[:, 0], YC - P[:, 1])), P[:, 2], off)
def onhair(p, n, off, far=.80):
    """From p back along -n until the hair (standing off by off) is met."""
    d = np.linspace(0, far, 161); Q = p - np.outer(d, n); z = Q[:, 2]; H = hair(np.degrees(np.arctan2(Q[:, 0], YC - Q[:, 1])), np.minimum(z, 3.49), off); inn = (np.hypot(Q[:, 0], Q[:, 1] - YC) < np.hypot(H[:, 0], H[:, 1] - YC)) & (z < 3.49 + off); return Q[int(np.argmax(inn))] if inn.any() else Q[-1]
def lathe(name, o, n, prof, mat, n_=36, line='dark', lw=.016, w8=HEAD, up=V(0, 0, 1), sq=1., **k):
    """Turned solid round the axis n through o. prof: (height along n, radius)."""
    n = nrm(n); a = nrm(np.cross(up, n)); b = np.cross(n, a); t = np.linspace(0, 2 * np.pi, n_ + 1); P = np.array([[o + n * h + (a * math.cos(q) * r + b * math.sin(q) * r * sq) for q in t] for h, r in prof]).reshape(-1, 3); T = tris(grid(n_ + 1, len(prof)))
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); m = P[T].mean(1) - o; m = m - np.outer(m @ n, n); T = T if np.sum(fn * m) >= 0 else T[:, ::-1]; return C.add(name, P, T, mat, w8, np.c_[np.tile(t / 2 / np.pi, len(prof)), np.repeat(np.linspace(0, 1, len(prof)), n_ + 1)], line, lw, fix=False, **k)
for s in (-1, 1):
    n = nrm(V(s * .29, -.60, .75)); o = V(s * .875, -1.215, 3.04) - n * .11
    lathe(f'GogPad{s}', o, n, [(-.27, .52), (-.262, .60), (-.29, .645), (-.35, .665), (-.38, .64)], 'GogL', 48, lw=.016); ga_ = nrm(np.cross(V(0, 0, 1), n)); gb_ = np.cross(n, ga_); C.tube(f'GogStitch{s}', [o - n * .262 + (ga_ * math.cos(t) + gb_ * math.sin(t)) * .592 for t in np.linspace(0, 2 * np.pi, 49)], .010, .006, 'StitchP', HEAD, 5, caps=False)
    lathe(f'GogCup{s}', o - n * .56, n, [(.18, .535), (.21, .558), (.25, .535), (.44, .515), (.48, .54), (.54, .545), (.57, .525), (.58, .485), (.52, .47)], 'BrassT', lw=.014); C.tube(f'GogBand{s}', [o - n * .30 + (nrm(np.cross(V(0, 0, 1), n)) * math.cos(a) + np.cross(n, nrm(np.cross(V(0, 0, 1), n))) * math.sin(a)) * .526 for a in np.linspace(0, 2 * np.pi, 41)], .018, .018, 'BrassDark', HEAD, 6, caps=False)
    a_ = nrm(np.cross(V(0, 0, 1), n)); b_ = np.cross(n, a_); g = [(r, t) for r in (0, .2, .34, .475) for t in np.linspace(0, 2 * np.pi, 33)]; P = np.array([o - n * (.045 + .10 * (r / .505) ** 2 - .10) + (a_ * math.cos(t) + b_ * math.sin(t)) * r - n * .06 for r, t in g]); C.add(f'Lens{s}', P, grid(33, 4), 'LensT', HEAD, np.array([(.5 + r * math.cos(t) / 1.03, .5 + r * math.sin(t) / 1.03) for r, t in g]), None, 0, nor=np.tile(n, (len(P), 1)), centre=o - n * 3)
PRESS = []
def band(name, L, w, mat, off=.10, th=.045, n=60, line='dark', lw=.014, taper=None, dip=(0, 0)):
    """A strap over the hair through the points (phi, z); w: half width."""
    q = spline(L, n); Pc = hair(q[:, 0], q[:, 1], off); T = nrm(np.gradient(Pc, axis=0)); O = nrm(hair(q[:, 0], q[:, 1], off + .2) - Pc); O = nrm(O - T * np.sum(O * T, 1, keepdims=True)); B = np.cross(T, O); PRESS.append((Pc, O, float(np.max(w)) + .02)); w = np.full(n, w) if taper is None else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(taper)), taper); S_ = [(-1, 0), (-1, .7), (-.9, 1), (.9, 1), (1, .7), (1, 0)]
    g_ = np.linspace(0, 1, n); of_ = off - dip[0] * sm(.055, .02, g_) - dip[1] * (sm(.80, .92, g_) if dip[0] == 0 else sm(.945, .98, g_)); P = np.array([lay([c + b * k * w_ for k, h in S_], off_ + np.array([h * th for k, h in S_])) for c, b, o, w_, off_ in zip(Pc, B, O, w, of_)]).reshape(-1, 3); T_ = tris(grid(6, n)); fn = np.cross(P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]]); T_ = T_ if np.sum(fn * np.repeat(O, 6, 0)[T_[:, 0]]) >= 0 else T_[:, ::-1]; C.add(name, P, T_, mat, HEAD, np.c_[np.repeat(np.linspace(0, 1, n), 6), np.tile([0, .1, .15, .85, .9, 1], n)], line, lw, fix=False); return Pc, T, O, B
def buckle(name, c, T, O, B, a, b, r=.028, mat='Gold', bone=HEAD, lw=.010, fit=None):
    sq = .28 * min(a, b); q = [(sx * (a - sq) + sq * math.cos(math.radians(t0 + d)), sy * (b - sq) + sq * math.sin(math.radians(t0 + d))) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for d in (0, 30, 60, 90)]; P = [c + T * x + B * y + O * .05 for x, y in q]; P = P if fit is None else list(lay(P, fit)); C.tube(name, P + [P[0]], r, r, mat, bone, 8, caps=False, side=O, line='dark', lw=lw)
def gear(name, o, n, r, w8=HEAD, th=.09, lw=.010, up=V(0, 0, 1)):
    """A brass disc with a gear drawn on it."""
    lathe(name + 'Rim', o, n, [(-.02, r), (th * .6, r), (th, r * .9)], 'Gold', 28, lw=lw, w8=w8); n = nrm(n); a = nrm(np.cross(up, n)); b = np.cross(n, a); g = [(q, t) for q in (0, .5, .92) for t in np.linspace(0, 2 * np.pi, 29)]; C.add(name, [o + n * th + (a * math.cos(t) + b * math.sin(t)) * r * q for q, t in g], grid(29, 3), 'GearT', w8, np.array([(.5 + .5 * q * math.cos(t), .5 + .5 * q * math.sin(t)) for q, t in g]), None, 0, nor=np.tile(n, (len(g), 1)), centre=o - n * 3)
for s in (-1, 1):
    A_ = sp([(1425, 392), (1450, 418), (1477, 450), (1503, 482), (1531, 514)]); A_ = A_ if s > 0 else mir(A_); Pc, T, O, B = band(f'Strap{s}', A_, .205, 'Strap', off=.065, dip=(0, .05))
    buckle(f'StrapBk{s}', Pc[16], T[16], O[16], B[16], .15, .26, .040, fit=.175); C.tube(f'StrapPin{s}', [lay([Pc[16] + B[16] * d_], .20)[0] for d_ in (-.24, -.08, .10)], .02, .018, 'Gold', HEAD, 6, line='brown', lw=.007); k = 47; gear(f'Badge{s}', Pc[k] + O[k] * .055, nrm(O[k] + V(0, -.25, 0)), .215) ; lathe(f'PadEar{s}', hair(*(lambda q: (q[0] * s, q[1]))(sp([(1560, 546)])[0]), -.30), nrm(hair(sp([(1560, 546)])[0][0] * s, 1.2, .3) - hair(sp([(1560, 546)])[0][0] * s, 1.2) + V(0, -.075, 0)), [(-.30, .36), (-.10, .405), (.03, .412), (.065, .398), (.090, .355), (.106, .29), (.118, .20), (.125, .10), (.127, 0)], 'Leather', 40, lw=.018); c_ = hair(*(lambda q: (q[0] * s, q[1]))(sp([(1560, 546)])[0]), -.30); C.mat('PadHi', (134, 98, 74), (112, 82, 62), cast=0); n_ = nrm(hair(sp([(1560, 546)])[0][0] * s, 1.2, .3) - hair(sp([(1560, 546)])[0][0] * s, 1.2) + V(0, -.075, 0)); a_ = nrm(np.cross(V(0, 0, 1), n_)); b_ = np.cross(n_, a_); [C.tube(f'PadSt{s}{i_}', [c_ + n_ * .125 + (a_ * math.cos(t) + b_ * math.sin(t)) * .335 for t in np.linspace(2 * np.pi * i_ / 20, 2 * np.pi * (i_ + .6) / 20, 3)], .011, .008, 'StitchP', HEAD, 5) for i_ in range(20)]; C.tube(f'PadRim{s}', [c_ + n_ * .090 + (a_ * math.cos(t) + b_ * math.sin(t)) * .392 for t in np.linspace(0, 2 * np.pi, 41)], .036, .034, 'Leather', HEAD, 8, caps=False, line='dark', lw=.012); C.tube(f'PadHi{s}', [c_ + n_ * .125 + (a_ * math.cos(t) * -s + b_ * math.sin(t)) * .235 for t in np.linspace(1.75, 2.9, 14)], [.003, .026, .034, .026, .003], .008, 'PadHi', HEAD, 6)
Bp = bp([(1935, 527), (2000, 494), (2075, 476), (2155, 472), (2235, 476), (2310, 494), (2375, 527)]); PE = sp([(1568, 545)])[0]; Pc, T, O, B = band('StrapBack', [(PE[0] + (360 - 2 * PE[0]) * (.5 + .5 * u_), Bp[3][1] - (Bp[3][1] - PE[1]) * abs(u_) ** 1.8) for u_ in np.linspace(-1, 1, 25)], .245, 'Strap', off=.075, n=90, dip=(.02, .02)); buckle('StrapBuckle', Pc[45], T[45], O[45], B[45], .28, .33, .058, fit=.105); p_ = C.parts[[q_['name'] for q_ in C.parts].index('StrapBack')]; X = p_['P']; ao = np.degrees(np.arctan2(X[:, 0], YC - X[:, 1])) % 360; ao = np.minimum(ao, 360 - ao); X[:, :2] += nrm(X[:, :2] - np.array([0, YC])) * (.0 * ao)[:, None]; C.tube('StrapBPin', [lay([Pc[45] + T[45] * d_], .175)[0] for d_ in (-.27, -.12, .02, .17)], .034, .034, 'Gold', HEAD, 8, side=V(0, 0, 1), line='brown', lw=.007)
kp = 58; C.tube('StrapKeep', [lay([Pc[kp] + B[kp] * d_], o_)[0] for d_, o_ in ((-.25, .09), (-.235, .175), (0, .185), (.235, .175), (.25, .09))], .075, .026, 'Leather', HEAD, 10, side=T[kp], p=4, line='brown', lw=.014)
for k_ in (36, 32, 28): C.ball(f'StrapHole{k_}', lay([Pc[k_]], .150)[0], .032, 'GogD', HEAD, 10, 6)
c_ = V(0, -1.12, 2.98); C.tube('GogBridge', [(-.42, -1.16, 2.80), (-.18, -1.38, 2.95), (0, -1.42, 2.97), (.18, -1.38, 2.95), (.42, -1.16, 2.80)], [.17, .19, .19, .19, .17], [.045, .045, .045, .045, .045], 'Leather', HEAD, 16, side=V(0, .72, .7), p=4.5, line='dark', lw=.014)

for x_, k_ in ((-.15, .9), (.02, 1.), (.17, .8)): C.tube(f'BridgeCr{x_}', [V(x_ + .02 * h_, -1.42 + .12 * abs(x_) ** 1.2, 2.97) + V(0, .72, .70) * h_ * .17 * k_ + V(0, -.70, .72) * .047 for h_ in np.linspace(-1, 1, 8)], [.003, .014, .003], .006, 'GogD', HEAD, 5)

C.mat('TealHi', (36, 126, 148), (30, 108, 130), cast=0)
for s in (-1, 1):      # strands of the teal hair behind the jaw, seen from in front
    for i, p_ in enumerate(np.linspace(101, 150, 9)):
        z_ = np.linspace(.35 - .3 * (i % 2), float(np.interp(p_, pa, pz)) + .20, 16); ao = np.full(16, p_); q_ = hair(p_ * s - 3 * s * np.linspace(0, 1, 16), z_, -.385 - .62 * sm(132, 100, ao) * sm(1.5, .7, z_) - .16 * sm(-.3, -1.1, z_)); C.tube(f'TealIn{i}{s}', q_, np.interp(np.linspace(0, 1, 16), [0, .45, 1], [.003, .018 + .010 * (i % 3), .002]), .007, 'TealHi' if i % 3 else 'TealE', bobw(.9), 5)

# hair lies under the straps and the ear discs: whatever would come through is pressed down below them
for s in (-1, 1):
    q_ = sp([(1560, 546)])[0]; c_ = hair(q_[0] * s, q_[1], -.30); n_ = nrm(hair(q_[0] * s, 1.2, .3) - hair(q_[0] * s, 1.2) + V(0, -.075, 0)); PRESS.append((np.array([c_ + n_ * .08]), np.array([n_]), .53)); gn_ = nrm(V(s * .29, -.60, .75)); GO_ = V(s * .875, -1.215, 3.04) - gn_ * .11; PRESS.append((np.array([GO_ - gn_ * .46]), np.array([gn_]), .60)); 0
for p_ in C.parts:
    if not p_['name'].startswith(('Fringe', 'Back', 'Flap', 'SideLk', 'SideLn', 'FrL', 'Teal')): continue
    X = p_['P']
    for c_, o_, w_ in PRESS:
        if p_['name'] in ('Back0', 'Back1') and len(c_) > 60: continue
        near = np.where(np.linalg.norm(X - c_[len(c_) // 2], axis=1) < 6)[0]; D = X[near][:, None] - c_[None]; k_ = np.argmin(np.sum(D * D, -1), 1); d_ = D[np.arange(len(near)), k_]; h_ = np.sum(d_ * o_[k_], 1); r_ = np.linalg.norm(d_ - o_[k_] * h_[:, None], axis=1); up = np.clip(h_ + .03, 0, None) * (h_ < .8) * sm(w_ + (.95 if len(c_) == 1 and w_ < .6 and p_['name'].startswith('Back') else .20), w_ + .03, r_); X[near] -= o_[k_] * up[:, None]
# the bob stands off the head beside the straps and falls in one curve to its tips; the back strap rides on it
def bell(X):
    k = np.interp(X[:, 2], [-1.25, -1.0, -.8, -.6, -.4, -.2, 0, .3, .7, 1.1, 1.5], [.02, .06, .14, .21, .25, .25, .22, .13, .05, .01, 0]); return np.sign(X[:, 0]) * sm(.9, 2.1, np.abs(X[:, 0])) * k * sm(-.3, .5, X[:, 1])
def dome(X):      # the back of the crown is a full round
    return np.interp(X[:, 2], [.2, 1.0, 2.0, 2.5, 3.0, 3.25, 3.42, 3.5], [0, .19, .20, .24, .32, .36, .20, 0]) * sm(-.1, 1.7, X[:, 1])
for p_ in C.parts:
    if p_['name'].startswith(('Back', 'StrapB', 'StrapKeep', 'StrapHole', 'CrownLn')) and not p_['name'].startswith('StrapBk'): p_['P'][:, 1] += dome(p_['P'])
for p_ in C.parts:
    if p_['name'].startswith(('Back', 'StrapB', 'StrapKeep', 'StrapHole')) and not p_['name'].startswith('StrapBk'): p_['P'][:, 0] += bell(p_['P'])

# the back strap lies on the hair that is really there, all the way down to the ear discs; lines and tips gather towards the nape
def polar(X): return np.degrees(np.arctan2(X[:, 0], YC - X[:, 1])) % 360, X[:, 2], np.hypot(X[:, 0], X[:, 1] - YC)
HV_ = polar(np.vstack([p_['P'] for p_ in C.parts if p_['name'].startswith('Back')]))
def surf(a, z, da=3.5, dz=.10):
    out = []
    for a_, z_ in zip(np.atleast_1d(a), np.atleast_1d(z)): k_ = (np.abs(HV_[0] - a_) < da) & (np.abs(HV_[1] - z_) < dz); out.append(HV_[2][k_].max() if k_.any() else np.nan)
    o = np.array(out); g = np.isfinite(o); return np.interp(np.arange(len(o)), np.arange(len(o))[g], o[g])
p_ = C.parts[[q_['name'] for q_ in C.parts].index('StrapBack')]; X = p_['P'].reshape(90, 6, 3); ph_, zz_, rr_ = [q_.reshape(90, 6) for q_ in polar(X.reshape(-1, 3))]; want = np.maximum(surf(ph_[:, 2], zz_[:, 2], 3.5, .09), surf(ph_[:, 3], zz_[:, 3], 3.5, .09)) + .035
for _ in range(5): want[1:-1] = (want[:-2] + 2 * want[1:-1] + want[2:]) / 4
base = rr_[:, 2:4].mean(1); want = base + .02 - .55 * sm(121, 111, np.minimum(ph_[:, 2], 360 - ph_[:, 2]))
ao = np.minimum(ph_[:, 2], 360 - ph_[:, 2]); dl = (want - rr_[:, 2:4].mean(1)) * sm(152, 138, ao); disc = {}
for s in (-1, 1): q_ = sp([(1560, 546)])[0]; c_ = hair(q_[0] * s, q_[1], -.30); n_ = nrm(hair(q_[0] * s, 1.2, .3) - hair(q_[0] * s, 1.2) + V(0, -.075, 0)); disc[s] = (c_, n_)
X = X + nrm((X - V(0, YC, 0)) * V(1, 1, 0)) * dl[:, None, None]
for j_ in range(90):      # under the rim of the disc the strap goes in below it
    s = 1 if ph_[j_, 2] < 180 else -1; c_, n_ = disc[s]; d_ = X[j_] - c_; h_ = d_ @ n_; r_ = np.linalg.norm(d_.mean(0) - n_ * h_.mean()); k_ = sm(.72, .36, r_); X[j_] -= n_ * (np.maximum(h_ - .02, 0) * k_)[:, None]
X_ = polar(X.reshape(-1, 3)); fin = X_[2].reshape(90, 6)[:, 2:4].mean(1); lean = (lambda z6, r6: np.clip((r6[:, 3] - r6[:, 2]) / (z6[:, 3] - z6[:, 2] + 1e-9), -1.2, 1.2))(X_[1].reshape(90, 6), X_[2].reshape(90, 6))
for q_ in C.parts:      # the hair is drawn in a little below the strap
    if not q_['name'].startswith('Back') or q_['name'] in ('Back0', 'Back1'): continue
    a_, z_, r_ = polar(q_['P']); o_ = np.argsort(ph_[:, 2]); zs = np.interp(a_, ph_[o_, 2], zz_[o_, 2:4].mean(1)); rs = np.interp(a_, ph_[o_, 2], fin[o_]) - .05 + np.interp(a_, ph_[o_, 2], lean[o_]) * np.clip(z_ - zs, -.36, .36); in_ = sm(ph_[:, 2].min() - 16, ph_[:, 2].min() - 8, a_) * sm(ph_[:, 2].max() + 16, ph_[:, 2].max() + 8, a_); k_ = sm(.85, .34, np.abs(z_ - zs)) * in_; d_ = np.maximum(r_ - rs, 0) * k_; q_['P'][:, :2] -= nrm(q_['P'][:, :2] - np.array([0, YC])) * d_[:, None]
p_['P'] = X.reshape(-1, 3)
for i, (a0, a1, z0, z1, w_) in enumerate(((168, 176, 1.0, -.92, .016), (192, 184, .9, -.90, .016))):
    t_ = np.linspace(0, 1, 26); a_ = a0 + (a1 - a0) * t_ ** 1.6; z_ = z0 + (z1 - z0) * t_; r_ = surf(a_, z_, 2.5, .08); r_[1:-1] = (r_[:-2] + r_[1:-1] + r_[2:]) / 3; q_ = np.radians(a_); C.tube(f'BackVe{i}', np.stack([r_ * np.sin(q_), YC - r_ * np.cos(q_), z_], -1) + nrm(np.stack([np.sin(q_), -np.cos(q_), 0 * q_], -1)) * .004, w_ * np.interp(t_, [0, .3, .75, 1], [.1, .7, 1.3, .15]), .010, 'HairLn', bobw(), 5)

# the gold cups a little larger; a rolled leather rim that follows the hair really lying below them
def hits(o, d, tr):
    A, B_, C_ = tr; e1, e2 = B_ - A, C_ - A; p = np.cross(d, e2); det = np.sum(e1 * p, 1); ok = np.abs(det) > 1e-9; det = np.where(ok, det, 1); t0 = o - A; u = np.sum(t0 * p, 1) / det; q = np.cross(t0, e1); v = np.sum(q * d, 1) / det; t = np.sum(e2 * q, 1) / det; k = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0); return t[k].min() if k.any() else np.nan
for s in (-1, 1):
    n = nrm(V(s * .29, -.60, .75)); o = V(s * .875, -1.215, 3.04) - n * .11; ga_ = nrm(np.cross(V(0, 0, 1), n)); gb_ = np.cross(n, ga_)
    for p_ in C.parts:
        if p_['name'] in [f'{q_}{s}' for q_ in ('GogPad', 'GogStitch', 'GogCup', 'GogBand', 'GogSeam', 'Lens')]: d_ = p_['P'] - o; h_ = (d_ @ n)[:, None] * n; p_['P'] = o + h_ + (d_ - h_) * 1.09
    TR = []
    for p_ in C.parts:
        if p_['name'].startswith(('Fringe', 'Back', 'CapIn')): q_ = p_['P'][p_['T']]; k_ = np.linalg.norm(q_.mean(1) - o, axis=1) < 2; TR.append(q_[k_])
    TR = np.concatenate(TR).transpose(1, 0, 2); th_ = np.linspace(0, 2 * np.pi, 73)[:-1]; dr = ga_ * np.cos(th_)[:, None] + gb_ * np.sin(th_)[:, None]; hh = np.min([[hits(o + d_ * r_ + n * .30, -n, TR) for d_ in dr] for r_ in (.66, .70, .74, .78, .83)], 0); hh = .30 - hh; hh = np.interp(np.arange(72), np.arange(72)[np.isfinite(hh)], hh[np.isfinite(hh)]); print('goggle rim', s, hh.min().round(2), hh.max().round(2)); hh = np.clip(hh, -.95, -.26) + .13
    hh = np.max([np.roll(hh, k_) for k_ in (-2, -1, 0, 1, 2)], 0)
    for _ in range(10): hh = (np.roll(hh, 1) + 2 * hh + np.roll(hh, -1)) / 4
    for p_ in C.parts:      # nothing of the pad shows below the rim
        if p_['name'] in (f'GogPad{s}', f'GogStitch{s}'): d_ = p_['P'] - o; h_ = d_ @ n; an = np.degrees(np.arctan2(d_ @ gb_, d_ @ ga_)) % 360; p_['P'] = p_['P'] + n * (np.maximum(h_, np.interp(an, np.arange(73) * 5., np.r_[hh, hh[0]]) + .01) - h_)[:, None]
    hh = np.r_[hh, hh[0]]; dr = np.vstack([dr, dr[:1]]); ring = lambda r_, h_: o + dr * r_ + n * np.asarray(h_)[..., None]
    G = np.array([ring(.68, np.maximum(hh, -.36) + .02), ring(.715, np.maximum(hh, -.42) * .5 - .21), ring(.735, hh), ring(.60, hh - .06)]); T = tris(grid(73, 4)); P = G.reshape(-1, 3); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T if np.sum(fn * (P[T].mean(1) - o)) >= 0 else T[:, ::-1]; C.add(f'GogSkirt{s}', P, T, 'GogL', HEAD, None, None, 0, fix=False)
    C.tube(f'GogRim{s}', ring(.735, hh), .058, .058, 'GogL', HEAD, 10, caps=False, line='dark', lw=.016)
