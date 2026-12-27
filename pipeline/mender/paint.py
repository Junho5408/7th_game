"""Pictures of the star-clock mender. Face and ear are drawn in the pixels of the head sheet (x right, y down as negative numbers)."""
from shape import *
SKIN, SKIN2 = (245, 213, 192), (217, 150, 127)
N = lambda P: [(x, -y) for x, y in P]
MI = lambda P: [(642 - x, y) for x, y in P]
def face(lid=False):
    p = Paint(1536, 1536, (145, 497, -852.4, -500.4), SKIN, 2)
    p.disc(384, -700, 34, 20, (250, 194, 176), blur=14, alpha=.36); p.disc(258, -700, 34, 20, (250, 194, 176), blur=14, alpha=.36)
    if lid: return p
    p.poly([(140, -500), (500, -500), (500, -584), (440, -580), (400, -592), (360, -612), (321, -634), (282, -612), (242, -592), (200, -580), (140, -584)], (238, 192, 172), blur=7, alpha=.38)      # the fringe throws a soft shade on the brow
    box0 = p.box; p.box = (box0[0], box0[1], box0[2] + 7, box0[3] + 7)      # the eyes, a little lower than in the first sheet
    for s in (1, -1):
        m = (lambda P: P) if s > 0 else MI; e = lambda P, **k: N(m(P))
        # white of the eye
        p.poly(e([(368, 626), (374, 616), (386, 609), (400, 606), (420, 606), (436, 612), (451, 622), (453, 635), (447, 645), (436, 653), (424, 659), (404, 661), (388, 658), (379, 650), (372, 639)]), (251, 250, 251), smooth=8, blur=1.1)
        p.poly(e([(419, 610), (436, 615), (446, 621), (451, 630), (450.5, 640), (446, 632), (439, 625), (430, 620), (420, 617.5)]), (180, 180, 196), smooth=5, blur=.6, alpha=.95); p.poly(e([(371, 628), (380, 619), (392, 612), (388, 619), (380, 626), (375, 631)]), (192, 188, 202), smooth=6, blur=.9, alpha=.8)
        # iris
        cx = m([(405, 0)])[0][0]; cy = 639.6; g = Image.new('L', p.im.size, 0); q = p.p([(cx - 26.4, -cy + 28.6), (cx + 26.4, -cy - 28.6)]); ImageDraw.Draw(g).ellipse((*q[0], *q[1]), fill=255); clip = np.asarray(g)
        p.disc(cx, -cy, 27.9, 30.0, (58, 34, 24)); 
        def iris(X, Y, a):
            y = -Y; x = X - cx; t = np.stack([np.interp(y, [607, 618, 632, 645, 652, 668], c) for c in ((146, 176, 202, 236, 250, 254), (88, 114, 134, 172, 214, 236), (38, 52, 60, 78, 118, 146))], -1); d = np.sqrt((x / 28) ** 2 + ((y - cy) / 32) ** 2); k = np.clip((d - .80) / .2, 0, 1)[..., None]; t = t * (1 - .42 * k * k)
            th = np.arctan2(x / 28, (cy - y) / 32); sc = np.floor((th + .10 * np.sin(5 * th)) / (2 * np.pi) * 17).astype(int) % 17; f_ = np.array([.5, -.7, .2, 1., -.4, .6, -1., .3, .9, -.6, .4, -.9, .8, -.2, 1., -.8, .1])[sc]; r0_ = np.array([.42, .60, .36, .55, .46, .64, .40, .58, .34, .52, .62, .44, .56, .38, .50, .60, .45])[sc]; t = t * (1 + (.13 * f_ * np.clip((d - r0_) / .06, 0, 1) * np.clip((.97 - d) / .05, 0, 1))[..., None]) + np.array([14., 12., 2.]) * (np.clip(f_, 0, 1) * np.clip((d - r0_) / .06, 0, 1) * np.clip((.95 - d) / .05, 0, 1))[..., None]      # cut like a stone: crisp facets
            sh = np.clip((633 - y - .012 * x * x) / 18, 0, 1)[..., None]; t = t * (1 - .40 * sh); return np.where((clip > 127)[..., None], t, a)
        p.field(iris)
        p.poly([(cx + a, -b) for a, b in ((-20, 648), (-10, 646), (0, 650), (10, 646), (20, 648), (17, 658), (8, 666), (0, 668), (-8, 666), (-17, 658))], (255, 240, 160), smooth=6, blur=2, alpha=.75)
        for k in range(12):       # the clock ring
            a = math.radians(30 * k); r0, r1 = (.76, .90) if k % 3 else (.68, .91); a += .09 * math.sin(k * 2.4); p.poly([(cx + 26 * r_ * math.sin(a + d_), -cy + 28.8 * r_ * math.cos(a + d_)) for r_, d_ in ((.92, -.13), (.92, .13), (r0 - .22 + .08 * math.sin(k * 1.7), .0))], (176, 104, 34), blur=.9, alpha=.34)
        p.disc(cx, -cy, 4.0, 8.8, (66, 40, 28), blur=.7); p.disc(cx, -cy, 2.6, 7.0, (104, 76, 58), blur=.8, alpha=.7)
        p.poly([(cx + a, -b) for a, b in ((-23.5, 624), (-21, 629.4), (-15, 629.6), (-10.4, 625), (-9.6, 619.8), (-13, 617.6), (-19, 619.4))], (248, 247, 252), smooth=6, blur=.5); p.disc(cx - 6.4, -627.4, 1.7, .9, (252, 236, 206), blur=.3)
        # lash
        L = [(362.5, 634), (366.5, 626.5), (372, 619), (383.6, 607.7), (395, 601.5), (407, 598.4), (418.6, 597.8), (430, 600), (440, 604.6), (449.7, 612), (457, 619.6), (467, 625), (479, 627.5), (468, 631.5), (461, 638), (454, 647), (444, 657), (449.5, 646), (451, 636), (449.5, 627), (444, 620.4), (436, 616), (428, 613.2), (418, 611.6), (406, 611.2), (394, 613.4), (383, 619.2), (374, 626), (368, 631)]
        p.poly(e(L), (32, 16, 16), smooth=5)
        p.poly(e([(452, 618), (461, 621.5), (470, 625), (461, 629), (456, 637), (451, 646), (452.8, 637), (453, 628)]), (82, 34, 28), smooth=4, blur=1.2)
        for a, w in (([(408, 600), (413, 597.5), (417, 593)], 2.6), ([(421, 600), (429, 598), (436, 593)], 3.4), ([(434, 604), (443, 603), (451, 600.5)], 3.6), ([(446, 611.5), (455, 612.5), (464, 611)], 3.4), ([(379, 613), (370, 620), (363.5, 628)], 2.4)): p.pen(e(a), [w, w * .55, .25], (32, 16, 16))
        for a in ([(424, 670), (426.5, 668.6)], [(443, 658.6), (445, 656.6)]): p.pen(e(a), [1.3, .6], (92, 58, 54), smooth=0, alpha=.9)
        p.pen(e([(388, 667.6), (396, 669.6), (405, 670.2), (418, 669.4)]), [.4, 1.3, 1.3, .3], (74, 46, 40))
        p.pen(e([(366.5, 609), (372, 602.5), (380, 597.4), (395, 592.8), (411, 592), (428, 595.6)]), [.3, 1.1, 1.3, 1.1, .8, .2], (96, 56, 50))
        p.poly(e([(369.5, 586.5), (373, 581.5), (379, 578), (386, 578.4), (393, 581.4), (400, 586), (390, 584.4), (380, 584.6)]), (196, 150, 134), smooth=6, blur=.8, alpha=.85)
    p.box = (box0[0], box0[1], box0[2] + 4, box0[3] + 4); p.poly([(322.5, -682.5), (325, -690), (322.5, -698), (317.5, -701), (314.5, -697), (316, -689)], (255, 251, 246), smooth=6, blur=.9) if 0 else 0; p.pen([(321.4, -702.5), (322.8, -706.5), (322.6, -711.5)], [.2, .75, .2], (112, 70, 62))
    # mouth
    p.box = (box0[0], box0[1], box0[2] + 8, box0[3] + 8)
    p.pen(N([(286.5, 749.4), (294, 752.6), (305, 755.0), (321, 755.8), (337, 755.0), (348, 752.6), (355.5, 749.4)]), [.7, .75, .5, .35, .5, .75, .7], (208, 146, 128), alpha=.8); p.pen(N([(283.5, 747.0), (288.5, 750.4), (300, 754.2)]), [1.0, 1.35, .2], (74, 44, 42)); p.pen(N([(358.5, 747.0), (353.5, 750.4), (342, 754.2)]), [1.0, 1.35, .2], (74, 44, 42))
    p.disc(321, -771, 9, 3.4, (248, 200, 184), blur=2.6, alpha=.45); p.box = box0
    return p
