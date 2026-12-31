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
# ---------------------------------------------------------------- silver embroidery, drawn flat in units and laid on the cloth by bake()
TH, THD, THL = (166, 169, 167), (84, 93, 89), (200, 203, 200)
def _at(c, r, a, L, sx=1): ca, sa = math.cos(a), math.sin(a); return [(c[0] + r * (sx * x * ca - y * sa), c[1] + r * (sx * x * sa + y * ca)) for x, y in L]
def leaf(p, c, r, a, w=.30):
    up = [(0, 0), (.22, w * .8), (.42, w * 1.05), (.50, w * .72), (.72, w * .74), (.78, w * .42), (1.05, .02)]; L = up + [(x, -y * .8) for x, y in up[::-1][1:]]; p.poly(_at(c, r, a, L), TH, 3); p.pen(_at(c, r, a, L + L[:1]), [.016] * 3, THD, alpha=.8); p.pen(_at(c, r, a, [(0, 0), (.5, .03), (.95, .0)]), [.02, .014, .004], THD)
    for x in (.25, .45, .65): p.pen(_at(c, r, a, [(x, .02), (x + .13, w * .6)]), [.010, .004], THD); p.pen(_at(c, r, a, [(x, .0), (x + .13, -w * .45)]), [.010, .004], THD)
def curl(p, c, r, a, s=1, w=.034): t = np.linspace(0, 5.2, 24); L = [(q / 5.2 * 1.0 - .28 * math.sin(q) * q / 5.2, s * .34 * (1 - math.cos(q)) * (q / 5.2)) for q in t]; p.pen(_at(c, r, a, L), [w * .7, w, w, w * .8], TH)
def flower(p, c, r, a=0., heart=True):
    """An opened lotus: rings of pointed petals, dark at their root and light at the tip, round a green heart."""
    N = 8 if r > .3 else 6
    for n, k, b in ((N, 1., 0), (N, .72, .5), (6, .46, .2)):
        for i in range(n):
            g = a + (b + i) * 2 * math.pi / n; h = 2.7 / n; q = _at(c, r * k, g, [(.10, 0), (.48, -h * .80), (.74, -h * .78), (.94, -.10), (1.04, 0), (.94, .10), (.74, h * .78), (.48, h * .80)]); p.poly(q, THL if k > .9 else TH, 4); p.pen(_at(c, r * k, g, [(.25, 0), (.80, 0)]), [r * k * .20, r * k * .015], (76, 85, 81), alpha=.75, blur=r * .05); p.pen(q[1:], [.011, .016, .011], (62, 72, 68))
    p.disc(c[0], c[1], r * .27, r * .27, (52, 84, 62))
    if heart: p.disc(c[0], c[1], r * .21, r * .21, (92, 146, 94)); p.disc(c[0] - r * .05, c[1] + r * .06, r * .08, r * .08, (170, 206, 160), blur=.012)
def butterfly(p, c, r, a=0.):
    for s in (1, -1):
        up = [(.05, .06), (.20, .50), (.52, .92), (.86, 1.02), (.96, .82), (.84, .46), (.56, .14), (.10, .0)]; lo = [(.06, .0), (.42, -.04), (.62, -.24), (.58, -.52), (.40, -.60), (.30, -.92), (.22, -.62), (.08, -.22)]
        for L in (lo, up): p.poly(_at(c, r, a, L, s), TH, 4); p.pen(_at(c, r, a, L + L[:1], s), [.014] * 3, THD)
        for q in ((.24, .46), (.50, .78), (.76, .88), (.82, .62), (.62, .30)): p.pen(_at(c, r, a, [(.07, .06), q], s), [.016, .010, .006], THD)
        for x, y, k in ((.58, .62, .11), (.36, .38, .08), (.74, .74, .06)): p.disc(*_at(c, r, a, [(x, y)], s)[0], r * k, r * k * 1.1, (74, 120, 98), alpha=.85)
        for q in ((.44, -.18), (.42, -.42), (.24, -.46)): p.pen(_at(c, r, a, [(.07, -.04), q], s), [.014, .006], THD)
        p.disc(*_at(c, r, a, [(.44, -.30)], s)[0], r * .07, r * .07, (74, 120, 98), alpha=.8); p.pen(_at(c, r, a, [(.02, .26), (.10, .56), (.26, .70), (.30, .60), (.22, .56)], s), [.012, .014, .014, .008], TH)
    p.pen(_at(c, r, a, [(0, .30), (0, .1), (0, -.36)]), [.03, .055, .015], THL); p.pen(_at(c, r, a, [(0, .30), (0, .1), (0, -.36)]), [.006, .010, .004], THD)
