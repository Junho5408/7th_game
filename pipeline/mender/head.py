# face, ears, hair and goggles (run inside build.py)
HEAD = 'head'; fb = (-1.6, 1.6, -1.6, 1.6)
nu, nv = 89, 116; ZT, ZB = 1.9, -1.372
FT = table([(1.9, 1.36, -1.30, .30, 2), (1.6, 1.42, -1.42, .30, 2), (1.2, 1.46, -1.56, .22, 2.3), (.8, 1.48, -1.62, .16, 2.7), (.4, 1.47, -1.585, .13, 2.85), (.1, 1.43, -1.575, .13, 2.85), (-.2, 1.33, -1.585, .15, 2.75), (-.4, 1.21, -1.60, .16, 2.65), (-.6, 1.085, -1.63, .10, 2.5), (-.76, .965, -1.62, -.02, 2.35), (-.94, .755, -1.575, -.22, 2.15), (-1.03, .625, -1.55, -.36, 2), (-1.12, .475, -1.52, -.55, 2), (-1.21, .325, -1.49, -.82, 2), (-1.30, .185, -1.46, -1.12, 2), (-1.345, .10, -1.44, -1.28, 2), (-1.372, .02, -1.43, -1.36, 2)])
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
    ax = np.linspace(.32, 1.385, 40); top = cv([(.30, .44), (.45, .60), (.60, .705), (.80, .745), (1.0, .72), (1.2, .62), (1.40, .50)], ax); low = np.interp(ax, [.30, .45, .6, .75, .95, 1.1, 1.25, 1.40], [.30, .10, .055, .035, .045, .10, .16, .30]); on = lambda a, z, off: np.c_[s * a, skin(s * a, z) - off, z]; nz = 12
    roll = lambda bot, off: np.vstack([on(ax, top * (1 - k) + bot * k, off if k else .002) for k in np.linspace(0, 1, nz)]); bl = roll(low, .016)
    M_ = dict(blink=bl, joy=bl); M_['wink' if s > 0 else 'winkR'] = bl
    C.add(f'Lid{s}', np.vstack([on(ax, top, -.02)] * nz), grid(40, nz), 'Lid', HEAD, uvbox(fb, bl[:, 0], bl[:, 2]), nor=prox(bl), morph=M_, fix=False)
    lx = np.linspace(.42, 1.35, 30); wd = np.interp(np.linspace(0, 1, 30), [0, .2, .5, .8, .92, 1], [.05, .7, 1.0, 1.0, .7, .05])
    ledge = lambda z, th: np.concatenate([on(lx, z + a * wd * th, b) for a, b in ((.9, -.02), (1.0, .036), (-.6, .034), (-1.0, -.02))]); lash = ledge(cv([(.40, .42), (.75, .70), (1.35, .45)], lx), .010); lash[:, 1] += .06
    J_ = ledge(cv(HAPPY, lx), .034); M_ = dict(blink=ledge(cv(SHUT, lx), .032), joy=J_); M_['wink' if s > 0 else 'winkR'] = J_; C.add(f'Lash{s}', lash, grid(30, 4), 'Lash', HEAD, morph=M_)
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
ln = lambda w, z0, up, dn, off, th: np.vstack([np.c_[a * w, skin(a * w, z) - off, z] for th_ in (1, -1) for a, z in [(np.r_[q, q[::-1]], np.r_[z0 + up * q * q, z0 + up * q * q - dn * np.sqrt(np.maximum(0, 1 - q * q)) ** .8] + th_ * th * np.r_[np.ones(25), -np.ones(25)])]])
C.add('MouthLine', ln(.05, -.70, 0, 0, -.06, .002), grid(50, 2), 'Lash', HEAD, None, None, 0, morph=dict(laugh=ln(.375, zM + .01, .035, .40, .022, .010), oh=ln(.14, zM + .06, -.06, .26, .022, .009), grin=ln(.37, zM - .02, .09, .20, .022, .009)))
# under the jaw, neck
kk = [j for j in range(nv) if zz[j] < .25][::-1]; F_ = FACE_P.reshape(-1, 3); E0 = F_[[j * nu for j in kk] + list(range(1, nu - 1)) + [j * nu + nu - 1 for j in kk[::-1]]]; J = []
for t in np.linspace(0, 1, 9): a = E0 * (1 - t) + np.c_[E0[:, 0] * .42, np.maximum(E0[:, 1], -.25) * .2 + .05, np.full(len(E0), -1.05)] * t; a[:, 2] += .12 * np.sin(t * np.pi); J.append(a)
C.add('Jaw', np.vstack(J), grid(len(E0), 9), 'JawUnder', HEAD, None, None, 0, centre=V(0, .2, 0))
jl = [j for j in range(nv) if zz[j] < -.42][::-1]; JL = np.vstack([FACE_P[jl, 0], FACE_P[jl[::-1], -1]]) * V(1.0, 1, 1) + V(0, .05, -.012); jq = np.linspace(-1, 1, len(JL)); C.tube('JawInk', JL, np.interp(np.abs(jq), [0, .5, 1], [.019, .009, .002]), np.interp(np.abs(jq), [0, .5, 1], [.019, .009, .002]), 'JawLine', HEAD, 6)
neckw = W.ladder(V(0, 0, 1), ['chest', ((-2.6, -2.1), 'neck'), ((-1.75, -1.15), 'head')])
C.tube('NeckSkin', [(0, .42, -2.7), (0, .34, -2.1), (0, .22, -1.5), (0, .22, -.9), (0, .25, -.3)], [.60, .58, .565, .56, .6], [.60, .60, .60, .62, .6], 'SkinDim', neckw, 28)
# ears: a thin shell standing off the head, drawn in the side view
eo = spline([(1531, 640), (1545, 626), (1563, 624), (1578, 638), (1586, 666), (1581, 694), (1561, 717), (1541, 731), (1524, 729), (1516, 712), (1517, 680), (1522, 656), (1531, 640)], 64)[:-1]; ey, ez = hy(1546 + (eo[:, 0] - 1540) * 1.12), hz(eo[:, 1]); ec = np.array([ey.mean(), ez.mean()])
for s in (-1, 1):
    pt = lambda y, z, lift: np.stack([s * (1.375 + (y - .12) * .54 + lift * .88), y - lift * .50, z], -1); R_ = []
    for k, l in ((0, .02), (.35, .03), (.62, .055), (.84, .10), (.95, .11), (1.0, .075), (1.0, 0), (.9, -.05)): R_.append(pt(ec[0] + (ey - ec[0]) * k, ec[1] + (ez - ec[1]) * k, l))
    G_ = np.array(R_); Y_ = np.concatenate([ec[0] + (ey - ec[0]) * k for k in (0, .35, .62, .84, .95, 1, 1, .9)]); Z_ = np.concatenate([ec[1] + (ez - ec[1]) * k for k in (0, .35, .62, .84, .95, 1, 1, .9)]); C.add(f'Ear{s}', G_.reshape(-1, 3), grid(len(ey), 8, True), 'Ear', HEAD, np.c_[((Y_ * HP + 1500 - 1546) / 1.12 + 1540 - 1505) / 93, (-(826 - (Z_ + 1.36) * HP) + 740) / 128], 'skin', .016, centre=V(s * 1.2, .5, 0))