def ear():
    p = Paint(256, 384, (1505, 1598, -740, -612), SKIN, 3)
    p.poly(N([(1554, 664), (1561, 652), (1570, 644), (1577, 646), (1580, 662), (1576, 684), (1566, 700), (1568, 682), (1563, 668)]), (236, 180, 156), smooth=6, blur=1.0)
    p.poly(N([(1551, 666), (1562, 668), (1568, 680), (1565, 694), (1558, 703), (1548, 705), (1533, 711), (1536, 704), (1547, 696), (1550, 688), (1545, 679)]), (208, 146, 120), smooth=5, blur=.7)
    p.pen(N([(1551, 668), (1555, 656), (1564, 645), (1574, 642), (1580, 652), (1582, 668), (1576, 688)]), [.4, 1.6, 1.9, 1.8, 1.6, 1.2, .3], (150, 92, 76)); p.pen(N([(1544, 677), (1549, 687), (1547, 695), (1537, 704), (1533, 711)]), [.8, 1.5, 1.3, 1.3, .5], (104, 58, 48)); p.pen(N([(1551, 667), (1562, 668), (1568, 680), (1565, 694)]), [.3, .9, 1.0, .3], (160, 100, 82))
    return p
# ---------------------------------------------------------------- hair: drawn on the unrolled head (degrees across, length down the back of the head upwards)
HA, HL, HD, HI = (173, 177, 189), (234, 237, 243), (138, 145, 170), (88, 95, 120)
TA, TL, TD, TI = (27, 112, 134), (44, 140, 160), (16, 78, 102), (14, 48, 66)
def tress(p, L, R, seed, teal=False, band=(1.70, 1.92), lines=3, edge=1., tipz=.9, marks=(), amp=1.):
    """One lock between its two edges (phi, z): cool towards the tip, a few hair lines, a broken band of light."""
    r = np.random.default_rng(seed); A, B = spline(L, 60), spline(R, 60); at = lambda s: np.c_[A[:, 0] * (1 - s) + B[:, 0] * s, arc(A[:, 1] * (1 - s) + B[:, 1] * s)]; a, b = at(0.), at(1.); c0, c1, d, ink = (TA, TL, TD, TI) if teal else (HA, HL, HD, HI)
    pol = np.vstack([a, b[::-1]]); whole = p; X, Y = np.array(p.p(pol)).T; x0, x1, y0, y1 = max(0, int(X.min()) - 30), min(p.im.size[0], int(X.max()) + 30), max(0, int(Y.min()) - 30), min(p.im.size[1], int(Y.max()) + 30)
    p = Paint(1, 1, (0, 1, 0, 1), ss=1); p.kx, p.ky, p.ss = whole.kx, whole.ky, whole.ss; p.box = (whole.box[0] + x0 / p.kx, 0, 0, whole.box[3] - y0 / p.ky); p.im = whole.im.crop((x0, y0, x1, y1))      # only the patch around it is worked on
    M = Image.new('L', p.im.size, 0); ImageDraw.Draw(M).polygon(p.p(pol), fill=255); m = np.asarray(M)
    p.poly(pol, c0); zt = min(A[-1, 1], B[-1, 1]); w = abs(b[:, 0] - a[:, 0]).max()
    for i in range(7):       # cool towards the tip
        z = zt + tipz * (1 - i / 7) ; y = float(arc(z)); xx = np.linspace(pol[:, 0].min() - 3, pol[:, 0].max() + 3, 40); j = y + .10 * r.standard_normal(40).cumsum() * .25; p.poly([(xx[0], -1), *zip(xx, j), (xx[-1], -1)], d, alpha=.13 if band is None or band[0] < 2.2 else .19, mask=m, blur=.03)
    wide_ = band is not None and band[0] > 2.2
    for i in range(lines):       # hair lines, thin at both ends
        s = (i + .5 + .5 * (r.random() - .5)) / lines; q = at(s); u0, u1 = r.uniform(0, .35), r.uniform(.70, 1.); k = slice(int(60 * u0), max(int(60 * u1), int(60 * u0) + 8)); p.pen(q[k], [.002, .010 * edge, .002], (16, 88, 112) if teal else (124, 136, 166), smooth=0, alpha=.75 if not wide_ else .26, mask=m)
        if i % 2 == 0: p.pen(at(min(1, s + .10))[int(60 * .3):58], [.004, .030, .055, .01] if not wide_ else [.002, .02, .07, .17, .01], d, smooth=0, alpha=.55 if not wide_ else .75, mask=m, blur=.012 if not wide_ else .016)
    for q, k in marks: q = spline([(u, float(arc(z))) for u, z in q], 40); p.pen(q, [.002, .012 * k, .015 * k, .003], ink, smooth=0, mask=m); p.pen(q + [1.0, .02], [.004, .05 * k, .07 * k, .01], d, smooth=0, alpha=.45, mask=m, blur=.02)
    if band is not None:       # the light on the hair: a few groups of long tapering streaks
        z0, z1 = band; mid = (z0 + z1) / 2; full = np.interp(mid, B[::-1, 1], np.abs(b[:, 0] - a[:, 0])[::-1]); groups = 1 if full < 24 or band[0] > 2.2 else 2 if full < 44 else 3
        for g_ in range(groups):
            sc = (g_ + .5 + .18 * (r.random() - .5)) / groups; wd = min(.42, .40 / groups) * r.uniform(.8, 1.1); wd = .36 if band[0] > 2.2 else wd
            if groups > 1 and r.random() < (.12 if wide_ else .26): continue
            n_ = 5 if wide_ else max(5, int(full * wd * 2 / 1.5)) | 1; v = np.linspace(-1, 1, n_); P_ = []; Q_ = []; sl = .05 * np.sin(seed * 1.7 + g_ * 2.1)
            for i, o in enumerate(v):      # one patch of light with ragged edges: short teeth above, long ones below
                e_ = (1 - .75 * abs(o) ** 2.2) * amp; j = r.uniform(.6, 1.25); P_.append((o, (.13 * j if i % 2 else .035) * e_ + sl * o)); Q_.append((o + r.uniform(-.3, .3) / n_, -(.045 if i % 2 else .20 * j) * e_ + sl * o))
            up = r.uniform(-.09, .09) if wide_ else r.uniform(-.17, .17); F_ = lambda L: [(q_[0], q_[1] + up) for q_ in F0(L)]; F0 = lambda L: [(np.interp(arc(mid) + h_, at(np.clip(sc + o_ * wd * 1.15, .05, .95))[::-1, 1], at(np.clip(sc + o_ * wd * 1.15, .05, .95))[::-1, 0]), arc(mid) + h_) for o_, h_ in L]; p.poly(F_(P_) + F_(Q_)[::-1], c1, alpha=.20, mask=m, blur=.035); p.poly(F_(P_) + F_(Q_)[::-1], c1, alpha=(.58 if wide_ else .72) if not teal else .4, mask=m, blur=.004)
            for o in r.uniform(-.95, .95, 2): p.pen(F_([(o, .10), (o, -.12), (o, -.34 * amp)]), [.002, .016, .002], c1, smooth=0, alpha=.55, mask=m, blur=.004)
    for e in (a, b):
        if band is None or band[0] < 2.2: p.pen(e, [.004, .012 * edge, .013 * edge, .010 * edge], ink, smooth=0)
        else: p.pen(e[:44], [.003, .011, .008, .004], d, smooth=0, alpha=.85); p.pen(e[41:], [.001, .004, .014, .017], ink, smooth=0)      # the back: smooth over the crown, parted below the strap
    whole.im.paste(p.im, (int(x0), int(y0)))