def cloth(p, base, seed, streak=.10, n=9):      # long soft folds down the cloth
    r = np.random.default_rng(seed); X = r.uniform(p.box[0], p.box[1], n); W_ = r.uniform(.08, .30, n); A = r.uniform(-1, 1, n)
    def f(x, y, im): k = sum(a * np.exp(-((x - x0 - .05 * (y - p.box[2]) * a) / w) ** 2) for x0, w, a in zip(X, W_, A)); return np.array(base, float) * (1 + streak * np.clip(k, -1.2, 1.2))[..., None]
    p.field(f)
def vine(kind='F'):
    """A panel of the overskirt, spread flat: x from its front edge, y the height. A stem climbs beside the edge with flowers, leaves and a butterfly on top."""
    p = Paint(1024, 2400, (0, 8.4, -28.4, -8.4), GREEN, ss=2); cloth(p, GREEN, 3 if kind == 'F' else 8, .10, 12)
    for x, w in ((3.1, .10), (4.0, .14), (4.9, .10), (5.7, .13), (6.6, .10)): p.pen([(x * .72, -9.5), (x * .9, -18), (x, -28.4)], [.01, w, w * 1.2], (15, 47, 39), blur=.07, alpha=.8); p.pen([(x * .72 + .28, -11), (x * .9 + .30, -18), (x + .34, -28.4)], [.01, w * .8, w], (37, 94, 78), blur=.10, alpha=.55)
    y0 = -13.6; X = lambda y: 1.08 + .20 * np.sin((np.asarray(y) + 14) * .85) + .20 * sm(-16, -26, np.asarray(y)); zs = np.linspace(-15.0, -26.6, 60); p.pen([(X(z), z) for z in zs], [.03, .045, .05, .055, .04], TH); curl(p, (X(-26.5), -26.4), .95, -2.1, 1, .05)
    for x, z, r_, a in ((-.05, -19.6, 1.0, 2.75), (.05, -20.1, 1.0, .95), (-.03, -20.9, 1.15, 2.35), (.03, -21.4, 1.1, .75), (0, -22.0, .85, 2.5), (.05, -22.7, 1.1, 1.15), (-.05, -24.6, 1.15, 2.45), (.05, -25.9, 1.4, .35), (0, -25.8, .8, 2.0), (.1, -24.3, .8, .9), (-.05, -16.1, .7, 2.9), (.05, -17.9, .7, .1), (0, -18.6, .6, 3.5), (0, -23.6, .7, 3.3)): leaf(p, (X(z) + x, z), r_, a)
    for z, r_, a, s in ((-17.6, .7, -.5, 1), (-18.2, .6, 2.6, -1), (-20.2, .8, 3.0, 1), (-22.0, .75, .2, -1), (-23.6, .8, 2.8, 1), (-24.9, 1.0, .5, 1), (-25.2, .7, 2.6, -1), (-26.2, .9, 2.9, 1), (-26.0, .8, -.4, -1), (-21.2, .7, 2.9, -1)): curl(p, (X(z), z), r_, a, s, .05)
    for z, r_, h in ((-16.9, .72, 1), (-18.8, .60, 1), (-22.9, .44, 1), (-15.35, .48, 0)): flower(p, (X(z) + (0 if r_ > .5 else -.18), z), r_, z, h)
    for x, z, r_ in ((-.58, -18.0, .26), (.72, -23.7, .28)): flower(p, (X(z) + x, z), r_, .4, False)
    butterfly(p, (1.02, y0), .82, -.12)
    if kind == 'F': butterfly(p, (.62, -10.5), .52, .4)
    p.pen([(.05, -8.4), (.05, -28.4)], [.02, .02], (15, 45, 37)); p.pen([(.17, -8.4), (.17, -28.4)], [.012, .012], (17, 50, 42)); return p