# ================================================================ hair
def lockmesh(name, L, R, mat, off=0., th=.07, nu=9, nv=30, tex=None, w8=HEAD, lw=.012, tuck=.10, line='hair', slide=None, roll=False):
    """A lock lying on the hair's surface between two edges; its middle stands a little higher, its tip tucks in."""
    A, B = spline(L, nv), spline(R, nv); o0 = off; s = np.linspace(0, 1, nu); t = np.linspace(0, 1, nv)[:, None]; ph = A[:, :1] * (1 - s) + B[:, :1] * s; z = A[:, 1:] * (1 - s) + B[:, 1:] * s
    wide = np.clip(np.abs(B[:, :1] - A[:, :1]) / 8, .12, 1); h = th * np.sqrt(np.maximum(0, 1 - (2 * s - 1) ** 2)) * wide * (sm(0, .12, t) if not roll else .22 + .78 * sm(.38, .66, t)); off = off(ph, z) if callable(o0) else off; o = off + h - tuck * sm(.72, 1.0, t) ** 2; rl = (lambda a, z_: .10 * sm(124, 104, np.minimum(a % 360, 360 - a % 360)) * sm(1.35, .3, z_)) if roll else (lambda a, z_: 0 * a); G = hair(ph, z, o - rl(ph, z)); I = hair(ph[:, ::-1], z[:, ::-1], (off[:, ::-1] if callable(o0) else off) - .035 * wide - tuck * sm(.72, 1.0, t) ** 2 - rl(ph[:, ::-1], z[:, ::-1])); Q = np.concatenate([G, I], 1).reshape(-1, 3); H = np.c_[np.concatenate([ph, ph[:, ::-1]], 1).ravel(), np.concatenate([z, z[:, ::-1]], 1).ravel()]
    if slide is not None: Q = slide(Q)
    F = grid(2 * nu, nv, True); x0, x1, y0, y1 = tex; uv = np.c_[(H[:, 0] - x0) / (x1 - x0), (arc(H[:, 1]) - y0) / (y1 - y0)]; n = 2 * nu
    T = tris(F); fn = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]); c = np.repeat((G.mean(1) + I.mean(1)) / 2, n, 0)[T[:, 0]]; T = T if np.sum(fn * (Q[T].mean(1) - c)) >= 0 else T[:, ::-1]
    return C.add(name, Q, T, mat, w8, uv, line, lw * sm(3.30, 2.75, H[:, 1]), fix=False)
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
F([(270, 320), (260, 400), (256, 470), (260, 530), (280, 590), (319, 620)], [(372, 320), (384, 400), (383, 470), (372, 530), (353, 585), (319, 620)], seed=35, lines=1, marks=[(fp([(281, 400), (283, 450), (296, 500), (317, 549)]), 1.), (fp([(364, 395), (358, 450), (342, 500), (319, 552)]), 1.), (fp([(300, 420), (303, 470), (316, 530)]), .6), (fp([(343, 415), (337, 470), (322, 525)]), .6), (fp([(268, 505), (285, 550), (311, 600)]), .8), (fp([(368, 510), (350, 555), (328, 600)]), .8), (fp([(320, 560), (321, 590)]), .5)])
BL = []      # behind the ears: from the crown down, her left first
def Bk(a0, a1, b0, b1, tip, zt, seed, wide=1.0, **k):
    """a: the angles of the two edges under the crown, b: where they are widest; tip: angle of the point."""
    side_ = lambda a_, b_: [(a_, 3.488), (a_ + (b_ - a_) * .35, 2.95), (a_ + (b_ - a_) * .75, 2.2), (b_, 1.2), (b_ + (tip - b_) * .08, .55), (b_ + (tip - b_) * .26, 0), (b_ + (tip - b_) * .48, -.45), (b_ + (tip - b_) * .74, -.80), (tip, zt)]; L, R = side_(a0, b0), side_(a1, b1); BL.append(dict(L=L, R=R, seed=seed, **k))
