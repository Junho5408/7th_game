# face, ears, hair and goggles (run inside build.py)
HEAD = "head"; GF = .09; GU = -.085; PADP = (1472, 490); fb = (-1.6, 1.6, -1.6, 1.6)
nu, nv = 89, 116; ZT, ZB = 1.9, -1.392
FT = table([(1.9, 1.36, -1.30, .30, 2), (1.6, 1.42, -1.42, .30, 2), (1.2, 1.46, -1.56, .22, 2.3), (.8, 1.48, -1.62, .16, 3.2), (.4, 1.475, -1.585, .13, 3.6), (.1, 1.435, -1.575, .13, 3.5), (-.2, 1.335, -1.585, .15, 3.2), (-.4, 1.235, -1.60, .06, 3.0), (-.6, 1.12, -1.615, -.12, 2.8), (-.76, 1.00, -1.60, -.30, 2.65), (-.94, .795, -1.565, -.50, 2.4), (-1.03, .675, -1.55, -.64, 2), (-1.12, .545, -1.52, -.80, 2), (-1.21, .390, -1.49, -.96, 2.0), (-1.30, .232, -1.46, -1.08, 1.95), (-1.355, .120, -1.425, -1.22, 1.9), (-1.392, .02, -1.37, -1.31, 1.9)])
NOSE = table([(.55, 0, .12), (.35, .03, .12), (.2, .055, .11), (.1, .10, .11), (0, .185, .115), (-.09, .30, .115), (-.165, .385, .115), (-.215, .365, .12), (-.28, .29, .125), (-.34, .215, .125), (-.41, .165, .12), (-.5, .085, .11), (-.6, .03, .1), (-.7, 0, .1)])
PROFL = lambda z: -1.968 + mono(z, [-1.13, -.985, -.863, -.765, -.715, -.675, -.61, -.575, -.51, -.413, -.305, -.165], [.467, .44, .40, .34, .302, .312, .245, .218, .20, .158, .085, 0.])
zz = np.linspace(0, 1, nv); zz = ZB + (ZT - ZB) * np.interp(zz, [0, .30, .72, 1], [0, (-.55 - ZB) / (ZT - ZB), (.55 - ZB) / (ZT - ZB), 1]); u = np.linspace(-1, 1, nu); P = []
for z in zz:
    w, yf, ye, pw = FT(np.array([z]))[0]; t = u * np.pi / 2; n = 2 / pw; s = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** n; c = np.abs(np.cos(t)) ** n; x = w * s; y = ye + (yf - ye) * c; ax = np.abs(x); d, sg = NOSE(np.array([z]))[0]; y -= d * np.exp(-(ax / sg) ** 1.7)
    y -= np.exp(-(x / .22) ** 2) * (.072 * np.exp(-((z + .59) / .075) ** 2) + .050 * np.exp(-((z + .755) / .06) ** 2)) - .010 * np.exp(-(x / .2) ** 2) * np.exp(-((z + .86) / .05) ** 2)      # lips and the dip under them
    y += .27 * np.exp(-(np.abs(ax - .82) / .50) ** 4) * sm(-.80, -.02, z) * sm(1.30, .82, z); y -= .035 * np.exp(-(np.abs(ax - .85) / .44) ** 4) * np.exp(-((z - .80) / .09) ** 2)      # the eyes lie a little deeper, under a brow
    y -= .085 * np.exp(-(ax / .40) ** 2) * sm(-.04, .26, z) * sm(1.7, 1.2, z)      # the brow and the root of the nose, measured on the turntable's side view
    y += .15 * np.exp(-((ax - .48) / .26) ** 2) * np.exp(-((z + .64) / .17) ** 2)      # the corners of the mouth lie further back, so that the smile is seen from the side
    if -1.2 < z < -.23: k_ = np.exp(-(ax / np.interp(z, [-1.1, -.86, -.60, -.42, -.28], [.30, .26, .24, .15, .11])) ** 2) * sm(-.23, -.30, z) * sm(-1.18, -1.0, z); y = y * (1 - k_) + PROFL(z) * k_      # the line from the nose to the chin, measured on the turntable's side view
    P += [(a, b, z) for a, b in zip(x, y)]
P = np.array(P); FACE_P = P.reshape(nv, nu, 3); prox = lambda q: np.asarray(q) - V(0, .35, 0)
def uvbox(b, x, y): return np.c_[(np.asarray(x) - b[0]) / (b[1] - b[0]), (np.asarray(y) - b[2]) / (b[3] - b[2])]
C.add('FaceIn', (P - V(0, .3, .4)) * V(.88, .80, .88) + V(0, .52, .4), grid(nu, nv), 'JawUnder', HEAD, None, None, 0, fix=False); C.parts[-1]['T'] = np.vstack([C.parts[-1]['T'], C.parts[-1]['T'][:, ::-1]]) if 0 else C.parts[-1]['T']
C.add('Face', P, grid(nu, nv), 'Face', HEAD, uvbox(fb, P[:, 0], P[:, 2]), 'skin', .018 * (1 - .95 * np.exp(-((np.abs(P[:, 0]) - .44) / .24) ** 4) * np.exp(-((P[:, 2] + .66) / .30) ** 4)) * (1 - np.exp(-((np.abs(P[:, 0]) - .62 - .26 * sm(-.62, -.45, P[:, 2]) * sm(.18, .02, P[:, 2])) / .50) ** 8) * (.45 + .55 * sm(-.42, -.25, P[:, 2])) * sm(-.92, -.80, P[:, 2]) * sm(1.4, 1.2, P[:, 2]) * (.88 + .12 * sm(-.45, -.25, P[:, 2])) * (1 - sm(.80, .92, np.tile(np.abs(np.linspace(-1, 1, nu)), nv)) * sm(-.05, -.30, P[:, 2]))), nor=prox(P), centre=V(0, .5, 0)); C.parts[-1]['ON'] = (lambda p_, g_, q_: nrm(p_['N'] * (1 - g_) + q_ * g_))(C.parts[-1], np.maximum(sm(.38, .58, np.abs(P[:, 0])), sm(-1.0, -1.12, P[:, 2]))[:, None], normals(C.parts[-1]['P'], C.parts[-1]['T']))      # the ink line follows the true form, not the smoothed light: else the far cheek loses it
_fn = normals(C.parts[-1]['P'], C.parts[-1]['T']); C.parts[-1]['lw'] = C.parts[-1]['lw'] * (1 - sm(.62, .46, np.abs(_fn[:, 0])) * sm(.30, .42, np.abs(P[:, 0])) * sm(-1.0, -.85, P[:, 2]) * sm(.15, 0, P[:, 2]))      # no line where the near cheek hides the mouth
def skin(x, z):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); o = []
    for a, b in zip(x.ravel(), z.ravel()):
        j = int(np.clip(np.searchsorted(zz, b) - 1, 0, nv - 2)); k = (b - zz[j]) / (zz[j + 1] - zz[j]); o.append(np.interp(a, FACE_P[j, :, 0], FACE_P[j, :, 1]) * (1 - k) + np.interp(a, FACE_P[j + 1, :, 0], FACE_P[j + 1, :, 1]) * k)
    return np.array(o).reshape(x.shape)
