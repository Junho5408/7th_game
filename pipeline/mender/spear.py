"""The clock-hand spear. Its own axes: x across the blade, y through it, s along the shaft towards the tip; s = 0 is the brass ring in the middle (47 px a unit on the sheet)."""
from kit import *
Q = lambda L: [((x - 1741) / 235, 9.02 + (1065 - y) / 235) for x, y in L]      # points read off the enlarged drawing of the head
GO, GOD, GOL = (184, 142, 76), (112, 78, 38), (246, 222, 160); BOX = (-1.6, 1.6, 6.4, 17.3)
def blade():
    p = Paint(768, 2304, BOX, GO, 2)
    for x0, k in ((-2.6, 1), (-.2, .8), (2.1, 1), (4.6, .7), (7.0, .9)): p.poly([(-1.8, 9.2 + x0), (1.8, 11.6 + x0), (1.8, 12.4 + x0), (-1.8, 10.0 + x0)], GOL, blur=.02, alpha=.75 * k); p.poly([(-1.8, 8.3 + x0), (1.8, 10.7 + x0), (1.8, 11.2 + x0), (-1.8, 8.8 + x0)], (146, 106, 54), blur=.05, alpha=.55)
    ink = (74, 50, 26)
    def star(c, r, n, w=.22, col=GOL):
        x, z = c; P = []
        for i in range(2 * n): a = math.pi * i / n; q = r * (1 if i % 4 == 0 else .62) if i % 2 == 0 else r * w; P.append((x + q * math.sin(a), z + q * math.cos(a)))
        p.poly(P, ink); P = [(x + (a - x) * .82, z + (b - z) * .82) for a, b in P]; p.poly(P, col)
        for i in range(0, 2 * n, 2): p.poly([(x, z), P[i], P[(i + 1) % (2 * n)]], (140, 100, 52))
    c = Q([(1740, 358)])[0]
    for r in (.24, .29, .34): t = np.linspace(0, 2 * np.pi, 60); p.pen([(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in t], .008, ink, smooth=0)
    star(c, .37, 8, .20); star(Q([(1740, 185)])[0], .15, 8, .42); star(Q([(1740, 478)])[0], .10, 4, .3)
    for y in range(235, 280, 8): p.disc(*Q([(1740, y)])[0], .012, .012, ink)
    for m in (-1, 1): p.pen([(m * .10, 14.6), (m * .33, 12.6), (m * .55, 11.7)], .02, GOL); p.pen([(m * .07, 14.6), (m * .29, 12.6), (m * .50, 11.7)], .008, ink)
    return p
def gem():
    p = Paint(256, 256, (-1, 1, -1, 1), (24, 176, 160), 2); W, L, D = (222, 255, 246), (96, 232, 210), (8, 112, 116)
    for P, c in (([(-1, .1), (-.4, .1), (0, .9)], (44, 206, 186)), ([(-.4, .1), (.4, .1), (0, .9)], L), ([(1, .1), (.4, .1), (0, .9)], (20, 160, 150)), ([(-1, .1), (-.4, .1), (0, -1)], D), ([(-.4, .1), (.4, .1), (0, -1)], (30, 190, 172)), ([(1, .1), (.4, .1), (0, -1)], (10, 134, 132)), ([(-.3, -.1), (.25, -.1), (0, -.55)], W)): p.poly(P, c)
    for L_ in ([(-1, .1), (1, .1)], [(-.4, .1), (0, .9)], [(.4, .1), (0, .9)], [(-.4, .1), (0, -1)], [(.4, .1), (0, -1)]): p.pen(L_, .012, W, smooth=0)
    return p
def build(C, O, B, w='spear'):
    """O: the ring in the middle, B: columns x, y, s of the spear in the model."""
    O = V(*O); B = np.asarray(B, float); X, Y, Z = B.T; at = lambda x, y, s: O + X * x + Y * y + Z * s; path = lambda L, y=0.: np.array([at(x, y, s) for x, s in L]); mx = lambda L: [(-x, s) for x, s in L]
    C.mat('SpBlade', shade=(178, 156, 130), thr=-.25, soft=.05, tex=blade().done(), cast=.1); C.mat('SpGold', GO, GOD, thr=-.05, soft=.04, spec=(GOL, .86), cast=.1); C.mat('SpDark', (118, 84, 42), (78, 54, 28), thr=-.1, cast=0); C.mat('SpNavy', (38, 46, 78), (24, 28, 52), thr=.0, spec=((86, 104, 150), .93), cast=.1); C.mat('SpGem', shade=(150, 214, 214), thr=-.6, tex=gem().done(), cast=0)
    ln = dict(line='brown', lw=.016)
    def bar(name, L, wd, th, mat='SpGold', n=26, y=0., k=8, p=2., **kw):      # a tapered bar lying in the plane of the blade
        P = path(spline(L, n), y); T = nrm(np.gradient(P, axis=0)); C.tube(name, P, np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(wd)), wd), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(th)), th), mat, w, k, side=np.cross(Y, T), p=p, **{**ln, **kw})
    def flat(name, L, d, mat, uvb=None, y=0.):
        M = np.stack([X, Z, Y], 1); A = np.array(L); uv = None if uvb is None else np.tile(np.c_[(A[:, 0] - uvb[0]) / (uvb[1] - uvb[0]), (A[:, 1] - uvb[2]) / (uvb[3] - uvb[2])], (2, 1)); q = C.slab(name, A, M, O + Y * y, d, mat, w, uv=uv, fix=False, **ln); P, T = q['P'], q['T']; n = len(A); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); c = (T.max(1) < n)
        if (f[c] @ Y).sum() < 0: q['T'] = T[:, ::-1]; q['N'] = normals(P, q['T'])
    lat = lambda name, prof, mat='SpGold', n=18: C.tube(name, [at(0, 0, s) for s, r in prof], [r for s, r in prof], [r for s, r in prof], mat, w, n, side=X, caps=True, **ln)
    def lathe(name, prof, mat='SpGold', n=18):
        t = np.linspace(0, 2 * np.pi, n + 1); P = np.array([[at(r * math.cos(a), r * math.sin(a), s) for a in t] for s, r in prof]).reshape(-1, 3); T = tris(grid(n + 1, len(prof))); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); m = P[T].mean(1) - O; m -= np.outer(m @ Z, Z); T = T if np.sum(f * m) >= 0 else T[:, ::-1]; C.add(name, P, T, mat, w, None, fix=False, **ln)
    def cogw(name, x, s, r, y, teeth=14, th=.05, inner=.68, spokes=6, mat='SpGold'):
        t = np.linspace(0, 2 * np.pi, teeth * 6 + 1); ph = (t * teeth / 2 / np.pi) % 1; R_ = r * np.interp(ph, [0, .2, .3, .7, .8, 1], [.86, .86, 1, 1, .86, .86]); f = lambda q, h: np.array([at(x + a_ * math.cos(a), y + h, s + a_ * math.sin(a)) for a_, a in zip(np.broadcast_to(q, t.shape), t)]); G = np.array([f(R_, th), f(R_, -th), f(r * inner, -th), f(r * inner, th), f(R_, th)]); P = G.reshape(-1, 3); T = tris(grid(len(t), 5)); mid = np.tile(f(r * .78, 0), (5, 1)); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T if np.sum(fn * (P[T].mean(1) - mid[T[:, 0]])) >= 0 else T[:, ::-1]; C.add(name, P, T, mat, w, None, fix=False, **ln)
        for i in range(spokes): a = 2 * math.pi * i / spokes; C.tube(f'{name}S{i}', [at(x, y, s), at(x + r * (inner + .04) * math.cos(a), y, s + r * (inner + .04) * math.sin(a))], r * .07, th * .7, mat, w, 6, side=Y, line='brown', lw=.01)
        C.ball(name + 'H', at(x, y, s), r * .24, mat, w, 10, 6, line='brown', lw=.01); C.ball(name + 'P', at(x, y + math.copysign(r * .14, y), s), r * .13, 'SpDark', w, 8, 5)
    # the blade: a plate in the middle, two bars that meet in the point
    pl = Q([(1741, -280), (1786, 0), (1836, 300), (1880, 470), (1870, 520), (1830, 492), (1785, 500), (1741, 545)]); flat('SpPlate', [(0, 13.0 + 1.8)] + pl[1:] + mx(pl[1:-1])[::-1], .07, 'SpBlade', BOX)
    for m, f in ((1, lambda L: L), (-1, mx)):
        bar(f'SpBar{m}', f(Q([(1745, -805), (1766, -560), (1800, -300), (1866, 0), (1927, 380), (1966, 540), (1952, 610), (1930, 690)])), [.01, .10, .125, .13, .15, .13, .10, .03], [.02, .10, .13, .15, .17, .16, .12, .06], n=34, p=1.3)
        q = Q([(1880, 440), (1925, 470), (1950, 560), (1935, 660), (1880, 740), (1810, 800), (1790, 770), (1850, 690), (1888, 600), (1880, 530)]); flat(f'SpFlank{m}', f(q), .10, 'SpBlade', BOX)
        bar(f'SpClaw{m}', f(Q([(1880, 480), (1915, 470), (1930, 440), (1920, 400)])), [.05, .06, .05, .01], [.12, .12, .1, .02], n=12)
        bar(f'SpHookA{m}', f(Q([(1900, 740), (1925, 670), (1965, 628), (2005, 635), (2012, 668)])), [.09, .085, .075, .05, .004], [.12, .11, .09, .06, .01], n=18); bar(f'SpHookB{m}', f(Q([(1865, 790), (1885, 750), (1915, 735), (1935, 746)])), [.07, .06, .045, .004], [.1, .09, .07, .01], n=12); bar(f'SpHookC{m}', f(Q([(1850, 770), (1890, 810), (1925, 815), (1938, 798)])), [.08, .07, .05, .004], [.1, .09, .07, .01], n=12)
        bar(f'SpWing{m}', f(Q([(1890, 850), (1960, 862), (2020, 890), (2050, 915), (2058, 945)])), [.12, .16, .15, .10, .004], [.16, .15, .12, .08, .01], n=20, p=1.4); bar(f'SpWingUp{m}', f(Q([(1975, 880), (1980, 830), (1988, 775)])), [.10, .07, .004], [.10, .07, .01], n=10); bar(f'SpWingDn{m}', f(Q([(1955, 890), (1975, 915), (2010, 920), (2040, 900)])), [.03, .06, .06, .02], [.1, .1, .08, .03], n=10)
        bar(f'SpFrame{m}', f(Q([(1815, 800), (1915, 845), (1975, 920), (1925, 1005), (1905, 1060), (1912, 1130), (1870, 1215), (1860, 1260), (1872, 1360), (1888, 1390), (1860, 1435), (1800, 1440)])), [.07, .09, .10, .10, .09, .09, .09, .10, .11, .11, .10, .06], [.18, .22, .24, .24, .26, .28, .30, .32, .34, .34, .32, .30], n=54)
        q = [(1741, 545), (1782, 494), (1833, 492), (1878, 528), (1884, 600), (1850, 680), (1792, 752), (1741, 806)]; bar(f'SpHeart{m}', f(Q(q)), [.075, .07, .065, .065, .065, .07, .08, .09], [.17] * 8, n=40)
        for y in (-1, 1): cogw(f'SpCog{m}{y}', m * (1838 - 1741) / 235, Q([(0, 965)])[0][1], .43, y * .20, 18); 
        cogw(f'SpCogO{m}', m * 187 / 235, Q([(0, 1120)])[0][1], .34, .02, 14)
    bar('SpNeck', Q([(1741, 790), (1741, 880), (1741, 990)]), [.20, .15, .17], [.18, .2, .24], n=10, p=3)
    t = np.linspace(0, 2 * np.pi, 33)[:-1]; flat('SpDisc', [(.62 * math.cos(a), Q([(0, 1065)])[0][1] + .62 * math.sin(a)) for a in t], .13, 'SpNavy'); flat('SpBox', Q([(1640, 1190), (1842, 1190), (1836, 1290), (1850, 1395), (1800, 1420), (1682, 1420), (1632, 1395), (1646, 1290)]), .22, 'SpNavy')
    for y in (-1, 1):
        q = Q([(1741, 940), (1775, 975), (1822, 1000), (1852, 1045), (1832, 1090), (1818, 1150), (1741, 1172), (1664, 1150), (1650, 1090), (1630, 1045), (1660, 1000), (1707, 975)]); flat(f'SpMount{y}', q, .08, 'SpGold', y=y * .34)
        g = Q([(1741, 978), (1818, 1043), (1741, 1152), (1664, 1043)]); c = V(0, Q([(0, 1050)])[0][1]); G = [g[0], g[1], g[2], g[3]]; ring_ = [at(x, y * .40, s) for x, s in G]; tabl = [at(x * .42, y * .62, c[1] + (s - c[1]) * .42) for x, s in G]; P = np.array(ring_ + tabl); T = np.array([(i, (i + 1) % 4, 4 + (i + 1) % 4) for i in range(4)] + [(i, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4, 5, 6), (4, 6, 7)]); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T if (f @ Y).sum() * y > 0 else T[:, ::-1]; uv = np.array([(x / .33, (s - c[1]) / .43) for x, s in G] + [(x / .33 * .42, (s - c[1]) / .43 * .42) for x, s in G]) * .5 + .5; C.add(f'SpGem{y}', P, T, 'SpGem', w, np.clip(uv, .02, .98), 'dark', .012, fix=False)
        for i, (yy, r, n) in enumerate(((1222, .27, 14), (1326, .30, 14))): cogw(f'SpCogB{i}{y}', 0, Q([(0, yy)])[0][1], r, y * .27, n, .04)
        for x_, yy in ((1688, 1127), (1794, 1127), (1648, 1240), (1834, 1240)): C.ball(f'SpRiv{x_}{y}', at((x_ - 1741) / 235, y * (.41 if yy < 1200 else .23), Q([(0, yy)])[0][1]), .045, 'SpDark', w, 8, 5)
    # collars, shaft, rings, finial
    s = lambda y: (828 - y) / 47.
    lathe('SpNavyCol', [(s(476), .36), (s(487), .36)], 'SpNavy'); lathe('SpSock', [(s(470), .20), (s(471), .40), (s(478), .42), (s(486), .40), (s(487), .47), (s(492), .47), (s(495), .38), (s(508), .36), (s(511), .43), (s(516), .43), (s(519), .33), (s(576), .31), (s(580), .38), (s(588), .38), (s(592), .30), (s(593), .20)]); lathe('SpShaft', [(s(588), .265), (s(1220), .265)], 'SpNavy', 14)
    for i in range(6): a = i * math.pi / 3; C.tube(f'SpEngr{i}', [at(.335 * math.cos(a + .35 * math.sin(k * 6.3)), .335 * math.sin(a + .35 * math.sin(k * 6.3)), s(522 + 52 * k)) for k in np.linspace(0, 1, 14)], .02, .012, 'SpDark', w, 5)
    lathe('SpRing', [(s(820), .26), (s(821), .33), (s(827), .36), (s(833), .33), (s(834), .26)]); q = []
    for y in (1216, 1230, 1244): q += [(s(y), .27), (s(y + 1), .345), (s(y + 9), .345), (s(y + 10), .27)]
    lathe('SpRibs', q); lathe('SpFoot', [(s(1254), .33), (s(1324), .33)], 'SpNavy', 14); lathe('SpFin', [(s(1322), .30), (s(1323), .37), (s(1333), .37), (s(1335), .27), (s(1346), .27), (s(1348), .38), (s(1358), .36), (s(1364), .20), (s(1374), .22), (s(1380), .35), (s(1388), .33), (s(1394), .14), (s(1404), .01)])
    # the crescent and its star
    c = (502 - 507) / 47, s(1422); a = np.radians(np.linspace(100, 398, 48)); k = np.sin(np.pi * np.linspace(0, 1, 48)) ** .75; L = [(c[0] + (1.70 - .26 * q) * math.cos(t), c[1] + (1.70 - .26 * q) * math.sin(t)) for t, q in zip(a, k)]; P = path(L); T = nrm(np.gradient(P, axis=0)); C.tube('SpMoon', P, .02 + .25 * k, .02 + .15 * k, 'SpGold', w, 10, side=np.cross(Y, T), p=1.4, **ln)
    P = []; o = (503 - 507) / 47, s(1437)
    for i in range(12): r = .60 if i % 2 == 0 else .25; P.append(at(o[0] + r * math.sin(i * math.pi / 6), 0, o[1] + r * math.cos(i * math.pi / 6)))
    P = np.array(P + [at(o[0], .16, o[1]), at(o[0], -.16, o[1])]); T = np.array([(i, (i + 1) % 12, 12) for i in range(12)] + [((i + 1) % 12, i, 13) for i in range(12)]); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); m = P[T].mean(1) - (P[12] + P[13]) / 2; T = T if np.sum(f * m) > 0 else T[:, ::-1]; C.add('SpStar', P, T, 'SpGold', w, None, fix=False, **ln)