def sleevepic():
    """The outside of the wide sleeve as seen from her left: x is how far back, y the height."""
    p = Paint(1024, 1400, (-2.2, 6.0, -18, -2.4), GREEN); cloth(p, GREEN, 21, .09, 10); butterfly(p, (.85, -4.7), .62, .1); butterfly(p, (1.45, -9.4), 1.15, -.12); flower(p, (1.35, -11.7), .42, .3); leaf(p, (1.0, -11.5), .55, 2.4); leaf(p, (1.2, -12.0), .5, 4.4); flower(p, (2.15, -11.9), .30, .1, False); leaf(p, (2.0, -12.2), .45, 4.0); butterfly(p, (2.75, -13.6), .56, -.9); flower(p, (2.45, -10.7), .24, .1, False)
    p.pen([(1.5, -11.9), (2.1, -12.3), (2.6, -12.0), (2.8, -11.3), (2.6, -10.6)], [.03, .045, .04, .02], TH); curl(p, (2.2, -12.3), .6, -.9); curl(p, (1.3, -11.3), .5, 1.9, -1); curl(p, (2.75, -11.6), .5, .4); leaf(p, (2.75, -11.4), .5, 1.0); leaf(p, (2.7, -12.2), .5, -.6); return p
def bodicepic(back=False):
    p = Paint(1200, 1400, (-2.6, 2.6, -9.0, -1.6), GREEN); cloth(p, GREEN, 5, .06, 8)
    if back: p.pen([(0, -1.6), (0, -7)], [.012, .012], (20, 58, 47)); return p
    for L in ([(-2.0, -6.2), (-1.0, -6.0), (.3, -5.75)], [(2.1, -5.9), (1.2, -5.95), (.2, -5.6)], [(1.9, -6.3), (1.0, -6.3), (.1, -5.9)], [(-1.9, -5.6), (-1.0, -5.75), (-.2, -5.6)]): p.pen(L, [.002, .05, .002], (22, 62, 50), blur=.012)
    flower(p, (-1.42, -4.25), .46, .2); p.pen([(-1.3, -4.7), (-1.0, -5.0), (-1.05, -5.4)], [.02, .035, .03], TH); curl(p, (-1.35, -5.2), .55, 2.6); curl(p, (-1.0, -5.0), .5, .9); leaf(p, (-1.05, -5.3), .5, 3.3); leaf(p, (-1.0, -5.1), .4, .2); flower(p, (-.80, -5.72), .38, .5, False); butterfly(p, (.88, -4.85), .62, -.35); return p
def tint(seed, base, n=7, streak=.13): p = Paint(256, 512, (0, 1, 0, 1), base); cloth(p, base, seed, streak, n); return p
def sashpic():
    p = Paint(1024, 256, (0, 1, 0, 1), BLACK); r = np.random.default_rng(4)
    for y in (.93, .80, .66, .60, .40, .33, .22, .10): x = np.linspace(0, 1, 30); p.pen([(a, y + .02 * math.sin(a * 9 + y * 20)) for a in x], [.008] * 5, (20, 19, 22)); p.pen([(a, y + .045 + .02 * math.sin(a * 9 + y * 20)) for a in x], [.012] * 5, (54, 53, 56), blur=.004)
    return p
def vialpic(c, l, full):
    """Round a vial (x) and up it (y): poison that glows at the bottom of dark glass. full: how high it is coloured."""
    p = Paint(128, 256, (0, 1, 0, 1), (30, 28, 36)); dk = [q * .30 + 8 for q in c]; p.field(lambda x, y, im: np.stack([np.interp(y, [0, .08, .20, full, full + .10, .70, .73, .80, 1], [c[i], l[i], c[i], c[i] * .75, dk[i] * .8, 34, 150, 176, 120]) for i in range(3)], -1))
    for x in (.12, .62): p.pen([(x, .10), (x, .68)], [.045, .045], (226, 228, 240), alpha=.80, blur=.01)
    for x in (.45, .95): p.pen([(x, .16), (x, .70)], [.10, .10], (10, 9, 16), alpha=.35, blur=.03)
    return p
def sleeveRpic():
    """The black sleeve round (x) and up (y) her right arm: folds at the shoulder and the elbow, a band where the upper part ends."""
    p = Paint(768, 1200, (0, 1, 0, 1), BLACK); r = np.random.default_rng(12); L_, D_ = (58, 57, 61), (12, 11, 14)
    for y0, y1, n in ((.60, .70, 12), (.70, .90, 8), (.18, .34, 13), (.40, .54, 5)):
        for _ in range(n): x, y, w, k = r.uniform(0, .9), r.uniform(y0, y1), r.uniform(.12, .28), r.uniform(-.05, .05); q = [(x, y), (x + w * .5, y - .018 + k * .5), (x + w, y + k)]; p.pen(q, [.0005, .0045, .0005], D_); p.pen([(a, b - .008) for a, b in q], [.0005, .0050, .0005], L_, blur=.003)
    p.poly([(0, .535), (1, .535), (1, .580), (0, .580)], (24, 23, 26)); [p.pen([(0, y), (1, y)], [.0022, .0022], c) for y, c in ((.535, D_), (.580, D_), (.541, L_), (.586, L_))]; return p
