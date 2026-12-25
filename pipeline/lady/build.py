"""The white-hat lady: every measure below was read off the turnaround sheet (front, right side, back)."""
import sys, os, hashlib, inspect, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
from kit import *; import paint as A, hat as HT
SH = Sheet(px=17.8, chin=177, front=187.6, side=757)
OUT = os.environ.get('OUT', HERE + '/out'); os.makedirs(OUT, exist_ok=True)
def cached(n, *a):
    """Pictures are only painted again when their code changes."""
    src = open(A.__file__).read(); src = src[:src.index('def face(')] + inspect.getsource(getattr(A, n)); k = f'{OUT}/{n}{"".join(map(str, a))}_{hashlib.md5(src.encode()).hexdigest()[:8]}.pkl'
    if not os.path.exists(k): p = getattr(A, n)(*a); pickle.dump((p.box, p.done()) if isinstance(p, Paint) else (None, p), open(k, 'wb'))
    return pickle.load(open(k, 'rb'))
def uvbox(b, x, y): return np.c_[(np.asarray(x) - b[0]) / (b[1] - b[0]), (np.asarray(y) - b[2]) / (b[3] - b[2])]

C = Character(); R = C.rig; W = C.w; SG = {'L': 1, 'R': -1}
# ================================================================ skeleton
S0, EL, WR = V(2.02, .50, -3.10), V(4.75, .62, -7.15), V(7.15, .25, -11.35)
FD = nrm(V(.44, -.05, -.90)); HIPJ, KNEE, ANK, BALL, FLOOR = V(1.35, .10, -11.2), V(1.66, -.08, -19.7), V(1.88, .62, -28.4), V(1.90, -1.35, -30.3), -31.
R.bone('root', (0, 0, FLOOR), (0, 1, FLOOR)); R.bone('hips', (0, 0, -9.7), (0, -.3, -7.7), 'root'); R.bone('spine', (0, -.35, -7.7), (0, -.25, -6.1), 'hips'); R.bone('chest', (0, -.2, -6.1), (0, .25, -2.4), 'spine'); R.bone('neck', (0, .28, -2.4), (0, .15, -1.3), 'chest'); R.bone('head', (0, .15, -1.25), (0, .15, 2.6), 'neck')
for S, s in SG.items():
    m = V(s, 1, 1); R.bone('clavicle_' + S, V(.4, .4, -2.7) * m, S0 * m, 'chest'); R.bone('upperarm_' + S, S0 * m, EL * m, 'clavicle_' + S); R.bone('forearm_' + S, EL * m, WR * m, 'upperarm_' + S); R.bone('hand_' + S, WR * m, (WR + FD * 1.2) * m, 'forearm_' + S)
    R.bone('thigh_' + S, HIPJ * m, KNEE * m, 'hips'); R.bone('shin_' + S, KNEE * m, ANK * m, 'thigh_' + S); R.bone('foot_' + S, ANK * m, BALL * m, 'shin_' + S); R.bone('toe_' + S, BALL * m, V(1.9, -2.4, -30.8) * m, 'foot_' + S)
# the hand: d points along the fingers, a across the palm (index finger side), n out of the back of the hand
Ha = V(-.72, -.70, 0); Ha = nrm(Ha - FD * (Ha @ FD)); Hn = np.cross(FD, Ha); Hn *= np.sign(Hn[0]); FING = []      # the thumb looks forwards and in
for i, (o, ln) in enumerate(((.40, 1.18), (.135, 1.34), (-.135, 1.26), (-.39, .98))): p = WR + FD * (1.18 - .05 * abs(i - 1.2)) + Ha * o; FING.append((f'finger{i + 1}', [p, p + (FD + Ha * o * .42) * ln * .42 + Hn * .03, p + (FD + Ha * o * .50) * ln * .75 - Hn * .02, p + (FD + Ha * o * .52) * ln - Hn * .10], [.118, .110, .096, .055]))
tb = WR + FD * .30 + Ha * .26; FING.append(('thumb', [tb, tb + FD * .42 + Ha * .36 - Hn * .06, tb + FD * .86 + Ha * .56 - Hn * .12, tb + FD * 1.22 + Ha * .62 - Hn * .14], [.15, .145, .12, .06]))
for S, s in SG.items():
    m = V(s, 1, 1)
    for n, P, r in FING: P = [q * m for q in P]; R.bone(f'{n}a_{S}', P[0], P[1], 'hand_' + S); R.bone(f'{n}b_{S}', P[1], P[2], f'{n}a_{S}'); R.bone(f'{n}c_{S}', P[2], P[3], f'{n}b_{S}')