def hairpic(locks, back=False):
    """locks: the list built in head.py, in drawing order."""
    x0, x1 = (4, 356) if back else (-128, 128); p = Paint(3072 if back else 2048, 1536, (x0, x1, float(arc(-1.8)), float(arc(3.49))), HA, 2)
    for k in locks: tress(p, **k)
    if back:      # dark wedges that open from the partings towards the tips, and short ones under the strap
        for n_, k in enumerate(locks):
            if k.get('seed', 0) >= 71: continue
            for E_, d_ in ((k['L'], 1), (k['R'], -1)):
                E_ = np.array(E_, float); z_ = np.linspace(1.0 - .5 * ((n_ + d_) % 3) / 2, E_[-1, 1] + .10, 24); a_ = np.interp(-z_, -E_[:, 1], E_[:, 0]); w_ = (6.2 + 2.6 * (n_ % 2)) * np.linspace(0, 1, 24) ** 1.3 * np.interp(np.linspace(0, 1, 24), [0, .75, 1], [1, 1, .1])
                p.poly([(a, float(arc(z))) for a, z in zip(a_, z_)] + [(a + d_ * w, float(arc(z))) for a, z, w in zip(a_[::-1], z_[::-1], w_[::-1])], (126, 133, 163), blur=.004, alpha=.9)
                z_ = np.linspace(1.62, .75 - .3 * (n_ % 2), 12); a_ = np.interp(-z_, -E_[:, 1], E_[:, 0]); w_ = 2.6 * np.linspace(1, 0, 12)
                p.poly([(a, float(arc(z))) for a, z in zip(a_, z_)] + [(a + d_ * w, float(arc(z))) for a, z, w in zip(a_[::-1], z_[::-1], w_[::-1])], (149, 160, 187), blur=.004, alpha=.7)
    if back: p.poly([(4, float(arc(-1.8))), (356, float(arc(-1.8))), (356, float(arc(-.1))), (4, float(arc(-.1)))], (126, 139, 170), blur=.42, alpha=.55); p.poly([(4, float(arc(-1.8))), (356, float(arc(-1.8))), (356, float(arc(-.75))), (4, float(arc(-.75)))], (118, 131, 163), blur=.25, alpha=.34)
    return p