# the nose's own contour: a thin fin on its ridge, seen as a small angled line from beside and not at all from the front
zn = np.linspace(.06, -.33, 26); nw = .036 * np.interp(np.linspace(0, 1, 26), [0, .35, .72, .9, 1], [0, .5, 1, .7, 0]); C.mat('NoseLn', (146, 92, 80), (150, 98, 88), cast=0, thr=-1); yn = skin(0 * zn, zn); yn = yn
# the light on the nose is a small card across its ridge: seen from the front, edge-on from beside
hz_ = spline(np.array([(.010, -.02), (.044, -.075), (.050, -.13), (.026, -.185), (-.016, -.19), (-.034, -.14), (-.022, -.075), (.010, -.02)]), 26)[:-1]; nh_ = len(hz_); hz_ = np.vstack([hz_.mean(0) + (hz_ - hz_.mean(0)) * q_ for q_ in (.02, .35, .7, 1)]); C.mat('NoseHi', (252, 236, 224), (252, 234, 222), cast=0, thr=-1); th_ = tris(grid(nh_, 4, True)); C.add('NoseHi', np.c_[hz_[:, 0], skin(0 * hz_[:, 0], hz_[:, 1]) - .004, hz_[:, 1]], np.vstack([th_, th_[:, ::-1]]), 'NoseHi', HEAD, None, None, 0, nor=np.tile(V(0, -1, 0), (len(hz_), 1)), fix=False)
# lids and lashes: the eye itself is painted; to blink, a patch of skin rolls down over it and a real lash comes out
X0 = .755; EYE = .065; cv = lambda L, x: (lambda q: np.interp(x, q[:, 0], q[:, 1]))(spline(L, 200))
SHUT = [(x_, z_ - .065) for x_, z_ in [(.40, .30), (.52, .235), (.66, .195), (.80, .185), (.95, .20), (1.10, .245), (1.24, .315), (1.35, .40)]]; HAPPY = [(x_, z_ - .065) for x_, z_ in [(.43, .20), (.55, .285), (.68, .335), (.82, .35), (.96, .325), (1.10, .27), (1.24, .19), (1.34, .15)]]
for s in (-1, 1):
    ax = np.linspace(.30, 1.47, 44); top = cv([(.28, .50), (.42, .70), (.58, .83), (.80, .885), (1.0, .875), (1.2, .81), (1.36, .72), (1.48, .60)], ax) - EYE; low = np.interp(ax, [.28, .45, .6, .75, .95, 1.1, 1.25, 1.40, 1.48], [.34, .10, .055, .035, .045, .10, .16, .30, .42]) - EYE; on = lambda a, z, off: np.c_[s * a, skin(s * a, z) - off, z]; nz = 12
    roll = lambda a_, b_, off, n: np.vstack([on(ax, a_ * (1 - k) + b_ * k, off + .020 * math.sin(math.pi * k) + .030 * k) for k in np.linspace(0, 1, n)]); c0, c1 = cv(SHUT, ax), cv(HAPPY, ax)      # both lids run to the line of the lash, so that no iris is left beside it
    bl = roll(top, c0, .016, nz); jy = roll(top, c1, .016, nz); M_ = dict(blink=bl, joy=jy); M_['wink' if s > 0 else 'winkR'] = jy
    b2 = roll(low, c0, .014, 5); j2 = roll(low, c1, .014, 5); M2 = dict(blink=b2, joy=j2); M2['wink' if s > 0 else 'winkR'] = j2; C.add(f'Lid2{s}', np.vstack([on(ax, low, .040)] * 5), grid(44, 5), 'Lid', HEAD, uvbox(fb, b2[:, 0], b2[:, 2]), nor=prox(b2), morph=M2, fix=False)
    C.add(f'Lid{s}', np.vstack([on(ax, top, .062)] * nz), grid(44, nz), 'Lid', HEAD, uvbox(fb, bl[:, 0], bl[:, 2]), nor=prox(bl), morph=M_, fix=False)
    lx = np.linspace(.42, 1.35, 30); wd = np.interp(np.linspace(0, 1, 30), [0, .2, .5, .8, .92, 1], [.05, .7, 1.0, 1.0, .7, .05])
    ledge = lambda z, th: np.concatenate([on(lx, z + a * wd * th, b) for a, b in ((.9, -.02), (1.0, .060), (-.6, .058), (-1.0, -.02))]); lash = np.concatenate([on(lx, np.interp(lx, ax, top), .066)] * 4)
    J_ = ledge(cv(HAPPY, lx), .036); M_ = dict(blink=ledge(cv(SHUT, lx), .034), joy=J_); M_['wink' if s > 0 else 'winkR'] = J_; C.add(f'Lash{s}', lash, grid(30, 4), 'Lash', HEAD, morph=M_)
    # brows: thin strips that the face can lower and lift
    bx = np.linspace(.34, 1.20, 20); bz = cv([(.33, .955), (.50, 1.00), (.70, 1.055), (.90, 1.10), (1.20, 1.125)], bx) - .06; bw = np.interp(np.linspace(0, 1, 20), [0, .10, .32, .6, 1], [.10, .72, 1, .75, .06]) * .027; br = lambda dz, dx=0.: np.vstack([on(bx + dx, bz + dz + bw, .012), on(bx + dx, bz + dz - bw, .012)])
    br_ = lambda dz: np.vstack([on(bx, bz + dz + bw + .011, .006), on(bx, bz + dz - bw - .009, .006)]); C.mat('BrowInk', (58, 62, 82), (52, 56, 76), cast=0, thr=-1); C.add(f'BrowInk{s}', br_(0), grid(20, 2), 'BrowInk', HEAD, nor=prox(br_(0)), morph=dict(angry=br_(np.linspace(-.24, .02, 20)), lift=br_(.10)))
    C.add(f'Brow{s}', br(0), grid(20, 2), 'Brow', HEAD, nor=prox(br(0)), morph=dict(angry=br(np.linspace(-.24, .02, 20)), lift=br(.10)))
# the mouth opens in three shapes: a laugh, a small round one, a grin
q = np.linspace(-1, 1, 25)
def mshape(w, z0, up, dn, off, n=8):      # up: how the upper edge is bent, dn: depth of the lower edge
    return np.vstack([np.c_[q * w, skin(q * w, z0 + up * q * q - dn * k * np.sqrt(np.maximum(0, 1 - q * q)) ** .8) - off, z0 + up * q * q - dn * k * np.sqrt(np.maximum(0, 1 - q * q)) ** .8] for k in np.linspace(0, 1, n)])