def Sw(L, R, seed, **k):
    A_, B_ = sp(L), sp(R); BL.append(dict(L=A_, R=B_, seed=seed, **k)); BL.append(dict(L=[(360 - p, z) for p, z in B_], R=[(360 - p, z) for p, z in A_], seed=seed + 50, **k))
Sw([(1500, 293), (1488, 320), (1500, 390), (1545, 470), (1590, 550), (1612, 620), (1622, 700), (1600, 800)], [(1520, 293), (1555, 322), (1610, 400), (1655, 480), (1680, 550), (1695, 640), (1680, 730), (1600, 800)], seed=71, lines=3)
def Two(*a, seed, **k):
    Bk(*a, seed=seed, **k); a0, a1, b0, b1, tip, zt = a; Bk(360 - a1, 360 - a0, 360 - b1, 360 - b0, 360 - tip, zt, seed + 50, **k)
Two(144, 170, 142, 168, 167, -1.12, seed=41, lines=1); Two(102, 128, 112, 134, 134, -1.10, seed=42, lines=2); Two(124, 150, 128, 152, 151, -1.02, seed=43, lines=1); Bk(160, 200, 161, 199, 181, -1.30, 44, lines=2)
Two(136, 146, 134, 144, 147, -1.22, seed=45, lines=1)
NF = len(BL)
for c_, tp, zt, sd in ():
    for m in (0, 1): f_ = (lambda a: a) if not m else (lambda a: 360 - a); A_, B_ = [[(f_(c_ + d_ * w_), z_) for w_, z_ in ((.02, .30), (.45, .05), (.95, -.25), (.95, -.50))] + [(f_(tp), zt)] for d_ in (-5, 5)]; BL.append(dict(L=B_ if m else A_, R=A_ if m else B_, seed=sd + 50 * m, lines=1))