# ================================================================ paint
wh = dict(base=(243, 243, 249), shade=(208, 203, 228), thr=.02, soft=.05); tw = (212, 207, 232); SK, SKS = (251, 245, 245), (238, 216, 222)
C.line('dark', (38, 32, 46)); C.line('skin', (46, 35, 42)); C.line('hair', (37, 32, 39)); C.line('soft', (92, 86, 110)); C.line('glow', (96, 228, 255)); C.line('mid', (122, 114, 138))
fb, ft = (-1.6, 1.6, -1.6, 1.6), cached('face')[1]
C.mat('Face', SK, (250, 214, 212), thr=-.30, soft=.02, cast=0, proxy=True, tex=ft, q=95); C.mat('Lid', SK, (250, 214, 212), thr=-.30, soft=.02, cast=0, proxy=True, tex=cached('face', True)[1])
C.mat('Lash', (44, 28, 44), (36, 22, 38), cast=0); C.mat('Skin', SK, SKS, thr=.02, cast=1.2); C.mat('SkinLeg', (239, 233, 235), (240, 210, 204), thr=-.04, soft=.22, cast=1.); C.mat('JawInk', (50, 38, 46), (46, 35, 42), cast=0); [C.mat(f'NeckS{q}', tuple(int(a + (b - a) * (q + 1) / 5) for a, b in zip((236, 212, 206), (184, 156, 180))), tuple(int(a + (b - a) * (q + 1) / 5) for a, b in zip((236, 212, 206), (184, 156, 180))), cast=0) for q in range(5)]; C.mat('JawInk2', (52, 40, 50), (50, 38, 48), cast=0); C.mat('JawUnder', (184, 156, 180), (182, 154, 178), cast=0); C.mat('SkinDim', (236, 210, 209), (222, 194, 204), cast=0); C.mat('MouthIn', (150, 50, 62), (130, 40, 54), cast=0)
C.mat('White', **wh); C.mat('TipBlue', (36, 58, 218), (36, 58, 218), cast=0); C.mat('TipSky', (52, 128, 232), (52, 128, 232), cast=0); C.mat('TipGold', (98, 80, 78), (98, 80, 78), cast=0); C.mat('BrimLine', (44, 39, 58), (44, 39, 58), cast=0); C.mat('BrimLip', (233, 233, 244), (248, 248, 252), thr=.0, soft=.35, cast=0); C.mat('RimL', (238, 238, 246), (220, 218, 238), thr=.1, soft=.2, cast=.2); C.mat('CuffW', (246, 246, 251), (208, 202, 228), thr=.42, soft=.03); C.mat('GloveW', shade=(208, 203, 228), thr=.10, soft=.05, tex=cached('whiteglove')[1], wrap=True); C.mat('StrapHi', (92, 92, 108), (80, 80, 96), cast=0); C.mat('CuffIn', (186, 182, 206), (150, 146, 180), cast=0); C.mat('Glow', (64, 160, 255), (50, 130, 250), cast=0); C.mat('Band', (62, 66, 80), (42, 43, 54), cast=.3); C.mat('Silver', (206, 206, 216), (160, 158, 182), spec=((250, 250, 255), .985), cast=.3); C.mat('Ink2', (36, 33, 43), (30, 28, 38), cast=0); C.mat('HairSide', shade=(236, 232, 240), thr=.0, soft=.05, tex=cached('sidehair')[1], cast=0); C.mat('Plait', (52, 47, 45), (36, 32, 33), thr=.05, cast=.2); C.mat('Champagne', (196, 186, 168), (134, 122, 110), spec=((255, 246, 226), .95), cast=.2); C.mat('AmberLight', (255, 214, 120), (250, 190, 90), cast=0); C.mat('Strand', (55, 50, 56), (49, 44, 51), thr=.0, soft=.05, cast=0); C.mat('Plait2', (60, 55, 52), (40, 36, 36), thr=.05, cast=.2); C.mat('PlaitT', shade=(228, 238, 222), thr=-.15, soft=.10, tex=cached('plait')[1], cast=.15); C.mat('BroochT', shade=(236, 230, 230), thr=-.1, tex=cached('brooch')[1], cast=0); C.mat('AmberDark', (128, 84, 14), (120, 60, 12), cast=0); C.mat('PewterD', (92, 93, 104), (56, 56, 66), cast=.2); C.mat('Pewter', (112, 115, 126), (44, 46, 56), thr=.12, soft=.10, spec=((214, 218, 230), .95), cast=.2); C.mat('HornTip', (36, 34, 41), (28, 26, 33), cast=0); C.mat('SkinMid', (240, 196, 184), (226, 172, 162), cast=0); C.mat('SkinBlush', (246, 220, 213), (232, 192, 184), cast=0); C.mat('HornTop', (66, 64, 78), (40, 38, 48), cast=0); C.mat('HornFace', (30, 28, 35), (22, 20, 27), cast=0); C.mat('HornGold', (232, 194, 104), (176, 138, 66), spec=((255, 246, 206), .90), cast=0); [C.mat(f'Jaw{q}', tuple(int(a + (b - a) * q / 6) for a, b in zip((250, 244, 245), (242, 224, 220))), tuple(int(a + (b - a) * q / 6) for a, b in zip((242, 230, 233), (238, 220, 217))), cast=0) for q in range(7)]; C.mat('Ink', (92, 44, 46), (92, 44, 46), cast=0); C.mat('Pearl', (237, 233, 218), (196, 187, 210), thr=.12, soft=.08, cast=0); C.mat('Bronze', (178, 165, 134), (126, 112, 86), cast=.2); C.mat('Gold', (176, 142, 92), (104, 78, 56), spec=((250, 232, 190), .92), cast=.2); C.mat('Black', (50, 46, 56), (30, 27, 36), thr=.12, spec=((78, 74, 92), .985)); C.mat('GoldDark', (118, 101, 84), (62, 50, 50), spec=((226, 200, 158), .95), cast=.2); C.mat('Cloth', (240, 239, 246), (204, 199, 224), thr=.15); C.mat('Rim', (104, 100, 112), (84, 80, 94), cast=0); C.mat('Scroll', (186, 184, 172), (134, 130, 124), spec=((236, 234, 222), .97), cast=0); C.mat('Horn', (26, 24, 30), (18, 16, 22), thr=.10); C.mat('Talon', (92, 78, 72), (52, 43, 48), spec=((198, 172, 140), .95), cast=.2); C.mat('HornLight', (92, 90, 102), (52, 49, 58), thr=.10); C.mat('Amber', (188, 146, 46), (128, 90, 24), spec=((255, 232, 170), .90), cast=0); C.mat('Blue', (46, 60, 214), (30, 34, 140), spec=((150, 180, 255), .92), cast=0)
bb, bt = cached('bust'); db, dt_ = cached('drape'); jb, jt = cached('jacket'); kb, kt = cached('skirt'); pb, pt = cached('panel'); nb, nt_ = cached('brim'); ub, ut = cached('brim', False)
C.mat('Bust', shade=(236, 190, 190), tex=bt, cast=1.2); C.mat('BustT', shade=(196, 192, 206), thr=-.1, soft=.3, tex=bt, cast=0); C.mat('Jacket', shade=(222, 217, 238), thr=-.02, soft=.10, tex=jt, cast=.8); C.mat('SleeveL', shade=tw, thr=.12, tex=cached('sleeve')[1], wrap=True); C.mat('SleeveR', shade=tw, thr=.12, tex=cached('sleeve', False)[1], wrap=True); C.mat('Skirt', shade=tw, thr=.06, tex=kt, cast=.6); C.mat('Drape', shade=tw, thr=-.3, tex=dt_, cast=0); C.mat('Panel', shade=tw, tex=pt, cast=.6); C.mat('Lining', shade=(150, 150, 190), thr=-.2, tex=cached('lining')[1], cast=0)
C.mat('Brim', shade=tw, tex=nt_, cast=.3); C.mat('Under', shade=(232, 228, 242), thr=-.5, tex=ut, cast=0, fill=False); C.mat('Crown', shade=tw, thr=-.6, tex=cached('crown')[1], cast=0); C.mat('KnotT', shade=tw, tex=cached('knotcloth')[1], cast=.2); C.mat('BowPlate', shade=(190, 184, 206), tex=cached('bowplate')[1], cast=.4); C.mat('Cap', shade=tw, thr=.02, soft=.10, tex=cached('capcloth')[1], cast=.25); C.mat('Yoke', shade=tw, thr=.02, soft=.10, tex=cached('yokecloth')[1], cast=.8); C.mat('HatBand', shade=(176, 173, 184), tex=cached('hatband')[1], cast=.6, wrap=True); C.mat('Eye', (212, 210, 210), (178, 172, 182), cast=.3); C.mat('Bead', (224, 224, 226), (166, 166, 172), thr=.25, soft=.6, cast=.1); C.mat('PetalBack', (48, 45, 62), (36, 33, 50), cast=.2)
C.mat('BroochIn', (40, 32, 41), (36, 28, 38), cast=0); C.mat('BeadW', (241, 238, 231), (216, 210, 216), thr=-.2, cast=.1); C.mat('CapSilver', shade=(214, 210, 224), thr=-.2, soft=.2, tex=cached('capsilver')[1], cast=.1); C.mat('AmberT', shade=(214, 196, 178), thr=-.2, soft=.2, tex=cached('amber')[1], cast=.1); C.mat('Hair', shade=(206, 202, 210), thr=.0, soft=.05, tex=cached('hair')[1], cast=.2, wrap=True); C.mat('HairBack', shade=(200, 196, 204), thr=.0, soft=.05, tex=cached('hair', False, True, True)[1], cast=.2, wrap=True); C.mat('HairF', shade=(176, 168, 186), thr=.0, soft=.05, tex=cached('hair', False, False)[1], cast=0, wrap=True); C.mat('InnerR', (93, 82, 115), (93, 82, 115), cast=0); C.mat('InnerL', (112, 105, 128), (112, 105, 128), cast=0); C.mat('HairInk', (38, 31, 37), (36, 29, 35), cast=0); C.mat('HairUnder', (48, 42, 47), (46, 40, 46), cast=0); C.mat('Fringe', shade=(232, 228, 236), thr=.0, soft=.05, tex=cached('fringe')[1], cast=0); C.mat('HairBlue', shade=(196, 190, 224), thr=-.3, soft=.1, tex=cached('hair', True)[1], cast=0, wrap=True)
C.mat('Satin', shade=(150, 146, 170), tex=cached('satin')[1], wrap=True, cast=.2); C.mat('StockingR', shade=(247, 226, 222), thr=-.04, soft=.22, tex=cached('stocking', True)[1], cast=1.); lb, lt = cached('hiplace'); C.mat('HipLace', shade=(226, 222, 238), tex=lt, cast=.4); C.mat('Stocking', shade=(247, 226, 222), thr=-.04, soft=.22, tex=cached('stocking')[1], cast=1.); C.mat('HeelW', (226, 222, 236), (186, 180, 212), thr=.1, cast=.3); C.mat('Window', (212, 210, 219), (184, 180, 200), cast=.3); C.mat('UnderP', shade=(120, 116, 146), tex=cached('under')[1], wrap=True); C.mat('Glove', shade=(150, 144, 172), tex=cached('gauntlet')[1], wrap=True); C.mat('Collar', shade=(238, 236, 243), tex=cached('collar')[1], wrap=True, cast=0); C.mat('Claw', shade=(200, 190, 230), tex=cached('claw')[1], cast=0, spec=((150, 200, 255), .992)); C.mat('Tail', shade=(150, 146, 180), tex=cached('tailskin')[1], wrap=True, cast=.2); C.mat('Slate', (66, 72, 90), (38, 40, 53), thr=.10, soft=.10, spec=((92, 100, 124), .97), cast=.2); C.mat('PetalBlue', shade=(206, 200, 222), thr=-.1, soft=.5, tex=cached('petal', True)[1], cast=.15); C.mat('PetalVein', shade=(206, 200, 222), thr=-.1, soft=.5, tex=cached('petal', 2)[1], cast=.15); C.mat('PetalPlain', shade=(206, 200, 222), thr=-.1, soft=.5, tex=cached('petal', 3)[1], cast=.15); C.mat('PetalLow', shade=(206, 200, 222), thr=-.1, soft=.5, tex=cached('petal', 4)[1], cast=.15); C.mat('PetalTip', shade=(206, 200, 222), thr=-.1, soft=.5, tex=cached('petal', True, True)[1], cast=.15); C.mat('ClaspT', shade=(196, 196, 210), thr=-.10, soft=.10, tex=cached('claspskin')[1], cast=.2); C.mat('HornT', shade=(196, 190, 206), thr=-.05, tex=cached('hornskin')[1], cast=.15); C.mat('PetalNavy', shade=(168, 160, 196), tex=cached('navy')[1], cast=.15); C.mat('PetalBlack', shade=(206, 200, 222), thr=-.1, soft=.5, tex=cached('petal', False)[1], cast=.15); C.mat('Scarf', shade=(190, 184, 214), tex=cached('scarf')[1], cast=.5); C.mat('Brass', (192, 168, 126), (112, 90, 68), spec=((255, 242, 206), .93), cast=.2); C.mat('Ink3', (52, 52, 64), (34, 33, 42), thr=.12, spec=((84, 88, 106), .975)); C.mat('Moon', (216, 220, 230), (150, 152, 168), spec=((255, 255, 255), .95), cast=0); C.mat('Strap', (156, 150, 144), (112, 106, 106), cast=.2); C.mat('Bone', (172, 155, 124), (98, 80, 62), thr=.12, spec=((255, 250, 226), .90), cast=.2); C.mat('Lilac', (222, 218, 230), (196, 190, 214), thr=-.1, cast=0); C.mat('SkinGlow', (253, 226, 219), (244, 200, 192), cast=0); C.mat('ScarfT', shade=(190, 184, 214), tex=cached('ribbon')[1], cast=.5); C.mat('PlateF', shade=(214, 209, 232), tex=cached('plate')[1], cast=.4); C.mat('PlateB', shade=(214, 209, 232), tex=cached('plate', False)[1], cast=.4); C.mat('Cameo', shade=(120, 118, 146), tex=cached('cameo')[1], cast=0)

