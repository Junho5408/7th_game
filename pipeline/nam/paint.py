"""Pictures of the Namgung swordswoman. All drawn here; measures come from shape.py. The face is painted straight on from the front, so every point is a pixel of her front view."""
from shape import *
SKIN, SKIN2 = (252, 238, 232), (226, 188, 179)
def face(lid=False):
    p = Paint(2048, 2048, (-1.6, 1.6, -1.6, 1.6), SKIN); mir = lambda L: [(-x, z) for x, z in L]
    for s in (1, -1): p.disc(s * .80, -.22, .30, .15, (251, 224, 218), blur=.10, alpha=.35)
    for s in (1, -1): p.poly([(s * x, z) for x, z in F([(408, 612), (425, 603), (452, 598), (448, 606), (430, 622), (414, 636), (404, 640)])], (244, 212, 204), 4, blur=.036, alpha=.75)      # the hollow beside the nose
    if lid:      # the fold over a closed eye
        for s in (1, -1): p.pen([(s * x, z) for x, z in [(.42, .235), (.58, .262), (.80, .275), (1.0, .305), (1.10, .335)]], [.001, .006, .007, .006, .001], (222, 172, 164))
        return p
    for s in (1, -1): p.poly([(s * .10, .10), (s * .16, -.30), (s * .13, -.62), (s * .05, -.70), (s * .05, .05)], (249, 229, 223), 4, blur=.06, alpha=.35)      # the sides of the nose
    p.disc(0, -.335, .034, .062, (255, 251, 248), blur=.016, alpha=.95)      # the light on its tip
    for s in (1, -1): p.disc(s * .070, -.545, .014, .010, (214, 172, 164), blur=.008, alpha=.65)
    # mouth: a thin level line, darker at the corners, soft rose lips
    p.poly(F([(330, 819), (350, 814.5), (362, 812.5), (370, 814), (378, 812.5), (390, 814.5), (411, 819), (390, 821), (370, 822), (350, 821)]), (238, 192, 186), 4, blur=.018, alpha=.9)
    p.poly(F([(335, 821), (370, 822.5), (405, 821), (394, 828), (382, 832), (370, 833), (358, 832), (346, 828)]), (244, 198, 191), 4, blur=.020, alpha=.95); p.disc(float(hx(363)), float(hz(828)), .022, .010, (255, 228, 222), blur=.007, alpha=.9)
    p.pen(F([(322, 819.6), (335, 820.6), (352, 820.2), (364, 820.4), (370, 821.8), (376, 820.4), (388, 820), (405, 820.4), (418, 819)]), [.004, .0055, .005, .005, .006, .005, .005, .0055, .004], (150, 88, 86), alpha=.95)
    for s, L in ((1, [(319.5, 818), (323, 819.6), (330, 820.8)]), (-1, [(420.5, 817), (416, 819), (409, 820.4)])): p.pen(F(L), [.009, .010, .002], (74, 46, 46))
    p.poly(F([(356, 846), (370, 848), (384, 846), (380, 853), (370, 855), (360, 853)]), (242, 212, 205), 4, blur=.018, alpha=.9)
    # eyes: drawn on her left and mirrored, only the light stays on one side
    TOP = [(428, 661), (437, 654), (447, 647), (458, 641), (470, 638), (485, 637), (500, 638), (510, 641), (520, 645), (531, 649)]; LOW = [(531.5, 652), (530, 659), (526, 666), (520, 673), (512, 679), (500, 683), (485, 685), (468, 685), (455, 682.5), (445, 678), (435, 671), (428, 664)]
    for s in (1, -1):
        m = (lambda L: F(L)) if s > 0 else (lambda L: mir(F(L)))
        p.poly(m([(536, 668), (545, 655), (552, 650), (552, 676), (540, 690)]), (247, 212, 204), 4, blur=.040, alpha=.22)      # a breath of rose at the outer corner
        p.poly(m([(436, 634), (455, 624), (475, 620), (505, 621), (505, 628), (470, 630), (446, 640)]), (238, 222, 210), 4, blur=.012, alpha=.8)      # the lid between crease and lash
        E_ = spline(m(TOP + LOW + TOP[:1]), 200); p.poly(E_, (240, 238, 241)); w = Image.new('L', p.im.size, 0); ImageDraw.Draw(w).polygon(p.p(E_), fill=255); w = np.asarray(w).astype(float)
        p.poly(m([(505, 634), (540, 640), (531, 659), (508, 652)]), (176, 168, 174), blur=.004, mask=w); p.poly(m([(420, 668), (430, 650), (448, 640), (446, 656), (434, 665)]), (186, 176, 180), blur=.006, mask=w)      # the lash shades the white
        cx, cz = m([(475.5, 655)])[0]; rx, rz = 31.6 / 145, 30.2 / 145; el = lambda a, b, dx=0, dz=0: [(cx + dx + a * np.sign(math.cos(q)) * abs(math.cos(q)) ** (2 / 2.25), cz + dz + b * np.sign(math.sin(q)) * abs(math.sin(q)) ** (2 / 2.25)) for q in np.linspace(0, 6.283, 120)]
        w2 = Image.new('L', p.im.size, 0); ImageDraw.Draw(w2).polygon(p.p(el(rx, rz)), fill=255); w = np.minimum(w, np.asarray(w2).astype(float))      # nothing of the iris runs out over the white
        x0, y1 = p.p([(cx - .30, cz - .30)])[0]; x1, y0 = p.p([(cx + .30, cz + .30)])[0]; x0, x1, y0, y1 = map(int, (x0, x1, y0, y1)); sub = np.asarray(p.im.crop((x0, y0, x1, y1))).astype(float); Y, X = np.mgrid[y0:y1, x0:x1]; X = s * (p.box[0] + (X + .5) / p.kx - cx); Z = p.box[3] - (Y + .5) / p.ky - cz
        d = (np.abs(X / (rx * (1.0 - .03 * sm(0, -.15, Z)))) ** 2.25 + np.abs(Z / rz) ** 2.25) ** (1 / 2.25); col = np.stack([np.interp(-Z, [-.14, -.06, .0, .035, .085, .14, .20], [c[q] for c in ((36, 54, 116), (44, 78, 150), (54, 116, 178), (82, 164, 204), (126, 198, 222), (178, 222, 238), (206, 234, 246))]) for q in range(3)], -1)
        mix = lambda c, a, q: c * (1 - np.clip(a, 0, 1)[..., None]) + np.array(q, float) * np.clip(a, 0, 1)[..., None]; an = np.arctan2(Z + .02, X)
        col = col * (1 + (0.018 * np.cos(an * 24) + .02 * np.cos(an * 11 + 1)) * sm(.35, .7, d) * sm(1., .85, d))[..., None]      # fine rays
        side = sm(.55, 1.0, np.abs(X) / rx) * sm(-.10, -.02, Z); col = mix(col, side * .55, (28, 48, 112)); low = sm(.74, .98, d) * sm(.0, -.06, Z); col = mix(col, low * .62, (46, 112, 158))
        dp = np.hypot((X + .017) / (.060 - .06 * np.clip(-Z - .01, 0, .09)), (Z + .008) / .068); col = mix(col, sm(2.1, 1.0, dp) * .55, (28, 44, 96)); col = mix(col, sm(1.10, .95, dp), (10, 12, 30))      # pupil
        rim = sm(.90, .955, d); rc = np.stack([np.interp(-Z, [-.05, .05, .16, .20], [c[q] for c in ((20, 26, 66), (24, 44, 92), (38, 92, 138), (60, 124, 160))]) for q in range(3)], -1); col = col * (1 - rim[..., None]) + rc * rim[..., None]
        for q in (-1, 1): r_ = np.clip((q * X - .085) / .13, 0, 1); a = r_ ** 1.3 * np.exp(-((Z + .070 - .16 * (q * X - .19)) / (.004 + .010 * r_)) ** 2); col = mix(col, a * .95, (226, 246, 252))      # a short light cuts the rim on either side
        ww = np.asarray(Image.fromarray(w.astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)).crop((x0, y0, x1, y1))).astype(float)[..., None] / 255; p.im.paste(Image.fromarray(np.clip(sub * (1 - ww) + col * ww, 0, 255).astype('uint8')), (x0, y0))
        p.poly([(cx - .30, cz + .30), (cx + .30, cz + .30), (cx + .30, cz + .098), (cx, cz + .118), (cx - .30, cz + .092)], (22, 30, 74), blur=.012, alpha=.62, mask=w)      # the shade of the lid
        lx, lz = float(hx(467)) if s > 0 else -float(hx(484)), float(hz(647.5)); p.disc(lx, lz, .031, .026, (255, 255, 255), blur=.003); p.disc(lx + .145, lz + .008, .013, .006, (150, 196, 236), blur=.005, alpha=.8)
        dk, br = (24, 20, 22), (92, 62, 56)
        p.poly(m([(417, 667.5), (424, 657), (432, 648), (441, 640), (452, 632), (463, 627.5), (476, 624), (489, 622.8), (504, 624.5), (519, 629), (529, 633.5), (537, 638), (545.5, 641), (538, 645), (535, 651), (532.5, 658), (528, 665.5), (520.5, 673), (513, 679.5), (520, 672), (526, 665), (529.8, 657), (531, 650), (520, 645.6), (510, 641.8), (500, 639), (485, 637.6), (470, 638.6), (458, 641.8), (447, 648), (437, 655), (427, 662)]), dk, 5)
        for L, v in (([(424, 660), (419, 662), (415.5, 667)], .008), ([(431, 651), (425, 654), (420, 659.5)], .009), ([(438, 644), (431, 646), (425, 651)], .008), ([(503, 626), (508, 623), (511, 618.5)], .012), ([(522, 630), (528, 628), (532.5, 624.5)], .011), ([(535, 654.5), (540, 656.5), (543.5, 658)], .008)): p.pen(m(L), [v, v * .7, .001], dk)
        p.poly(m([(448, 636.5), (462, 630.5), (478, 627), (496, 626), (497, 629), (480, 630.5), (464, 634.5), (451, 640)]), (84, 76, 74), 4, blur=.007, alpha=.75)      # a soft light along the lash
        p.poly(m([(419, 665), (427, 655), (437, 645.5), (442, 646), (432, 656), (422, 665)]), br, 3, blur=.012, alpha=.65)
        p.pen(m([(515, 678), (505, 682), (492, 684.6), (478, 685.6), (464, 685), (452, 682.4), (446, 680)]), [.012, .0095, .008, .0065, .005, .003, .0006], (66, 42, 48))
        for L, v in (([(509, 680.5), (516, 681), (521, 684.5)], .012), ([(495, 684.5), (500, 687.5), (503.5, 692.5)], .009), ([(482, 685.6), (486, 687), (489, 690.5)], .007)): p.pen(m(L), [v, v * .7, .001], (52, 32, 38))
        p.disc(cx + s * .02, float(hz(690)), .16, .014, (240, 200, 192), blur=.014, alpha=.6)
        p.pen(m([(420, 640.5), (429, 631), (440, 625), (452, 621), (465, 619), (480, 617.8), (492, 618), (502, 619)]), [.001, .006, .010, .0115, .0115, .0105, .008, .001], (98, 68, 68))
    return p
