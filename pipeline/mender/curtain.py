# the curtain of the bob: every lock below the strap is one long leaf, traced from the view of the turntable that faces it (run inside build.py by head.py)
RA = [58, 66, 84, 94, 105, 118, 137, 158, 180, 202, 223, 242, 255, 266, 276, 288, 302]
RZ = [2.2, 1.8, 1.5, 1.25, 1.0, .75, .5, .25, 0, -.25, -.5, -.75, -1.0, -1.25]
RT = np.array([      # how far the hair reaches, by angle (row) and height (column): read off the outlines all the way round
 [1.70, 1.78, 1.82, 1.82, 1.82, 1.82, 1.82, 1.82, 1.80, 1.78, 1.74, 1.66, 1.58, 1.50],
 [1.74, 1.82, 1.86, 1.88, 1.88, 1.88, 1.88, 1.88, 1.88, 1.87, 1.83, 1.76, 1.66, 1.55],
 [1.80, 1.89, 1.95, 1.98, 1.99, 2.00, 2.01, 2.04, 2.07, 2.07, 2.00, 1.88, 1.72, 1.55],
 [1.84, 1.98, 2.08, 2.15, 2.21, 2.27, 2.33, 2.38, 2.40, 2.38, 2.29, 2.13, 1.91, 1.65],
 [1.88, 2.06, 2.19, 2.29, 2.39, 2.48, 2.56, 2.62, 2.64, 2.62, 2.53, 2.35, 2.09, 1.79],
 [1.92, 2.10, 2.23, 2.33, 2.42, 2.50, 2.57, 2.61, 2.62, 2.58, 2.47, 2.27, 2.00, 1.70],
 [1.98, 2.13, 2.22, 2.29, 2.35, 2.41, 2.46, 2.49, 2.49, 2.43, 2.30, 2.09, 1.81, 1.52],
 [2.00, 2.13, 2.18, 2.23, 2.28, 2.32, 2.35, 2.36, 2.34, 2.27, 2.13, 1.91, 1.62, 1.35],
 [2.01, 2.12, 2.16, 2.20, 2.24, 2.27, 2.29, 2.29, 2.26, 2.18, 2.03, 1.80, 1.52, 1.27],
 [2.00, 2.12, 2.16, 2.20, 2.24, 2.27, 2.29, 2.29, 2.26, 2.18, 2.03, 1.80, 1.52, 1.27],
 [1.97, 2.10, 2.17, 2.22, 2.27, 2.31, 2.34, 2.35, 2.33, 2.26, 2.12, 1.90, 1.62, 1.35],
 [1.92, 2.06, 2.15, 2.23, 2.31, 2.39, 2.46, 2.50, 2.51, 2.47, 2.35, 2.14, 1.86, 1.56],
 [1.88, 2.02, 2.12, 2.21, 2.31, 2.41, 2.49, 2.55, 2.57, 2.55, 2.45, 2.27, 2.00, 1.70],
 [1.84, 1.96, 2.05, 2.12, 2.19, 2.26, 2.32, 2.37, 2.39, 2.37, 2.29, 2.13, 1.90, 1.64],
 [1.80, 1.89, 1.95, 1.99, 2.02, 2.05, 2.08, 2.11, 2.13, 2.12, 2.05, 1.93, 1.76, 1.58],
 [1.76, 1.84, 1.88, 1.90, 1.92, 1.93, 1.94, 1.95, 1.95, 1.93, 1.87, 1.77, 1.64, 1.50],
 [1.70, 1.76, 1.79, 1.80, 1.80, 1.80, 1.80, 1.80, 1.79, 1.77, 1.72, 1.64, 1.54, 1.44]])