# ================================================================ head
from paint import PLA, plait_h, BRO, claspskin
exec(open(HERE + '/head.py').read())
# The head was modelled a little large for the sheet: gather it in towards the face (.88 wide and high), keep its depth, and let the long hair run on unchanged below the shoulders.
def headfit(P):
    P = np.asarray(P, float); x, y, z = P.T; w = np.interp(z, [-3.6, -1.9], [0, 1]); w = w * w * (3 - 2 * w); ax = np.abs(x)
    X = np.sign(x) * np.interp(ax, [0, 1.2, 2.9, 4], [0, 1.056, 2.80, 3.9]); Y = np.interp(y, [-3, -1.62, .3, 2.5, 4], [-2.85, -1.62, .06, 2.5, 4]); Z = np.interp(z, [-6, -.34, .8, 2.1, 4], [-5.32, -.34, .66, 2.0, 3.9])
    return P + (np.c_[X, Y, Z] - P) * w[:, None]
def deeper(P):      # the back of the head is rounder than the ball it was built on: pushed out behind the ears, nothing at the face or down the back
    P = np.asarray(P, float); x, y, z = P.T; s = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); return P + np.c_[0 * x, (.36 * s(.35, 1.7, y) * s(1.7, .7, z) + .26 * s(.5, 2.0, y) * s(1.05, .45, z)) * s(-7.5, -3.2, z), 0 * x]
for q_ in C.parts:
    if q_['name'].startswith(('Brim', 'Crown', 'Hat', 'NeckCloth', 'NeckSkin', 'NeckShade')): continue
    if q_['name'].startswith(('Horn', 'Clasp', 'Side2', 'SideShell', 'Fringe')): continue      # measured on the finished head
    q_['P'] = deeper(headfit(q_['P'])); q_['morph'] = {k: headfit(m) for k, m in q_['morph'].items()}
# The hair grows out from under the hat: whatever stands above the temples is drawn up to its lower side.
def upto(P, name, z1=1.05):
    P = np.array(P, float); zt = P[:, 2].max()
    if zt < 1.5: return P
    d = np.degrees(np.arctan2(P[:, 0], -P[:, 1])); a, b = HT.ring(HT.BAND, d), HT.rim(d); r, ra, rb = np.hypot(P[:, 0], P[:, 1]), np.hypot(*a[:, :2].T), np.hypot(*b[:, :2].T); B = HT.BAND; pl = B[2] + B[3] * (P[:, 0] - B[0]) + B[4] * (P[:, 1] - B[1]); T = np.where(r < ra, pl, HT.brim(d, np.clip((r - ra) / (rb - ra), 0, 1))[:, 2]) + .02
    k = np.clip((P[:, 2] - z1) / (zt - z1), 0, 1); return P + np.c_[0 * k, 0 * k, k * k * (3 - 2 * k) * (T - zt)]
for q_ in C.parts:
    if q_['name'].startswith(('Fringe', 'Side', 'Back')) and ('Ink' not in q_['name'] or q_['name'].startswith('Side2Ink')): q_['P'] = upto(q_['P'], q_['name'])
# The face pressed to the outlines of six pictures: how far each place moves back (y) and out (x), by distance from the middle line and height. Solved from the measured cameras, not by eye.
FX = [0, .25, .5, .8, 1.15, 1.6]; FZ = [-1.6, -1.38, -1.2, -1.02, -.85, -.68, -.5, -.34, -.15, .05, .25, .5, .9, 1.4]
FY_ = [[-0.055, -0.019, 0.012, 0.047, 0.025, -0.028, -0.134, -0.075, 0.015, 0.039, 0.021, -0.006, -0.013],
       [-0.057, -0.067, -0.015, 0.053, 0.022, -0.001, -0.022, -0.023, 0.001, 0.023, 0.078, 0.066, 0.026],
       [-0.047, -0.079, -0.087, -0.007, 0.029, 0.048, 0.067, 0.051, -0.013, 0.004, 0.099, 0.132, 0.071],
       [-0.016, -0.019, -0.017, -0.013, 0.008, 0.036, 0.111, 0.127, 0.092, 0.081, 0.142, 0.161, 0.078],
       [0.0, 0.001, -0.0, -0.002, 0.007, 0.025, 0.045, 0.057, 0.062, 0.063, 0.078, 0.084, 0.04],
       [0.003, 0.004, 0.003, 0.002, -0.0, -0.005, -0.011, -0.01, -0.002, 0.001, -0.008, -0.016, -0.008]]
FX_ = [[-0.0, 0.003, -0.001, -0.0, 0.0, -0.001, 0.001, 0.0, 0.0, 0.0, 0.001, 0.001, 0.0],
       [-0.011, -0.077, -0.059, -0.002, -0.011, -0.015, 0.004, -0.015, -0.01, 0.008, 0.023, 0.018, -0.003],
       [-0.031, -0.076, -0.043, -0.021, -0.029, -0.032, -0.045, -0.042, -0.024, -0.016, -0.018, -0.018, -0.013],
       [-0.013, -0.029, -0.045, -0.068, -0.123, -0.074, -0.031, -0.04, -0.056, -0.069, -0.079, -0.051, -0.014],
       [-0.002, -0.014, -0.03, -0.051, -0.085, -0.046, 0.036, 0.048, 0.018, -0.036, -0.041, -0.028, -0.007],
       [0.001, -0.007, -0.016, -0.023, -0.006, 0.01, 0.026, 0.033, 0.024, 0.007, 0.002, 0.002, 0.001]]