def ear():
    """Her left ear from the side, in units of the picture (y, z)."""
    p = Paint(512, 896, (-.02, .82, -.75, .72), SKIN); Q = lambda L: [(float(hy(a)), float(hz(b))) for a, b in L]; I = (132, 86, 82)
    p.poly(Q([(321, 648), (332, 639), (345, 636), (356, 642), (361, 654), (354, 663), (350, 678), (349, 698), (344.5, 709), (334, 718), (321, 721), (318, 707), (323, 692), (316, 677), (319, 662)]), (206, 160, 150), 5, blur=.003)      # the hollow, from under the rim down to the bowl
    p.poly(Q([(323, 692), (331, 684), (338, 694), (337, 708), (328, 717), (320, 719), (318, 707)]), (180, 130, 120), 4, blur=.003)      # its deepest place
    p.poly(Q([(330, 652), (342, 646), (352, 652), (350, 664), (340, 672), (333, 664)]), (226, 184, 174), 4, blur=.004)      # the ridge that catches the light
    p.pen(Q([(367, 668), (366, 682), (362, 696), (353, 712), (339, 726)]), [.004, .010, .011, .009, .001], (196, 150, 142)); p.pen(Q([(318, 652), (317, 664), (318, 674)]), [.002, .008, .002], I); p.pen(Q([(318, 694), (320, 704), (318, 716)]), [.002, .010, .002], I, alpha=.7); p.pen(Q([(303, 721), (304, 728), (301, 732)]), [.002, .009, .003], I, alpha=.8)
    p.pen(Q([(322, 640), (333, 635), (345, 632.5), (357, 638), (365, 650), (369, 664)]), [.001, .007, .008, .008, .006, .001], (186, 138, 130)); return p