def teal(locks):
    p = Paint(1536, 768, (60, 300, float(arc(-1.9)), float(arc(1.4))), TA, 2)
    for k in locks: tress(p, teal=True, **k)
    return p
def lens():
    p = Paint(256, 256, (-1, 1, -1, 1), (16, 60, 72), 3); p.disc(-.25, -.5, .8, .6, (34, 98, 108), blur=.34); p.disc(.55, .55, .6, .6, (12, 46, 56), blur=.3, alpha=.8); p.poly([(-1, 1), (1, 1), (1, .30), (.3, .46), (-.3, .44), (-1, .16)], (14, 50, 60), blur=.10, alpha=.9)
    p.poly([(.30, -1), (1, -.45), (1, .55), (.62, .30)], (14, 54, 64), blur=.05, alpha=.75); p.poly([(-.80, -.22), (.30, .70), (.40, .64), (-.73, -.33)], (186, 236, 232), blur=.010, alpha=.85); p.poly([(-.70, -.42), (.46, .57), (.50, .53), (-.67, -.47)], (178, 232, 228), blur=.010, alpha=.7); p.poly([(-.55, -.58), (.66, .42), (.72, .34), (-.46, -.66)], (110, 190, 190), blur=.02, alpha=.18); return p
def brass():
    """Turned brass: broad dark and bright bands round the barrel."""
    p = Paint(1024, 128, (0, 1, 0, 1), (148, 108, 54), 2); r = np.random.default_rng(3)
    for a, w, c in ((.03, .05, (92, 62, 28)), (.14, .035, (236, 198, 112)), (.20, .06, (98, 66, 30)), (.33, .03, (238, 202, 116)), (.39, .02, (226, 178, 86)), (.47, .07, (88, 58, 28)), (.60, .035, (238, 200, 114)), (.67, .05, (100, 68, 32)), (.79, .03, (236, 196, 110)), (.85, .015, (220, 172, 80)), (.93, .05, (90, 60, 28))): p.poly([(a - w, 0), (a + w, 0), (a + w, 1), (a - w, 1)], c, blur=.045, alpha=.68)
    return p