rest = mshape(.05, -.70, 0, .0, -.05); zM = -.64
C.add('MouthHole', rest, grid(25, 8), 'MouthIn', HEAD, None, None, 0, nor=prox(rest), morph=dict(laugh=mshape(.375, zM + .01, .035, .40, .012), oh=mshape(.20, zM + .06, -.06, .26, .012), grin=mshape(.37, zM - .02, .09, .20, .012)))
def tongue(w, z0, dn, off): return np.vstack([np.c_[q * w, skin(q * w, z0 + dn * k * (1 - q * q)) - off, z0 + dn * k * (1 - q * q)] for k in np.linspace(-1, 1, 5)])
C.add('Tongue', tongue(.04, -.72, .0, -.06), grid(25, 5), 'Tongue', HEAD, None, None, 0, nor=prox(tongue(.04, -.72, .0, -.06)), morph=dict(laugh=tongue(.235, zM - .275, .085, .018), oh=tongue(.13, zM - .13, .05, .018)))
tr = mshape(.05, -.70, 0, .0, -.06, 8); C.add('Teeth', tr, grid(25, 8), 'Teeth', HEAD, None, None, 0, nor=prox(tr), morph=dict(laugh=mshape(.335, zM + .008, .025, .075, .020, 8), grin=mshape(.355, zM - .022, .088, .185, .034, 8)))
tl = lambda w, z0, up, dn, off: np.vstack([np.c_[q * w, skin(q * w, z) - off, z] for d_ in (.006, -.006) for z in [z0 + up * q * q - dn * np.sqrt(np.maximum(0, 1 - q * q)) ** .8 + d_ * (1 - q ** 4)]]); C.mat('ToothL', (186, 176, 186), (170, 160, 172), cast=0, thr=-1); C.add('ToothL', tl(.05, -.70, 0, 0, -.06), grid(25, 2), 'ToothL', HEAD, None, None, 0, nor=prox(tl(.05, -.70, 0, 0, -.06)), morph=dict(grin=tl(.345, zM - .022, .088, .098, .040)), fix=False)
ln = lambda w, z0, up, dn, off, th: np.vstack([np.c_[a * w, skin(a * w, z) - off, z] for th_ in (1, -1) for a, z in [(np.r_[q, q[::-1]], np.r_[z0 + up * q * q, z0 + up * q * q - dn * np.sqrt(np.maximum(0, 1 - q * q)) ** .8] + th_ * th * np.r_[np.ones(25), -np.ones(25)])]])
C.add('MouthLine', ln(.05, -.70, 0, 0, -.06, .002), grid(50, 2), 'Lash', HEAD, None, None, 0, morph=dict(laugh=ln(.375, zM + .01, .035, .40, .022, .010), oh=ln(.20, zM + .06, -.06, .26, .022, .009), grin=ln(.368, zM - .02, .09, .20, .050, .012)))
# under the jaw, neck
kk = [j for j in range(nv) if zz[j] < .25][::-1]; F_ = FACE_P.reshape(-1, 3); E0 = F_[[j * nu for j in kk] + list(range(1, nu - 1)) + [j * nu + nu - 1 for j in kk[::-1]]]; J = []
for t in np.linspace(0, 1, 9): a = E0 * (1 - t) + np.c_[E0[:, 0] * .30, np.maximum(E0[:, 1], -.25) * .2 + .05, np.full(len(E0), -1.05)] * t; a[:, 2] += .12 * np.sin(t * np.pi); J.append(a)
C.mat('JawNeck', (208, 146, 122), (200, 138, 114), cast=0); C.add('Jaw', np.vstack(J), grid(len(E0), 9), 'JawNeck', HEAD, None, None, 0, centre=V(0, .2, 0))
jl = [j for j in range(nv) if zz[j] < -.22][::-1]; JL = np.asarray(even(np.vstack([FACE_P[jl, 0], FACE_P[jl[::-1], -1]]), 81)); [JL.__setitem__(slice(1, -1), (JL[:-2] + 2 * JL[1:-1] + JL[2:]) / 4) for _ in range(4)]; jq = np.abs(np.linspace(-1, 1, 81)); C.tube('JawInk', JL + V(0, .012, -.002), np.interp(jq, [0, .8, 1], [.013, .011, .001]), np.interp(jq, [0, .8, 1], [.013, .011, .001]), 'JawLine', HEAD, 6)      # the ink along the jaw, from ear to ear
neckw = W.ladder(V(0, 0, 1), ['chest', ((-2.6, -2.1), 'neck'), ((-1.75, -1.15), 'head')])
_nk = [(.42, 1.1), (.46, .74), (.54, .56), (.63, .47), (.87, .47), (.96, .60), (1.04, .76), (1.08, 1.1)]; _np = A.sheet(512, 512, (0, 1, 0, 1), (212, 148, 121), [('poly', [(x_ + d_, y_) for x_, y_ in _nk], (212, 148, 121), .004, 1.) for d_ in (-1, 0)] + [('poly', [(-.1, -.1), (1.1, -.1), (1.1, .48), (-.1, .48)], (222, 163, 137), .07, 1.), ('poly', [(-.1, .60), (1.1, .60), (1.1, 1.1), (-.1, 1.1)], (176, 124, 108), .05, .85), ('poly', [(.605, .745), (.625, .690), (.67, .618), (.715, .562), (.75, .537), (.785, .562), (.83, .618), (.875, .690), (.895, .745), (.88, .82), (.62, .82)], (38, 20, 22), .0015, 1.)]); C.mat('NeckT', shade=(250, 226, 214), thr=-.82, cast=0, tex=_np.done())
C.tube('NeckSkin', [(0, .36, -2.7), (0, .20, -2.1), (0, .0, -1.5), (0, .02, -.9), (0, .20, -.3)], [.56, .55, .58, .62, .66], [.50, .49, .53, .60, .6], 'NeckT', neckw, 28, line='skin', lw=.014)
# ears: a thin shell standing off the head, drawn in the side view
eo = spline([(1531, 640), (1545, 626), (1563, 624), (1578, 638), (1586, 666), (1581, 694), (1561, 717), (1541, 731), (1524, 729), (1516, 712), (1517, 680), (1522, 656), (1531, 640)], 64)[:-1]; ey, ez = hy(1546 + (eo[:, 0] - 1540) * 1.12), hz(eo[:, 1]) + .13; ec = np.array([ey.mean(), ez.mean()])
for s in (-1, 1):
    pt = lambda y, z, lift: np.stack([s * (1.12 + (y - .12) * .98 + lift * .88), y - lift * .50 - .44, z], -1); R_ = []
    for k, l in ((0, .02), (.35, .03), (.62, .055), (.84, .10), (.95, .11), (1.0, .075), (1.0, 0), (.9, -.05)): R_.append(pt(ec[0] + (ey - ec[0]) * k, ec[1] + (ez - ec[1]) * k, l))
    G_ = np.array(R_); Y_ = np.concatenate([ec[0] + (ey - ec[0]) * k for k in (0, .35, .62, .84, .95, 1, 1, .9)]); Z_ = np.concatenate([ec[1] + (ez - ec[1]) * k for k in (0, .35, .62, .84, .95, 1, 1, .9)]); G_ = (G_ - V(0, .5, .2)) * V(1, .90, 1.10) + V(0, .5 - .21, .20); G_[..., 0] -= s * .16 * (np.maximum(sm(ey.min() + .30, ey.min(), Y_), sm(ez.min() + .20, ez.min(), Z_) * sm(ey.max() - .05, ey.min() + .15, Y_))).reshape(G_.shape[:2]); C.add(f'Ear{s}', G_.reshape(-1, 3), grid(len(ey), 8, True), 'Ear', HEAD, np.c_[((Y_ * HP + 1500 - 1546) / 1.12 + 1540 - 1505) / 93, (-(826 - (Z_ + 1.36) * HP) + 740) / 128], 'skin', .016 * sm(ey.min() + .26, ey.min() + .44, Y_) * sm(ez.max() - .10, ez.max() - .32, Z_) * sm(ez.min() + .08, ez.min() + .24, Z_), centre=V(s * 1.2, .5, 0))

# ================================================================ hair
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bob.py')).read())      # bob(), surf(), addlock()
import locks; lsrc_ = inspect.getsource(locks.lock_grid) + inspect.getsource(locks.edge) + inspect.getsource(locks.deep) + repr((locks.SHADE, locks.STROKE, locks.INK, locks.LIGHT, locks.LIGHTF)); bf, tf = cached('hairmap', locks.LOCKS, lsrc_, key='H'); bt_, tt_ = cached('hairmap', locks.TEAL, lsrc_, True, key='T')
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
C.mat('Lock', shade=(232, 235, 244), thr=-.10, soft=.05, tex=tf, cast=0); C.mat('LockT', shade=(200, 212, 224), thr=-.10, soft=.05, tex=tt_, cast=0)
C.tube('SlitFill', np.array([surf(a_, 1.33, -.10).ravel() for a_ in np.linspace(284, 316, 9)]), .20, .02, 'HairFill', HEAD, 8, side=V(0, 0, 1))      # behind the slit beside the strap
C.mat('HairFill', (164, 167, 183), (152, 156, 175), thr=-.6, cast=0);
# stray strands that hang outside the bob, and a fine line down the ridge of her nose: a fin that only shows from the side
for i_, (a0, a1, z0, z1, o0, o1, w_) in enumerate(((92, 84, .9, -.86, .08, .11, .046), (268, 277, .9, -.86, .08, .11, .046))):
    q_ = np.linspace(0, 1, 34); z_ = z0 + (z1 - z0) * q_; W_ = np.array([surf(x_, y_, o_).ravel() for x_, y_, o_ in zip(a0 + (a1 - a0) * q_ ** 2, z_, o0 + (o1 - o0) * np.sin(np.pi * .62 * q_) - .10 * q_ ** 5)])
    if abs((a0 + 180) % 360 - 180) < 120: W_ = W_ * V(1.05, 1, 1)
    C.tube(f'Stray{i_}', W_, w_ * np.interp(q_, [0, .3, .65, 1], [.02, .8, 1, .02]), .010, 'HairFill', HEAD, 6, side=nrm(np.cross(np.gradient(W_, axis=0), W_ * V(1, 1, 0) - V(0, YC, 0))), line='lock', lw=.008)