for k in BL[:NF]: k.update(band=(2.28, 2.56), amp=1.45)
for k in BL[NF:]: k.update(band=None)
IL = []      # the teal hair underneath
def In(b0, b1, tip, zt, seed, zt0=1.1, **k):
    for m in (0, 1): f = (lambda a: a) if not m else (lambda a: 360 - a); A_, B_ = [(f(b0), zt0), (f(b0), .4), (f(b0), -.3), (f(b0 + (tip - b0) * .3), -.8), (f(tip), zt)], [(f(b1), zt0), (f(b1), .4), (f(b1), -.3), (f(b1 + (tip - b1) * .3), -.8), (f(tip), zt)]; IL.append(dict(L=B_ if m else A_, R=A_ if m else B_, seed=seed + 50 * m, band=None, **k))
In(150, 184, 170, -1.20, 61); 
for m in (): f = (lambda L: L) if not m else (lambda L: [(360 - a, z) for a, z in L]); A_, B_ = f(sp([(1545, 575), (1588, 640), (1580, 700), (1560, 745), (1586, 798)])), f(sp([(1604, 575), (1632, 640), (1636, 710), (1630, 760), (1586, 798)])); IL.append(dict(L=B_ if m else A_, R=A_ if m else B_, seed=63 + 50 * m, band=None))
bf, tf = cached('hairpic', FL, key='F'); bk_, tk_ = cached('hairpic', BL, True, key='B'); bi, ti = cached('teal', IL)
C.mat('Lock', shade=(240, 242, 248), thr=-.10, soft=.05, tex=tf, cast=0); C.mat('LockB', shade=(196, 200, 224), thr=-.05, soft=.05, tex=tk_, cast=.25); C.mat('LockT', shade=(170, 188, 206), thr=0, soft=.05, tex=ti, cast=0)
for i, k in enumerate(FL): lockmesh(f'Fringe{i}', k['L'], k['R'], 'Lock', off=.012 * (i % 3) + (.0 if i < 8 else .06), th=.05 if i < 8 else .06, tex=bf, tuck=.05, nu=11 if i in (0, 1, 13) else 9, nv=42)
for i, k in enumerate(BL): lockmesh(f'Back{i}', k['L'], k['R'], 'LockB', off=[.05, .05, 0, 0, .03, .03, .015, .015, .045, .03, .03, *[.09] * 10][i], th=.09 if i < NF else .05, tex=bk_, nu=13, nv=44, tuck=.12, roll=True)
# the bob's front edge turns in behind the ear: a broad lock seen from the front
for s in (-1, 1):
    E_ = spline(sp([(1480, 345), (1500, 390), (1545, 470), (1590, 550), (1612, 620), (1622, 700), (1600, 800)]), 34); E_ = hair(E_[:, 0], E_[:, 1], -.07); k = np.interp(np.linspace(0, 1, 34), [0, .25, .5, .72, .88, 1], [.05, .30, .62, .84, .64, .02]); u_ = np.linspace(0, 1, 9); G = E_[:, None] + (V(-1, 0, 0) * k[:, None])[:, None] * u_[:, None] + (V(0, -1, 0) * (.16 * k)[:, None])[:, None] * np.sin(np.pi * u_)[:, None]; Bk2 = G[:, ::-1] + V(0, .06, 0); Q = np.concatenate([G, Bk2, G[:, :1]], 1); n_ = Q.shape[1]; P = Q.reshape(-1, 3) * V(s, 1, 1); T = tris(grid(n_, 34)); c = np.repeat((G.mean(1) + V(0, .03, 0)), n_, 0) * V(s, 1, 1); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T if np.sum(fn * (P[T].mean(1) - c[T[:, 0]])) >= 0 else T[:, ::-1]
    U_ = np.concatenate([u_, u_[::-1], u_[:1]]); ph = 168 + 22 * np.tile(U_, 34); z = np.repeat(np.linspace(1.6, -1.05, 34), n_); C.add(f'Flap{s}', P, T, 'LockB', HEAD, np.c_[(ph - bk_[0]) / (bk_[1] - bk_[0]), (arc(z) - bk_[2]) / (bk_[3] - bk_[2])], 'hair', .016, fix=False)