def neck():
    """Round the neck (0 her left side, .25 the back, .75 the front) by height: the head throws its shade on it down to a line that leaves an arch of light under each ear."""
    p = Paint(1024, 1024, (0, 1, -2.9, .1), (247, 220, 210)); u = np.linspace(-.1, 1.1, 400); d = np.abs((u * 360 + 90 + 180) % 360 - 180)
    z = mono(d, [0, 25, 45, 63, 78, 90, 102, 122, 140, 180], [-2.20, -2.02, -1.72, -1.36, -1.02, -.80, -.86, -1.22, -1.75, -1.95]); p.poly([(1.2, .3), (-.2, .3)] + list(zip(u, z)), (219, 176, 166), blur=.004); return p
def brow():
    """Along the brow (0 the inner end) and across it (1 the upper edge): it begins as a breath of colour and its lower edge stays soft."""
    p = Paint(512, 64, (0, 1, 0, 1), (84, 72, 86), ss=1); u = np.linspace(0, 1, p.im.size[0])[None, :, None]; v = np.linspace(1, 0, p.im.size[1])[:, None, None]; k = np.clip(sm(.26, .0, u) * .85 + .42 * sm(.45, .0, v) * sm(.75, .2, u), 0, .92); a = np.array(SKIN) * V(.96, .88, .88); p.im = Image.fromarray((np.array((84, 72, 86.)) * (1 - k) + a * k).astype('uint8')); return p