mid_ = FACE_P[:, nu // 2]; tip_ = int(np.argmin(np.where((mid_[:, 2] > -.6) & (mid_[:, 2] < .35), mid_[:, 1], 9))); print('nose tip', mid_[tip_].round(3)); zt_ = mid_[tip_, 2]; zq_ = np.linspace(zt_ + .24, zt_ - .10, 22); yq_ = np.interp(zq_, mid_[:, 2], mid_[:, 1]); f_ = np.interp(np.linspace(0, 1, 22), [0, .3, .75, 1], [.0, .016, .022, .0]); NP = np.vstack([np.c_[0 * zq_, yq_ + .006, zq_], np.c_[0 * zq_, yq_ - f_, zq_]]); NF = grid(22, 2)
C.mat('NoseLine', (176, 108, 88), (176, 108, 88), cast=0); C.add('NoseLine', NP, np.vstack([tris(NF), tris(NF)[:, ::-1]]), 'NoseLine', HEAD, None, None, 0, fix=False)
CAST = []
for k in locks.LOCKS:      # the shade of the fringe on her brow: every lock seen from the front, a little lower
    if k['kind'] == 'F' and k['name'] != 'F0b': ga_, gz_, *_ = locks.lock_grid(k); e_ = np.vstack([np.c_[ga_[:, 0], gz_[:, 0]], np.c_[ga_[::-1, -1], gz_[::-1, -1]]]); G_ = surf(e_[:, 0], e_[:, 1], .1); CAST.append([(round(321 + x_ * 110, 1), round(-676.4 + (z_ - .035 + .22 * k['name'].startswith('F2') * sm(1.0, 1.3, abs(x_)) * sm(.6, .1, z_)) * 110, 1)) for x_, _, z_ in G_[::2]])
C.mat('Face', shade=(250, 214, 200), thr=-.30, soft=.02, cast=0, proxy=True, tex=cached('face', False, CAST)[1], q=95)
for k in locks.LOCKS:
    if k['kind'] == 'F': addlock(dict(k, name='Fringe' + k['name']), 'Lock', cheekw(1) if k['name'].startswith('F2') else cheekw(-1) if k['name'].startswith('F3') else HEAD, bf, lw=.018)
C.mat('TealFr', (24, 82, 105), (17, 64, 87), thr=.02, cast=0); neckteal('TealFr', bobw(.35), bt_)
for k in locks.TEAL: addlock(dict(k, name='Teal' + k['name']), 'LockT', bobw(.9), bt_, lw=.005 if k['name'] == 'T0' else .012)
C.mat('HairTop', (166, 169, 184), (150, 155, 175), thr=-.6, cast=0)
# one closed cap underneath, so that no gap opens between the locks
ph, zc = np.meshgrid(np.linspace(-19, 341, 121), np.r_[3.499, 3.47, 3.40, 3.28, np.linspace(3.1, .10, 30)]); g_ = surf(ph, zc, -.05 - .05 * sm(3.499, 3.28, zc)); aw_ = np.abs((ph[0] + 180) % 360 - 180); keep = [[zc[j + 1, i] > (1.95 if aw_[i] < 52 else 1.35 if aw_[i] < 66 else 1.35 if aw_[i] < 75 else .95 if aw_[i] < 90 else .80) for i in range(120)] for j in range(33)]; C.add('CapIn', g_.reshape(-1, 3), grid(121, 34, keep=keep), 'Lock', HEAD, np.c_[(ph.ravel() - bf[0]) / (bf[1] - bf[0]), (zc.ravel() - bf[2]) / (bf[3] - bf[2])], 'hair', np.interp(zc.ravel(), [1.6, 2.2, 3.0, 3.3, 3.5], [0, .066, .066, .040, .024]), centre=V(0, .3, 1))      # its ink shows round the crown as one clean outline
C.mat('TealInk', (18, 60, 82), (16, 54, 76), cast=0)
# the curl on the crown
C.mat('CurlS', (176, 180, 195), (143, 150, 175), thr=.22, cast=0)
C.mat('HairGap', (88, 97, 128), (78, 87, 118), cast=0); C.mat('HairLn', (122, 134, 168), (104, 116, 150), cast=0); ph_t = np.linspace(97, 263, 167)
_a, _z = np.meshgrid(np.linspace(0, 360, 73), np.array([3.495, 3.47, 3.43, 3.36, 3.25, 3.1, 2.9, 2.65, 2.4, 2.1])); C.add('HairHull', surf(_a, _z, .002 - .07 * sm(85, 60, np.abs((_a + 180) % 360 - 180))).reshape(-1, 3) + np.outer(.026 * sm(3.30, 3.45, _z), V(0, 0, 1)), grid(73, 10), 'HairTop', HEAD, None, 'lock', (.042 * sm(2.15, 2.75, _z) * np.maximum(sm(70, 95, np.abs((_a + 180) % 360 - 180)), sm(2.9, 3.2, _z))).ravel(), centre=V(0, YC, 2))      # one plain skin under the locks: nothing shows through between them, and it carries the outline of the crown
C.mat('Whorl', (136, 142, 166), (130, 136, 162), thr=-.6, cast=0); lathe0 = [(0, .15), (.022, .11), (.035, .06), (.04, 0)]; t_ = np.linspace(0, 2 * np.pi, 25); C.add('CrownDot', np.array([(r * .62 * math.cos(t), YC + r * .62 * math.sin(t), 3.50 + h * .4) for h, r in lathe0 for t in t_]), grid(25, 4), 'Whorl', HEAD, None, None, 0, centre=V(0, YC, 2))
crv_ = lambda a_: (lambda zs_, S_: (zs_, np.hypot(S_[:, 0], S_[:, 1] - YC)))(np.linspace(3.485, 2.9, 200), surf(np.full(200, a_), np.linspace(3.485, 2.9, 200)))
for i_, (a_, r1_, wd_) in enumerate(((84, .95, .030), (128, .80, .026), (152, 1.0, .036), (185, .72, .030), (207, 1.0, .036), (238, .78, .026), (280, .95, .030))):      # the partings run together in one whorl
    q_ = np.linspace(0, 1, 26); r1_ = r1_ * 1.35 if q_[0] == 0 else r1_; r_ = .05 + (r1_ - .05) * q_; az_ = a_ + 26 * (1 - q_) ** 2; W_ = []
    for aa, rr in zip(az_, r_): zs_, rs_ = crv_(aa); W_.append(surf(aa, float(np.interp(rr, rs_, zs_)), .012).ravel() + V(0, 0, .036))
    C.tube(f'Whorl{i_}', np.array(W_), wd_ * np.interp(q_, [0, .25, .7, 1], [.5, 1, .7, .02]), .006, 'Whorl', HEAD, 6, side=np.cross(nrm(np.gradient(np.array(W_), axis=0)), V(0, 0, 1)))
q = np.linspace(0, 1, 34); K_ = spline([(.02, 3.20), (-.09, 3.44), (-.21, 3.69), (-.19, 3.97), (-.02, 4.17), (.23, 4.28), (.48, 4.29), (.72, 4.18)], 34); dg = nrm(V(.52, .854, 0)); Cq = np.outer(K_[:, 0] * 1.08, dg) + np.c_[0 * q, 0 * q - .58, K_[:, 1] - .11]; w_ = np.interp(q, [0, .18, .34, .48, .62, .76, .9, 1], [.075, .10, .150, .170, .13, .072, .025, .002])
Cq = Cq[0] + (Cq - Cq[0]) * V(1.06, 1.06, 1.00) + np.outer(.12 * sm(.30, 1., q) ** 1.5 - .07 * np.sin(np.pi * np.clip(q / .6, 0, 1)), V(dg[1], -dg[0], 0)); w_ = w_ * 1.05; C.tube('Curl', Cq, w_ * .84, w_ * .50, 'CurlS', HEAD, 16, side=np.cross(nrm(np.gradient(Cq, axis=0)), V(-dg[1], dg[0], 0)), line='hair', lw=np.repeat(np.interp(q, [0, .72, .9, 1], [.016, .015, .007, .004]), 17))
cv_ = nrm(np.gradient(nrm(np.gradient(Cq, axis=0)), axis=0)); C.mat('CurlD', (139, 146, 172), (128, 136, 164), cast=0); 0 and [C.tube(f'CurlSh{g_ > 0}', (Cq + cv_ * (w_ * .26)[:, None] + V(dg[1], -dg[0], 0) * g_ * (w_ * .62)[:, None])[4:22], (w_ * .50)[4:22] * np.interp(np.arange(18), [0, 4, 12, 17], [.1, 1, 1, .05]), (w_ * .24)[4:22] * np.interp(np.arange(18), [0, 4, 12, 17], [.1, 1, 1, .05]), 'CurlD', HEAD, 8, side=cv_[4:22]) for g_ in (-1, 1)]
nq = nrm(np.gradient(Cq, axis=0)); bn = V(dg[1], -dg[0], 0); wq = np.cross(nq, bn)
for a_, k_ in ((.30, .010),):
    for s in (): r_ = slice(7, 18); C.tube(f'CurlLn{a_ > 0}{s}', Cq[r_] + wq[r_] * (w_[r_] * a_)[:, None] + bn * s * (w_[r_] * .85 * math.sqrt(1 - a_ * a_))[:, None], k_, .006, 'HairLn', HEAD, 5)
# ================================================================ goggles
C.mat('GogL', (70, 49, 39), (46, 33, 27), thr=-.55, cast=0, spec=((130, 98, 74), .965)); C.mat('GogD', (48, 34, 27), (40, 28, 23), cast=0); C.mat('StitchP', (138, 104, 78), (112, 82, 60), cast=0)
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
    n = nrm(V(s * .24, -.60, .76)); o = V(s * .875, -1.215 - GF, 3.12 + GU) - nrm(V(s * .41, -.52, .75)) * .17
    lathe(f'GogPad{s}', o, n, [(-.24, .52), (-.232, .57), (-.26, .60), (-.33, .62), (-.40, .60)], 'GogL', 48, lw=.016); ga_ = nrm(np.cross(V(0, 0, 1), n)); gb_ = np.cross(n, ga_); 0 and C.tube(f'GogStitch{s}', [o - n * .262 + (ga_ * math.cos(t) + gb_ * math.sin(t)) * .592 for t in np.linspace(0, 2 * np.pi, 49)], .010, .006, 'StitchP', HEAD, 5, caps=False)
    lathe(f'GogCup{s}', o - n * .56, n, [(.24, .540), (.262, .556), (.29, .556), (.305, .543), (.46, .543), (.475, .557), (.545, .557), (.57, .537), (.58, .485), (.52, .47)], 'BrassT', lw=.014); C.tube(f'GogBand{s}', [o - n * .25 + (nrm(np.cross(V(0, 0, 1), n)) * math.cos(a) + np.cross(n, nrm(np.cross(V(0, 0, 1), n))) * math.sin(a)) * .546 for a in np.linspace(0, 2 * np.pi, 41)], .018, .018, 'BrassDark', HEAD, 6, caps=False)
    C.tube(f'GogSeam{s}', [o + n * .004 + (nrm(np.cross(V(0, 0, 1), n)) * math.cos(a) + np.cross(n, nrm(np.cross(V(0, 0, 1), n))) * math.sin(a)) * .468 for a in np.linspace(0, 2 * np.pi, 49)], .026, .018, 'GogD', HEAD, 6, caps=False)
    a_ = nrm(np.cross(V(0, 0, 1), n)); b_ = np.cross(n, a_); g = [(r, t) for r in (0, .2, .34, .475) for t in np.linspace(0, 2 * np.pi, 33)]; P = np.array([o - n * (.005 + .10 * (r / .505) ** 2 - .10) + (a_ * math.cos(t) + b_ * math.sin(t)) * r - n * .06 for r, t in g]); C.add(f'Lens{s}', P, grid(33, 4), 'LensT', HEAD, np.array([(.5 + r * math.cos(t) / 1.03, .5 + r * math.sin(t) / 1.03) for r, t in g]), None, 0, nor=np.tile(n, (len(P), 1)), centre=o - n * 3)
PRESS = []; PADO = [(.33 * math.cos(a_), .31 * math.sin(a_)) for a_ in np.linspace(-1.571, 1.571, 25)] + [(-.40, .205), (-.40, -.205)]; ins_ = lambda k: [(.5 + x_ * k - .01, .5 + y_ * k) for x_, y_ in PADO + PADO[:1]]; C.mat('PadT', shade=(200, 186, 184), thr=-.4, cast=0, tex=A.sheet(512, 512, (0, 1, 0, 1), (58, 40, 33), [('poly', ins_(.93), (80, 56, 45), .008, 1.), ('poly', ins_(.55), (98, 70, 56), .10, .8)] + [('poly', [(x_ - .004, y_ - .004), (x_ + .006, y_ - .004), (x_ + .006, y_ + .006), (x_ - .004, y_ + .006)], (50, 34, 28), .002, 1.) for x_, y_ in spline(ins_(.80), 64)]).done())
def band(name, L, w, mat, off=.10, th=.045, n=60, line='dark', lw=.014, taper=None, dip=(0, 0), end=.66):
    """A strap over the hair through the points (phi, z); w: half width."""
    q = spline(L, n); Pc = hair(q[:, 0], q[:, 1], off); T = nrm(np.gradient(Pc, axis=0)); O = nrm(hair(q[:, 0], q[:, 1], off + .2) - Pc); O = nrm(O - T * np.sum(O * T, 1, keepdims=True)); B = np.cross(T, O); PRESS.append((Pc, O, float(np.max(w)) + .02)); w = np.full(n, w) if taper is None else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(taper)), taper); S_ = [(-1, 0), (-1, .7), (-.9, 1), (.9, 1), (1, .7), (1, 0)]
    g_ = np.linspace(0, 1, n); of_ = off - dip[0] * sm(.055, .02, g_) - dip[1] * (sm(end, end + .08, g_) if dip[0] == 0 else sm(.945, .98, g_)); P = np.array([lay([c + b * k * w_ for k, h in S_], off_ + np.array([h * th for k, h in S_])) for c, b, o, w_, off_ in zip(Pc, B, O, w, of_)]).reshape(-1, 3); T_ = tris(grid(6, n)); fn = np.cross(P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]]); T_ = T_ if np.sum(fn * np.repeat(O, 6, 0)[T_[:, 0]]) >= 0 else T_[:, ::-1]; C.add(name, P, T_, mat, HEAD, np.c_[np.repeat(np.linspace(0, 1, n), 6), np.tile([0, .1, .15, .85, .9, 1], n)], line, lw, fix=False); return Pc, T, O, B