def strap():
    p = Paint(1024, 96, (0, 10, 0, 1), (50, 34, 27), 2); r = np.random.default_rng(5)
    for i in range(26): x = r.uniform(0, 10); p.poly([(x, .05), (x + r.uniform(.2, .8), .05), (x + r.uniform(.2, .8), .95), (x, .95)], (48, 32, 25) if i % 2 else (66, 46, 37), blur=.10, alpha=.5)
    p.poly([(0, .15), (10, .15), (10, 0), (0, 0)], (48, 31, 25)); p.poly([(0, .85), (10, .85), (10, 1), (0, 1)], (54, 36, 29)); p.poly([(0, .62), (10, .62), (10, .74), (0, .74)], (112, 82, 66), blur=.05, alpha=.55); p.pen([(0, .17), (10, .17)], .03, (92, 66, 51), smooth=0, alpha=.45)
    for x in np.arange(0, 10, .16): p.pen([(x, .22), (x + .08, .22)], .020, (30, 20, 16), smooth=0, alpha=.7); p.pen([(x, .79), (x + .08, .79)], .020, (30, 20, 16), smooth=0, alpha=.7)
    return p
def gear():
    p = Paint(192, 192, (-1, 1, -1, 1), (146, 106, 54), 3); p.disc(0, 0, .93, .93, (112, 74, 30)); p.disc(0, 0, .86, .86, (168, 126, 66)); t = np.linspace(0, 2 * np.pi, 8 * 12 + 1)[:-1]; c = np.arange(len(t)) % 12
    p.disc(0, 0, .62, .62, (62, 42, 22)); [p.pen([(0, 0), (.62 * math.sin(a_), .62 * math.cos(a_))], [.13, .10], (168, 126, 66), smooth=0) for a_ in np.arange(5) * 2 * np.pi / 5]; p.disc(0, 0, .25, .25, (186, 142, 76)); p.disc(0, 0, .09, .09, (96, 62, 26)); [p.disc(.80 * math.sin(a_), .80 * math.cos(a_), .045, .045, (112, 74, 30)) for a_ in np.arange(10) * 2 * np.pi / 10]; p.poly([(-.7, .3), (-.3, .75), (-.1, .8), (-.8, .1)], (252, 224, 140), blur=.04, alpha=.6); return p
def sheet(w, h, box, bg, ops):
    """A picture made of the strokes body.py works out: ('poly', points, colour, blur, alpha) | ('pen', points, widths, colour, alpha) | ('disc', x, y, a, b, colour, blur, alpha)."""
    p = Paint(w, h, box, bg, 2)
    for o in ops:
        if o[0] == 'poly': p.poly(o[1], o[2], blur=o[3], alpha=o[4])
        elif o[0] == 'pen': p.pen(o[1], o[2], o[3], alpha=o[4], blur=o[5] if len(o) > 5 else 0)
        else: p.disc(*o[1:5], o[5], blur=o[6], alpha=o[7])
    return p
def dial():
    p = Paint(320, 320, (-1, 1, -1, 1), (204, 201, 195), 3); p.disc(.08, -.1, .9, .9, (217, 214, 207), blur=.2)
    for i in range(60):
        a = math.radians(6 * i); r = .74 if i % 5 == 0 else .82; p.pen([(math.sin(a) * r, math.cos(a) * r), (math.sin(a) * .90, math.cos(a) * .90)], .030 if i % 5 == 0 else .012, (66, 56, 52), smooth=0)
    p.pen([(-.42, -.18), (0, 0), (.58, .24)], [.02, .055, .012], (44, 34, 34), smooth=0); p.disc(0, 0, .10, .10, (60, 44, 36)); p.disc(0, 0, .045, .045, (190, 150, 80)); p.poly([(-.8, .3), (-.3, .82), (-.1, .8), (-.78, .1)], (235, 233, 227), blur=.05, alpha=.7); return p