# ---------------------------------------------------------------- hair
INK, INKD, INKL = (42, 42, 67), (27, 27, 47), (94, 92, 152); BLUE, BLUE2 = (30, 92, 182), (52, 142, 226)
def streaks(seed, n, k):
    """Smooth 1-d noise on a circle, 0..1."""
    r = np.random.default_rng(seed); x = np.linspace(0, 2 * np.pi, n, endpoint=False); v = sum(r.normal() / (1 + j / k) * np.cos(j * x + r.uniform(0, 6.28)) for j in range(1, int(k * 4))); return (v - v.min()) / (v.max() - v.min())
def shine(c, u, v, v0, seed, m=(3, 8), dp=.05, th=.035, am=.8):
    """A band of light across the hair that breaks up into points above and below."""
    saw = lambda k, sd: np.abs(((u * k + .8 * np.interp(u * 511 % 511, np.arange(512), streaks(sd, 512, 3))) % 1) - .5) * 2; b = v0 + dp * (.6 * saw(m[0], seed) + .4 * saw(m[1], seed + 1) - .5); g = np.interp(u * 511 % 511, np.arange(512), streaks(seed + 2, 512, 12)); w = th * (.35 + 1.1 * g); k = sm(b - w, b - w * .35, v) * sm(b + w * 1.25, b + w * .2, v) * sm(.22, .36, g); return c + (np.array(INKL, float) - c) * (k * am)[..., None]