def buckle(name, c, T, O, B, a, b, r=.028, mat='Gold', bone=HEAD, lw=.010, fit=None):
    sq = .28 * min(a, b); q = [(sx * (a - sq) + sq * math.cos(math.radians(t0 + d)), sy * (b - sq) + sq * math.sin(math.radians(t0 + d))) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for d in (0, 30, 60, 90)]; P = [c + T * x + B * y + O * .05 for x, y in q]; P = P if fit is None else list(lay(P, fit)); C.tube(name, P + [P[0]], r, r, mat, bone, 8, caps=False, side=O, line='dark', lw=lw)
def gear(name, o, n, r, w8=HEAD, th=.09, lw=.010, up=V(0, 0, 1), face='GearT'):
    """A brass disc with a gear drawn on it."""
    lathe(name + 'Rim', o, n, [(-.02, r), (th * .6, r), (th, r * .9)], 'Gold', 28, lw=lw, w8=w8); n = nrm(n); a = nrm(np.cross(up, n)); b = np.cross(n, a); g = [(q, t) for q in (0, .5, .92) for t in np.linspace(0, 2 * np.pi, 29)]; C.add(name, [o + n * th + (a * math.cos(t) + b * math.sin(t)) * r * q for q, t in g], grid(29, 3), face, w8, np.array([(.5 + .5 * q * math.cos(t), .5 + .5 * q * math.sin(t)) for q, t in g]), None, 0, nor=np.tile(n, (len(g), 1)), centre=o - n * 3)