def apronpic():
    p = Paint(700, 900, (-2.2, 2.2, -14.6, -8.4), BLACK); cloth(p, BLACK, 31, .16, 8)
    for a, b in ((-9.0, -10.4), (-9.4, -11.6), (-10.0, -12.8)): p.pen([(-1.6, a), (-.3, (a + b) / 2 - .35), (1.3, b)], [.004, .022, .006], (17, 16, 19))
    butterfly(p, (-.05, -11.6), .56, -.35); return p
def drapepic():
    p = Paint(1024, 512, (0, 1, 0, 1), GREEN); cloth(p, GREEN, 33, .05, 6)
    for y in (.86, .62, .34): p.pen([(0, y + .05), (.3, y - .02), (.6, y), (1, y + .06)], [.004, .016, .014, .004], (20, 58, 46), blur=.006); p.pen([(0, y + .10), (.3, y + .03), (.6, y + .05), (1, y + .11)], [.004, .020, .018, .004], (42, 104, 84), blur=.02, alpha=.7)
    return p
def bootpic():
    """Black leather: round the boot from her outer side over the front (.25) and inner side (.5) to the back (.75), sole to top."""
    p = Paint(1024, 1400, (0, 1, 0, 1), (33, 32, 35)); H = lambda z: (z + 31) / 11.2; p.field(lambda x, y, im: im * (1 + .75 * np.exp(-((x - .22) / .030) ** 2) * sm(.02, .15, y) * sm(.98, .80, y) + .30 * np.exp(-((x - .36) / .05) ** 2))[..., None])
    for d, c, w in ((0, (13, 12, 15), .0035), (-.006, (72, 71, 76), .0016)): p.pen([(.02, H(-20.9) + d), (.12, H(-21.4) + d), (.25, H(-22.35) + d)], [w] * 3, c, smooth=6); p.pen([(.48, H(-20.9) + d), (.38, H(-21.4) + d), (.25, H(-22.35) + d)], [w] * 3, c, smooth=6); p.pen([(.02, H(-20.9) + d), (-.02, H(-20.8) + d)], [w] * 2, c); p.pen([(.48, H(-20.9) + d), (.75, H(-20.8) + d), (1.02, H(-20.9) + d)], [w] * 3, c)
    for z, a, b in ((-27.35, .10, .34), (-27.75, .16, .42), (-28.1, .08, .30), (-28.45, .18, .44)): L = [(x, H(z - .22 * math.sin((x - a) / (b - a) * math.pi))) for x in np.linspace(a, b, 7)]; p.pen(L, [.0004, .0030, .0004], (12, 11, 14)); p.pen([(x, y - .010) for x, y in L], [.0004, .0030, .0004], (60, 59, 64), blur=.002)
    p.pen([(.25, H(-28.6)), (.25, H(-30.2))], [.0025, .0025], (14, 13, 16)); return p
def launchpic():
    """The leather under the launcher on her right forearm."""
    p = Paint(512, 512, (0, 1, 0, 1), (34, 33, 37)); p.field(lambda x, y, im: im * (1 + .9 * np.exp(-((x - .12) / .03) ** 2) + .7 * np.exp(-((x - .33) / .025) ** 2))[..., None])
    for x in (.05, .20, .42, .60, .80): p.pen([(x, .0), (x, 1)], [.006, .006], (12, 11, 14)); p.pen([(x + .014, .0), (x + .014, 1)], [.003, .003], (74, 73, 80))
    return p
def glovepic():
    import hand; im = np.asarray(hand.picture(SKIN, (232, 194, 184), (250, 224, 218), (212, 162, 152))).copy(); H, W = im.shape[:2]; a = (1 - (np.arange(H) + .5) / H) * 4.45 - .65; b = ((np.arange(W) + .5) / W * 2 % 1) * 3.2 - 1.6; A_, B_ = np.meshgrid(a, b, indexing='ij'); k = A_ < 1.30 - .5 * B_ ** 2 * .5; e = np.abs(A_ - (1.30 - .25 * B_ ** 2)) < .035; im[k] = (36, 35, 38); im[e] = (13, 12, 15); return Image.fromarray(im)