eardip = lambda a, z: sm(134, 112, np.minimum(a % 360, 360 - a % 360)) * sm(-.75, -.25, z) * sm(1.7, 1.1, z)      # room for the ear
for i, k in enumerate(IL): lockmesh(f'Teal{i}', k['L'], k['R'], 'LockT', line=None, off=(lambda a, z, o=[-.16, -.16][i]: o - .30 * np.exp(-((z + .35) / .5) ** 2) * (o < -.4) - (1.18 + o) * eardip(a, z)), th=.10, tex=bi, tuck=.05)
C.mat('TealS', A.TA, A.TD, thr=-.35, cast=.3)
for s in (-1, 1):      # the long points beside the neck
    for i, (L_, w_, d_) in enumerate((([(1.48, .34, .70), (1.86, .34, .0), (1.92, .28, -.52), (1.76, .20, -1.02), (1.38, .10, -1.46)], [.004, .20, .28, .19, .004], .06), ([(1.50, .56, .50), (1.76, .56, -.25), (1.62, .48, -.74), (1.22, .42, -1.16)], [.004, .16, .19, .004], .07), ([(1.40, .74, .40), (1.58, .80, -.40), (1.38, .72, -.86), (.96, .66, -1.08)], [.004, .18, .20, .004], .07))):
        q_ = spline(np.array(L_), 24) + V(0, .78, 0); C.tube(f'TealPt{i}{s}', q_ * V(s, 1, 1), np.interp(np.linspace(0, 1, 24), np.linspace(0, 1, len(w_)), w_), d_ * np.interp(np.linspace(0, 1, 24), [0, .7, 1], [1, 1, .05]), 'TealS', HEAD, 12, side=V(s * .72, -.69, .2), line='hair', lw=.012)