for s in (-1, 1):
    A_ = sp([(1399, 384), (1430, 410), (1463, 446)] + ([(1482, 484), (1496, 512), (1506, 538)] if s > 0 else [(1469, 473)])); A_ = A_ if s > 0 else mir(A_); Pc, T, O, B = band(f'Strap{s}', A_, .205, 'Strap', off=.050, dip=(0, .30), end=.47 if s > 0 else .20)
    kb = 13 if s > 0 else 18; kc_ = lay([Pc[kb]], .235 if s > 0 else .30)[0]; no_ = nrm(np.cross(T[kb], B[kb])); no_ = no_ * np.sign(no_ @ (kc_ - V(0, YC, 1.4))); fr_ = [(sx * (.140 - .05) + .05 * math.cos(math.radians(t0 + d_)), sy * (.225 - .05) + .05 * math.sin(math.radians(t0 + d_))) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for d_ in (0, 30, 60, 90)]; C.tube(f'StrapBk{s}', [kc_ + T[kb] * x_ + B[kb] * y_ - no_ * (.045 * (y_ / .225) ** 2) for x_, y_ in fr_ + fr_[:1]], .036, .034, 'Gold', HEAD, 8, side=no_, caps=False, line='brown', lw=.010); FA_ = Pc[kb] - T[kb] * (.10 if s < 0 else -.17); FB_ = hair(*(lambda q: (q[0] * s, q[1]))(sp([PADP])[0]), .1); FP_ = np.array(lay([FA_ * (1 - u_) + FB_ * u_ for u_ in np.linspace(0, .66, 17)], .20)); FP_[1:-1] = (FP_[:-2] + 2 * FP_[1:-1] + FP_[2:]) / 4; FT_ = nrm(np.gradient(FP_, axis=0)); FS_ = nrm(np.cross(nrm((FP_ - V(0, YC, 1.4))), FT_)); s > 0 or C.tube('StrapFil2', FP_, .195, .022, 'Leather', HEAD, 8, side=FS_, p=4, line='dark', lw=.016); C.tube(f'StrapFill{s}', lay([Pc[kb] + T[kb] * d_ for d_ in np.linspace(-.150, .150, 9)], .222), .190, .030, 'Leather', HEAD, 8, side=B[kb], p=4); 0 and C.tube(f'StrapPin{s}', [lay([Pc[16] + B[16] * d_], .20)[0] for d_ in (-.24, -.08, .10)], .02, .018, 'Gold', HEAD, 6, line='brown', lw=.007); k = 37; (lambda q_: gear(f'Badge{s}', hair(q_[0], q_[1], .105), nrm(hair(q_[0], q_[1], .4) - hair(q_[0], q_[1]) + V(0, 0, .04)), .255, th=.05))(sp([(1446, 497)])[0] - np.array([6., 0])) if s > 0 else 0 and buckle(f'StrapBkB{s}', Pc[k], T[k], O[k], B[k], .085, .25, .036, fit=.145); PN_ = len(C.parts); lathe(f'PadEar{s}', hair(*(lambda q: (q[0] * s, q[1]))(sp([PADP])[0]), .17), nrm(hair(sp([PADP])[0][0] * s, 1.2, .3) - hair(sp([PADP])[0][0] * s, 1.2) + V(0, -.075, 0)), [(-.14, 0.298), (-.05, 0.323), (-.02, 0.336), (.0, 0.346), (.030, 0.334), (.048, 0.298), (.060, 0.244), (.068, 0.168), (.073, 0.084), (.075, 0)], 'Leather', 40, lw=.018); c_ = hair(*(lambda q: (q[0] * s, q[1]))(sp([PADP])[0]), .17); C.mat('PadHi', (134, 98, 74), (112, 82, 62), cast=0); n_ = nrm(hair(sp([PADP])[0][0] * s, 1.2, .3) - hair(sp([PADP])[0][0] * s, 1.2) + V(0, -.075, 0)); a_ = nrm(np.cross(V(0, 0, 1), n_)); b_ = np.cross(n_, a_); 0 and [C.tube(f'PadSt{s}{i_}', [c_ + n_ * .073 + (a_ * math.cos(t) + b_ * math.sin(t)) * .335 for t in np.linspace(2 * np.pi * i_ / 20, 2 * np.pi * (i_ + .6) / 20, 3)], .011, .008, 'StitchP', HEAD, 5) for i_ in range(20)]; 0 and C.tube(f'PadRim{s}', [c_ + n_ * .090 + (a_ * math.cos(t) + b_ * math.sin(t)) * .330 for t in np.linspace(0, 2 * np.pi, 41)], .036, .034, 'Leather', HEAD, 8, caps=False, line='dark', lw=.012); pad_ = C.parts[-1] if False else [q_ for q_ in C.parts if q_['name'] == f'PadEar{s}'][0]; X_ = pad_['P'] - c_; dn_ = nrm(Pc[-1] - Pc[-12]) if s > 0 else FT_[-1]; dn_ = nrm(dn_ - n_ * (dn_ @ n_)); sd_ = nrm(np.cross(n_, dn_)); u1_, u2_, u3_ = X_ @ dn_, X_ @ sd_, X_ @ n_; r_ = .346; th_ = np.arctan2(np.abs(u2_), u1_); ex_ = [(0, .33), (90, .31), (120, .325), (138, .375), (153, .455), (165, .425), (180, .41)]; k_ = np.hypot(u1_, u2_) / r_ * np.interp(np.degrees(th_), *np.array(ex_, float).T); Y1_, Y2_ = k_ * np.cos(th_), k_ * np.sin(th_) * np.sign(u2_); pad_['P'] = c_ + np.outer(Y1_, dn_) + np.outer(Y2_, sd_) + np.outer(np.where(u3_ > 0, .75 * np.minimum(u3_, .056), u3_), n_); pad_['uv'] = np.c_[.5 + Y1_, .5 + Y2_]; pad_['nor'] = nrm(n_ * .92 + (np.outer(Y1_, dn_) + np.outer(Y2_, sd_)) * .5 * (u3_ < .055)[:, None] + V(0, 0, .02)); pad_['mat'] = 'PadT'; C.tube('StrapKp', [FP_[9] + FS_[9] * d_ + nrm(np.cross(FT_[8], FS_[8])) * (.03 if abs(d_) < .2 else -.02) * np.sign(np.cross(FT_[8], FS_[8]) @ (FP_[8] - V(0, YC, 1.4))) for d_ in (-.225, -.12, 0, .12, .225)], .036, .034, 'Gold', HEAD, 8, line='brown', lw=.010)
    if s > 0: STR1 = Pc, T, O, B      # on her right it ends in a flat tab of leather, square where it meets the strap, round at its end
    if s > 0: del C.parts[PN_:]      # on her left the strap ends in the hair, and the badge is pinned to the lock before it
Bp = bp([(1935, 527), (2000, 494), (2075, 476), (2155, 472), (2235, 476), (2310, 494), (2375, 527)]); PE = sp([(1568, 545)])[0]; Pc, T, O, B = band('StrapBack', [(180 + 81 * u_, Bp[3][1] - .95 * (Bp[3][1] - PE[1]) * abs(u_ * 81 / (180 - PE[0])) ** 1.8) for u_ in np.linspace(-.95, .95, 25)], .262, 'Strap', off=.050, n=90, dip=(.0, .0)); buckle('StrapBuckle', Pc[45], T[45], O[45], B[45], .245, .285, .055, fit=.110); p_ = C.parts[[q_['name'] for q_ in C.parts].index('StrapBack')]; X = p_['P']; ao = np.degrees(np.arctan2(X[:, 0], YC - X[:, 1])) % 360; ao = np.minimum(ao, 360 - ao); X[:, :2] += nrm(X[:, :2] - np.array([0, YC])) * (.0 * ao)[:, None]; C.tube('StrapBPin', [lay([Pc[45] + T[45] * d_], .175)[0] for d_ in (-.27, -.18, -.10, -.02)], .034, .034, 'Gold', HEAD, 8, side=V(0, 0, 1), line='brown', lw=.007)
kp = 58; 0 and C.tube('StrapKeep', [lay([Pc[kp] + B[kp] * d_], o_)[0] for d_, o_ in ((-.25, .09), (-.235, .175), (0, .185), (.235, .175), (.25, .09))], .075, .026, 'Leather', HEAD, 10, side=T[kp], p=4, line='brown', lw=.014)
for k_ in (36, 32, 28): C.ball(f'StrapHole{k_}', lay([Pc[k_]], .055)[0], .032, 'GogD', HEAD, 10, 6)
c_ = V(0, -1.12, 2.98); C.tube('GogBridge', [(x_, y_ - GF, z_ + GU) for x_, y_, z_ in ((-.42, -1.16, 3.00), (-.18, -1.36, 3.09), (0, -1.40, 3.11), (.18, -1.36, 3.09), (.42, -1.16, 3.00))], [.15, .165, .165, .165, .15], [.045, .045, .045, .045, .045], 'Leather', HEAD, 16, side=V(0, .72, .7), p=4.5, line='dark', lw=.014)