def hairmap(locks, src, teal=False):
    """One picture for all the locks: each is laid over the ones before it, light above, dark wedges climbing from its points."""
    import locks as K
    p = Paint(4096, 2048, (K.A0, K.A1, K.Z0, K.Z1), TA if teal else (160, 164, 178), 1); r = np.random.default_rng(5)
    LT, MID, DK, LN = ((22, 88, 112), (17, 77, 101), (12, 60, 84), (10, 44, 64)) if teal else ((166, 169, 184), (138, 142, 163), (112, 116, 137), (78, 82, 104))
    if not teal: p.poly([(60, K.Z0), (296, K.Z0), (296, .1), (60, .1)], (116, 121, 144)); p.poly([(279, 0), (300, 0), (300, 1.7), (279, 1.7)], (116, 121, 144), blur=.03); p.poly([(K.A0, K.Z0), (60, K.Z0), (60, .8), (K.A0, .8)], (138, 143, 164)); p.poly([(296, K.Z0), (K.A1, K.Z0), (K.A1, .8), (296, .8)], (138, 143, 164))      # what shows between two points is in shade
    for k in locks:
        a, z, S, _, _ = K.lock_grid(k); fr = k['kind'] == 'F'; hem = np.c_[a[-1], z[-1]]; out = np.vstack([np.c_[a[:, 0], z[:, 0]], hem, np.c_[a[::-1, -1], z[::-1, -1]]])
        xs = p.p(out); X, Y = np.array(xs).T; x0, x1, y0, y1 = max(0, int(X.min()) - 40), min(p.im.size[0], int(X.max()) + 40), max(0, int(Y.min()) - 40), min(p.im.size[1], int(Y.max()) + 40); g = Paint(1, 1, (0, 1, 0, 1), ss=1); g.kx, g.ky = p.kx, p.ky; g.box = (p.box[0] + x0 / p.kx, 0, 0, p.box[3] - y0 / p.ky); g.im = p.im.crop((x0, y0, x1, y1))
        M = Image.new('L', g.im.size, 0); ImageDraw.Draw(M).polygon(g.p(out), fill=255); m = np.asarray(M); at = lambda s, z_: np.array([np.interp(-zz, -np.array([np.interp(s_, S, row) for row in z]), [np.interp(s_, S, row) for row in a]) for s_, zz in zip(np.atleast_1d(s), np.atleast_1d(z_))])
        g.poly(out, LT); n = k['teeth'] or 3; hi, lo = k['dark']; dk = (124, 131, 156) if fr else DK
        def wedge(hi, lo, c, al, jit, ph=0.):      # the dark climbs in wedges, the light comes down between them
            s_, z_ = [0.], [hi + jit * r.uniform(-.5, 1)]
            for i in range(n): c0 = (i + .5 + .22 * r.uniform(-1, 1)) / n; s_ += [c0]; z_ += [lo + jit * .6 * r.uniform(-1, .8)]; s_ += [(i + 1) / n + (.12 * r.uniform(-1, 1) / n if i < n - 1 else 0)]; z_ += [hi + jit * r.uniform(-1, 1)]
            sf = np.linspace(0, 1, 30 * n + 1); i_ = np.clip(np.searchsorted(s_, sf) - 1, 0, len(s_) - 2); u = (sf - np.array(s_)[i_]) / (np.array(s_)[i_ + 1] - np.array(s_)[i_]); up = i_ % 2 == 1; q = np.where(up, u ** 1.7, 1 - (1 - (1 - u) ** 1.7)); zf = np.where(up, np.array(z_)[i_] + (np.array(z_)[i_ + 1] - np.array(z_)[i_]) * u ** 1.7, np.array(z_)[i_ + 1] + (np.array(z_)[i_] - np.array(z_)[i_ + 1]) * (1 - u) ** 1.7); zf = np.maximum(zf, np.interp(sf, S, z[-1]) + .0); g.poly([*zip(at(sf, zf), zf)] + [*hem[::-1]], c, alpha=al, mask=m, blur=.003)
        if teal or fr: wedge(hi + .35, lo + .35, MID, .55 if not fr else .30, .28); wedge(hi, lo, dk, .92 if not fr else .75, .22)
        else:      # the points stay light: the shade climbs in slim blades out of the cuts between them, and lies in a few long hollows
            wedge(hi + .10, lo + .10, (154, 157, 172), .45, .30); zh_ = z[-1]; c_i = [i for i in range(2, len(S) - 2) if zh_[i] > zh_[i - 1] and zh_[i] >= zh_[i + 1]]; wd = max(4., float(np.ptp(a[-1])))
            def blade(c, z0, z1, w0, col, al, pk=.3, lean=0., blur=.003):      # pointed at both ends, widest at pk
                u = np.linspace(0, 1, 30); b = w0 / wd * np.where(u < pk, sm(0, pk, u), (1 - np.clip((u - pk) / (1 - pk), 0, 1)) ** 1.35); zz_ = z0 + (z1 - z0) * u; m0 = c + lean / wd * np.sin(u * np.pi * .8); L_, R_ = np.clip(m0 - b, 0, 1), np.clip(m0 + b, 0, 1); g.poly([*zip(at(L_, zz_), zz_)] + [*zip(at(R_, zz_)[::-1], zz_[::-1])], col, alpha=al, mask=m, blur=blur)
            if k['kind'] in 'BS':      # the lower half lies in shade; pale leaves come down into it, each to a sharp point, and slits climb between them
                sf = np.linspace(0, 1, 60); zl = np.interp(sf, S, zh_); up = lambda h: np.maximum(zl, -.35 + h + .10 * np.sin(sf * 9 + r.uniform(0, 6)))
                for h in np.linspace(1.35, .25, 9): q = up(h); g.poly([*zip(at(sf, q), q)] + [*hem[::-1]], (98, 103, 128), alpha=.16, mask=m, blur=.05)
                nl = max(2, int(round(wd / 9.))); sd_ = math.copysign(1, float(a[-1].mean()) - 181)
                for i in range(nl):
                    c = (i + .5 + .16 * r.uniform(-1, 1)) / nl; w0 = wd / nl * r.uniform(.40, .52); tip = float(np.interp(c, S, zh_)) * .55 - .19 + r.uniform(.10, .75); top = 1.9; u = np.linspace(0, 1, 40); zz_ = top + (tip - top) * u; b = w0 / wd * np.minimum(1, (1 - u) * 2.3) ** .8; m0 = c - sd_ * 1.5 / wd * u ** 3; L_, R_ = np.clip(m0 - b, 0, 1), np.clip(m0 + b, 0, 1); g.poly([*zip(at(L_, zz_), zz_)] + [*zip(at(R_, zz_)[::-1], zz_[::-1])], (169, 173, 187), alpha=.88, mask=m, blur=.005)
                for i in range(nl - 1): c = (i + 1 + .10 * r.uniform(-1, 1)) / nl; z0 = r.uniform(-.05, .30); blade(c, z0, z0 + r.uniform(.9, 1.6), r.uniform(.8, 1.7), (106, 111, 137), .80, .25, -.4 * sd_, .005)
                for c, z0 in [(S[i], zh_[i]) for i in c_i]: blade(c, z0 - .3, z0 + r.uniform(.7, 1.2), 2.2, (92, 97, 123), .85, .3, 0., .006)
            for c, z0 in ([(S[i], zh_[i]) for i in c_i] + [(0., zh_[0]), (1., zh_[-1])]) * 0:
                sd_ = math.copysign(1, float(a[-1].mean()) - 181) if k['kind'] == 'B' else 0; h_ = r.uniform(1.4, 2.4); l_ = r.uniform(-.9, .9) + 1.5 * sd_; blade(c, z0 - .62, z0 + h_, 5.2, (138, 141, 160), .85, .28, l_ * 1.6, .016); blade(c, z0 - .42, z0 + h_ * .62, 2.7, (108, 112, 134), .85, .30, l_, .006)
            nb = max(1, int(wd / (24 if k['kind'] == 'B' else 26)))
            for i in range(nb * 0): c = (i + r.uniform(.2, .8)) / nb; z0 = float(np.interp(c, S, zh_)) + r.uniform(.10, .45); h_ = r.uniform(1.0, 1.9); l_ = r.uniform(-1, 1) + 1.2 * (math.copysign(1, float(a[-1].mean()) - 181) if k['kind'] == 'B' else 0); blade(c, z0, z0 + h_, r.uniform(1.6, 2.6), (142, 145, 163), .65, .35, l_ * 1.6, .014); i % 2 or blade(c, z0 + .12, z0 + h_ * .6, .9, (120, 124, 146), .55, .4, l_)
        zz = np.linspace(z[0, 0], 1, 2)
        for i in range(max(1, n // 2)):      # fine hair lines
            s_ = (i + .5 + .3 * r.uniform(-1, 1)) / max(1, n // 2); zh = float(np.interp(s_, S, z[-1])); q = np.linspace(min(3.0, z[0, 0]) - r.uniform(.2, 1.2) * (1 if z[0, 0] > 2 else .2), zh + r.uniform(.05, .5), 18); g.pen([*zip(at(np.full(18, s_), q), q)], [.001, .006, .001], MID if not teal else DK, smooth=0, alpha=.06 if k['kind'] == 'B' else .10 if k['kind'] == 'S' else .30, mask=m)
        for s_, d_ in ((0., 1), (1., -1)):      # the edge: a soft shade over the crown, an ink line below
            zh = z[-1, 0 if s_ == 0 else -1]; c_ = 0 if s_ == 0 else -1; e, q = a[:, c_] + d_ * .28, z[:, c_]; w = np.interp(q, [zh, .9, 1.6, 2.3, 2.8, 3.1, 3.4], [.7, .7, .8, 1.7, 1.4, .4, 0]) * (.28 if fr or teal else .7 if k['kind'] == 'S' else 1) * r.uniform(.6, 1.25); g.poly([*zip(e, q)] + [*zip((e + d_ * w)[::-1], q[::-1])], MID if fr or teal else (138, 141, 160), alpha=.7, mask=m, blur=.012)
            if k['name'] in ('B1', 'B3', 'B8', 'B10', 'B12') or (k['name'], s_) == ('B4', 1.): continue      # the lock beside it lies on top there: a second line would only run beside the first
            g.pen([*zip(e, q)], np.interp(q[::-1], [zh, zh + .75, max(1.0, zh + .8), 1.5, 2.3, 2.75, 3.0], [.0022 if k['kind'] == 'B' else .006, .006, .0025, .002, .002, .0008, .0001])[::-1], LN, smooth=0, mask=m)
        g.pen(hem, .005 if k['kind'] == 'B' else .008, (104, 110, 138) if k['kind'] == 'B' else LN, smooth=0, mask=m); p.im.paste(g.im, (x0, y0))
    if not teal:      # two strands cross over her brow
        for Q_ in ([(-10.5, 1.75), (-8.6, 1.42), (-4.6, 1.08), (.8, .80)], [(11.0, 1.75), (8.8, 1.42), (4.2, 1.06), (-1.4, .80)]): p.poly(Q_ + [(x_ - math.copysign(1.5, Q_[0][0]) * k_, z_ - .10 * k_) for (x_, z_), k_ in zip(Q_[::-1], (0, 1, 1, .2))], (139, 143, 165), blur=.006, alpha=.55); p.pen(Q_, [.0008, .0045, .0035, .0005], LN, smooth=4, alpha=.8)
    p.poly([(K.A0, K.Z0), (K.A0 + 8, K.Z0), (K.A0 + 8, K.Z0 + .16), (K.A0, K.Z0 + .16)], DK)      # a plain patch for the cut sides of the locks
    if not teal:
        b_ = [(113, 1.05), (125, 1.2), (140, 1.4), (155, 1.53), (170, 1.6), (190, 1.6), (210, 1.5), (225, 1.35), (240, 1.17), (249, 1.07)]; p.poly([(a, z + .1) for a, z in b_] + [(a, z - .045) for a, z in b_[::-1]], (126, 133, 163), blur=.022, alpha=.6)      # under the strap
        for E in ([(6, 2.6), (12, 2.36), (24, 2.20), (38, 2.18), (52, 2.12), (60, 1.95), (67, 1.66)], [(341, 2.36), (330, 2.18), (318, 2.16), (308, 2.02), (297, 1.62), (292, 1.45)]): p.poly(E + [(x_, z_ + .42) for x_, z_ in E[::-1]], (126, 133, 160), blur=.05, alpha=.6)      # under the goggles and their straps
        for c, w, z in ((118, 5, 2.7), (141, 6, 2.55), (160, 5, 2.95), (171, 3, 3.0), (186, 3.4, 2.9), (197, 5, 2.9), (216, 6, 2.6), (243, 5, 2.75), (268, 5, 2.8)): q = np.linspace(0, 1, 16); b = w * np.minimum(q * 3, 1) * (1 - q) ** 1.2; zz = 3.46 + (z - 3.46) * q; x = c + (c - 180) * .05 * q; p.poly([*zip(x - b, zz)] + [*zip((x + b)[::-1], zz[::-1])], (138, 144, 169), blur=.008, alpha=.55)      # the whorl: a few broad partings that run out over the crown
        def bat(c, w, z, h, t=0.):      # a light: a row of hollows, drawn out into points where they meet
            m_ = 1 + int(w > 4); h = h * r.uniform(.80, 1.15); w = w * r.uniform(.6, 1.35); z = z + r.uniform(-.06, .06); al = r.uniform(.45, .92) * (.78 if 100 < c < 260 else 1); k_ = np.r_[-1, np.sort(np.linspace(-1, 1, m_ + 1)[1:-1] + r.uniform(-.25, .25, m_ - 1)), 1]; uq = r.uniform(.25, 1.15, m_ + 1) * h; dq = r.uniform(.25, 1.35, m_ + 1) * h; uq[[0, -1]] *= r.uniform(.6, 1.3, 2); U, D = [], []
            for i in range(m_):
                q = np.linspace(0, 1, 11); x = c + w * (k_[i] + (k_[i + 1] - k_[i]) * q); g = np.abs(2 * q - 1) ** 2.4; lz = z + t * (k_[i] + (k_[i + 1] - k_[i]) * q); U += [*zip(x, lz + .16 * h + g * np.where(q < .5, uq[i], uq[i + 1]))]; D += [*zip(x, lz - .10 * h - g * np.where(q < .5, dq[i], dq[i + 1]))]
            p.poly(U + D[::-1], (232, 234, 241), blur=.006, alpha=al)
        for c, w, z, h, t in ((78, 4.5, 2.36, .20, .02), (87, 3.2, 2.33, .16, 0), (97, 2.6, 2.40, .16, -.05), (107, 3.4, 2.34, .16, -.04), (117.5, 5.2, 2.44, .22, -.03), (132, 6, 2.52, .22, .02), (146, 3.4, 2.42, .22, -.05), (162, 5, 2.37, .18, -.02), (179, 7, 2.31, .16, 0), (196, 5, 2.38, .20, .05), (214, 3.2, 2.45, .20, 0), (229, 6, 2.50, .22, 0), (247, 4.6, 2.42, .20, 0), (264, 3.6, 2.30, .18, .03), (274, 4.6, 2.30, .16, 0),
            (303, 3.6, 1.73, .20, .02), (313, 3.4, 1.74, .20, .02), (324.5, 2.6, 1.74, .16, .02), (330.5, 2.0, 1.72, .18, .02), (337, 1.6, 1.74, .16, .02), (-14.5, 1.8, 1.78, .18, 0), (-6, 5.2, 1.76, .20, -.02), (3.0, 2.8, 1.74, .22, 0), (9.5, 2.4, 1.74, .18, 0), (14.6, 1.3, 1.72, .16, 0), (25, 2.2, 1.80, .18, 0), (32.5, 3.2, 1.78, .22, 0), (45.5, 4.6, 1.82, .18, .02)): bat(c, w, z, h, t)
    return p