# one closed cap underneath, so that no gap opens between the locks
ph, zc = np.meshgrid(np.linspace(-180, 180, 73), np.r_[3.499, 3.47, 3.40, 3.28, np.linspace(3.1, .55, 26)]); g_ = hair(ph, zc, -.12 * sm(3.499, 3.28, zc)); keep = [[min(abs(ph[j, i]), abs(ph[j, i + 1])) > 125 or zc[j + 1, i] > (1.95 if abs(ph[j, i]) < 52 else 1.35) for i in range(72)] for j in range(29)]; C.add('CapIn', g_.reshape(-1, 3), grid(73, 30, keep=keep), 'HairIn', HEAD, None, None, 0, centre=V(0, .3, 1))
ph, zv = np.meshgrid(np.linspace(97, 263, 167), np.linspace(0, 1, 18)); jag = np.abs(((ph[0] - 97) / 11.857) % 2 - 1); zb_ = -.86 - .26 * jag - .10 * np.sin(ph[0] * .9); zc = 1.2 + (zb_ - 1.2) * zv; ao_ = np.minimum(ph, 360 - ph); Q_ = hair(ph, zc, -.34 - .62 * sm(132, 100, ao_) * sm(1.5, .7, zc) - .16 * sm(-.3, -1.1, zc)).reshape(-1, 3); T_ = tris(grid(167, 18)); fn = np.cross(Q_[T_[:, 1]] - Q_[T_[:, 0]], Q_[T_[:, 2]] - Q_[T_[:, 0]]); T_ = T_ if np.sum(fn * (Q_[T_].mean(1) - V(0, .3, 0))) >= 0 else T_[:, ::-1]      # the under-hair as one curtain with a jagged hem
C.mat('TealE', (18, 84, 108), (16, 78, 102), cast=0); ph, zc = np.meshgrid(np.linspace(74, 118, 23), np.linspace(1.75, .10, 14)); Qf = hair(ph, zc, -.26); Qf[..., 0] = np.minimum(Qf[..., 0], 1.50 + .55 * sm(1.0, 1.7, zc)); Qf = Qf.reshape(-1, 3)
for s in (-1, 1): T_f = tris(grid(23, 14)); q3 = Qf * V(s, 1, 1); fn = np.cross(q3[T_f[:, 1]] - q3[T_f[:, 0]], q3[T_f[:, 2]] - q3[T_f[:, 0]]); T_f = T_f if np.sum(fn * (q3[T_f].mean(1) - V(0, .3, 1))) >= 0 else T_f[:, ::-1]; C.add(f'TealEar{s}', q3, T_f, 'TealE', HEAD, None, None, 0, fix=False)
C.mat('TealC', (23, 100, 124), (18, 84, 108), thr=-.95, cast=0); C.add('TealOut', Q_, T_, 'TealC', HEAD, None, None, 0, fix=False); C.add('TealIn', Q_ + 0., T_[:, ::-1], 'TealD', HEAD, None, None, 0, fix=False)
# the curl on the crown
q = np.linspace(0, 1, 34); K_ = spline([(.02, 3.20), (-.09, 3.44), (-.21, 3.69), (-.19, 3.97), (-.02, 4.17), (.22, 4.26), (.42, 4.23), (.57, 4.12)], 34); dg = nrm(V(.74, .67, 0)); Cq = np.outer(K_[:, 0], dg) + np.c_[0 * q, 0 * q + .26, K_[:, 1]]; w_ = np.interp(q, [0, .18, .34, .48, .62, .76, .9, 1], [.03, .055, .125, .17, .14, .08, .03, .002])
Cq = Cq[0] + (Cq - Cq[0]) * 1.14; w_ = w_ * 1.1; C.tube('Curl', Cq, w_, w_ * .85, 'HairS', HEAD, 12, side=nrm(np.gradient(Cq, axis=0)) @ np.array([[0, 0, 0], [0, 0, 0], [0, 0, 0]]) + np.cross(nrm(np.gradient(Cq, axis=0)), V(-dg[1], dg[0], 0)), line='hair', lw=.026)
# ================================================================ goggles
C.mat('GogL', (90, 66, 50), (62, 46, 36), thr=-.55, cast=0, spec=((130, 98, 74), .965)); C.mat('StitchP', (138, 104, 78), (112, 82, 60), cast=0)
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
    n = nrm(V(s * .29, -.60, .75)); o = V(s * .88, -1.20, 3.10) + n * .10
    lathe(f'GogPad{s}', o, n, [(-.27, .55), (-.265, .68), (-.30, .745), (-.38, .785), (-.48, .79), (-.60, .775), (-.80, .74)], 'GogL', 48, lw=.016); ga_ = nrm(np.cross(V(0, 0, 1), n)); gb_ = np.cross(n, ga_); C.tube(f'GogStitch{s}', [o - n * .262 + (ga_ * math.cos(t) + gb_ * math.sin(t)) * .665 for t in np.linspace(0, 2 * np.pi, 49)], .010, .006, 'StitchP', HEAD, 5, caps=False)
    lathe(f'GogCup{s}', o - n * .56, n, [(.18, .57), (.21, .595), (.25, .57), (.46, .55), (.50, .575), (.56, .58), (.59, .56), (.60, .515), (.52, .50)], 'BrassT', lw=.014); C.tube(f'GogBand{s}', [o - n * .30 + (nrm(np.cross(V(0, 0, 1), n)) * math.cos(a) + np.cross(n, nrm(np.cross(V(0, 0, 1), n))) * math.sin(a)) * .56 for a in np.linspace(0, 2 * np.pi, 41)], .018, .018, 'BrassDark', HEAD, 6, caps=False)
    a_ = nrm(np.cross(V(0, 0, 1), n)); b_ = np.cross(n, a_); g = [(r, t) for r in (0, .2, .36, .505) for t in np.linspace(0, 2 * np.pi, 33)]; P = np.array([o - n * (.045 + .10 * (r / .505) ** 2 - .10) + (a_ * math.cos(t) + b_ * math.sin(t)) * r - n * .06 for r, t in g]); C.add(f'Lens{s}', P, grid(33, 4), 'LensT', HEAD, np.array([(.5 + r * math.cos(t) / 1.03, .5 + r * math.sin(t) / 1.03) for r, t in g]), None, 0, nor=np.tile(n, (len(P), 1)), centre=o - n * 3)