for x_, k_ in (): C.tube(f'BridgeCr{x_}', [V(x_ + .02 * h_, -1.42 - GF + .12 * abs(x_) ** 1.2, 2.97 + GU) + V(0, .72, .70) * h_ * .17 * k_ + V(0, -.70, .72) * .047 for h_ in np.linspace(-.8, .7, 8)], [.003, .014, .003], .006, 'GogD', HEAD, 5)

# hair lies under the straps and the ear discs: whatever would come through is pressed down below them
for s in (-1, 1):
    if s > 0: gn_ = nrm(V(s * .20, -.61, .765)); GO_ = V(s * .875, -1.215 - GF, 3.12 + GU) - gn_ * .17; PRESS.append((np.array([GO_ - gn_ * .46]), np.array([gn_]), .60)); continue
    q_ = sp([PADP])[0]; c_ = hair(q_[0] * s, q_[1], -.10); n_ = nrm(hair(q_[0] * s, 1.2, .3) - hair(q_[0] * s, 1.2) + V(0, -.075, 0)); PRESS.append((np.array([c_ - n_ * .06]), np.array([n_]), .47)) ; gn_ = nrm(V(s * .20, -.61, .765)); GO_ = V(s * .875, -1.215 - GF, 3.12 + GU) - gn_ * .17; PRESS.append((np.array([GO_ - gn_ * .46]), np.array([gn_]), .60)); 0