from scipy.interpolate import RectBivariateSpline
FF = [RectBivariateSpline(FX, FZ, np.c_[q, np.zeros(6)], kx=2, ky=2) for q in (FY_, FX_)]
# the middle line of the lower face (height, depth): three side views worked back to it agree to .03
MID = np.array([(-1.40, -1.04), (-1.32, -1.12), (-1.20, -1.16), (-1.08, -1.21), (-.98, -1.30), (-.915, -1.325), (-.875, -1.31), (-.845, -1.29), (-.825, -1.35), (-.79, -1.415), (-.70, -1.435), (-.64, -1.46), (-.55, -1.56), (-.49, -1.63), (-.36, -1.715)])
m_ = headfit(FACE_P[:, nu // 2]); m_ = m_[np.argsort(m_[:, 2])]; MD = np.interp(m_[:, 2], MID[:, 0], MID[:, 1]) - m_[:, 1] - FF[0].ev(0 * m_[:, 2], np.clip(m_[:, 2], -1.6, 1.4)); MD *= np.interp(m_[:, 2], [-1.42, -1.36, -.45, -.36], [0, 1, 1, 0])
def facefit(P):
    P = np.asarray(P, float); ax = np.abs(P[:, 0]); a, b = np.clip(ax, 0, 1.6), np.clip(P[:, 2], -1.6, 1.4); t = np.clip((-.05 - P[:, 1]) / .70, 0, 1); w = t * t * (3 - 2 * t); return P + np.c_[np.sign(P[:, 0]) * np.minimum(ax / .15, 1) * FF[1].ev(a, b) * w, FF[0].ev(a, b) * w + np.interp(P[:, 2], m_[:, 2], MD) * np.exp(-(ax / np.interp(P[:, 2], [-1.25, -1.0, -.78, -.68], [.24, .40, .40, .20])) ** np.interp(P[:, 2], [-1.25, -1.0, -.78, -.68], [2, 4, 4, 2])) * w, -.075 * np.exp(-((ax - .75) / .58) ** 4 - ((P[:, 2] - .25) / .50) ** 4) * w - .060 * np.exp(-((ax - .27) / .15) ** 2) * np.interp(P[:, 2], [-1.35, -1.05], [1, 0]) * np.clip((P[:, 2] + 1.385) / .12, 0, 1) * w]      # lip_, then the eyes a little lower, and the chin rounded
for q_ in C.parts:
    if q_['name'].startswith(('Face', 'Lid', 'Lash', 'Mouth', 'Jaw')): q_['P'] = facefit(q_['P']); q_['morph'] = {k: facefit(m) for k, m in q_['morph'].items()}
# From the front the face ends where the light ends: behind that edge the jaw does not get any wider, so its shaded side stays hidden.
FE = []
for row in FACE_P[(zz < -.30) & (zz > -1.43)]:
    h = headfit(row[nu // 2:]); z = row[0, 2]; ye = h[-1, 1]; a_, b_ = .90 * max(1e-4, min(1, (-.86 - z) / .52)) ** .8, .74 * (ye - h[:, 1].min()); y_ = ye - a_ * b_ / (a_ ** 4 + b_ ** 4 + 1e-9) ** .25; h = facefit(h); od = np.argsort(h[:, 1]); FE.append((h[:, 2].mean(), np.interp(y_, h[od, 1], h[od, 0]), y_))
FE = np.array(sorted(FE))
for _ in range(16): FE[1:-1] = (FE[:-2] + 2 * FE[1:-1] + FE[2:]) / 4
def tuck(P, d=0):
    P = np.array(P, float); ax = np.abs(P[:, 0]); e = np.interp(P[:, 2], FE[:, 0], FE[:, 1]); o = np.maximum(0, ax - e) * np.interp(P[:, 2], [-1.5, -1.45, -.90, -.35], [1, 1, 1, 0]); P[:, 0] -= np.sign(P[:, 0]) * (o * .94 - np.where(o > 0, d, 0)); return P
for q_ in C.parts:
    if q_['name'].startswith(('Face', 'Jaw')): d_ = .003 + .0015 * int(q_['name'][11]) if q_['name'].startswith('JawShade') else .004 if q_['name'].startswith('JawLine') else 0; q_['P'] = tuck(q_['P'], d_); q_['morph'] = {k: tuck(m, d_) for k, m in q_['morph'].items()}
# the ink of the jaw: a strip that stands across the view from the front and is edge-on from the side
e_ = FE[FE[:, 0] < -.62]; e_ = np.vstack([e_[::-1] * V(1, 1, 1), [(e_[0, 0] - .012, 0, e_[0, 2])], e_ * V(1, -1, 1)]); e_ = np.array(even(spline(np.c_[e_[:, 1], e_[:, 2] - .011, e_[:, 0]], 160), 80)); t_ = np.gradient(e_, axis=0); n_ = np.c_[-t_[:, 2], 0 * t_[:, 0], t_[:, 0]]; n_ /= np.linalg.norm(n_, axis=1)[:, None]; n_ *= np.sign(n_ @ V(0, 0, -1) + 1e-9)[:, None]; w_ = .013 * np.interp(np.linspace(0, 1, 80), [0, .12, .35, .5, .65, .88, 1], [.02, .55, 1., 1., 1., .55, .02])[:, None]
for d_ in (0,): f_ = grid(2, 80); C.add(f'JawInk{d_}', np.stack([e_ - (n_ - V(0, 1, 0)) * w_, e_ + (n_ - V(0, 1, 0)) * w_], 1).reshape(-1, 3), [q[::-1] for q in f_] if d_ else f_, 'JawInk2', HEAD, np.full((160, 2), 40.), None, 0, fix=False, nor=np.repeat(np.c_[np.clip(e_[:, 0] / .14, -1, 1), np.abs(np.clip(e_[:, 0] / .14, -1, 1)) - 1.001, 0 * e_[:, 0]], 2, 0))      # its normals look sideways, so that the shader can drop the side that has turned to the eye

# >>> turn
# The face against a full turn of the head: its outline in 95 pictures, one every two degrees, solved for how far each place moves out from the middle of the head, by angle round it and height. It then lies on every outline to half a pixel.
TP = np.radians([0, 5, 11, 18, 26, 35, 45, 56, 68, 80, 92, 105, 125]); TZ_ = [-1.5, -1.42, -1.34, -1.25, -1.15, -1.06, -1, -0.95, -0.9, -0.85, -0.8, -0.73, -0.65, -0.55, -0.45, -0.38, -0.3, -0.2, -0.08, 0.08, 0.25, 0.45, 0.7, 1.1]
TD = [[0.11, 0.106, 0.091, 0.079, 0.07, 0.05, 0.069, 0.055, 0.086, 0.104, 0.068, 0.061, 0.053, 0.055, 0.057, 0.059, 0.04, 0.02, 0.017, 0.028, 0.028, 0.052, 0.114, 0.096],
      [0.096, 0.078, 0.069, 0.065, 0.06, 0.046, 0.069, 0.058, 0.045, 0.075, 0.035, 0.041, 0.055, 0.098, 0.162, 0.139, 0.086, 0.074, 0.07, 0.011, -0.012, 0.083, 0.12, 0.085],
      [0.065, 0.063, 0.068, 0.027, 0.013, -0.028, 0.001, 0.001, 0.036, 0.003, -0.04, 0.008, 0.023, 0.07, 0.125, 0.143, 0.084, 0.057, 0.019, 0.02, 0.024, 0.059, 0.065, 0.071],
      [-0.035, -0.014, 0.063, 0.043, -0.005, -0.051, -0.044, -0.027, 0.007, -0.009, -0.031, -0.028, -0.011, 0.02, 0.046, 0.051, 0.008, -0.059, -0.089, -0.045, -0.026, 0.044, 0.048, 0.057],
      [-0.109, -0.059, 0.005, 0.049, 0.032, 0.006, -0.01, -0.022, -0.014, -0.009, -0.015, -0.026, -0.03, -0.02, -0.006, -0.008, -0.034, -0.077, -0.077, -0.054, -0.046, 0.003, 0.028, 0.043],
      [-0.148, -0.095, -0.045, 0.014, 0.049, 0.062, 0.075, 0.086, 0.091, 0.084, 0.066, 0.024, -0.011, -0.019, -0.009, -0.004, -0.022, -0.041, 0.004, -0.02, -0.026, -0.006, 0.016, 0.03],
      [-0.163, -0.112, -0.06, -0.008, 0.026, 0.073, 0.118, 0.148, 0.166, 0.166, 0.149, 0.121, 0.093, 0.064, 0.052, 0.051, 0.038, 0.008, -0.007, 0.009, 0.011, 0.007, 0.012, 0.019],
      [-0.161, -0.114, -0.068, -0.023, 0.018, 0.053, 0.092, 0.13, 0.155, 0.169, 0.161, 0.144, 0.109, 0.065, 0.056, 0.061, 0.066, 0.061, 0.06, 0.076, 0.052, 0.028, 0.016, 0.012],
      [-0.148, -0.109, -0.071, -0.035, -0.002, 0.023, 0.045, 0.07, 0.09, 0.104, 0.103, 0.094, 0.072, 0.007, -0.033, -0.012, 0.023, 0.044, 0.075, 0.102, 0.081, 0.05, 0.025, 0.01],
      [-0.128, -0.1, -0.073, -0.047, -0.024, -0.005, 0.011, 0.027, 0.043, 0.053, 0.054, 0.053, 0.053, 0.055, 0.042, 0.016, 0.018, 0.041, 0.074, 0.1, 0.092, 0.066, 0.036, 0.012],
      [-0.106, -0.09, -0.074, -0.058, -0.045, -0.032, -0.021, -0.01, 0, 0.009, 0.017, 0.025, 0.036, 0.046, 0.049, 0.04, 0.036, 0.048, 0.071, 0.091, 0.092, 0.075, 0.047, 0.019],
      [-0.083, -0.079, -0.074, -0.07, -0.065, -0.059, -0.052, -0.045, -0.036, -0.026, -0.014, 0, 0.017, 0.034, 0.046, 0.051, 0.055, 0.061, 0.072, 0.083, 0.087, 0.078, 0.057, 0.028],
      [-0.061, -0.068, -0.075, -0.081, -0.085, -0.086, -0.083, -0.078, -0.07, -0.058, -0.043, -0.024, -0.002, 0.021, 0.042, 0.058, 0.069, 0.074, 0.075, 0.077, 0.08, 0.078, 0.066, 0.039]]
def turned(P):
    P = np.array(P, float); v = P[:, :2] - [0, -0.1]; r = np.linalg.norm(v, axis=1); P[:, 2] += np.interp(P[:, 2], [-1.45, -1.387, -1.2, -0.86, -0.6, -0.36, -0.15, 2], [-0.1, -0.097, -0.082, -0.045, -0.03, -0.02, 0, 0]); a = np.clip(np.interp(np.arctan2(np.abs(P[:, 0]), -v[:, 1]), TP, np.arange(len(TP))), 0, len(TP) - 1.001); b = np.clip(np.interp(P[:, 2], TZ_, np.arange(len(TZ_))), 0, len(TZ_) - 1.001)
    i, j = a.astype(int), b.astype(int); a, b, D = a - i, b - j, np.array(TD); d = (D[i, j] * (1 - a) + D[i + 1, j] * a) * (1 - b) + (D[i, j + 1] * (1 - a) + D[i + 1, j + 1] * a) * b; P[:, :2] += v / (r[:, None] + 1e-6) * (d * np.minimum(1, r / .5))[:, None]; return P
for q_ in C.parts:
    if q_['name'].startswith(('Face', 'Lid', 'Lash', 'Mouth', 'Jaw')): q_['P'] = turned(q_['P']); q_['morph'] = {k: turned(m) for k, m in q_['morph'].items()}
# <<< turn
# the ink of the nose: a fin on its ridge, edge-on from the front, that shows as the line past the nose as soon as the head turns
_f = [q for q in C.parts if q['name'] == 'Face'][0]['P']; _z = np.linspace(-.12, -.66, 28); from scipy.interpolate import griddata as _g; _k = _f[:, 1] < -1.2; _y = _g(_f[_k][:, [0, 2]], _f[_k][:, 1], np.c_[0 * _z, _z]); _h = np.interp(-_z, [.16, .24, .32, .40, .46, .50, .54], [.005, .010, .013, .015, .014, .012, .005])
from scipy.ndimage import gaussian_filter1d as _gf; _s = _gf(_y, 1.6, mode='nearest'); _s = _s - np.max(_s - _y) - .001      # drawn as a soft bend a hair's breadth in front of the ridge
C.add('NoseInk', np.vstack([np.c_[0 * _z, _s, _z], np.c_[0 * _z, _s - _h * 1.15, _z]]), grid(28, 2), 'HairInk', HEAD, None, None, 0)
for q_ in C.parts:
    if q_['name'] == 'Drop': p_ = np.asarray(q_['P'], float); c_ = p_.reshape(-1, 16, 3).mean(1).repeat(16, 0) if len(p_) % 16 == 0 else p_[:272].reshape(-1, 16, 3).mean(1).repeat(16, 0); c_ = np.vstack([c_, p_[len(c_):]]); q_['mat'] = 'AmberT'; h_ = (p_[:, 2] - p_[:, 2].min()) / np.ptp(p_[:, 2]); q_['uv'] = np.c_[.5 - np.arctan2(p_[:, 0] - c_[:, 0], p_[:, 1] - c_[:, 1]) / np.pi / 2, h_]; print('drop', len(p_), h_[:3], h_[-3:])
for q_ in C.parts:      # the cameo and its drop sit at the height of the sheet
    if q_['name'].startswith(('Brooch', 'Drop', 'Amber')): p_ = q_['P'] + np.array([0, .05, .06]); p_[:, 1] = np.where(p_[:, 1] > 1.9, p_[:, 1], p_[:, 1]) if not q_['name'].startswith('Brooch') else p_[:, 1].max() - (p_[:, 1].max() - p_[:, 1]) * (.72 - .12 * np.interp(p_[:, 2], [-1.05, -.95, -.82, -.70], [0, 1, 1, 0])); q_['P'] = p_ - np.c_[0 * p_[:, 0], .16 * np.clip(p_[:, 2] + .36, -.7, 1), 0 * p_[:, 0]]
exec(open(HERE + '/body.py').read())
# Sleeves and jacket stay under the cloth of the shoulders.
from scipy.interpolate import LinearNDInterpolator as _LN
_f = YK[Q_ > .02]; _fy = _LN(_f[:, [0, 2]], _f[:, 1])
for q_ in C.parts:      # the black cloth stays well inside the open collar of the jacket
    if q_['name'] in ('BustT', 'BustN', 'Bust'):
        P_ = np.array(q_['P'], float); x_ = np.abs(P_[:, 0]); zr_ = A.YZ(np.maximum(x_, 1.05)); P_[:, 2] = np.where((x_ > .98) & (P_[:, 2] > zr_ - .14), zr_ - .14, P_[:, 2]); P_[:, 2] = np.where(x_ > .48, np.minimum(P_[:, 2], -2.17 + .5 * np.clip(x_ - .85, 0, .2)), P_[:, 2])      # low enough for the pearls to go round the neck in sight
        y_ = _fy(np.maximum(x_, 1.30), P_[:, 2]); k_ = np.clip((x_ - .90) / .15, 0, 1); P_[:, 1] = np.where(np.isfinite(y_) & (P_[:, 1] < .6) & (P_[:, 2] > -3.6), np.maximum(P_[:, 1], P_[:, 1] * (1 - k_) + k_ * np.maximum(P_[:, 1], np.nan_to_num(y_) + .10)), P_[:, 1]); q_['P'] = P_
for q_ in C.parts:      # the head of the sleeve ends under the shoulder cloth, it never shows at the neck
    if q_['name'] in ('SleeveL', 'SleeveR'): P_ = np.array(q_['P'], float); lo_ = 1.85 * np.clip((P_[:, 2] + 4.1) / .3, 0, 1); P_[:, 0] = np.sign(P_[:, 0]) * np.maximum(np.abs(P_[:, 0]), lo_); q_['P'] = P_
_yk = _LN(YK.reshape(-1, 3)[:, :2], YK.reshape(-1, 3)[:, 2])
for q_ in C.parts:
    if q_['name'] in ('SleeveL', 'SleeveR', 'JacketL', 'JacketR', 'JacketBack'): P_ = np.array(q_['P'], float); t_ = _yk(np.abs(P_[:, 0]), P_[:, 1]); P_[:, 2] = np.where(np.isfinite(t_) & (P_[:, 2] > -4.2), np.minimum(P_[:, 2], np.nan_to_num(t_) - .07), P_[:, 2]); q_['P'] = P_; q_['lw'] = np.where(np.isfinite(t_) & (P_[:, 2] > np.nan_to_num(t_) - .40), 0, q_['lw'])      # and draws no ink through it
for q_ in C.parts:      # the locks beside the face sweep back under the long hair
    if q_['name'].startswith('Side2'): P_ = np.array(q_['P'], float); P_[:, 1] += .9 * np.clip((-1.55 - P_[:, 2]) / .7, 0, 1.6) ** 1.5; P_[:, 1] = np.minimum(P_[:, 1], 1.75); q_['P'] = P_      # its end stays hidden inside the long hair
def finer(q):      # every triangle split in four, so that a bend in it is no staircase
    T = q['T']; e = np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); u, k = np.unique(e, axis=0, return_inverse=True); n = len(q['P']); m = n + k.ravel().reshape(3, -1); f = lambda a: np.concatenate([np.asarray(a), (np.asarray(a)[u[:, 0]] + np.asarray(a)[u[:, 1]]) / 2])
    q['W'] = {b: f(np.broadcast_to(np.asarray(w, float), (n,))) for b, w in q['W'].items()}; q['morph'] = {a: f(v) for a, v in q['morph'].items()}
    for a in ('P', 'uv', 'lw'): q[a] = f(q[a])
    q['N'] = nrm(f(q['N'])); q['T'] = np.vstack([np.c_[T[:, 0], m[0], m[2]], np.c_[m[0], T[:, 1], m[1]], np.c_[m[2], m[1], T[:, 2]], np.c_[m[0], m[1], m[2]]])
for q_ in C.parts:      # the inner hair passes behind the last pearls
    if q_['name'].startswith(('SideIn', 'NapeIn')): P_ = np.array(q_['P'], float); k_ = sm(-1.45, -1.80, P_[:, 2]) * sm(1.45, 1.10, np.abs(P_[:, 0])); P_[:, 1] += k_ * np.maximum(0, 1.28 - P_[:, 1]); P_[:, 0] -= np.sign(P_[:, 0]) * .12 * sm(-1.2, -1.8, P_[:, 2]) * (np.abs(P_[:, 0]) > .8); q_['P'] = P_
EDGE = np.array([(y, x, float(_yk(x, y))) for y, x in ((.10, 1.48), (.35, 1.42), (.55, 1.38), (.75, 1.41), (.95, 1.49), (1.12, 1.59))]); EDGE = np.vstack([EDGE, [(1.40, 1.80, -2.62), (1.7, 2.1, -2.9)]]); print('edge', EDGE.round(2).tolist())      # read off the turn on both sides
def _soft(a, sd): k = np.exp(-.5 * (np.arange(-9, 10) / sd) ** 2); k /= k.sum(); b = np.concatenate([2 * a[:1] - a[9:0:-1], a, 2 * a[-1:] - a[-2:-11:-1]]); return sum(w * b[i:i + len(a)] for i, w in enumerate(k))      # evened along the rows
BEND = {}
def touch(u): return np.array([np.interp(u, np.arange(len(EDGE)), EDGE[:, k]) for k in (1, 0, 2)])      # a place on that line, counted in its points
def land(p, c, k_, reach, own, amount=1., back_=True, lift=(.35, .20)):
    """One hair line p (top to tip) led in a smooth bend onto the place c of the cloth, which it reaches at its row k_, then straight down inside. own: its values that go along (uv)."""
    n = len(p); t = np.linspace(0, 1, 12 * n); d_ = np.linspace(0, 1, n); f = np.stack([np.interp(t, d_, p[:, k]) for k in range(3)], 1); g = np.stack([np.interp(t, d_, own[:, k]) for k in range(own.shape[1])], 1); i = int(np.linalg.norm(f - c, axis=1).argmin()); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]
    e = amount * (c - f[i]); w = np.clip(1 - (L[i] - L) / reach, 0, 1); w = w * w * (3 - 2 * w); q = f + e * w[:, None]; b = np.arange(len(f)) > i; dn = L - L[i]
    h = q[:, 2] - _yk(q[:, 0], q[:, 1]); up = np.where(np.isfinite(h) & ~b & (L[i] - L < 1.6), np.maximum(0, np.minimum(lift[0] * (L[i] - L), lift[1]) - np.nan_to_num(h)), 0) * amount; up = np.convolve(np.pad(up, 20, mode='edge'), np.hanning(41) / np.hanning(41).sum(), 'valid'); q[~b, 2] += (up * np.clip((L[i] - L) / .15, 0, 1))[~b]      # clear of the cloth until then
    hold = (sm(1.5, .35, dn)[b, None] if back_ else 1) * amount; q[b] = (q[i] + (f[b] - f[i]) * V(.25, .25, 1) - V(0, 0, 1) * np.minimum(.8 * dn[b], .45)[:, None]) * hold + f[b] * (1 - hold)
    r = np.r_[np.linspace(0, i, k_ + 1), np.linspace(i, len(f) - 1, n - k_)[1:]] if amount > 0 else np.linspace(0, len(f) - 1, n); z = np.arange(len(f)); return np.stack([np.interp(r, z, q[:, k]) for k in range(3)], 1), np.stack([np.interp(r, z, g[:, k]) for k in range(g.shape[1])], 1)
for q_ in C.parts:      # every line of a lock that ends over the shoulder comes down to its own place on that line
    if q_['name'].startswith('SideShell'):
        s_ = 1 if q_['name'].endswith('l1') else -1; m_ = V(s_, 1, 1); P_ = np.array(q_['P'], float) * m_; uv_ = np.array(q_['uv'], float); G_, I_ = P_[:1300].reshape(50, 26, 3).copy(), P_[1300:].reshape(50, 26, 3); D_ = I_ - G_; U_ = uv_[:1300].reshape(50, 26, 2).copy(); U_[..., 0] = _soft(U_[..., 0], 2.5); G_[14:] = _soft(G_, 1.5)[14:]
        for i_ in range(26): G_[:, i_], U_[:, i_] = land(G_[:, i_], touch(np.interp(i_, [0, 5, 13], [3.7 if s_ < 0 else 4.2, 5.4, 7])), 30, 1.9, U_[:, i_], float(sm(19, 12, i_)))
        q_['P'] = np.vstack([G_.reshape(-1, 3), (G_ + D_).reshape(-1, 3)]) * m_; uv_[:1300] = U_.reshape(-1, 2); q_['uv'] = uv_; finer(q_)
    elif q_['name'].startswith('Side2') and 'Ink' not in q_['name']:
        s_ = -1 if q_['name'].endswith('-1') else 1; m_ = V(s_, 1, 1); P_ = np.array(q_['P'], float) * m_; n_ = len(P_) // 60; G_ = P_.reshape(-1, n_, 3).copy(); lo, hi = (3.5, 4.8) if s_ < 0 else (3.6, 4.9); a_, b_ = spline([V(*e) for e in RF[s_]], 400), spline([V(*e) for e in RB[s_]], 400); r_ = len(G_) // 2; mid = G_[r_].mean(0); fa, fb = a_[np.abs(a_[:, 2] - mid[2]).argmin()], b_[np.abs(b_[:, 2] - mid[2]).argmin()]
        for i_ in range(n_): t_ = float(np.clip(((G_[r_, i_] - fa) @ (fb - fa)) / ((fb - fa) @ (fb - fa)), 0, 1)); G_[:, i_] = land(G_[:, i_], touch(lo + (hi - lo) * t_) + V(0, 0, .09 * t_), int(len(G_) * .86), .9, np.zeros((len(G_), 1)), 1., False, (.5, .02 + .13 * t_))[0]
        q_['P'] = G_.reshape(-1, 3) * m_; BEND[s_] = P_ * m_, q_['P'] - P_ * m_
for q_ in C.parts:      # its inked edges go with it
    if q_['name'].startswith('Side2Ink'):
        P_ = np.array(q_['P'], float); A_, D_ = BEND[-1 if q_['name'].endswith('-1') else 1]; d_ = np.linalg.norm(P_[:, None] - A_[None], axis=2); k_ = np.argsort(d_, 1)[:, :6]; w_ = 1 / (np.take_along_axis(d_, k_, 1) + .004) ** 2; q_['P'] = P_ + (D_[k_] * (w_ / w_.sum(1, keepdims=True))[..., None]).sum(1)
# inside the open collar: a narrow turned hem, then the black cloth going back over the shoulder
_b = next(q for q in C.parts if q['name'] == 'BustT'); _k = np.linalg.norm(np.array(_b['P'], float)[:, [0, 2]] - [-1.12, -3.3], axis=1).argmin(); DARK = np.array(_b['uv'], float)[_k]      # the tone of the cloth beside the lapel
for S_, s_ in SG.items():
    q_ = np.linspace(0, 1, 30); E_ = yoke(0 * q_, q_); w_ = np.linspace(0, 1, 14); G_ = np.array([[(e[0] + .02, e[1] + .10 + (1.25 - e[1]) * w, e[2] - .09) for w in w_] for e in E_]).reshape(-1, 3); z_ = _yk(G_[:, 0], G_[:, 1]); G_[:, 2] = np.where(np.isfinite(z_), np.minimum(G_[:, 2], np.nan_to_num(z_) - .06), G_[:, 2]); G_ *= V(s_, 1, 1)
    C.add('CollarBlack' + S_, G_, grid(14, 30), 'BustT', shoulderw, np.tile(DARK, (len(G_), 1)), centre=V(s_ * 3, .3, -3))
    H_ = np.array([[e + V(0, .008, 0), e + V(-.075, .08, -.02) * (1 - .35 * float(sm(.55, 1.0, k)))] for k, e in zip(q_, E_)]).reshape(-1, 3) * V(s_, 1, 1); C.add('CollarHem' + S_, H_, grid(2, 30), 'White', shoulderw, centre=V(s_ * 1.2, 2, -3)); H_ = np.array([[e + V(-.045, .16, -.06), e + V(-.30, .28, -.14)] for e in E_]).reshape(-1, 3) * V(s_, 1, 1); C.add('CollarFill' + S_, H_, grid(2, 30), 'Collar', shoulderw, np.tile([.5, .04], (len(H_), 1)), centre=V(s_ * 1.2, 2, -3))      # and black between it and the chest, no hair shows through
for S_, s_ in SG.items():      # a rolled rim carries the edge of the collar on into the lapel, over the seam between the two
    E_ = yoke(np.zeros(30), np.linspace(0, 1, 30)); J_ = np.array(next(q for q in C.parts if q['name'] == 'Lapel' + S_)['P'], float).reshape(-1, 8, 3).mean(1) * V(s_, 1, 1) if len(next(q for q in C.parts if q['name'] == 'Lapel' + S_)['P']) % 8 == 0 else np.zeros((0, 3)); J_ = J_[J_[:, 2] < E_[-1, 2] - .06]; print('rim', S_, E_[[15, 22, 29]].round(2).tolist(), J_[:12:3].round(2).tolist())
    R_ = even(np.vstack([E_[15:] + V(-.012, -.012, 0), J_[:34] + V(.018, -.105, 0) - np.linspace(0, .07, len(J_[:34]))[:, None] * V(0, 1, 0)]), 60); R_ = R_ + (V(-.03, .04, 0) * sm(-2.75, -3.05, R_[:, 2:3]) if S_ == 'R' else 0); w_ = np.interp(np.linspace(0, 1, 60), [0, .2, .5, .85, 1], [.004, .036, .066, .066, .05]); C.tube('LapelRim' + S_, R_ * V(s_, 1, 1), w_, w_, 'RimL', shoulderw, 8, line=None)
    # nothing of the coat reaches past the rim, and black cloth goes on behind it all the way down
    q_ = next(q for q in C.parts if q['name'] == 'Jacket' + S_); p_ = q_['P'] = np.array(q_['P'], float); o_ = np.argsort(R_[:, 2]); lim = np.interp(p_[:, 2], R_[o_, 2], R_[o_, 0]); k_ = (p_[:, 1] < 0) & (p_[:, 2] < R_[:, 2].max()) & (p_[:, 2] > R_[:, 2].min()) & (p_[:, 0] * s_ > 0) & (p_[:, 0] * s_ < lim) & (p_[:, 0] * s_ > lim - .30); p_[k_, 0] = s_ * (lim[k_] + .05 * sm(R_[:, 2].max(), R_[:, 2].max() - .3, p_[k_, 2]))
    if S_ == 'R': F_ = R_[R_[:, 2] < E_[-1, 2] + .15]; G_ = np.array([[e + V(.03, .20, 0), e + V(-.22, .30, 0)] for e in F_]).reshape(-1, 3) * V(s_, 1, 1); C.add('CollarBlackLow' + S_, G_, grid(2, len(F_)), 'BustT', shoulderw, np.tile(DARK, (len(G_), 1)), centre=V(s_ * 1.2, 3, -4))
# the cap of the sleeve: one cloth laid over shoulder and sleeve, so that its lattice runs on unbroken
def _hits(O, D, P, T):
    a, e1, e2 = P[T[:, 0]], P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; far, tri, bc = np.full(len(O), np.inf), np.zeros(len(O), int), np.zeros((len(O), 2))
    for i in range(len(O)):
        h = np.cross(D[i], e2); d = (e1 * h).sum(1); d = np.where(np.abs(d) < 1e-9, 1e-9, d); f = O[i] - a; u = (f * h).sum(1) / d; q = np.cross(f, e1); v = q @ D[i] / d; t = (e2 * q).sum(1) / d; t = np.where((u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0), t, np.inf); k = t.argmin(); far[i], tri[i], bc[i] = t[k], k, (u[k], v[k])
    return far, tri, bc
def _cap(S, s, nu=57, nv=57):
    A_ = [q for q in C.parts if q['name'] in ('Yoke' + S, 'Sleeve' + S)]; off = np.r_[0, np.cumsum([len(q['P']) for q in A_])]; P = np.vstack([q['P'] for q in A_]); T = np.vstack([q['T'] + o for q, o in zip(A_, off)]); sl = A_[[q['name'] for q in A_].index('Sleeve' + S)]['P']
    ax = lambda z: np.array([sl[np.abs(sl[:, 2] - z) < .22].mean(0)[:2] if (np.abs(sl[:, 2] - z) < .22).any() else [np.nan, np.nan]]).ravel(); zs = np.linspace(-5.8, -3.4, 13); c_ = np.array([ax(z) for z in zs]); g_ = np.isfinite(c_[:, 0]); cx, cy = (np.polynomial.Polynomial.fit(zs[g_], c_[g_, k], 1) for k in (0, 1))
    u, v = np.linspace(-1.5, 1.5, nu), np.linspace(.02, 2.75, nv); U, V_ = np.meshgrid(u, v); Z = np.interp(V_, [0, .116, .715, 1.5, 2.75], [-2.42, -2.50, -3.05, -4.00, -5.25]); th = np.radians(70) * U; D = np.stack([-s * np.cos(th), np.sin(th), 0 * th], -1); O = np.stack([cx(Z), cy(Z), Z], -1) - D * 6
    R = np.full(U.shape, np.inf); K_ = np.zeros(U.shape, int); B = np.zeros(U.shape + (2,)); Z = Z.copy()
    for _ in range(40):
        m = ~np.isfinite(R) | (R > 6.4)
        if not m.any(): break
        O[..., 2] = Z; f, k, b = _hits(O[m], D[m], P, T); R[m], K_[m], B[m] = f, k, b; bad = ~np.isfinite(R) | (R > 6.4); Z = np.where(bad, Z - .04, Z)
    bad = ~np.isfinite(R); print('cap', S, 'no hit', int(bad.sum()), 'radius', np.nanmin(R[~bad]), np.nanmax(R[~bad])); R[bad] = 6; R0 = R.copy()
    for _ in range(12): Q = np.pad(R, 1, mode='edge'); R = np.minimum(R0, (Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:]) / 4)
    edge = np.minimum(np.minimum(np.arange(nu), np.arange(nu)[::-1])[None, :], np.minimum(np.arange(nv), np.arange(nv)[::-1])[:, None]); R = R - np.interp(edge, [0, 1, 2, 3], [-.05, .02, .05, .07]) - np.minimum(edge / 3, 1) * .045 * sm(.55, .25, V_); O[..., 2] = Z; X = (O + D * R[..., None]).reshape(-1, 3); W_ = {}
    t3 = T[K_.ravel()]; b = B.reshape(-1, 2); bw3 = np.c_[1 - b.sum(1), b]
    for n in {n for q in A_ for n in q['W']}: w_ = np.concatenate([np.broadcast_to(q['W'].get(n, 0.), (len(q['P']),)) for q in A_]); W_[n] = (w_[t3] * bw3).sum(1)
    # the cloth and what lies under it bend as one: weights evened over the cap, then handed down to the yoke and the sleeve below, or they show through once the arm hangs
    for n, w_ in W_.items():
        g_ = w_.reshape(nv, nu)
        for _ in range(60): Q = np.pad(g_, 1, mode='edge'); g_ = (Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:]) / 4
        W_[n] = g_.ravel()
    tot = sum(W_.values()); W_ = {n: w_ / tot for n, w_ in W_.items()}
    for q in A_:
        d2 = np.concatenate([((p_[:, None] - X[None]) ** 2).sum(-1).argmin(1) for p_ in np.array_split(q['P'], 1 + len(q['P']) // 400)]); d_ = np.linalg.norm(q['P'] - X[d2], axis=1); t_ = 1 - sm(.18, .55, d_)
        q['W'] = {n: np.broadcast_to(q['W'].get(n, 0.), (len(q['P']),)) * (1 - t_) + (W_[n][d2] if n in W_ else 0) * t_ for n in set(q['W']) | set(W_)}
    C.add('Cap' + S, X, grid(nu, nv), 'Cap', W_, np.c_[(U.ravel() + 1.55) / 3.1, 1 - V_.ravel() / 2.8], 'dark', np.where((edge > 2) & (np.abs(U) < .7) & (V_ > .08), .014, 0).ravel(), centre=V(s * 2.2, .2, -4.5))
for S_, s_ in SG.items(): _cap(S_, s_)
RP = .72
for q in C.parts:      # the cloth of the neck ends well under the cloth of the chest
    if q['name'] == 'NeckCloth': p_ = q['P'] = np.array(q['P'], float); p_[:, 1] += .5 * sm(-2.45, -2.75, p_[:, 2]) * sm(-.1, -.4, p_[:, 1])
    if q['name'] in ('BustT', 'BustN', 'Bust'): p_ = q['P'] = np.array(q['P'], float); p_[:, 1] += .10 * sm(-.45, -.85, p_[:, 0]) * sm(-2.6, -3.0, p_[:, 2]) * sm(-.2, -.6, p_[:, 1])
# under the bow the coat lies closer to her: the whole stack of cloth is pressed in together, so that nothing changes places
for q in C.parts:
    if q['name'].startswith(('Jacket', 'Lapel', 'Yoke', 'Collar', 'Bust', 'BowTail', 'BowSeam', 'BowPlate', 'Cap')) and not q['name'].startswith(('BustN', 'CollarGold')): p_ = q['P'] = np.array(q['P'], float); p_[:, 1] += .48 * np.exp(-((p_[:, 0] - 1.45) / .55) ** 2 - ((p_[:, 2] + 3.32) / .50) ** 2) * sm(-.3, -.7, p_[:, 1]) + RP * sm(-.15, -.72, p_[:, 0]) * sm(-1.95, -1.45, p_[:, 0]) * sm(-2.80, -3.95, p_[:, 2]) * sm(-7.0, -5.6, p_[:, 2]) * sm(-.2, -.6, p_[:, 1]); p_[:, 0] -= (0 if q['name'].startswith('Bust') else .09) * sm(-.72, -1.0, p_[:, 0]) * sm(-2.2, -1.8, p_[:, 0]) * sm(-2.80, -3.95, p_[:, 2]) * sm(-7.0, -5.6, p_[:, 2]) * sm(-.0, -.4, p_[:, 1])
exec(open(HERE + '/skirt.py').read())
# measured on the turn: against the face the neck, the chest and all they carry stand further back and a little lower, the points of the shoulders hardly move. Everything that does not hang from the head moves together, fading out at the waist
HB = {'head'} | {b for c in R.chains.values() if c['kind'] in ('back', 'side') for b in c['bones']}; shift = lambda P: np.asarray(P, float) + sm(-6.6, -4.0, np.asarray(P, float)[..., 2:3]) * (V(0, 0, -.05) + V(0, .19, 0) * (1 - .85 * sm(1.2, 2.2, np.abs(np.asarray(P, float)[..., :1]))))
for q in C.parts:
    if q['name'] == 'NeckSkin': p_ = np.array(q['P'], float); q['P'] = p_ + (shift(p_) - p_) * sm(-.7, -1.6, p_[:, 2:3])
    elif q['name'] == 'NeckCloth' or sum(float(np.mean(w_)) for n, w_ in q['W'].items() if n in HB) < .5: q['P'] = shift(q['P'])
for q in C.parts:      # the brooch lies on the bow, not half in it
    if q['name'] == 'PlaqueA': q['P'] = np.array(q['P'], float) + V(0, .05, 0)
# the edge of the right lapel, read row by row in three pictures of the turn, and the shift in space that lays ours on it
for q in C.parts:      # the loose strand on her left: its line in space from four pictures of the turn (front, 30, 150 and 180 degrees)
    if q['name'] == 'FreeL1': p_ = q['P'] = np.array(q['P'], float); k_ = sm(-.9, -2.0, p_[:, 2]) * sm(-7, -4, p_[:, 2]); p_[:, 0] -= .12 * k_; p_[:, 1] += .45 * k_      # it stays inside the sheet: from her back the shoulder shows between the strand and the rest
    if q['name'] == 'FreeL0': p_ = q['P'] = np.array(q['P'], float); z_ = p_[:, 2].copy(); K_ = [-3.4, -2.8, -2.4, -2.0, -1.6, -1.2, -.8, -.4, 0, .4, .8, 1.4]; p_[:, 0] += np.interp(z_, K_, [0, -.05, -.02, -.01, .01, .02, .02, .02, .02, .01, .01, 0]); p_[:, 1] += np.interp(z_, K_, [-.12, .05, .33, .64, .89, 1.03, 1.02, .85, .60, .36, .15, 0])
for q in C.parts:      # and the curtain behind it reaches back as far as that strand
    if q['name'] in ('SideShell1', 'BackL'): p_ = q['P'] = np.array(q['P'], float); z_ = p_[:, 2]; w_ = sm(.2, -1.0, z_) * sm(-5.2, -2.4, z_) * (sm(.7, 1.3, p_[:, 1]) * sm(1.25, 1.6, p_[:, 0]) if q['name'] != 'BackL' else sm(1.35, 1.75, p_[:, 0])) * (1 - sm(1.5, 2.2, p_[:, 1]));  p_[:, 0] += (.03 if q['name'] != 'BackL' else .02 + .04 * sm(1.0, .1, z_) * sm(-1.6, -.8, z_)) * w_; p_[:, 1] += (.40 if q['name'] != 'BackL' else .50) * w_
for q in C.parts:      # low down all of it lies closer to her back
    if q['name'] in ('SideShell1', 'BackL', 'FreeL1', 'FreeL2', 'FreeL3', 'NapeIn1', 'SideIn1') or q['name'].startswith('InL'): p_ = q['P'] = np.array(q['P'], float); p_[:, 1] -= .24 * sm(1.5, 2.6, p_[:, 1]) * sm(.2, -2.6, p_[:, 2]) * sm(-7, -3.6, p_[:, 2]) * sm(.7, 1.5, p_[:, 0])
for q in C.parts:      # the sleeve starts in a gathered puff below the cap
    if q['name'] == 'CapR': p_ = q['P'] = np.array(q['P'], float); y_ = -(1 - np.asarray(q['uv'])[:, 1]) * 2.8; x_ = np.asarray(q['uv'])[:, 0] * 3.1 - 1.55; g_ = p_ - V(np.sign(p_[:, 0].mean()) * 2.6, .25, 0); g_[:, 2] = 0; p_ += nrm(g_) * (.13 * sm(-1.08, -1.20, y_) * sm(-2.3, -1.6, y_))[:, None]
LZ, LX, LY = [-4.6, -3.75, -3.56, -3.46, -3.36, -3.22, -3.08, -2.94, -2.8, -2.66, -2.4, -1.9], [0, -.03, -.03, -.015, -.004, -.027, -.038, -.056, -.055, -.042, -.031, 0], [0, -.12, -.12, -.05, .040, .116, .187, .198, .150, .098, .063, 0]
for q in C.parts:
    if q['name'].startswith(('Jacket', 'Lapel', 'Yoke', 'Collar', 'Bust', 'Cap')) and not q['name'].startswith(('BustN', 'CollarGold')): p_ = q['P'] = np.array(q['P'], float); f_ = sm(-.30, -.90, p_[:, 0]) * sm(-1.9, -1.45, p_[:, 0]) * sm(.35, -.05, p_[:, 1]); a_ = -p_[:, 2]; b_ = -np.array(LZ); p_[:, 0] += f_ * (0 if q['name'].startswith('Bust') else 1) * np.interp(a_, b_[::-1], LX[::-1]); p_[:, 1] += f_ * np.interp(a_, b_[::-1], LY[::-1])
for n in R.names:
    if n not in HB: R.head[n] = shift(R.head[n]); R.tail[n] = R.tail[n] if n == 'neck' else shift(R.tail[n])
if __name__ == '__main__':
    if os.path.exists(HERE + '/moves.py') and '--still' not in sys.argv: import moves; moves.make(C)
    
    SW = dict(back=dict(w=10, rel=.8, air=.26, keep=.30, hang=.55), side=dict(w=12, rel=.7, air=.18, keep=.2, hang=.5), skirt=dict(w=12, rel=.95, air=.42, keep=.55, hang=.0), front=dict(w=12, rel=.7, air=.4, keep=.38, hang=.55), tail=dict(w=10, rel=1.2, air=.10, keep=.1, hang=.0))
    for c in C.rig.chains.values(): c['sway'] = SW[c['kind']]
    C.extras['caps'] = [['thigh_L', 1.35, .95], ['thigh_R', 1.35, .95], ['shin_L', .95, .55], ['shin_R', .95, .55], ['hips', 1.9, 1.9], ['spine', 1.75, 1.75], ['chest', 1.75, 1.6], ['upperarm_L', .9, .8], ['upperarm_R', .9, .8]]
    C.glb(OUT + '/lady.glb')
    if '--blend' in sys.argv: C.blend(OUT + '/lady.blend')