def band(name, L, w, mat, off=.10, th=.045, n=60, line='dark', lw=.014, taper=None, dip=(0, 0)):
    """A strap over the hair through the points (phi, z); w: half width."""
    q = spline(L, n); Pc = hair(q[:, 0], q[:, 1], off); T = nrm(np.gradient(Pc, axis=0)); O = nrm(hair(q[:, 0], q[:, 1], off + .2) - Pc); O = nrm(O - T * np.sum(O * T, 1, keepdims=True)); B = np.cross(T, O); w = np.full(n, w) if taper is None else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(taper)), taper); S_ = [(-1, 0), (-1, .7), (-.9, 1), (.9, 1), (1, .7), (1, 0)]
    g_ = np.linspace(0, 1, n); of_ = off - dip[0] * sm(.10, .03, g_) - dip[1] * sm(.90, .97, g_); P = np.array([lay([c + b * k * w_ for k, h in S_], off_ + np.array([h * th for k, h in S_])) for c, b, o, w_, off_ in zip(Pc, B, O, w, of_)]).reshape(-1, 3); T_ = tris(grid(6, n)); fn = np.cross(P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]]); T_ = T_ if np.sum(fn * np.repeat(O, 6, 0)[T_[:, 0]]) >= 0 else T_[:, ::-1]; C.add(name, P, T_, mat, HEAD, np.c_[np.repeat(np.linspace(0, 1, n), 6), np.tile([0, .1, .15, .85, .9, 1], n)], line, lw, fix=False); return Pc, T, O, B
def buckle(name, c, T, O, B, a, b, r=.028, mat='Gold', bone=HEAD, lw=.010, fit=None):
    sq = .28 * min(a, b); q = [(sx * (a - sq) + sq * math.cos(math.radians(t0 + d)), sy * (b - sq) + sq * math.sin(math.radians(t0 + d))) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for d in (0, 30, 60, 90)]; P = [c + T * x + B * y + O * .05 for x, y in q]; P = P if fit is None else list(lay(P, fit)); C.tube(name, P + [P[0]], r, r, mat, bone, 8, caps=False, side=O, line='dark', lw=lw)