from scipy.interpolate import RectBivariateSpline, PchipInterpolator
_rs = RectBivariateSpline(RA, RZ[::-1], RT[:, ::-1], kx=2, ky=2, s=.004)
def reach(a, z):
    a, z = np.broadcast_arrays(np.asarray(a, float) % 360, np.asarray(z, float)); r = _rs.ev(np.clip(a, RA[0], RA[-1]), np.clip(z, RZ[-1], RZ[0])); b = surf(a, z, 0.); h = np.hypot(b[..., 0], b[..., 1] - YC); m = np.abs((a + 180) % 360 - 180); k = np.maximum(sm(1.6, 2.4, z), sm(.95, 1.45, z) * sm(112, 126, m)); return r + (h + .02 - r) * k
def seen(az, L):
    """Points read off one view (across the picture, height) as points on the hair (angle, height)."""
    o = []
    for x, z in L:
        a = az
        for _ in range(12): a = az + math.degrees(math.asin(np.clip((x - .3 * math.sin(math.radians(az))) / float(reach(a, z)), -.97, .97)))
        o.append((a, z))
    return o
def leafline(L, n, w=1.):
    L = np.array(L, float); d = np.r_[0, np.cumsum(np.hypot(np.diff(L[:, 0]) / 26, np.diff(L[:, 1])))]; d /= d[-1]; return PchipInterpolator(d, L[:, 0])(np.linspace(0, 1, n)), PchipInterpolator(d, L[:, 1])(np.linspace(0, 1, n))
