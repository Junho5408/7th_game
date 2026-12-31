"""Measures of the Namgung swordswoman: how a pixel of her turntable becomes a unit, and the surfaces everything hangs on."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from kit import *
# head turntable (145 px a unit): front view (frames 211 to 214) and her left side (frame 271)
hx = lambda px: (np.asarray(px, float) - 368) / 145; hz = lambda py: .182 - (np.asarray(py, float) - 667) / 145; hy = lambda px: (np.asarray(px, float) - 270) / 145
F = lambda L: [(float(hx(a)), float(hz(b))) for a, b in L]
SG = {'L': 1, 'R': -1}
# ---------------------------------------------------------------- the face: the lady's, with these changes
LADY = np.load(HERE + '/ladyface.npz')['P'].astype(float)
# how far the middle line comes forward (height, amount): a straighter bridge, the tip a little higher, more hollow under it. Read off six pictures between 62 and 100 degrees
NOSE = [(.60, 0), (.42, .015), (.23, .040), (.11, .072), (-.02, .092), (-.14, .098), (-.27, .078), (-.35, .028), (-.41, -.004), (-.51, -.034), (-.64, -.040), (-.74, -.008), (-.82, .012), (-.90, .010), (-1.01, -.030), (-1.14, -.012), (-1.26, 0), (-1.5, 0)]
NOSW = [(.60, .20), (.23, .16), (-.14, .15), (-.35, .15), (-.51, .20), (-.64, .24), (-.90, .26), (-1.2, .22)]
# the edge of the jaw seen from the side (depth, height): it climbs to the lobe of the ear
JAWZ = [(-1.25, -1.485), (-1.0, -1.470), (-.76, -1.405), (-.47, -1.30), (-.23, -1.12), (.02, -.78), (.17, -.48), (.30, -.10)]
# the edge of the upper lashes in every look: (top, bottom), read off the sheet of expressions
LOOK = dict(blink=([(.36, .182), (.43, .190), (.58, .200), (.80, .210), (.995, .236), (1.16, .286), (1.30, .322)], [(.36, .176), (.43, .172), (.58, .152), (.80, .130), (.967, .146), (1.13, .212), (1.30, .318)]),
    joy=([(.36, .135), (.46, .22), (.60, .292), (.74, .315), (.88, .302), (1.02, .258), (1.15, .20), (1.24, .160)], [(.36, .130), (.46, .195), (.60, .250), (.74, .262), (.88, .245), (1.02, .200), (1.15, .165), (1.24, .158)]),
    angry=([(.36, .16), (.415, .22), (.515, .322), (.62, .39), (.748, .432), (.90, .447), (1.04, .438), (1.18, .400), (1.29, .378)], [(.36, .15), (.433, .194), (.556, .281), (.65, .318), (.748, .331), (.90, .343), (1.03, .336), (1.15, .315), (1.29, .374)]),
    half=([(.36, .125), (.42, .165), (.534, .232), (.64, .278), (.753, .312), (1.0, .347), (1.18, .362), (1.31, .400)], [(.36, .12), (.425, .152), (.56, .205), (.75, .235), (.97, .262), (1.12, .282), (1.31, .396)]))
BROW = dict(angry=[(.27, .335), (.40, .395), (.556, .458), (.75, .545), (.912, .612), (1.06, .662), (1.17, .688)], half=[(.30, .472), (.40, .505), (.55, .548), (.75, .605), (.92, .652), (1.06, .684), (1.17, .70)])
# the opening of the eye that the lids close over, the brow, the line of the mouth
EYE = dict(top=[(.29, .26), (.33, .42), (.42, .51), (.55, .550), (.70, .560), (.85, .568), (1.0, .555), (1.12, .52), (1.24, .46), (1.34, .40)], low=F([(410, 672), (424, 682), (440, 689), (460, 693), (482, 696), (504, 697), (520, 691), (534, 680), (546, 666), (562, 640)]),
    brow=F([(402, 604), (412, 597), (424, 591), (440, 587), (458, 584.5), (478, 583), (500, 582.8), (522, 586), (542, 592)]), span=(float(hx(404)), float(hx(540))), thick=.029, mouth=float(hz(820.5)))
NU = 141
# half the width of the face from the front, by height (frames 211 to 214)
WIDE = [(.45, 1.322), (.30, 1.328), (.10, 1.296), (0, 1.270), (-.10, 1.243), (-.25, 1.203), (-.40, 1.158), (-.53, 1.107), (-.67, 1.042), (-.80, .965), (-.94, .853), (-1.08, .708), (-1.22, .535), (-1.36, .335), (-1.50, .10)]
FORE = [(.60, 0), (.72, .008), (.82, .030), (.92, .055), (1.02, .078), (1.20, .118), (1.40, .158), (1.60, .195), (1.95, .22)]      # how far the forehead comes forward in the middle, by height
BROWSIDE = [(.38, 0), (.50, .055), (.62, .125), (.74, .152), (.80, .162), (1.00, .165), (1.20, .172), (1.40, .185), (1.60, .20), (1.95, .22)]      # and over the outer half of the brow
def face():
    """Rows of points from the chin to the brow, each from her right to her left. Every row runs on past the lady's, back to the ear, and stops at the edge of the jaw."""
    from scipy.interpolate import CubicSpline; nz = np.array(NOSE); nw = np.array(NOSW); jz = np.array(JAWZ); c = LADY.shape[1] // 2; w = np.linspace(0, 1, NU // 2 + 1); w = .55 * w + .45 * w ** 1.6; O = []
    for r in LADY:
        x, y, z = r[c:, 0].copy(), r[c:, 1].copy(), r[0, 2]; zz = r[c:, 2]; h = z
        y -= mono(np.array([h]), nz[:, 0], nz[:, 1])[0] * np.exp(-(x / np.interp(h, nw[::-1, 0], nw[::-1, 1])) ** 2.4); x += .055 * sm(-1.0, -.55, y) * mono(np.array([h]), [-1.47, -1.30, -1.05, -.80, -.55, -.20], [0, .85, 1.0, .75, .30, 0])[0]
        k = np.r_[True, (np.diff(y) > -.002) | (x[1:] < .5)]; x, y, zz = x[k], y[k], zz[k]; m = 12; t = np.linspace(0, 1, m + 1)[1:]; ye = max(.40, y[-1] + .2); x = np.r_[x, np.full(m, x[-1])]; y = np.r_[y, y[-1] + (ye - y[-1]) * t]; zz = np.r_[zz, np.full(m, zz[-1])]
        s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; g = np.r_[True, np.diff(s) > 1e-5]; s, x, y, zz = s[g], x[g], y[g], zz[g]; yc = np.interp(h, jz[:, 1], jz[:, 0]) if h < -.10 else .30; i = np.where(y > min(yc, y[-1] - .001))[0]; i = i[i > np.argmin(y)][0] if len(i) else len(y) - 1; e = s[i - 1] + (s[i] - s[i - 1]) * np.clip((yc - y[i - 1]) / (y[i] - y[i - 1] + 1e-9), 0, 1)
        q = w * e; R = np.c_[np.interp(q, s, x), np.interp(q, s, y), np.interp(q, s, zz)] if 0 else np.c_[CubicSpline(s, x)(q), CubicSpline(s, y)(q), np.interp(q, s, zz)]; O.append(np.vstack([R[:0:-1] * V(-1, 1, 1), R]))
    P = np.array(O); P[..., 1] += .075 * np.clip((-1.37 - P[..., 2]) / .115, 0, 1) ** 2 * sm(-.95, -1.10, P[..., 1])      # the chin is round from the side
    P[..., 2] += .030 * np.exp(-(P[..., 0] / .15) ** 2) * sm(-1.28, -1.47, P[..., 2])      # and from the front
    mid = np.exp(-(np.abs(P[..., 0]) / .30) ** 4)      # the fold under the nose and the lips run in one soft curve
    for _ in range(5): D = P[..., 1].copy(); D[1:-1] = (D[:-2] + 2 * D[1:-1] + D[2:]) / 4; k = mid * sm(-.44, -.52, P[..., 2]) * (1 - .75 * np.exp(-((P[..., 2] + .87) / .07) ** 2)); P[..., 1] = P[..., 1] * (1 - k) + D * k
    for s in (1, -1):      # seen from the front the cheek never folds over itself
        H = P[:, NU // 2:, 0] if s > 0 else -P[:, NU // 2::-1, 0]; H[:] = np.maximum.accumulate(H, 1)
        if s < 0: P[:, NU // 2::-1, 0] = -H
    P[..., 2] -= .040 * sm(-1.05, -1.45, P[..., 2]); wd = np.array(WIDE)[::-1]
    for turn in range(2):
        for _ in range(3):
            i = np.abs(P[..., 0]).argmax(1); r = np.arange(len(P)); hz_, hw = P[r, i, 2], np.abs(P[r, i, 0]); o = np.argsort(hz_); X = P[..., 0]; Z = P[..., 2]; now = np.maximum(np.interp(Z, hz_[o], hw[o]), .05); k = np.clip(mono(Z.ravel(), wd[:, 0], wd[:, 1]).reshape(Z.shape) / now, .8, 1.35); k = np.where(Z > .45, 1, k); k = 1 + (k - 1) * sm(-1.40, -1.30, Z); P[..., 0] = X * (1 + (k - 1) * np.where(k > 1, sm(.80, 1.0, np.abs(X) / now), sm(.35, .85, np.abs(X) / now)))
        if turn: break
        w = sm(.62, .86, np.abs(P[..., 0])) * sm(-1.12, -.85, P[..., 2]) * sm(.95, .55, P[..., 2])      # the cheek runs down in one line, whatever side it is seen from
        for _ in range(150): D = P[..., :2].copy(); D[1:-1] = (D[:-2] + 2 * D[1:-1] + D[2:]) / 4; P[..., :2] += (D - P[..., :2]) * w[..., None]
        w = sm(.10, .26, np.abs(P[..., 0])) * sm(-.98, -1.12, P[..., 2])      # and rounds into the chin without a corner
        for _ in range(45): D = P.copy(); D[1:-1] = (D[:-2] + 2 * D[1:-1] + D[2:]) / 4; P += (D - P) * w[..., None]
    # the eye stands on a wall that is nearly upright, so that the iris keeps its shape when she turns
    from scipy.interpolate import LinearNDInterpolator; f = P[..., 1] < -.3; S = LinearNDInterpolator(P[f][:, [0, 2]], P[f][:, 1]); X, Z = P[..., 0], P[..., 2]; ax = np.abs(X); w = .8 * sm(-.24, -.02, Z) * sm(.58, .40, Z) * sm(.34, .50, ax) * sm(1.16, 1.0, ax); g = w > 0; P[g, 1] += w[g] * ((S(X[g], 0 * Z[g] + .18) + S(X[g], 0 * Z[g] + .34)) / 2 - .030 - P[g, 1])
    for _ in range(2): P[1:-1, :NU // 2 - 25] = (P[:-2, :NU // 2 - 25] + 2 * P[1:-1, :NU // 2 - 25] + P[2:, :NU // 2 - 25]) / 4; P[1:-1, NU // 2 + 26:] = (P[:-2, NU // 2 + 26:] + 2 * P[1:-1, NU // 2 + 26:] + P[2:, NU // 2 + 26:]) / 4
    # the lady's forehead falls back early; this one stands upright to the hairline and turns the corner over the brow (read off the turntable, 33 to 90 degrees)
    n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); n *= np.sign(-n[..., 1].mean()); phi = np.degrees(np.arctan2(np.abs(n[..., 0]), np.maximum(-n[..., 1], 1e-3)))
    for _ in range(12): phi[1:-1] = (phi[:-2] + 2 * phi[1:-1] + phi[2:]) / 4; phi[:, 1:-1] = (phi[:, :-2] + 2 * phi[:, 1:-1] + phi[:, 2:]) / 4
    z = P[..., 2]; f = lambda t: mono(z.ravel(), *map(list, zip(*t))).reshape(z.shape); k = sm(.02, .86, np.abs(P[..., 0])); d = (f(FORE) * (1 - k) + f(BROWSIDE) * k * (1 - .45 * sm(58, 88, phi))) * (.5 + .5 * sm(.2, -.4, P[..., 1])); r = np.radians(phi)
    for _ in range(10): d[1:-1] = (d[:-2] + 2 * d[1:-1] + d[2:]) / 4
    P[..., 0] += d * np.sin(r) * np.sign(P[..., 0]); P[..., 1] -= d * np.cos(r)
    return P
# ---------------------------------------------------------------- the skull under the hair, round the axis x = 0, y = YC
YC = .42
TOP = 3.05; CAP = table([(3.05, .02, .42, .55), (3.02, .40, -.02, .98), (2.94, .80, -.46, 1.28), (2.80, 1.08, -.80, 1.52), (2.60, 1.30, -1.02, 1.74), (2.30, 1.49, -1.22, 1.96), (2.00, 1.61, -1.42, 2.10), (1.70, 1.68, -1.52, 2.18), (1.30, 1.72, -1.55, 2.23), (.90, 1.68, -1.45, 2.20), (.50, 1.58, -1.18, 2.08), (.10, 1.42, -1.02, 1.86), (-.30, 1.22, -.8, 1.58), (-.65, 1.06, -.6, 1.34), (-1.0, .90, -.4, 1.20)])
KNOT = V(0, 1.38, 2.80); HUB = V(0, .30, 1.0); _ax = nrm(KNOT - HUB); _au = V(1, 0, 0); _av = np.cross(_ax, _au)
def comb(P): d = nrm(np.asarray(P) - HUB); return np.degrees(np.arctan2(d @ _au, d @ _av)) % 360, np.degrees(np.arccos(np.clip(d @ _ax, -1, 1)))      # round the foot of the tail, and away from it
def clear(P, off):      # nothing sinks into the skull
    P = np.array(P, float); z = np.clip(P[..., 2], -1, TOP - .001); w, yf, yb = np.moveaxis(CAP(z.ravel()).reshape(z.shape + (3,)), -1, 0); fr = P[..., 1] < YC; L = np.where(fr, YC - yf, yb - YC) + off; p = np.where(fr, 1.9, 2.1); g = (np.abs(P[..., 0]) / (w + off)) ** p + (np.abs(P[..., 1] - YC) / L) ** p; k = np.where((g < 1) & (P[..., 2] < TOP), np.maximum(g, .05) ** (-1 / p), 1); P[..., 0] *= k; P[..., 1] = YC + (P[..., 1] - YC) * k; return P
def sup(t, z, tab, p=2.2, off=0., cy=None):
    """A section by height: table z -> half width, front, back. t: degrees from the front towards her left."""
    t, z = np.broadcast_arrays(np.radians(np.asarray(t, float)), np.asarray(z, float)); w, yf, yb = np.moveaxis(tab(z.ravel()).reshape(z.shape + (3,)), -1, 0); s, c = np.sin(t), np.cos(t); m = (yf + yb) / 2 if cy is None else cy; e = 2 / p; L = np.where(c > 0, m - yf, yb - m) + off; return np.stack([(w + off) * np.sign(s) * np.abs(s) ** e, m - L * np.sign(c) * np.abs(c) ** e, z], -1)
def cap(phi, z, off=0.): f = np.cos(np.radians(np.asarray(phi, float))); return np.where((f > 0)[..., None], sup(phi, z, CAP, 1.9, off, YC), sup(phi, z, CAP, 2.1, off, YC))
_EA = spline(np.array([(a, b) for a, b in zip([0, 20, 40, 52, 60, 66, 72, 78, 90, 100, 108, 114, 122, 135, 150, 180], [1.66, 1.62, 1.42, 1.15, .82, .50, .25, .10, -.05, -.26, -.52, -.68, -.84, -.96, -1.02, -1.04])], float), 300); EDGE = lambda phi: np.interp(np.abs((np.asarray(phi, float) + 180) % 360 - 180), _EA[:, 0], _EA[:, 1])
EARIN = lambda phi, z: -.30 * np.exp(-((np.abs(np.asarray(phi, float)) - 96) / 19) ** 4) * sm(.90, .58, z)      # the hair lies flat behind the ear

def onto(P, off):      # laid on the skull, wherever it was
    P = np.array(P, float); w, yf, yb = np.moveaxis(CAP(np.clip(P[..., 2], -1, TOP - .001).ravel()).reshape(P.shape), -1, 0); fr = P[..., 1] < YC; L = np.where(fr, YC - yf, yb - YC) + off; p = np.where(fr, 1.9, 2.1); k = ((np.abs(P[..., 0]) / (w + off)) ** p + (np.abs(P[..., 1] - YC) / L) ** p) ** (-1 / p); P[..., 0] *= k; P[..., 1] = YC + (P[..., 1] - YC) * k; return P
# ---------------------------------------------------------------- the body: her sheet (55 px a unit), front, her left side, back
bx = lambda px: (np.asarray(px, float) - 487) / 55; bz = lambda py: (308 - np.asarray(py, float)) / 55; by = lambda px: (np.asarray(px, float) - 523) / 55; bb = lambda px: -(np.asarray(px, float) - 520) / 55
TT = table([(-1.70, .98, -.10, 1.36), (-1.95, 1.18, -.28, 1.50), (-2.25, 1.62, -.50, 1.62), (-2.55, 2.02, -.70, 1.72), (-2.9, 2.22, -.94, 1.80), (-3.5, 2.27, -1.40, 1.84), (-4.2, 2.28, -1.92, 1.84), (-4.9, 2.26, -2.20, 1.76), (-5.5, 2.16, -2.22, 1.64), (-6.2, 1.90, -2.06, 1.48), (-7, 1.76, -1.96, 1.40), (-8.0, 1.84, -2.00, 1.44), (-9.0, 2.05, -2.08, 1.58)])
torso = lambda t, z, off=0.: sup(t, z, TT, 2.3, off)
def outside(P, off=.06):      # nothing worn sinks into her
    P = np.array(P, float); z = np.clip(P[..., 2], -9, -1.7); w, yf, yb = np.moveaxis(TT(z.ravel()).reshape(z.shape + (3,)), -1, 0); m = (yf + yb) / 2; L = (yb - yf) / 2 + off; g = (np.abs(P[..., 0]) / (w + off)) ** 2.3 + (np.abs(P[..., 1] - m) / L) ** 2.3; k = np.where(g < 1, np.maximum(g, .02) ** (-1 / 2.3), 1); P[..., 0] *= k; P[..., 1] = m + (P[..., 1] - m) * k; return P
SK = table([(-8.5, 2.04, -2.12, 1.58), (-9.0, 2.20, -2.16, 1.72), (-11, 2.92, -2.28, 2.20), (-13.5, 3.62, -2.42, 2.75), (-16, 4.25, -2.55, 3.30), (-20, 5.22, -2.70, 4.10), (-24, 6.20, -2.80, 4.85), (-28.4, 7.1, -2.90, 5.6)])
def skirt(t, z, off=0., fold=1.):
    q = sup(t, z, SK, 2.05, 0); a = np.radians(np.asarray(t, float)); k = sm(-10, -23, z); f = np.cos(a * 11 + .9 * np.sin(a * 4)) * .032 * k * fold * sm(25, 70, np.abs((np.asarray(t, float) + 180) % 360 - 180)); c = np.stack([0 * q[..., 0], np.full(q[..., 1].shape, .7), q[..., 2]], -1); d = q - c; r = np.linalg.norm(d, axis=-1, keepdims=True); return c + d * (1 + np.asarray(f)[..., None] + np.asarray(off)[..., None] / r)
_tf, _ts = np.linspace(-90, 90, 361), np.linspace(0, 180, 361)
def at_x(x, z): return np.array([np.interp(a, skirt(_tf, np.full(361, b), 0, 0)[:, 0], _tf) for a, b in zip(np.atleast_1d(x), np.atleast_1d(z))])      # the angle of a front-view point
def at_y(y, z): return np.array([np.interp(a, skirt(_ts, np.full(361, b), 0, 0)[:, 1], _ts) for a, b in zip(np.atleast_1d(y), np.atleast_1d(z))])      # of a point seen from her left
def at_b(x, z): return np.array([np.interp(-a, -skirt(_ts[180:], np.full(181, b), 0, 0)[:, 0], _ts[180:]) for a, b in zip(np.atleast_1d(x), np.atleast_1d(z))])      # of a point seen from behind
