"""Pictures of the star-clock mender. Face and ear are drawn in the pixels of the head sheet (x right, y down as negative numbers)."""
from shape import *
SKIN, SKIN2 = (241, 207, 184), (217, 150, 127)
N = lambda P: [(x, -y) for x, y in P]
MI = lambda P: [(642 - x, y) for x, y in P]
def face(lid=False, cast=()):
    p = Paint(1536, 1536, (145, 497, -852.4, -500.4), SKIN, 2)
    pass
    if lid: return p
    p.poly([(140, -500), (500, -500), (500, -588), (440, -590), (400, -604), (360, -622), (321, -632), (282, -622), (242, -604), (200, -590), (140, -588)], (238, 192, 172), blur=9, alpha=.16)
    if cast:      # and each lock its own clear warm shade beside it: a band along its edge, not all that lies behind it
        U = Image.new('L', p.im.size, 0); D_ = ImageDraw.Draw(U); [D_.polygon(p.p(Q_), fill=255) for Q_ in cast]; f_ = p.im.size[0] / 3072; B = np.asarray(U.filter(ImageFilter.GaussianBlur(24 * f_))).astype(float); O = np.asarray(U.filter(ImageFilter.GaussianBlur(9 * f_))).astype(float)
        H_, W_ = O.shape; Y_ = (p.box[3] - (np.arange(H_) + .5) / p.ky)[:, None]; X_ = (p.box[0] + (np.arange(W_) + .5) / p.kx)[None]; band = np.clip((O - 50) / 40, 0, 1) * np.clip((-560 - Y_) / 22, 0, 1) * np.clip((150 - np.abs(X_ - 321)) / 18, 0, 1);      # higher up and round the side it would stand alone on the bare skin when seen from beside
        L1 = Image.fromarray((band * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(2.2 * f_)); under = Image.fromarray((np.clip((B - 40) / 120, 0, 1) * 26).astype('uint8')); p.im.paste(Image.new('RGB', p.im.size, (240, 192, 168)), (0, 0), under); p.im.paste(Image.new('RGB', p.im.size, (232, 164, 132)), (0, 0), L1.point(lambda v: int(v * .55)))
    box0 = p.box; p.box = (box0[0], box0[1], box0[2] + 7, box0[3] + 7)      # the eyes, a little lower than in the first sheet
    for s in (1, -1):
        m = (lambda P: P) if s > 0 else MI; e = lambda P, **k: N(m(P))
        # white of the eye
        p.poly(e([(368, 626), (374, 616), (386, 609), (400, 606), (420, 606), (436, 612), (451, 622), (453, 635), (447, 645), (436, 653), (424, 659), (404, 661), (388, 658), (379, 650), (372, 639)]), (243, 241, 245), smooth=8, blur=1.1)
        p.poly(e([(419, 610), (436, 615), (446, 621), (451, 630), (450.5, 640), (446, 632), (439, 625), (430, 620), (420, 617.5)]), (180, 180, 196), smooth=5, blur=.6, alpha=.95); p.poly(e([(371, 628), (380, 619), (392, 612), (388, 619), (380, 626), (375, 631)]), (192, 188, 202), smooth=6, blur=.9, alpha=.8)
        # iris
        cx = m([(405, 0)])[0][0]; cy = 639.6; g = Image.new('L', p.im.size, 0); q = p.p([(cx - 26.7, -cy + 29.4), (cx + 26.7, -cy - 29.4)]); ImageDraw.Draw(g).ellipse((*q[0], *q[1]), fill=255); clip = np.asarray(g)
        p.disc(cx, -cy, 28.3, 30.8, (58, 34, 24)); 
        def iris(X, Y, a):
            y = -Y; x = (X - cx) / 1.07; t = np.stack([np.interp(y, [607, 618, 632, 645, 652, 668], c) for c in ((108, 138, 176, 216, 240, 250), (62, 84, 116, 158, 204, 230), (30, 38, 50, 70, 108, 140))], -1); d = np.sqrt((x / 26.4) ** 2 + ((y - cy) / 32.8) ** 2); k = np.clip((d - .80) / .2, 0, 1)[..., None]; t = t * (1 - .42 * k * k)
            th = np.arctan2(x / 28, (cy - y) / 32); sc = np.floor((th + .10 * np.sin(5 * th)) / (2 * np.pi) * 17).astype(int) % 17; f_ = np.array([.5, -.7, .2, 1., -.4, .6, -1., .3, .9, -.6, .4, -.9, .8, -.2, 1., -.8, .1])[sc]; r0_ = np.array([.42, .60, .36, .55, .46, .64, .40, .58, .34, .52, .62, .44, .56, .38, .50, .60, .45])[sc]; t = t * (1 + (.19 * f_ * np.clip((d - r0_) / .06, 0, 1) * np.clip((.97 - d) / .05, 0, 1))[..., None]) + np.array([14., 12., 2.]) * (np.clip(f_, 0, 1) * np.clip((d - r0_) / .06, 0, 1) * np.clip((.95 - d) / .05, 0, 1))[..., None]      # cut like a stone: crisp facets
            sh = np.clip((633 - y - .012 * x * x) / 18, 0, 1)[..., None]; t = t * (1 - .40 * sh); return np.where((clip > 127)[..., None], t, a)
        p.field(iris)
        p.poly([(cx + a, -b) for a, b in ((-20, 648), (-10, 646), (0, 650), (10, 646), (20, 648), (17, 658), (8, 666), (0, 668), (-8, 666), (-17, 658))], (255, 240, 160), smooth=6, blur=2, alpha=.75)
        for k in range(12):       # the clock ring
            a = math.radians(30 * k); r0, r1 = (.76, .90) if k % 3 else (.68, .91); a += .09 * math.sin(k * 2.4); p.poly([(cx + 26 * r_ * math.sin(a + d_), -cy + 28.8 * r_ * math.cos(a + d_)) for r_, d_ in ((.92, -.13), (.92, .13), (r0 - .22 + .08 * math.sin(k * 1.7), .0))], (176, 104, 34), blur=.9, alpha=.34)
        p.disc(cx, -cy, 4.0, 8.8, (66, 40, 28), blur=.7); p.disc(cx, -cy, 2.6, 7.0, (104, 76, 58), blur=.8, alpha=.7)
        p.poly([(cx + a, -b) for a, b in ((-23.5, 624), (-21, 629.4), (-15, 629.6), (-10.4, 625), (-9.6, 619.8), (-13, 617.6), (-19, 619.4))], (248, 247, 252), smooth=6, blur=.5); p.disc(cx - 6.4, -627.4, 1.7, .9, (252, 236, 206), blur=.3)
        # lash
        L = [(362.5, 634), (366.5, 626.5), (372, 619), (383.6, 607.7), (395, 601.5), (407, 598.4), (418.6, 597.8), (430, 600), (440, 604.6), (449.7, 612), (457, 619.6), (464, 624), (470, 627.5), (463, 630.5), (457.5, 636), (452.5, 645), (445.5, 654), (449.5, 646), (451, 636), (449.5, 627), (444, 620.4), (436, 616), (428, 613.2), (418, 611.6), (406, 611.2), (394, 613.4), (383, 619.2), (374, 626), (368, 631)]
        p.poly(e(L), (32, 16, 16), smooth=5)
        p.poly(e([(452, 618), (456, 620), (459, 624), (456, 628), (453.6, 634), (451, 641), (452.4, 635), (453, 628)]), (58, 26, 24), smooth=4, blur=1.2)
        for a, w in (([(408, 600), (413, 597.5), (417, 593)], 2.6), ([(421, 600), (429, 598), (436, 593)], 3.4), ([(434, 604), (443, 603), (451, 600.5)], 3.6), ([(446, 611.5), (455, 612.5), (464, 611)], 3.4), ([(379, 613), (370, 620), (363.5, 628)], 2.4)): p.pen(e(a), [w, w * .55, .25], (32, 16, 16))
        for a in ([(424, 670), (426.5, 668.6)], [(443, 658.6), (445, 656.6)]): p.pen(e(a), [.9, .4], (110, 72, 64), smooth=0, alpha=.9)
        p.pen(e([(388, 667.6), (396, 669.6), (405, 670.2), (418, 669.4)]), [.4, 1.3, 1.3, .3], (74, 46, 40))
        p.pen(e([(366.5, 609), (372, 602.5), (380, 597.4), (395, 592.8), (411, 592), (428, 595.6)]), [.3, 1.1, 1.3, 1.1, .8, .2], (96, 56, 50))
        p.poly(e([(369.5, 586.5), (373, 581.5), (379, 578), (386, 578.4), (393, 581.4), (400, 586), (390, 584.4), (380, 584.6)]), (196, 150, 134), smooth=6, blur=.8, alpha=.85)
    p.box = (box0[0], box0[1], box0[2] + 4, box0[3] + 4); p.poly([(322.5, -682.5), (325, -690), (322.5, -698), (317.5, -701), (314.5, -697), (316, -689)], (255, 251, 246), smooth=6, blur=.9) if 0 else 0; 0
    # the light on the tip of her nose is a card of its own (NoseHi)
    # mouth
    p.box = (box0[0], box0[1], box0[2] + 8, box0[3] + 8)
    p.pen(N([(286.5, 749.8), (294, 752.0), (305, 753.4), (321, 753.9), (337, 753.4), (348, 752.0), (355.5, 749.8)]), [.45, .55, .42, .35, .42, .55, .45], (150, 98, 86), alpha=.85); p.pen(N([(284.5, 748.0), (289, 750.6), (306, 753.3)]), [.95, .6, .1], (74, 44, 42)); p.pen(N([(357.5, 748.0), (353, 750.6), (336, 753.3)]), [.95, .6, .1], (74, 44, 42))
    p.disc(321, -770, 11, 3.2, (236, 180, 162), blur=2.4, alpha=.42); [p.disc(321 + s9 * 138, -700, 34, 62, (234, 180, 154), blur=17, alpha=.24) for s9 in (-1, 1)]; p.box = box0
    return p
def ear():
    p = Paint(256, 384, (1505, 1598, -740, -612), SKIN, 3)
    p.poly(N([(1544.9, 665.8), (1553.8, 648.9), (1567.1, 640.4), (1578.2, 644.9), (1582.0, 658.8), (1580.0, 676.3), (1571.6, 693.7), (1559.3, 703.1), (1553.8, 686.2)]), (246, 199, 173), smooth=6, blur=1.0)
    p.poly(N([(1544.4, 665.1), (1553.8, 648.9), (1567.1, 640.4), (1576.4, 644.9), (1573.8, 653.9), (1564.9, 661.3), (1560.4, 671.3), (1553.8, 668.8)]), (228, 166, 138), smooth=6, blur=1.6)
    p.poly(N([(1544.4, 666.3), (1554.2, 671.8), (1556.4, 683.7), (1552.0, 698.7), (1544.9, 709.1), (1534.9, 708.1), (1525.3, 712.1), (1531.1, 699.6), (1539.6, 688.2), (1537.3, 679.2), (1540.9, 672.8)]), (222, 163, 136), smooth=5, blur=.6)
    p.pen(N([(1544.4, 665.3), (1553.8, 648.9), (1567.1, 639.9), (1578.2, 643.9), (1582.0, 660.1), (1574.9, 688.2), (1560.4, 703.6)]), [.3, 1.0, 1.2, 1.1, 1.0, .7, .1], (150, 88, 70)); p.pen(N([(1537.3, 678.7), (1539.8, 688.2), (1531.6, 699.6), (1525.1, 712.1)]), [.2, .7, .7, .4], (140, 82, 66)); p.pen(N([(1525.1, 712.1), (1532.7, 709.1), (1543.8, 709.1)]), [.5, .5, .1], (140, 82, 66)); p.pen(N([(1544.4, 666.8), (1554.7, 672.3), (1556.7, 685.0), (1552.4, 698.7)]), [.2, 1.0, 1.1, .2], (128, 72, 58))
    return p
# ---------------------------------------------------------------- hair: drawn on the unrolled head (degrees across, length down the back of the head upwards)
HA, HL, HD, HI = (179, 180, 191), (234, 237, 243), (138, 145, 170), (88, 95, 120)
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
    p = Paint(256, 256, (-1, 1, -1, 1), (54, 100, 112), 3); p.disc(-.25, -.5, .8, .6, (66, 116, 126), blur=.34); p.disc(.55, .55, .6, .6, (44, 84, 96), blur=.3, alpha=.7); p.poly([(-1, 1), (1, 1), (1, .30), (.3, .46), (-.3, .44), (-1, .16)], (42, 82, 94), blur=.10, alpha=.7)
    p.poly([(.30, -1), (1, -.45), (1, .55), (.62, .30)], (46, 88, 100), blur=.05, alpha=.6); p.poly([(-.80, -.12), (-.10, .62), (.34, .80), (.52, .62), (-.05, .30), (-.62, -.34)], (112, 170, 176), blur=.05, alpha=.45); p.poly([(-.72, -.06), (-.10, .58), (.22, .72), (.30, .64), (-.04, .44), (-.62, -.18)], (188, 232, 230), blur=.05, alpha=.35); p.poly([(-.66, .02), (.02, .74), (.13, .70), (-.56, -.06)], (232, 250, 248), blur=.008, alpha=.85); p.poly([(-.50, -.12), (.20, .62), (.235, .60), (-.46, -.15)], (206, 240, 238), blur=.008, alpha=.6); t = np.linspace(0, 2 * np.pi, 49); p.pen([(.99 * math.sin(a), .99 * math.cos(a)) for a in t], .16, (22, 46, 56), alpha=.85, blur=.03); p.poly([(.99 * math.sin(a), .99 * math.cos(a)) for a in np.linspace(-1.35, 1.35, 25)] + [(.80 * math.sin(a), .80 * math.cos(a) - .06) for a in np.linspace(1.35, -1.35, 25)], (18, 40, 50), blur=.02, alpha=.8); return p
def brass():
    """Turned brass: broad dark and bright bands round the barrel."""
    p = Paint(1024, 128, (0, 1, 0, 1), (134, 97, 48), 2); r = np.random.default_rng(3)
    for a, w, c in ((.03, .05, (92, 62, 28)), (.14, .035, (236, 198, 112)), (.20, .06, (98, 66, 30)), (.33, .03, (238, 202, 116)), (.39, .02, (226, 178, 86)), (.47, .07, (88, 58, 28)), (.60, .035, (238, 200, 114)), (.67, .05, (100, 68, 32)), (.79, .03, (236, 196, 110)), (.85, .015, (220, 172, 80)), (.93, .05, (90, 60, 28))): p.poly([(a - w, 0), (a + w, 0), (a + w, 1), (a - w, 1)], c, blur=.045, alpha=.68)
    return p
def strap():
    p = Paint(1024, 96, (0, 10, 0, 1), (50, 34, 27), 2); r = np.random.default_rng(5)
    for i in range(26): x = r.uniform(0, 10); p.poly([(x, .05), (x + r.uniform(.2, .8), .05), (x + r.uniform(.2, .8), .95), (x, .95)], (48, 32, 25) if i % 2 else (66, 46, 37), blur=.10, alpha=.5)
    p.poly([(0, .15), (10, .15), (10, 0), (0, 0)], (48, 31, 25)); p.poly([(0, .85), (10, .85), (10, 1), (0, 1)], (54, 36, 29)); p.poly([(0, .40), (10, .40), (10, .74), (0, .74)], (70, 48, 38), blur=.10, alpha=.25); [p.poly([(a_, -.6), (b_, -.6), (b_ + .25, 1.6), (a_ + .25, 1.6)], c_, blur=.26, alpha=q_) for a_, b_, c_, q_ in ((2.3, 3.0, (92, 66, 53), .55), (6.6, 7.3, (92, 66, 53), .55), (2.5, 2.8, (124, 96, 80), .35), (6.8, 7.1, (124, 96, 80), .35), (-1, .7, (30, 20, 16), .7), (9.3, 11, (30, 20, 16), .7))]; p.pen([(0, .17), (10, .17)], .03, (92, 66, 51), smooth=0, alpha=.45)
    for x in np.arange(0, 10, .16): p.pen([(x, .20), (x + .09, .20)], .013, (32, 22, 18), smooth=0, alpha=.55); p.pen([(x, .81), (x + .09, .81)], .013, (32, 22, 18), smooth=0, alpha=.55)
    return p
def gear():
    p = Paint(192, 192, (-1, 1, -1, 1), (134, 96, 48), 3); p.disc(0, 0, .93, .93, (94, 62, 27)); p.disc(0, 0, .86, .86, (126, 89, 42)); t = np.linspace(0, 2 * np.pi, 8 * 12 + 1)[:-1]; c = np.arange(len(t)) % 12
    p.disc(0, 0, .72, .72, (58, 38, 20)); [p.poly([(.70 * math.sin(a_ - .24), .70 * math.cos(a_ - .24)), (.70 * math.sin(a_ + .24), .70 * math.cos(a_ + .24)), (.12 * math.sin(a_ + 1.2), .12 * math.cos(a_ + 1.2)), (.12 * math.sin(a_ - 1.2), .12 * math.cos(a_ - 1.2))], (172, 128, 68)) for a_ in np.arange(6) * 2 * np.pi / 6]; p.disc(0, 0, .40, .40, (238, 204, 138), blur=.16, alpha=.55); p.disc(0, 0, .07, .07, (110, 74, 34)); p.poly([(-.7, .3), (-.3, .75), (-.1, .8), (-.8, .1)], (252, 224, 140), blur=.04, alpha=.6); return p
def starbtn():
    """A coat button: a raised rim, a dark ring, a five-pointed star folded along its rays."""
    p = Paint(192, 192, (-1, 1, -1, 1), (136, 96, 46), 3); p.disc(0, 0, .95, .95, (104, 68, 28)); p.disc(0, 0, .88, .88, (150, 108, 52)); p.disc(0, 0, .74, .74, (54, 35, 20)); q_ = lambda a_, r_: (r_ * math.sin(a_), r_ * math.cos(a_))
    for i_ in range(5):
        a_ = 2 * np.pi * i_ / 5; p.poly([(0, 0), q_(a_, .72), q_(a_ - np.pi / 5, .24)], (206, 160, 86)); p.poly([(0, 0), q_(a_, .72), q_(a_ + np.pi / 5, .24)], (140, 98, 46))
    p.pen([q_(t_, .81) for t_ in np.linspace(-1.35, -.25, 9)], [.0, .045, .0], (240, 206, 132)); return p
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
    p = Paint(4096, 2048, (K.A0, K.A1, K.Z0, K.Z1), TA if teal else (165, 170, 185), 2); r = np.random.default_rng(5)
    LT, MID, DK, LN = ((25, 79, 103), (19, 69, 93), (13, 55, 78), (10, 42, 62)) if teal else ((165, 170, 185), (134, 140, 162), (108, 114, 137), (52, 54, 82))
    if not teal: p.poly([(60, K.Z0), (296, K.Z0), (296, .1), (60, .1)], (116, 121, 144)); p.poly([(279, 0), (300, 0), (300, 1.7), (279, 1.7)], (116, 121, 144), blur=.03); p.poly([(K.A0, K.Z0), (60, K.Z0), (60, .8), (K.A0, .8)], (138, 143, 164)); p.poly([(296, K.Z0), (K.A1, K.Z0), (K.A1, .8), (296, .8)], (138, 143, 164))      # what shows between two points is in shade
    for k in locks:
        a, z, S, _, _ = K.lock_grid(k); fr = k['kind'] == 'F'; hem = np.c_[a[-1], z[-1]]; out = np.vstack([np.c_[a[:, 0], z[:, 0]], hem, np.c_[a[::-1, -1], z[::-1, -1]]])
        xs = p.p(out); X, Y = np.array(xs).T; x0, x1, y0, y1 = max(0, int(X.min()) - 40), min(p.im.size[0], int(X.max()) + 40), max(0, int(Y.min()) - 40), min(p.im.size[1], int(Y.max()) + 40); g = Paint(1, 1, (0, 1, 0, 1), ss=1); g.kx, g.ky = p.kx, p.ky; g.box = (p.box[0] + x0 / p.kx, 0, 0, p.box[3] - y0 / p.ky); g.im = p.im.crop((x0, y0, x1, y1))
        M = Image.new('L', g.im.size, 0); ImageDraw.Draw(M).polygon(g.p(out), fill=255); m = np.asarray(M); at = lambda s, z_: np.array([np.interp(-zz, -np.array([np.interp(s_, S, row) for row in z]), [np.interp(s_, S, row) for row in a]) for s_, zz in zip(np.atleast_1d(s), np.atleast_1d(z_))])
        g.poly(out, LT if teal or k['name'][0] != 'B' else (163, 168, 182)); 'tone' in k and g.poly([(40, 1.05), (92, 1.05), (92, -.4), (40, -.4)], k['tone'], mask=m, blur=.10, alpha=.85); n = k['teeth'] or 3; hi, lo = k['dark']; dk = (124, 131, 156) if fr else DK
        def wedge(hi, lo, c, al, jit, ph=0.):      # the dark climbs in wedges, the light comes down between them
            s_, z_ = [0.], [hi + jit * r.uniform(-.5, 1)]
            for i in range(n): c0 = (i + .5 + .22 * r.uniform(-1, 1)) / n; s_ += [c0]; z_ += [lo + jit * .6 * r.uniform(-1, .8)]; s_ += [(i + 1) / n + (.12 * r.uniform(-1, 1) / n if i < n - 1 else 0)]; z_ += [hi + jit * r.uniform(-1, 1)]
            sf = np.linspace(0, 1, 30 * n + 1); i_ = np.clip(np.searchsorted(s_, sf) - 1, 0, len(s_) - 2); u = (sf - np.array(s_)[i_]) / (np.array(s_)[i_ + 1] - np.array(s_)[i_]); up = i_ % 2 == 1; q = np.where(up, u ** 1.7, 1 - (1 - (1 - u) ** 1.7)); zf = np.where(up, np.array(z_)[i_] + (np.array(z_)[i_ + 1] - np.array(z_)[i_]) * u ** 1.7, np.array(z_)[i_ + 1] + (np.array(z_)[i_] - np.array(z_)[i_ + 1]) * (1 - u) ** 1.7); zf = np.maximum(zf, np.interp(sf, S, z[-1]) + .0); g.poly([*zip(at(sf, zf), zf)] + [*hem[::-1]], c, alpha=al, mask=m, blur=.003)
        g_ = 'F' if fr else k['kind'][0]
        if teal:
            if k['name'] == 'T2': g.poly(out, (26, 104, 122), mask=m); g.poly([(272, -1), (279, .2), (281, 1), (296, 1), (296, -1)], (17, 70, 94), mask=m, blur=.02)      # beside her cheek it catches the light
            for h_ in (-.35, -.6, -.8) if k['name'] != 'T2' else (): g.poly([(K.A0, h_), (K.A1, h_), (K.A1, 3), (K.A0, 3)], DK, mask=m, blur=.10, alpha=.45)      # deep under the hair, clearer at the points
            nn_ = n if k['name'] == 'T0' else n * 3
            for j_ in range(nn_): s_ = (j_ + .5 + .3 * r.uniform(-1, 1)) / nn_; zh = float(np.interp(s_, S, z[-1])); q = np.linspace(zh + r.uniform(.55, 1.0), zh + r.uniform(.04, .22), 14); g.pen([*zip(at(np.full(14, s_), q), q)], r.uniform(.010, .026) * np.sin(np.pi * np.linspace(.03, .97, 14)), (12, 66, 90) if j_ % 3 else (24, 90, 114), smooth=0, alpha=.5, mask=m, blur=.003)
        else:      # broad light leaves and the shade between them, as listed in locks.py
            for d_ in (0, 360) if fr else (0,):
                for P_ in K.SHADE[g_]: g.poly([(x_ + d_, z_) for x_, z_ in P_], (121, 126, 153), mask=m, blur=.008, alpha=.66 if not fr else .70)
                for L_, w_ in K.STROKE[g_]: g.pen([(x_ + d_, z_) for x_, z_ in L_], w_ * .30 * np.array([.02, .55, .9, 1, .85, .62, .40, .20, .02]), (96, 102, 134), smooth=8, mask=m, blur=.005, alpha=(.55 if g_ == 'S' else .85) if not fr else .7)
            if not fr:
                for a_, b_ in ((74, 101), (258, 290)): g.poly([(a_, 2.52), (b_, 2.52), (b_, 1.2), (a_, 1.2)], (165, 170, 185), mask=m, blur=.10, alpha=1.)      # the drawing of the crown fades out where the side locks begin
                for h_ in (.25, .05, -.15, -.35, -.6): g.poly([(K.A0, h_), (K.A1, h_), (K.A1, K.Z0), (K.A0, K.Z0)], (102, 107, 134), mask=m, blur=.09, alpha=.012)      # it deepens toward the points
        zz = np.linspace(z[0, 0], 1, 2)
        for i in range(max(1, n // 2) if teal and k['name'] != 'T0' else 0):      # fine hair lines
            s_ = (i + .5 + .3 * r.uniform(-1, 1)) / max(1, n // 2); zh = float(np.interp(s_, S, z[-1])); q = np.linspace(min(3.0, z[0, 0]) - r.uniform(.2, 1.2) * (1 if z[0, 0] > 2 else .2), zh + r.uniform(.05, .5), 18); g.pen([*zip(at(np.full(18, s_), q), q)], [.001, .006, .001], MID if not teal else DK, smooth=0, alpha=.06 if k['kind'] == 'B' else .10 if k['kind'] == 'S' else .30, mask=m)
        for s_, d_ in ((0., 1), (1., -1)):      # the edge: a soft shade over the crown, an ink line below
            zh = z[-1, 0 if s_ == 0 else -1]; c_ = 0 if s_ == 0 else -1; e, q = a[:, c_] + d_ * .28, z[:, c_]; w = np.interp(q, [zh, .9, 1.6, 2.3, 2.8, 3.1, 3.4], [.7, .7, .8, 1.7, 1.4, .4, 0]) * (.28 if fr or teal else .7 if k['kind'] == 'S' else 1) * r.uniform(.6, 1.25); (fr or teal) and g.poly([*zip(e, q)] + [*zip((e + d_ * w)[::-1], q[::-1])], MID if fr or teal else (138, 141, 160), alpha=.7, mask=m, blur=.012)
            if k['kind'] in 'BS':      # beside every seam the hair falls away into a dark groove that opens towards the points
                for wd_, al_ in (((2.6, .42), (1.2, .5)) if k['kind'] == 'B' else ((2.0, .26), (.8, .5))): f_ = np.interp(q, [zh, zh + .25, zh + .9, zh + 1.7, zh + 2.4], [.15, 1, .8, .35, 0]); g.poly([*zip(e, q)] + [*zip((e + d_ * wd_ * f_)[::-1], q[::-1])], (92, 97, 124), alpha=al_, mask=m, blur=.010)
            if k['kind'] in 'BS':      # a seam shows as a line near the points; higher up only the main ones do
                top_ = 2.1 if 'ink' not in k else max(k['ink'][int(s_)], zh + .02); g.pen([*zip(e, q)], np.interp(q[::-1], [zh, zh + .3, top_ - .4, top_], [.0022, .0082, .0074, .0030])[::-1] * (q < top_ + .02), LN, smooth=0, mask=m, alpha=.95); continue
            g.pen([*zip(e, q)], np.interp(q[::-1], [zh, zh + .25, max(1.0, zh + .8), 1.5, 2.3, 2.75, 3.0], [.0012, .0038, .0034, .0036, .0036, .0016, .0002])[::-1] * (q < k.get('ink', (9, 9))[int(s_)] + .02) * np.interp(q, [zh + .02, zh + .10], [0, 1]), LN, smooth=0, mask=m)
        k.get('leaf') or g.pen(hem, .005 if k['kind'] == 'B' else .008, (104, 110, 138) if k['kind'] == 'B' else LN, smooth=0, mask=m); zt9 = float(z[0].max()); f9 = Image.fromarray(np.repeat(np.clip((zt9 - (g.box[3] - np.arange(g.im.size[1]) / g.ky)) / .45, 0, 1)[:, None] * 255, g.im.size[0], 1).astype('uint8')) if k['kind'] == 'S' and zt9 < 3 else None; p.im.paste(g.im, (x0, y0), f9)
    if not teal:      # long partings run from the crown to the strap
        for a_, zt_, zb_, d_ in ((57, 3.05, 1.75, 2), (70, 3.3, 1.35, 3), (83, 3.2, 1.75, 2.5), (99, 3.35, 1.55, 3), (113, 3.2, 1.9, 2), (127, 3.35, 1.8, 2), (148, 3.3, 1.9, 1.5), (166, 3.3, 1.95, 1), (194, 3.3, 1.95, -1), (212, 3.3, 1.9, -1.5), (233, 3.35, 1.8, -2), (248, 3.2, 1.6, -2.5), (262, 3.35, 1.3, -3), (277, 3.2, 1.8, -2.5), (290, 3.3, 1.4, -3), (302, 3.05, 1.8, -2)):
            q = np.linspace(0, 1, 20); L_ = [(a_ + d_ * u_ ** 1.6 * -.8, zt_ + (zb_ - zt_) * u_) for u_ in q]; p.pen(L_, .034 * np.sin(np.pi * np.clip(q * .9 + .04, 0, 1)) ** .8, (140, 146, 168), smooth=0, alpha=.55, blur=.010); p.pen(L_, .0065 * np.sin(np.pi * np.clip(q * .95 + .02, 0, 1)) ** .6, (104, 110, 138), smooth=0, alpha=.75)
    if not teal:      # two strands cross over her brow
        for Q_ in ([(-10.5, 1.75), (-8.6, 1.42), (-4.6, 1.08), (.8, .80)], [(11.0, 1.75), (8.8, 1.42), (4.6, 1.09), (.9, .84)]): p.poly(Q_ + [(x_ - math.copysign(1.5, Q_[0][0]) * k_, z_ - .10 * k_) for (x_, z_), k_ in zip(Q_[::-1], (0, 1, 1, .2))], (139, 143, 165), blur=.006, alpha=.55); p.pen(Q_, [.0008, .0045, .0035, .0005], LN, smooth=4, alpha=.8)
    p.poly([(K.A0, K.Z0), (K.A0 + 8, K.Z0), (K.A0 + 8, K.Z0 + .16), (K.A0, K.Z0 + .16)], DK if teal else (84, 88, 112)); not teal and p.poly([(K.A0 + 4, K.Z0), (K.A0 + 8, K.Z0), (K.A0 + 8, K.Z0 + .16), (K.A0 + 4, K.Z0 + .16)], LT, blur=.02)      # a plain patch for the cut sides of the locks: dark at the points, plain hair at the crown
    if not teal:
        b_ = [(113, 1.05), (125, 1.2), (140, 1.4), (155, 1.53), (170, 1.6), (190, 1.6), (210, 1.5), (225, 1.35), (240, 1.17), (249, 1.07)]; p.poly([(a, z + .1) for a, z in b_] + [(a, z - .045) for a, z in b_[::-1]], (126, 133, 163), blur=.022, alpha=.6)      # under the strap
        for E in ([(6, 2.6), (12, 2.50), (24, 2.52), (38, 2.52), (49, 2.40), (56, 2.10), (61, 1.95), (67, 1.66)], [(341, 2.50), (330, 2.52), (318, 2.50), (310, 2.10), (297, 1.62), (292, 1.45)]): p.poly(E + [(x_, z_ + .42) for x_, z_ in E[::-1]], (126, 133, 160), blur=.05, alpha=.6)      # under the goggles and their straps
        for L_, al_ in ((K.LIGHT, .62), (K.LIGHTF, .92)):      # the lights: hollow shapes drawn out into points
            for Q_ in L_:
                c_ = np.mean(Q_, 0); Q_ = [tuple(np.array(u_) * (1 - t_) + np.array(v_) * t_ + (c_ - (np.array(u_) + v_) / 2) * .12 * 4 * t_ * (1 - t_)) for u_, v_ in zip(Q_, Q_[1:] + Q_[:1]) for t_ in np.linspace(0, .9, 8)]      # hollow sides
                for d_ in (0, 360): p.poly([(x_ + d_, z_) for x_, z_ in Q_], (230, 232, 240), blur=.005, alpha=al_)
    return p