for p_ in C.parts: p_['P0'] = p_['P'].copy()
for p_ in C.parts:
    if not p_['name'].startswith(('Fringe', 'Back', 'Flap', 'SideLk', 'SideLn', 'FrL', 'Teal')): continue
    X = p_['P']
    for c_, o_, w_ in PRESS:
        if p_['name'] in ('Back0', 'Back1') and len(c_) > 60: continue
        if p_['name'].startswith('BackS') and w_ == .47: continue      # the lock beside the ear lies over the rim of the disc
        near = np.where(np.linalg.norm(X - c_[len(c_) // 2], axis=1) < 6)[0]; D = X[near][:, None] - c_[None]; k_ = np.argmin(np.sum(D * D, -1), 1); d_ = D[np.arange(len(near)), k_]; h_ = np.sum(d_ * o_[k_], 1); r_ = np.linalg.norm(d_ - o_[k_] * h_[:, None], axis=1); up = np.clip(h_ + .03, 0, None) * (h_ < .8) * sm(w_ + (.12 if len(c_) == 1 and w_ < .6 and p_['name'].startswith('Back') else 1.05 if p_['name'].startswith('Back') else .20), w_ + .03, r_); X[near] -= o_[k_] * up[:, None]
for k in locks.LOCKS:
    if k['kind'] != 'F': addlock(dict(k, name='Back' + k['name']), 'Lock', bobw(), bf)
C.mat('Flick', (160, 165, 181), (128, 134, 158), thr=-.3, cast=0)
for i_, (a_, z0_, z1_, o_, t_, w_) in enumerate(()): flick(f'Flick{i_}', a_, z0_, z1_, o_, t_, w_, 'Flick', bobw())
# the loose end of the strap on her left lies on top of every lock it crosses
Pc, T, O, B = STR1; Hv = np.vstack([q_['P'] for q_ in C.parts if q_['name'].startswith(('Back', 'Fringe'))]); kt = np.arange(17, 34); ht = []
for k_ in kt: d_ = Hv - Pc[k_]; m_ = (np.abs(d_ @ T[k_]) < .10) & (np.abs(d_ @ B[k_]) < .25) & (np.abs(d_ @ O[k_]) < .6); ht.append((d_[m_] @ O[k_]).max() if m_.any() else 0.)
ht = np.maximum(np.array(ht), .05); ht = np.array([ht[max(0, i_ - 5):i_ + 6].max() for i_ in range(len(ht))]); ht = np.convolve(np.pad(ht, 4, 'edge'), np.ones(9) / 9, 'valid'); TP = Pc[kt] + O[kt] * (ht + .02 + .03 * np.linspace(0, 1, len(ht)))[:, None]; bt = nrm(B[kt].mean(0))
te_ = nrm(TP[-1] - TP[-4]) + V(0, 0, -.35); C.tube('StrapTail', [TP[-1] - O[kt[-1]] * (.02 + .55 * max(0, d_)) + te_ * d_ for d_ in np.linspace(-.06, .42, 9)], .150 * np.linspace(1, .30, 9), .012, 'GogD', HEAD, 8, side=bt, line='dark', lw=.010); C.tube('StrapTab', TP[::2], .188, .045, 'Leather', HEAD, 10, side=bt, p=5, line='dark', lw=.014); 0 and C.tube('StrapTabS', [TP[-3] + O[kt[-3]] * .035 + bt * d_ for d_ in np.linspace(-.15, .15, 5)], .010, .008, 'StitchP', HEAD, 5); C.ball('StrapRiv', TP[14] + O[kt[14]] * .034, .052, 'Gold', HEAD, 12, 8, line='brown', lw=.009); 0 and C.tube('StrapKp2', [TP[2] + O[kt[2]] * h_ + bt * d_ for d_, h_ in ((-.225, -.02), (-.21, .04), (0, .05), (.21, .04), (.225, -.02))], .036, .034, 'Gold', HEAD, 8, line='brown', lw=.010)
for p_ in C.parts: p_['P0'] = p_.get('P0', p_['P'].copy())
for s in ():      # between the edge of the bob and the hair below it lies more hair: nothing is hollow, not from above either
    zw = np.linspace(1.25, -.75, 22); aw = front(zw); kw = (sm(-.80, .75, zw) * sm(1.27, .80, zw))[:, None]; W0 = bob(aw + 1.6, zw, -.085 - .04 * sm(.35, .85, zw)); W_ = np.stack([W0, W0 + (bob(aw + 5, zw, -.16) * .55 + hair(aw + 5, zw, -.10) * .45 - W0) * kw, W0 + (hair(aw + 14, zw, -.24) - W0) * kw], 1); W_ = W_.reshape(-1, 3) * V(s, 1, 1); T_w = tris(grid(3, 22)); C.add(f'BobWall{s}', np.vstack([W_, W_]), np.vstack([T_w, T_w[:, ::-1] + len(W_)]), 'HairWall', bobw(), None, None, 0, fix=False); W3 = W_.reshape(22, 3, 3); [C.tube(f'WallLn{s}{i_}', (W3[2:-1, j_] * (1 - f_) + W3[2:-1, j_ + 1] * f_) + V(0, -.012, 0), [.002, .016, .019, .002], .007, 'HairLn', bobw(), 5) for i_, (j_, f_) in enumerate(()) ]
for s in ():      # a brass disc closes the strap at each end
    k_ = 0 if (np.degrees(np.arctan2(Pc[0, 0], YC - Pc[0, 1])) % 360 < 180) == (s > 0) else len(Pc) - 1; e_ = Pc[k_] + T[k_] * (.13 if k_ == 0 else -.13); gear(f'StrapBDisc{s}', lay([e_], .200)[0], nrm(nrm(O[k_] * V(1, 1, 0)) + V(0, -.12, .30)), .30, th=.03); lathe(f'StrapBDback{s}', lay([e_], .200)[0], nrm(nrm(O[k_] * V(1, 1, 0)) + V(0, -.12, .30)), [(-.18, .27), (-.01, .288), (.0, .27), (.002, 0)], 'BrassDark', 32, 'brown', .012)
for s in (-1, 1):      # a brass cap closes the strap at each end
    k_ = int(np.argmin([abs((min(a__, 360 - a__) - 122.5) if (a__ < 180) == (s > 0) else 999) for a__ in (np.degrees(np.arctan2(Pc[:, 0], YC - Pc[:, 1])) % 360)])); 0 and C.tube(f'StrapBEnd{s}', [lay([Pc[k_] + B[k_] * d_], o_)[0] for d_, o_ in ((-.27, -.06), (-.265, .10), (-.14, .135), (0, .14), (.14, .135), (.265, .10), (.27, -.06))], .125, .034, 'Gold', HEAD, 10, side=T[k_], p=5, line='brown', lw=.014)
for p_ in C.parts:      # what rides on the bob is measured from it
    if p_['name'].startswith(('StrapB', 'StrapKeep', 'StrapHole', 'CrownLn')) and not p_['name'].startswith('StrapBk'):
        X = p_['P']; a_ = np.degrees(np.arctan2(X[:, 0], YC - X[:, 1])) % 360; r_ = np.hypot(X[:, 0], X[:, 1] - YC); h_ = hair(a_, X[:, 2]); X[:, :2] -= nrm(X[:, :2] - np.array([0, YC])) * (0 * a_)[:, None]; b_ = bob(a_, X[:, 2]); X[:, :2] += nrm(X[:, :2] - np.array([0, YC])) * ((np.hypot(b_[:, 0], b_[:, 1] - YC) - np.hypot(h_[:, 0], h_[:, 1] - YC)) * (sm(60, 95, np.minimum(a_, 360 - a_)) if p_['name'].startswith('Crown') else sm(86, 93, np.minimum(a_, 360 - a_)) if p_['name'] == 'StrapBack' else 1) + ((.012 * sm(138, 122, np.minimum(a_, 360 - a_)) * sm(98, 104, np.minimum(a_, 360 - a_)) - .0 * sm(119, 114.5, np.minimum(a_, 360 - a_))) if p_['name'] == 'StrapBack' else 0))[:, None]

# the back strap lies on the hair that is really there, all the way down to the ear discs; lines and tips gather towards the nape
def polar(X): return np.degrees(np.arctan2(X[:, 0], YC - X[:, 1])) % 360, X[:, 2], np.hypot(X[:, 0], X[:, 1] - YC)
p_ = C.parts[[q_['name'] for q_ in C.parts].index('StrapBack')]; X = p_['P'].reshape(90, 6, 3); a_ = np.degrees(np.arctan2(X[..., 0], YC - X[..., 1])) % 360; X[..., :2] -= nrm(X[..., :2] - np.array([0, YC])) * (.26 * sm(107, 104, np.minimum(a_, 360 - a_) + 2.5 * (a_ > 180)))[..., None]      # its ends go in under the side locks
for s in (-1,):      # under the rim of the disc the strap goes in below it
    q_ = sp([PADP])[0]; c_ = hair(q_[0] * s, q_[1], -.10); n_ = nrm(hair(q_[0] * s, 1.2, .3) - hair(q_[0] * s, 1.2) + V(0, -.075, 0))
    for j_ in range(90):
        if X[j_, :, 0].mean() * s > 0: d_ = X[j_] - c_; h_ = d_ @ n_; r_ = np.linalg.norm(d_.mean(0) - n_ * h_.mean()); X[j_] -= n_ * (np.maximum(h_ - .05, 0) * sm(.50, .34, r_))[:, None]
    for p2 in C.parts:
        if p2['name'].startswith(('Back', 'Bob')): d_ = p2['P'] - c_; h_ = d_ @ n_; r_ = np.linalg.norm(d_ - np.outer(h_, n_), axis=1); p2['P'] = p2['P'] - np.outer(np.maximum(h_ - .13, 0) * (h_ < .8) * sm(.56, .36, r_), n_)
p_['P'] = X.reshape(-1, 3)

# the gold cups a little larger; a rolled leather rim that follows the hair really lying below them
def hits(o, d, tr):
    A, B_, C_ = tr; e1, e2 = B_ - A, C_ - A; p = np.cross(d, e2); det = np.sum(e1 * p, 1); ok = np.abs(det) > 1e-9; det = np.where(ok, det, 1); t0 = o - A; u = np.sum(t0 * p, 1) / det; q = np.cross(t0, e1); v = np.sum(q * d, 1) / det; t = np.sum(e2 * q, 1) / det; k = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0); return t[k].min() if k.any() else np.nan
for s in (-1, 1):
    n = nrm(V(s * .24, -.60, .76)); o = V(s * .875, -1.215 - GF, 3.12 + GU) - nrm(V(s * .41, -.52, .75)) * .17; ga_ = nrm(np.cross(V(0, 0, 1), n)); gb_ = np.cross(n, ga_)
    for p_ in C.parts:
        if p_['name'] in [f'{q_}{s}' for q_ in ('GogPad', 'GogStitch', 'GogCup', 'GogBand', 'GogSeam', 'Lens')]: d_ = p_['P'] - o; h_ = (d_ @ n)[:, None] * n; p_['P'] = o + h_ + (d_ - h_) * (1.03 if p_['name'].startswith(('GogPad', 'GogSt')) else 1.09) + n * (0 if p_['name'].startswith(('GogPad', 'GogSt')) else .10)
    TR = []
    for p_ in C.parts:
        if p_['name'].startswith(('Fringe', 'Back', 'CapIn')): q_ = p_['P'][p_['T']]; k_ = np.linalg.norm(q_.mean(1) - o, axis=1) < 2; TR.append(q_[k_])
    TR = np.concatenate(TR).transpose(1, 0, 2); th_ = np.linspace(0, 2 * np.pi, 73)[:-1]; dr = ga_ * np.cos(th_)[:, None] + gb_ * np.sin(th_)[:, None]; hh = np.min([[hits(o + d_ * r_ + n * .30, -n, TR) for d_ in dr] for r_ in (.66, .70, .74, .78, .83)], 0); hh = .30 - hh; hh = np.interp(np.arange(72), np.arange(72)[np.isfinite(hh)], hh[np.isfinite(hh)]); print('goggle rim', s, hh.min().round(2), hh.max().round(2)); hh = np.clip(hh, -.42, -.26) + .10
    hh = np.max([np.roll(hh, k_) for k_ in (-2, -1, 0, 1, 2)], 0)
    for _ in range(24): hh = (np.roll(hh, 1) + 2 * hh + np.roll(hh, -1)) / 4
    for p_ in C.parts:      # nothing of the pad shows below the rim
        if p_['name'] in (f'GogPad{s}', f'GogStitch{s}'): d_ = p_['P'] - o; h_ = d_ @ n; an = np.degrees(np.arctan2(d_ @ gb_, d_ @ ga_)) % 360; p_['P'] = p_['P'] + n * (np.maximum(h_, np.interp(an, np.arange(73) * 5., np.r_[hh, hh[0]]) + .01) - h_)[:, None]
    for p_ in C.parts:      # and the hair lies flat under it
        if p_['name'].startswith('Fringe') or p_['name'].startswith('Back'): d_ = p_['P'] - o; h_ = d_ @ n; w1_, w2_ = d_ @ ga_, d_ @ gb_; r_ = np.hypot(w1_, w2_); lim = np.interp(np.degrees(np.arctan2(w2_, w1_)) % 360, np.arange(73) * 5., np.r_[hh, hh[0]]) - .07; p_['P'] = p_['P'] - np.outer(np.maximum(h_ - lim, 0) * (h_ < .5) * sm(1.02, .80, r_), n)
    hh = np.r_[hh, hh[0]]; dr = np.vstack([dr, dr[:1]]); ring = lambda r_, h_: o + dr * r_ + n * np.asarray(h_)[..., None]
    G = np.array([ring(.64, np.maximum(hh, -.36) + .02), ring(.68, np.maximum(hh, -.42) * .5 - .21), ring(.70, hh), ring(.60, hh - .06)]); T = tris(grid(73, 4)); P = G.reshape(-1, 3); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T if np.sum(fn * (P[T].mean(1) - o)) >= 0 else T[:, ::-1]; C.add(f'GogSkirt{s}', P, T, 'GogL', HEAD, None, None, 0, fix=False)
    C.tube(f'GogRim{s}', ring(.70, hh), .052, .052, 'GogL', HEAD, 10, caps=False, line='dark', lw=.016)
for p_ in C.parts:      # no ink where hair was pressed down under strap, disc or goggles: it would show as broken dashes
    d_ = np.linalg.norm(p_['P'] - p_['P0'], axis=1) if p_['name'].startswith('Fringe') else None; p_.pop('P0', None)
    if d_ is not None: p_['lw'] = np.asarray(p_['lw']) * (1 - sm(.015, .06, d_))