outw = lambda P, T, c: (lambda fn: T if np.sum(fn * (P[T].mean(1) - c[T[:, 0]])) >= 0 else T[:, ::-1])(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]))
LT_, MD_, DK_, HL_ = (165, 170, 185), (141, 148, 173), (110, 116, 141), (196, 201, 214)
# name, view (None: angles), left edge, right edge, tip, how far it lies out, and its drawing: the dark climbs between these light points (place across, height), dark strokes, the side that lies in shadow
CURT = [
 ('B1', None, [(105, .98), (107.5, .65), (109.5, .1), (111, -.40), (112, -.72)], [(121, 1.12), (124, .7), (125, .2), (123.5, -.25), (119.5, -.72)], (113.8, -1.10), .055, dict(raw=1, pts=[(0.0, 0.35), (0.22, -0.28), (0.42, 0.62), (0.68, -0.5), (1.0, 0.7)], st=[])),
 ('B1x', None, [(117, 1.12), (121, .7), (122, .1), (123, -.35), (124, -.62)], [(134, 1.26), (137, .75), (137, .2), (135, -.25), (131.5, -.62)], (126.6, -.94), .000, dict(raw=1, pts=[(0.0, 0.3), (0.24, -0.1), (0.44, 0.72), (0.73, -0.42), (1.0, 0.5)], st=[])),
 ('B2', None, [(131, 1.46), (133.5, .7), (133.5, .1), (135, -.35), (138, -.70)], [(146, 1.64), (149, .7), (149.8, .1), (149, -.35), (146.8, -.68)], (143, -1.00), .050, dict(raw=1, pts=[(0, 0.45), (0.21, -0.02), (0.4, 0.75), (0.7, -0.45), (1.0, 0.6)], st=[])),
 ('B3', None, [(143, 1.62), (147, .7), (149, .15), (152, -.25), (157, -.60)], [(158, 1.74), (161.5, .7), (164, .1), (166.5, -.3), (166.5, -.6)], (163.5, -.90), .024, dict(raw=1, pts=[(0, 0.6), (0.2, 0.05), (0.4, 0.8), (0.67, -0.38), (1.0, 0.45)], st=[])),
 ('B4', None, [(155, 1.72), (158, .8), (161.5, .25), (167, -.18), (174, -.46)], [(169, 1.8), (171, .8), (174.5, .3), (178.5, -.10), (181.5, -.38)], (184, -.66), .135, dict(raw=1, pts=[(0, .35), (.18, -.10), (.36, .72), (.62, -.30), (.80, .55), (1., .10)], st=[])),
 ('B5', None, [(161, 1.78), (164, .7), (168.5, .0), (173, -.50)], [(198, 1.78), (199.5, .7), (197, .0), (191.5, -.45), (186.5, -.76)], (179.5, -1.04), .064, dict(raw=1, pts=[(0, .45), (.13, -.02), (.24, .70), (.36, .02), (.44, .55), (.55, -.34), (.67, .72), (.78, -.02), (.87, .60), (1., .1)], st=[])),
 ('B6', None, [(192, 1.8), (195.5, .7), (199, .1), (201, -.38)], [(208, 1.72), (211.5, .7), (212.5, .05), (210, -.48)], (203, -.96), .004, dict(raw=1, pts=[(0, 0.5), (0.22, 0.0), (0.4, 0.7), (0.68, -0.45), (1.0, 0.5)], st=[])),
 ('B7', None, [(204, 1.74), (208, .7), (212.5, .05), (216.5, -.42)], [(219, 1.60), (223.5, .65), (226, .05), (226, -.48)], (220.5, -.95), .052, dict(raw=1, pts=[(0, 0.55), (0.22, -0.02), (0.42, 0.78), (0.705, -0.42), (1.0, 0.6)], st=[])),
 ('B8', None, [(216.5, 1.62), (221, .65), (224.5, .05), (227, -.35)], [(231, 1.35), (235.5, .65), (237, .05), (237.5, -.35)], (236.5, -.74), .035, dict(raw=1, pts=[(0, .5), (.18, .02), (.34, .66), (.60, -.36), (.78, .52), (1., -.02)], st=[])),
 ('B9x', None, [(229, 1.3), (232.5, .65), (234.5, .05), (236.5, -.36), (239, -.62)], [(243, 1.26), (246, .6), (247, .0), (246, -.42), (244.5, -.66)], (242, -.92), -.005, dict(raw=1, pts=[(0, 0.5), (0.22, 0.02), (0.44, 0.7), (0.73, -0.42), (1.0, 0.35)], st=[])),
 ('B9', None, [(239.5, 1.27), (242, .65), (243, .05), (245, -.42), (247, -.76)], [(254, 1.25), (255.5, .6), (255.5, .0), (254.5, -.45), (252.5, -.78)], (249.5, -1.08), .050, dict(raw=1, pts=[(0, 0.6), (0.22, 0.02), (0.4, 0.62), (0.67, -0.5), (1.0, 0.4)], st=[])),
 # beside her left cheek, from the crown over the end of the strap
 ('S1d', 91, [(.02, 2.5), (.35, 1.5), (.66, .75), (.93, .25), (1.06, -.15), (1.07, -.48)], [(.28, 2.5), (.62, 1.45), (.92, .75), (1.17, .25), (1.28, -.08), (1.27, -.34), (1.18, -.54)], (.90, -.78), .050, dict(raw=1, pts=[(0, .1), (.25, -.35), (.45, .55), (.7, -.45), (1., -.1)], st=[(.35, 1.9, .5, .10)], sh='L')),
 ('S1c', 91, [(-.05, 2.5), (.34, 1.5), (.50, .75), (.58, .2), (.60, -.30), (.52, -.70)], [(.14, 2.5), (.68, 1.45), (.84, .75), (.99, .20), (1.07, -.15), (1.03, -.46), (.82, -.80)], (.33, -1.15), .085, dict(raw=1, pts=[(0, .2), (.14, -.45), (.30, .75), (.46, -.30), (.60, .9), (.78, -.10), (.9, .6), (1., .7)], st=[(.12, 1.7, .4, .12), (.55, 1.9, .9, .07)])),
 ('S1b', 91, [(-.12, 2.4), (.05, 1.5), (.15, .75), (.24, .2), (.30, -.30)], [(.0, 2.4), (.46, 1.4), (.60, .7), (.70, .1), (.66, -.30), (.50, -.60)], (.24, -.84), .115, dict(raw=1, pts=[(0, .3), (.22, -.45), (.42, .85), (.62, -.35), (.80, .80), (1., .9)], st=[(.32, 1.6, .5, .13), (.72, 1.7, .2, .10)])),
 ('S1a', 91, [(-.26, 2.2), (-.18, 1.5), (-.08, .9), (-.02, .4), (.01, .0), (-.05, -.28), (-.15, -.55)], [(-.08, 2.2), (.12, 1.5), (.20, .9), (.28, .3), (.30, -.05), (.24, -.36), (.06, -.62)], (-.47, -.84), .150, dict(pts=[(0, -.3), (.3, -.45), (.62, -.10), (.80, -.50), (1., .3)], st=[(.75, 1.4, -.1, .16)])),
 ('S1e', None, [(99, 1.35), (103, .7), (106.5, .2), (107.5, -.25), (104, -.60)], [(104, 1.35), (109.5, .7), (114, .2), (115, -.25), (110, -.68)], (97, -.84), .06, dict(pts=[(0, -.7), (.5, -.9), (1., -.6)], out=.20)),
 ('S2e', None, [(256, 1.35), (250.5, .7), (246, .2), (245, -.25), (250, -.68)], [(261, 1.35), (257, .7), (253.5, .2), (252.5, -.25), (256, -.60)], (263, -.84), .06, dict(pts=[(0, -.6), (.5, -.9), (1., -.7)], out=.16)),
 # beside her right cheek
 ('S2d', 269, [(-.30, 2.5), (-.72, 1.45), (-.88, .75), (-1.02, .2), (-1.07, -.10), (-1.03, -.42), (-.92, -.65)], [(.02, 2.5), (-.36, 1.45), (-.56, .75), (-.74, .2), (-.85, -.15), (-.87, -.45)], (-.70, -.82), .050, dict(raw=1, pts=[(0, -.1), (.3, -.45), (.55, .55), (.75, -.35), (1., .1)], st=[(.55, 1.8, .4, .10)], sh='R')),
 ('S2c', 269, [(-.06, 2.5), (-.62, 1.45), (-.70, .75), (-.77, .2), (-.81, -.18), (-.76, -.50), (-.55, -.86)], [(.12, 2.5), (-.26, 1.45), (-.33, .75), (-.36, .1), (-.32, -.40), (-.22, -.85)], (-.10, -1.20), .100, dict(raw=1, pts=[(0, .8), (.18, .1), (.36, .85), (.56, -.40), (.74, .7), (.88, -.45), (1., .2)], st=[(.45, 1.9, .8, .08), (.85, 1.5, .3, .12)])),
 ('S2b', 269, [(.02, 2.4), (-.42, 1.4), (-.46, .7), (-.45, .1), (-.40, -.40), (-.24, -.86)], [(.20, 2.4), (.26, 1.4), (.21, .7), (.13, .25), (.08, -.05), (.05, -.45), (.04, -.85)], (.06, -1.13), .030, dict(raw=1, pts=[(0, .6), (.2, -.30), (.40, .80), (.60, -.50), (.78, .65), (.90, -.3), (1., .4)], st=[(.3, 1.7, .5, .10), (.84, 1.2, .4, .14)])),
 ('S3', 317, [(-1.46, 1.65), (-1.38, 1.0), (-1.29, .55), (-1.25, .25), (-1.18, -.10), (-1.05, -.45), (-.74, -.80)], [(-.80, 1.5), (-.74, .8), (-.58, .2), (-.50, -.20), (-.48, -.55), (-.40, -.88)], (-.27, -1.10), .020, dict(pts=[(0, .4), (.16, -.20), (.30, .25), (.50, -.50), (.66, .0), (.82, -.70), (1., -.3)], st=[(.12, 1.3, .3, .16)])),
]
def curtain(w8, Pc):
    A9 = np.degrees(np.arctan2(Pc[:, 0], YC - Pc[:, 1])) % 360; k9 = np.argsort(A9); sz_ = lambda a: float(np.interp(a, A9[k9], Pc[k9, 2]))
    N = len(CURT); ZT, ZB = 2.7, -1.35; ops = []; LK = []
    for i, (n_, az, L, R_, tip, lay, dr) in enumerate(CURT):
        if n_[0] == 'B': u_ = lambda E: [(E[0][0], sz_(E[0][0]) + .02 - .26 * (sm(150, 133, E[0][0]) + sm(236, 248, E[0][0])))] + [(a_, min(z_, sz_(a_) - .30 - .12 * sm(126, 112, a_))) for a_, z_ in E[1:]]; L, R_ = u_(L), u_(R_)      # they come out from under the strap
        if n_[-1] == 'e': L, R_ = [[(a_, min(z_, sz_(a_) - .24 - .12 * (j_ > 0))) for j_, (a_, z_) in enumerate(E)] for E in (L, R_)]      # and so do the narrow ones at its ends
        cut_ = lambda E: E if E[0][1] < 2.2 else [(E[0][0] + (E[1][0] - E[0][0]) * (E[0][1] - 2.16) / (E[0][1] - E[1][1]), 2.16)] + E[1:]      # above that the crown's own drawing shows
        L, R_ = cut_(L), cut_(R_)
        if n_[0] == 'S': m_ = (.5 * (L[0][0] + R_[0][0]), max(L[0][1], R_[0][1]) + (.24, .10, .30, .16)[i % 4]); L, R_ = [m_, (.45 * L[0][0] + .55 * m_[0], L[0][1] + .06), (L[0][0] + (L[1][0] - L[0][0]) * min(.6, .26 / (L[0][1] - L[1][1])), L[0][1] - min(.26, .6 * (L[0][1] - L[1][1])))] + L[1:], [m_, (.45 * R_[0][0] + .55 * m_[0], R_[0][1] + .06), (R_[0][0] + (R_[1][0] - R_[0][0]) * min(.6, .26 / (R_[0][1] - R_[1][1])), R_[0][1] - min(.26, .6 * (R_[0][1] - R_[1][1])))] + R_[1:]      # beside the face they grow out of the crown as points
        L, R_ = (L + [tip], R_ + [tip]) if az is None else (seen(az, L + [tip]), seen(az, R_ + [tip])); LK.append((n_, L, R_, lay, dr, az)); q = lambda s, z, i=i: (i + .12 + .76 * s, z); top = max(L[0][1], R_[0][1]); lo = L[-1][1]
        P = list(dr['pts'])
        while n_[0] == 'B' and len(P) > 7 and 'raw' not in dr:      # behind: few broad locks, not a comb
            d_ = [abs(P[j][1] - P[j + 1][1]) for j in range(1, len(P) - 2)]; j = int(np.argmin(d_)) + 1; del P[j:j + 2]
        P = [(s, z - (.34 if 0 < j < len(P) - 1 and z < P[j - 1][1] and z < P[j + 1][1] else .0) + ((.26 + .24 * math.sin(2.3 * i + 1.7 * j)) if n_[0] == 'B' and 0 < j < len(P) - 1 and z > P[j - 1][1] and z > P[j + 1][1] else 0)) for j, (s, z) in enumerate(P)] if 'raw' not in dr else P; dn = lambda s: s + .03 * np.sin(7 * s + i)
        def comb(k, d): return [q(-.4, lo - .4), q(-.4, P[0][1] * 1. + d)] + [q(s, z + d * (1 if j % 2 == 0 else .4)) for j, (s, z) in enumerate(P)] + [q(1.4, P[-1][1] + d), q(1.4, lo - .4)]
        ops.append(('poly', [q(-.16, ZT + .2), q(1.16, ZT + .2), q(1.16, ZB - .2), q(-.16, ZB - .2)], LT_, 0, 1.)); ops.append(('poly', [q(-.16, .1), q(1.16, .1), q(1.16, ZB - .2), q(-.16, ZB - .2)], (160, 166, 183), .30, .55))
        # each light point is a leaf that narrows downwards; the dark between them climbs to a thin point
        def curve(d, bend=.35):
            o = [q(-.16, lo - .4), q(-.16, P[0][1] + d)]
            for (s0, z0), (s1, z1) in zip(P[:-1], P[1:]):
                for u in np.linspace(0, 1, 9)[(0 if (s0, z0) == P[0] else 1):]:
                    up = z1 > z0; e = u ** (1 + bend) if up else 1 - (1 - u) ** (1 + bend); o.append(q(s0 + (s1 - s0) * (1 - (1 - u) ** 1.5 if up else u ** 1.5), z0 + (z1 - z0) * u + d * (1 - u if not up else u)))
            return o + [q(1.16, P[-1][1] + d), q(1.16, lo - .4)]
        bd_ = 1.1 if n_[0] == 'B' else .35; bd_ = .30; kB_ = n_[0] == 'B'; ops.append(('poly', curve(.42, bd_), MD_, .12, .30 if kB_ else .45)); ops.append(('poly', curve(.14, bd_), MD_, .04, .48 if kB_ else .50)); ops.append(('poly', curve(0., bd_), tuple(int(.72 * a_ + .28 * b_) if not kB_ else int(.66 * a_ + .34 * b_) for a_, b_ in zip(DK_, MD_)), .010 if kB_ else .014, .92))
        if n_[-1] != 'e':      # long soft strands that run the whole way down from the strap
            for s, z1, z0, w_ in (((.40, 1.85, .45, .13),) if n_[0] == 'S' else ((.30, 1.15, .25, .08), (.72, 1.20, .30, .08))[i % 2:i % 2 + 1]):
                if n_ == 'S3': z1 = z1 * .35 + .15
                u = np.linspace(0, 1, 16); s = s + .05 * math.sin(5 * i + 9 * s); c = s + .05 * np.sin(2.6 * u + i); W_ = w_ * np.sin(np.pi * u ** .75) ** .9 * .5; z_ = z1 + .2 * math.sin(3 * i + 7 * s) + (z0 - z1) * u; ops.append(('poly', [q(a, b) for a, b in zip(c - W_, z_)] + [q(a, b) for a, b in zip((c + W_)[::-1], z_[::-1])], MD_, .012, .62))
        for s, z1, z0, w_ in [] if n_ == 'S3' else [*[(s_ + ds_, z1_ - dz_, z0_ - .22 - dz_, w9_ * f_) for s_, z1_, z0_, w9_ in dr.get('st', ())[:1] for ds_, dz_, f_ in (((0, 0, .42),) if n_[0] == 'B' else ((0, 0, .8),))], *([((.62, .35, .5)[i % 3], 2.75, 1.0, .065)] if n_ in ('S1c', 'S2c', 'S3') else ())]:
            u = np.linspace(0, 1, 12); c = s + .04 * np.sin(3 * u); W_ = w_ * np.sin(np.pi * u ** .8) ** .8 * .5; z_ = z1 + (z0 - z1) * u; ops.append(('poly', [q(a, b) for a, b in zip(c - W_, z_)] + [q(a, b) for a, b in zip((c + W_)[::-1], z_[::-1])], tuple(int(.45 * a_ + .55 * b_) for a_, b_ in zip(MD_, DK_)) if n_[0] == 'S' else tuple(int(.6 * a_ + .4 * b_) for a_, b_ in zip(MD_, DK_)), .005, .85))
        if n_[0] == 'B': ops.append(('poly', [q(-.16, 2.2), q(1.16, 2.2), q(1.16, sz_(R_[0][0]) - .33), q(-.16, sz_(L[0][0]) - .33)], MD_, .045, .75)); ops.append(('poly', [q(-.16, 2.2), q(1.16, 2.2), q(1.16, sz_(R_[0][0]) - .40), q(-.16, sz_(L[0][0]) - .40)], MD_, .10, .20))
        if n_[0] == 'S':
            for s0, s1, s2 in ((-.16, .16, .02), (1.16, .84, .98)): ops.append(('poly', [q(s0, 1.2), q(s2, 1.0), q(s1, .1), q(s1, lo + .25), q(s2, lo - .1), q(s0, lo - .3)], DK_, .03, .5))      # where one lock slips under the next it lies in shade
        for s0, s1 in ((-.16, .05 if n_[0] == 'B' else .035), (.95 if n_[0] == 'B' else .965, 1.16))[:1 if n_ == 'S1b' else 2]: zt_ = 1.9 if az is None or (n_ == 'S1d' and s0 > 0) or (n_ == 'S2d' and s0 < 0) else 1.45; ops.append(('poly', [q(s0, zt_), q(s1, zt_ - .5 * (s1 < .5)), q(s1, lo - .3), q(s0, lo - .3)] if s1 < .5 else [q(s0, zt_ - .5), q(s1, zt_), q(s1, lo - .3), q(s0, lo - .3)], (84, 90, 120) if n_[0] == 'B' else (96, 102, 132), .006, .9))
        if 'sh' in dr: s0, s1 = ((-.16, .30) if dr['sh'] == 'L' else (.70, 1.16)); e_ = s1 if dr['sh'] == 'L' else s0; f_ = s0 if dr['sh'] == 'L' else s1; ops.append(('poly', [q(f_, 1.0), q(e_, .1), q(e_, -.35), q(f_, -.9)], DK_, .02, .75))
    b_, t_ = cached('sheet', 256 * N, 1024, (0, N, ZB, ZT), LT_, ops, key='curt'); C.mat('LockC', shade=(232, 235, 244), thr=-.10, soft=.05, tex=t_, cast=0)
    nt, n = 46, 13; S = np.linspace(0, 1, n)[None]
    for i, (n_, L, R_, lay, dr, az_) in enumerate(LK):
        if n_[-1] == 'e': continue
        aL, zL = leafline(L, nt); aR, zR = leafline(R_, nt); u = 1 - (1 - np.linspace(0, 1, nt)) ** 1.35; g = np.linspace(0, 1, nt); aL, zL, aR, zR = [np.interp(u, g, v) for v in (aL, zL, aR, zR)]; a = aL[:, None] * (1 - S) + aR[:, None] * S; z = zL[:, None] * (1 - S) + zR[:, None] * S; r = reach(a, z)
        wd = np.hypot((aR - aL) / 57.3 * r.mean(1), zR - zL)[:, None]; mid = np.sqrt(np.clip(1 - (2 * S - 1) ** 2, 0, 1)); q = u[:, None]; full = np.clip(wd / .45, 0, 1); top = float(z[0].max()); side = n_[0] == 'S'
        o = lay * sm(0, .30, q) + (.075 * sm(.30, .10, q) * sm(0, .012, q) if side else -.015 * sm(.10, .0, q)) + .055 * mid * full * sm(.05, .4, q) - .02 * q ** 4 - .16 * (n_[-1] == 'e') * sm(.5, .0, q) + dr.get('out', 0) * np.exp(-((z + .10) / .55) ** 2) * sm(.02, .3, q) + {'S1d': .20, 'S1c': .12, 'S2d': .20, 'S2c': .12, 'B1': .12, 'B9': .12}.get(n_, 0) * sm(.35, -.6, z) - (.14 * np.clip(1 - S / .75, 0, 1) * sm(.35, .8, z) if n_ == 'S2b' else 0) + (-.25 * sm(.55, 1.05, z) if n_ == 'S3' else .10 * sm(-.2, 1.15, z) * sm(2.1, 1.5, z) * sm(.3, .8, S) if n_ == 'S1d' else 0); th = (.012 + .085 * mid * sm(.15, .6, q)) * np.clip(wd / .30, .05, 1)
        at = lambda o_: np.stack([(r + o_) * np.sin(np.radians(a)), YC - (r + o_) * np.cos(np.radians(a)), z], -1); G, I = at(o), at(o - th - .004); Q = np.concatenate([G, I[:, ::-1]], 1).reshape(-1, 3); T = tris(grid(2 * n, nt, True)); c = np.repeat((G + I).reshape(nt, n, 3).mean(1) / 2, 2 * n, 0); T = outw(Q, T, c)
        if n_ == 'S3': dv_ = .34 * sm(.30, .95, np.broadcast_to(S, a.shape)) * sm(1.15, .7, z) * sm(-.75, -.15, z); bk_ = .40 * sm(.25, 1., np.broadcast_to(S, a.shape)) * sm(.75, -.05, z) * sm(-1.12, -.75, z); Q += np.concatenate([dv_, dv_[:, ::-1]], 1).reshape(-1, 1) * V(-.85, .0, 0) + np.concatenate([bk_, bk_[:, ::-1]], 1).reshape(-1, 1) * V(0, 1, 0)      # its front edge stands clear of the teal lock, also seen from the front
        if n_ == 'S1a': dx_ = (np.maximum(0, (r + o) * np.sin(np.radians(a)) - 1.96) * np.clip(1 - S / .9, 0, 1) ** 1.2 * sm(1.3, .6, z) * V(1.) ); Q[:, 0] -= np.concatenate([dx_, dx_[:, ::-1]], 1).ravel()      # its front edge lies close beside the ear
        uv = np.stack([(i + .12 + .76 * np.broadcast_to(S, a.shape)) / N, (z - ZB) / (ZT - ZB)], -1); uv = np.concatenate([uv, uv[:, ::-1]], 1).reshape(-1, 2); lw = .026 * sm(.0, .12, q) * (1 - .75 * q ** 5) * (1 - (n_ == 'S1b') * (S > .5) * sm(.35, .7, z)) * ((sm(1.0, .5, z) if n_ == 'S1d' else sm(2.2, 1.6, z) if n_ == 'S2d' else (sm(.75, .35, z) * (S < .5) + sm(.9, .4, z) * (S >= .5)) if n_ == 'S3' else sm(1.6, 1.2, z) if az_ is None else sm(1.0, .45, z)) if side else sm(.22, .5, q) * (1 - .8 * sm(.72, .97, q))) * np.ones_like(z); lw = np.concatenate([lw, lw[:, ::-1]], 1).ravel()
        C.add('Back' + n_, Q, T, 'LockC', w8, uv, 'lock', lw, fix=False)
    C.mat('LockU', (166, 170, 185), (166, 170, 185), thr=-.95, cast=0); C.mat('LockUd', (156, 162, 180), (156, 162, 180), thr=-.95, cast=0)
    # hair of the same colour behind the side locks: nothing shows through where two of them part
    for s_ in (1, -1):
        A_ = np.linspace(64, 118, 24) if s_ > 0 else np.linspace(242, 298, 24); V_ = np.linspace(0, 1, 16)[:, None]; m_ = np.abs((A_ + 180) % 360 - 180); lo_ = .62 - .80 * sm(84, 92, m_) * sm(112, 106, m_) * (s_ > 0) + (.25 if s_ > 0 else -.30) * sm(84, 72, m_) - .1 * sm(95, 110, m_) - (.80 * sm(97, 110, m_) if s_ < 0 else 0); a = np.broadcast_to(A_[None], (16, 24)); z = 2.3 + (lo_[None] - 2.3) * V_; r = reach(a, z) - .075 - .08 * V_ ** 2 - .05 * sm(98, 106, m_) - .09 * sm(90, 98, m_) * (s_ > 0) - (.42 * sm(97, 106, m_) * V_ if s_ < 0 else 0) - .20 * sm(77, 67, m_); P_ = np.stack([r * np.sin(np.radians(a)), YC - r * np.cos(np.radians(a)), z], -1).reshape(-1, 3); N_ = nrm(P_ - V(0, YC, .8)); T = outw(P_, tris(grid(24, 16)), np.tile(V(0, YC, .8), (len(P_), 1)))
        [C.add(f'BackU{s_}{j_}', P_, T[k_], 'LockU' if j_ else 'LockUd', w8, None, None, 0, nor=N_, fix=False) for j_, k_ in enumerate((lambda q_: (~q_, q_))((a.ravel()[T].mean(1) > 268) | (s_ > 0))) if k_.any()]
