"""Pictures of the daughter of the Tang clan. The face is painted straight on from the front, in units, as read off her turntable."""
from shape import *
NP = borrow('paint'); SKIN = NP.SKIN; ear, neck, skullpic, lockpic = NP.ear, NP.neck, NP.skullpic, NP.lockpic
NP.INK, NP.INKD, NP.INKL = INK, INKD, INKL = (20, 47, 40), (12, 30, 26), (62, 122, 100)
def face(lid=False):
    p = Paint(2048, 2048, (-1.6, 1.6, -1.6, 1.6), SKIN); M = lambda s, L: [(s * x, z) for x, z in L]
    for s in (1, -1): p.disc(s * .78, -.20, .30, .15, (251, 222, 215), blur=.10, alpha=.38)
    for s in (1, -1): p.poly(M(s, [(.24, .53), (.36, .545), (.60, .545), (.55, .50), (.42, .44), (.33, .37), (.24, .33), (.20, .42)]), (240, 202, 192), 4, blur=.040, alpha=.80)      # the hollow beside the nose, under the brow
    if lid:      # the fold over a closed eye
        for s in (1, -1): p.pen(M(s, [(.42, .235), (.58, .262), (.80, .275), (1.0, .305), (1.10, .335)]), [.001, .006, .007, .006, .001], (216, 162, 152))
        return p
    for s in (1, -1): p.poly([(s * .10, .10), (s * .16, -.30), (s * .13, -.62), (s * .05, -.70), (s * .05, .05)], (249, 229, 223), 4, blur=.06, alpha=.35)      # the sides of the nose
    p.disc(0, -.335, .034, .062, (255, 251, 248), blur=.016, alpha=.95)      # the light on its tip
    for s in (1, -1): p.disc(s * .085, -.545, .018, .010, (200, 150, 140), blur=.008, alpha=.7)
    # mouth: a level line that rises at the corners into a faint smile
    p.poly([(-.29, -.843), (-.16, -.812), (-.07, -.796), (0, -.804), (.07, -.796), (.16, -.812), (.29, -.843), (.15, -.850), (0, -.860), (-.15, -.850)], (228, 164, 156), 4, blur=.018, alpha=.95)
    p.poly([(-.27, -.852), (0, -.862), (.27, -.852), (.19, -.890), (.10, -.916), (0, -.922), (-.10, -.916), (-.19, -.890)], (234, 170, 161), 4, blur=.020, alpha=.97)
    for x in (-.075, .045): p.disc(x, -.900, .022, .008, (255, 232, 226), blur=.006, alpha=.9)
    p.pen([(-.385, -.818), (-.33, -.836), (-.26, -.846), (-.17, -.850), (-.09, -.847), (-.04, -.853), (0, -.858), (.04, -.853), (.09, -.847), (.17, -.850), (.26, -.846), (.33, -.836), (.385, -.818)], [.006, .0075, .006, .0052, .005, .0055, .006, .0055, .005, .0052, .006, .0075, .006], (136, 74, 72), alpha=.95)
    for s in (1, -1): p.pen(M(s, [(.402, -.808), (.375, -.822), (.32, -.838)]), [.007, .011, .002], (70, 42, 42))
    p.poly([(-.11, -.965), (0, -.955), (.11, -.965), (.07, -.995), (0, -1.002), (-.07, -.995)], (240, 206, 198), 4, blur=.020, alpha=.9)
    # eyes: long and low, the upper lash one heavy wing. Only the light stays on one side
    TOP = [(.375, .172), (.41, .200), (.45, .235), (.50, .267), (.55, .288), (.62, .308), (.70, .327), (.80, .343), (.90, .345), (.98, .335), (1.05, .312)]; LOW = [(1.058, .270), (1.050, .220), (1.025, .180), (.975, .138), (.91, .108), (.84, .091), (.74, .081), (.64, .090), (.56, .118), (.48, .148), (.41, .166), (.375, .172)]
    for s in (1, -1):
        m = lambda L: M(s, L)
        p.poly(m([(1.06, .26), (1.16, .30), (1.22, .30), (1.20, .12), (1.05, .06)]), (246, 206, 198), 4, blur=.045, alpha=.35)      # a breath of rose at the outer corner
        p.poly(m([(.44, .37), (.55, .435), (.70, .458), (.86, .462), (.84, .435), (.66, .405), (.52, .365), (.42, .29)]), (240, 217, 206), 4, blur=.012, alpha=.8)      # the lid between crease and lash
        E_ = spline(m(TOP + LOW), 220); p.poly(E_, (241, 238, 242)); w = Image.new('L', p.im.size, 0); ImageDraw.Draw(w).polygon(p.p(E_), fill=255); w = np.asarray(w).astype(float)
        p.poly(m([(.90, .37), (1.10, .37), (1.08, .255), (.92, .262)]), (172, 160, 172), blur=.004, mask=w); p.poly(m([(.35, .15), (.42, .25), (.56, .30), (.545, .245), (.47, .195)]), (188, 174, 180), blur=.006, mask=w)      # the lash shades the white
        cx, cz = s * .728, .262; rx, rz = .198, .182; el = lambda a, b: [(cx + a * np.sign(math.cos(q)) * abs(math.cos(q)) ** (2 / 2.2), cz + b * np.sign(math.sin(q)) * abs(math.sin(q)) ** (2 / 2.2)) for q in np.linspace(0, 6.283, 120)]
        w2 = Image.new('L', p.im.size, 0); ImageDraw.Draw(w2).polygon(p.p(el(rx, rz)), fill=255); w = np.minimum(w, np.asarray(w2).astype(float))
        x0, y1 = p.p([(cx - .30, cz - .30)])[0]; x1, y0 = p.p([(cx + .30, cz + .30)])[0]; x0, x1, y0, y1 = map(int, (x0, x1, y0, y1)); sub = np.asarray(p.im.crop((x0, y0, x1, y1))).astype(float); Y, X = np.mgrid[y0:y1, x0:x1]; X = s * (p.box[0] + (X + .5) / p.kx - cx); Z = p.box[3] - (Y + .5) / p.ky - cz
        d = (np.abs(X / rx) ** 2.2 + np.abs(Z / rz) ** 2.2) ** (1 / 2.2); ramp = lambda at, cs: np.stack([np.interp(-Z, at, [c[q] for c in cs]) for q in range(3)], -1); mix = lambda c, a, q: c * (1 - np.clip(a, 0, 1)[..., None]) + np.array(q, float) * np.clip(a, 0, 1)[..., None]
        col = ramp([-.10, -.04, .01, .035, .075, .12, .18], ((52, 42, 104), (74, 62, 134), (92, 78, 156), (118, 100, 184), (150, 130, 206), (190, 170, 226), (206, 188, 232))); an = np.arctan2(Z + .02, X)
        col = col * (1 + (.018 * np.cos(an * 24) + .02 * np.cos(an * 11 + 1)) * sm(.35, .7, d) * sm(1., .85, d))[..., None]      # fine rays
        side = sm(.55, 1.0, np.abs(X) / rx) * sm(-.10, -.02, Z); col = mix(col, side * .50, (52, 40, 110)); low = sm(.74, .98, d) * sm(.0, -.06, Z); col = mix(col, low * .60, (118, 88, 168))
        dp = np.hypot((X - .002) / (.054 - .10 * np.clip(-Z - .01, 0, .06)), (Z + .006) / .062); col = mix(col, sm(1.9, 1.0, dp) * .50, (50, 36, 96)); col = mix(col, sm(1.10, .95, dp), (16, 8, 30))      # pupil
        rim = sm(.895, .95, d); rc = ramp([-.05, .05, .13, .18], ((36, 26, 74), (56, 40, 102), (90, 66, 138), (108, 82, 152))); col = col * (1 - rim[..., None]) + rc * rim[..., None]
        for q in (-1, 1): r_ = np.clip((q * X - .055) / .125, 0, 1); a = np.exp(-((Z + .018 + (.10 if q > 0 else .02) * (q * X - .10)) / (.006 + .012 * r_)) ** 2) * sm(0, .25, r_) * sm(1, .75, r_); col = mix(col, a * .55, (190, 170, 236))      # a pale streak on either side of the pupil
        ww = np.asarray(Image.fromarray(w.astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)).crop((x0, y0, x1, y1))).astype(float)[..., None] / 255; p.im.paste(Image.fromarray(np.clip(sub * (1 - ww) + col * ww, 0, 255).astype('uint8')), (x0, y0))
        p.poly([(cx - .30, cz + .30), (cx + .30, cz + .30), (cx + s * .30 * s, cz + .055), (cx, cz + .060), (cx - .30, cz + .045)], (30, 22, 66), blur=.014, alpha=.55, mask=w)      # the shade of the lid
        p.disc(cx - .036, cz + .040, .026, .023, (255, 255, 255), blur=.003)
        dk, br = (26, 18, 20), (96, 62, 54)
        p.poly(m([(.328, .150), (.36, .195), (.40, .240), (.45, .290), (.52, .350), (.58, .377), (.70, .406), (.82, .430), (.92, .440), (1.03, .424), (1.09, .408), (1.16, .402), (1.232, .408), (1.205, .368), (1.165, .330), (1.13, .292), (1.10, .245), (1.084, .205), (1.066, .185), (1.060, .230), (1.058, .280), (1.045, .312), (.98, .334), (.90, .343), (.80, .341), (.70, .325), (.62, .306), (.55, .286), (.50, .264), (.45, .232), (.40, .194), (.36, .168)]), dk, 5)
        for L, v in (([(.86, .428), (.895, .447), (.925, .474)], .013), ([(1.05, .412), (1.09, .438), (1.135, .462)], .012), ([(.49, .315), (.43, .287), (.385, .248)], .012), ([(.42, .24), (.37, .205), (.335, .16)], .010), ([(1.12, .275), (1.15, .272), (1.175, .262)], .009), ([(1.085, .212), (1.108, .196), (1.128, .178)], .008)): p.pen(m(L), [v, v * .75, .001], dk)
        p.poly(m([(.56, .345), (.68, .378), (.80, .402), (.88, .412), (.87, .395), (.76, .374), (.64, .345)]), (84, 72, 68), 4, blur=.010, alpha=.55)      # a soft light along the lash
        p.poly(m([(.33, .152), (.38, .20), (.46, .27), (.50, .30), (.53, .295), (.45, .228), (.39, .18)]), br, 3, blur=.012, alpha=.5)
        p.pen(m([(1.075, .200), (1.045, .172), (.98, .132), (.91, .102), (.84, .085), (.74, .075), (.65, .083), (.58, .105), (.54, .122)]), [.013, .009, .007, .0065, .007, .0075, .006, .003, .0006], (74, 44, 52))
        for L, v in (([(.795, .082), (.815, .062), (.832, .036)], .012), ([(.885, .095), (.912, .072), (.930, .036)], .013), ([(.965, .122), (1.0, .108), (1.025, .086)], .011)): p.pen(m(L), [v, v * .75, .001], (62, 36, 38))
        p.disc(s * .75, .045, .17, .014, (238, 194, 185), blur=.016, alpha=.6)
        p.pen(m([(.365, .330), (.42, .385), (.48, .419), (.55, .441), (.62, .455), (.70, .464), (.80, .468), (.875, .462)]), [.002, .008, .011, .012, .012, .011, .009, .001], (104, 68, 64))
    return p