def lockpic(seed=0, base=INK, light=(.30,), blue=None, lines=7, w=256, h=1024, edge=.22, root=.25, m=(2, 5), dp=.05, th=.03, vee=0., under=0.):
    """One lock: u across, v from the root (0) to the tip (1). blue: (from, to) along v, where the navy turns to sky blue."""
    u, v = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); c = np.array(base, float) * np.ones((h, w, 3)); r = np.random.default_rng(seed); n = np.interp(u * 511, np.arange(512), streaks(seed + 3, 512, 9))
    if blue: k = sm(blue[0], blue[1], v + .10 * (n - .5)); c = c + (np.array(BLUE, float) - c) * k[..., None]; k = sm(blue[1] - .08, blue[1] + .28, v + .14 * (n - .5)); c = c + (np.array(BLUE2, float) - c) * (k * .75)[..., None]
    c = c * (1 - edge * sm(.72, 1, np.abs(u - .5) * 2))[..., None]
    for q in r.uniform(.08, .92, lines): x = q + .04 * np.sin(v * 3 + r.uniform(0, 6)); a, b = r.uniform(-.2, .3), r.uniform(.6, 1.2); c = c * (1 - r.uniform(.16, .36) * np.exp(-((u - x) / r.uniform(.006, .018)) ** 2) * sm(a, a + .2, v) * sm(b, b - .2, v))[..., None]
    for q in r.uniform(.1, .9, lines // 2): x = q + .04 * np.sin(v * 3 + r.uniform(0, 6)); c = c * (1 + .14 * np.exp(-((u - x) / .025) ** 2))[..., None]
    if under: c = c * (1 - under * sm(.55, .22, u))[..., None]      # the part that lies under the lock in front
    for i, v0 in enumerate(light): c = shine(c, u, v, v0 + vee * np.maximum(0, np.cos((u - .25) * 2 * np.pi)), seed + 11 * i, m, dp, th)
    c = c * (1 - root * sm(.10, 0, v))[..., None]; return Image.fromarray(np.clip(c, 0, 255).astype('uint8'))
def skullpic():
    """The hair combed up to the crown, in (phi, share of the way from the top to the hairline): the lines meet under the silver band, one ring of light runs round it."""
    W, Hh = 2048, 1024; phi, v = np.meshgrid(np.linspace(-180, 180, W), np.linspace(0, 1, Hh)); P = cap(phi, TOP + (EDGE(phi) - TOP) * v); a, r = comb(P); N = 16384; i = (a / 360 % 1) * N; look = lambda n, w=0.: np.interp((i + w * np.sin(np.radians(r * 4))) % N, np.arange(N), n)
    c = np.array(INK, float) * np.ones(phi.shape + (3,)); f1, f2, f3 = streaks(1, N, 12), streaks(2, N, 110), streaks(3, N, 45); g = sm(6, 30, r); c = c * (1 - .22 * sm(.60, .35, look(f1)) * g)[..., None]; c = c * (1 - .24 * sm(.33, .27, look(f3, 30)) * g)[..., None]; c = c * (1 - .26 * sm(.34, .24, look(f2, -20)) * g)[..., None]; c = c * (1 + .16 * sm(.68, .8, look(f3, 15)) * g)[..., None]
    b1, b2 = look(streaks(5, N, 14)), look(streaks(14, N, 70)); saw = np.abs((a / 360 * 90 + 1.1 * look(f3)) % 1 - .5) * 2; k = np.exp(-((r - 46 - 10 * (b1 - .5) - 3.5 * saw) / (4.6 * (.25 + b2))) ** 4) * sm(.40, .55, b1) * sm(.30, .45, b2); c = c + (np.array(INKL, float) - c) * (k * .85)[..., None]
    c = c * (1 - .35 * sm(30, 12, r))[..., None]; c = c * (1 - .30 * sm(1.2, .3, P[..., 2]) * sm(.2, 1.2, P[..., 1]))[..., None]; n1, n2 = [np.interp((phi + 180) / 360 * 2047, np.arange(2048), streaks(q_, 2048, m_)) for q_, m_ in ((301, 260), (302, 90))]; t0 = .885 + .085 * np.exp(-(phi / 3.6) ** 2) + .05 * sm(8, 24, np.abs(phi)) + .045 * (n1 - .5) + .03 * (n2 - .5); k = sm(48, 34, np.abs(phi)) * sm(t0, t0 + .075, v); c = c + (np.array((176, 128, 126), float) - c) * sm(0, .5, k)[..., None]; c = c + (np.array((255, 239, 231), float) - c) * sm(.4, 1, k)[..., None]; k = np.exp(-(P[..., 0] / .014) ** 2) * (P[..., 1] < -.3); c = c + (np.array((112, 76, 90), float) - c) * (k * .75 * sm(.52, .66, v) * sm(.25, .6, np.interp(v * 511, np.arange(512), streaks(77, 512, 14))))[..., None]; return Image.fromarray(np.clip(c, 0, 255).astype('uint8'))
# ---------------------------------------------------------------- the crown
def scalepic():
    p = Paint(128, 128, (0, 1, 0, 1), (176, 174, 178))
    for y, q in ((1.0, 0), (.5, .5), (0, 0), (-.5, .5)):
        for x in (-1, 0, 1): p.disc(x + q + .5, y + .22, .54, .54, (92, 90, 100)); p.disc(x + q + .5, y + .34, .43, .43, (180, 178, 182)); p.disc(x + q + .45, y + .14, .24, .16, (214, 213, 217), blur=.06)
    return p
def gempic(d=False):      # u: how light the face is
    p = Paint(256, 32, (0, 1, 0, 1)); a, b, c = ((14, 40, 130), (36, 92, 205), (120, 180, 250)) if d else ((20, 120, 215), (60, 185, 248), (214, 246, 255)); A = np.array([a, b, c], float); p.field(lambda x, y, im: np.stack([np.interp(x, [.1, .55, .95], A[:, i]) for i in range(3)], -1)); return p
def silkpic():
    u, v = np.meshgrid(np.linspace(0, 1, 256), np.linspace(0, 1, 256)); c = np.stack([np.interp(v, [0, .35, .7, 1], q) for q in ((120, 62, 30, 24), (205, 150, 88, 62), (250, 236, 200, 160))], -1); n = np.interp(u * 511, np.arange(512), streaks(3, 512, 26)); c = c * (1 - .28 * sm(.45, .3, n) * sm(0, .15, v))[..., None]; return Image.fromarray(np.clip(c, 0, 255).astype('uint8'))
def clothpic():
    u, v = np.meshgrid(np.linspace(0, 1, 512), np.linspace(0, 1, 128)); c = np.array((30, 68, 150), float) * np.ones(u.shape + (3,)); n = np.interp((u + .02 * v) * 511 % 511, np.arange(512), streaks(8, 512, 22)); c = c * (1 - .16 * sm(.5, .2, n))[..., None] * (1 - .25 * sm(.2, 0, v))[..., None]; c = c + (np.array((64, 118, 200)) - c) * (.25 * sm(.65, .95, n))[..., None]; return Image.fromarray(np.clip(c, 0, 255).astype('uint8'))

def tailpic():
    """The tail, u round it (.25 = the back), v along it: one zigzag of light like a V near the top."""
    im = np.asarray(lockpic(40, light=(), blue=(.42, .85), lines=26, w=1024, edge=0)).astype(float); h, w = im.shape[:2]; u, v = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); d = (u - .25) * 2; e = np.abs(d); s = streaks(91, 1024, 40)[(u * 1023).astype(int)]; b = .205 - .16 * np.minimum(e, .5) ** .9; saw = lambda k, o: np.abs((d * k + o) % 1 - .5) * 2
    lo = b + .012 + .036 * saw(9, .5) * (.5 + .5 * saw(23, .2)); hi = b - .006 - .022 * saw(13, .1) * (.4 + .6 * s); k = sm(hi - .012, hi + .012, v) * sm(lo + .004, lo - .010, v) * sm(.52, .40, e) * (.25 + .75 * sm(.34, .52, streaks(92, 1024, 60)[(u * 1023).astype(int)])) * (1 - .55 * (saw(31, .3) > .86)); im = im + (np.array(INKL, float) - im) * (k * .78)[..., None]; return Image.fromarray(np.clip(im, 0, 255).astype('uint8'))