def gear(name, o, n, r, w8=HEAD, th=.09, lw=.010, up=V(0, 0, 1)):
    """A brass disc with a gear drawn on it."""
    lathe(name + 'Rim', o, n, [(-.02, r), (th * .6, r), (th, r * .9)], 'Gold', 28, lw=lw, w8=w8); n = nrm(n); a = nrm(np.cross(up, n)); b = np.cross(n, a); g = [(q, t) for q in (0, .5, .92) for t in np.linspace(0, 2 * np.pi, 29)]; C.add(name, [o + n * th + (a * math.cos(t) + b * math.sin(t)) * r * q for q, t in g], grid(29, 3), 'GearT', w8, np.array([(.5 + .5 * q * math.cos(t), .5 + .5 * q * math.sin(t)) for q, t in g]), None, 0, nor=np.tile(n, (len(g), 1)), centre=o - n * 3)
for s in (-1, 1):
    A_ = sp([(1425, 392), (1452, 420), (1482, 455), (1512, 493), (1545, 530)]); A_ = A_ if s > 0 else mir(A_); Pc, T, O, B = band(f'Strap{s}', A_, .205, 'Strap', dip=(0, .06))
    buckle(f'StrapBk{s}', Pc[14], T[14], O[14], B[14], .14, .25, fit=.175); C.tube(f'StrapPin{s}', [lay([Pc[14] + B[14] * d_], .20)[0] for d_ in (-.24, -.08, .10)], .02, .018, 'Gold', HEAD, 6, line='brown', lw=.007); k = 38; gear(f'Badge{s}', Pc[k] + O[k] * .085, nrm(O[k] + V(0, -.25, 0)), .215) ; lathe(f'PadEar{s}', hair(*(lambda q: (q[0] * s, q[1]))(sp([(1560, 546)])[0]), -.02), nrm(hair(sp([(1560, 546)])[0][0] * s, 1.2, .3) - hair(sp([(1560, 546)])[0][0] * s, 1.2)), [(-.26, .34), (-.02, .405), (.10, .415), (.150, .395), (.178, .35), (.200, .27), (.218, .16), (.224, 0)], 'Leather', 40, lw=.018); c_ = hair(*(lambda q: (q[0] * s, q[1]))(sp([(1560, 546)])[0]), -.02); n_ = nrm(hair(sp([(1560, 546)])[0][0] * s, 1.2, .3) - hair(sp([(1560, 546)])[0][0] * s, 1.2)); a_ = nrm(np.cross(V(0, 0, 1), n_)); b_ = np.cross(n_, a_); [C.tube(f'PadSt{s}{i_}', [c_ + n_ * .180 + (a_ * math.cos(t) + b_ * math.sin(t)) * .335 for t in np.linspace(2 * np.pi * i_ / 20, 2 * np.pi * (i_ + .6) / 20, 3)], .011, .008, 'StitchP', HEAD, 5) for i_ in range(20)]
Bp = bp([(1935, 527), (2000, 494), (2075, 476), (2155, 472), (2235, 476), (2310, 494), (2375, 527)]); PE = sp([(1575, 540)])[0]; Pc, T, O, B = band('StrapBack', [PE, ((PE[0] + Bp[0][0]) / 2, 1.27)] + Bp + [((360 - PE[0] + Bp[-1][0]) / 2, 1.27), (360 - PE[0], PE[1])], .215, 'Strap', off=.11, n=90, dip=(.07, .07)); buckle('StrapBuckle', Pc[45], T[45], O[45], B[45], .27, .32, .042, fit=.180); C.tube('StrapBPin', [lay([Pc[45] + T[45] * d_], .205)[0] for d_ in (-.27, -.05, .17)], .026, .022, 'Gold', HEAD, 6, line='brown', lw=.007)
c_ = V(0, -1.12, 2.98); C.tube('GogBridge', [(-.42, -1.26, 2.93), (-.2, -1.36, 2.97), (0, -1.39, 2.98), (.2, -1.36, 2.97), (.42, -1.26, 2.93)], [.17, .20, .20, .20, .17], [.06, .06, .06, .06, .06], 'Leather', HEAD, 16, side=V(0, .72, .7), line='dark', lw=.014)