def brow():
    """Along the brow (0 the inner end) and across it (1 the upper edge)."""
    p = Paint(512, 64, (0, 1, 0, 1), (58, 62, 54), ss=1); u = np.linspace(0, 1, p.im.size[0])[None, :, None]; v = np.linspace(1, 0, p.im.size[1])[:, None, None]; k = np.clip(sm(.16, .0, u) * .85 + .30 * sm(.40, .0, v) * sm(.75, .2, u), 0, .92); a = np.array(SKIN) * V(.96, .88, .88); p.im = Image.fromarray((np.array((58, 62, 54.)) * (1 - k) + a * k).astype('uint8')); return p
def ropepic(seed, at=.40):
    """A lock that lies under its upper neighbour: dark where it slips beneath, a lit rim along its lower edge."""
    c = np.asarray(lockpic(seed, base=(24, 56, 46), light=(at,), lines=3, w=256, edge=.1, root=.35, m=(2, 5), dp=.07, th=.034)).astype(float); u = np.linspace(0, 1, 256)[None, :, None]; v = np.linspace(0, 1, len(c))[:, None, None]
    c = c * (1 - .62 * sm(.45, .95, u)); c = c + (np.array((62, 122, 100.)) - c) * .42 * np.exp(-((u - .14) / .07) ** 2) * sm(.02, .2, v) * sm(.95, .7, v); return Image.fromarray(np.clip(c, 0, 255).astype('uint8'))
def bandpic():
    """Chased silver: scrolls between two raised rims. u: once round her, v: the height of the band."""
    p = Paint(2048, 128, (0, 32, 0, 2), (158, 157, 164))
    for i in range(32):
        y = 1 + .22 * (-1) ** i; t = np.linspace(0, 9, 40); r = .62 * (1 - .8 * t / 9); L = [(i + .5 + r_ * .8 * math.cos(a * (-1) ** i), y + r_ * math.sin(a)) for a, r_ in zip(t, r)]; p.pen([(a + .03, b - .06) for a, b in L], [.09] * 8, (84, 83, 92)); p.pen(L, [.05] * 8, (232, 231, 235))
    for y in (.12, 1.88): p.pen([(0, y), (32, y)], [.07, .07], (228, 227, 231)); p.pen([(0, y + (.13 if y < 1 else -.13)), (32, y + (.13 if y < 1 else -.13))], [.05, .05], (96, 95, 104))
    return p
