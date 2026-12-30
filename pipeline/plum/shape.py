"""Measures of the plum-blossom swordswoman: how a pixel of her reference pictures becomes a unit, and the surfaces everything hangs on."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
# head turntable (160 px a unit): front view and her left side
hx = lambda px: (np.asarray(px, float) - 383) / 160; hz = lambda py: -1.36 - (np.asarray(py, float) - 869) / 160; hy = lambda px: (np.asarray(px, float) - 297) / 160
# body sheet (46.2 px a unit): front, back
bx = lambda px: (np.asarray(px, float) - 457) / 46.2; bz = lambda py: -1.36 - (np.asarray(py, float) - 289) / 46.2; bb = lambda px: -(np.asarray(px, float) - 1960) / 46.2
# body turntable (37.4 px a unit): her left side, her right side
ty = lambda px: (np.asarray(px, float) - 354) / 37.4; tz = lambda py: -1.36 - (np.asarray(py, float) - 231) / 37.4; ry_ = lambda px: (395 - np.asarray(px, float)) / 37.4
SG = {'L': 1, 'R': -1}
def sup(t, z, tab, p=2.2, off=0., cy=None):
    """A section by height: table z -> half width, front, back. t: degrees from the front towards her left."""
    t, z = np.broadcast_arrays(np.radians(np.asarray(t, float)), np.asarray(z, float)); w, yf, yb = np.moveaxis(tab(z.ravel()).reshape(z.shape + (3,)), -1, 0); s, c = np.sin(t), np.cos(t); m = (yf + yb) / 2 if cy is None else cy; e = 2 / p; L = np.where(c > 0, m - yf, yb - m) + off; return np.stack([(w + off) * np.sign(s) * np.abs(s) ** e, m - L * np.sign(c) * np.abs(c) ** e, z], -1)
# ---------------------------------------------------------------- the combed hair: a cap round the axis x = 0, y = YC
YC = .35
CAP = table([(2.845, .02, .30, .42), (2.835, .30, .02, .68), (2.79, .56, -.24, .90), (2.70, .84, -.52, 1.10), (2.55, 1.10, -.80, 1.32), (2.36, 1.31, -1.02, 1.52), (2.10, 1.48, -1.18, 1.70), (1.80, 1.60, -1.29, 1.86), (1.50, 1.67, -1.33, 1.96), (1.15, 1.70, -1.31, 2.02), (.80, 1.66, -1.26, 2.00), (.40, 1.54, -1.15, 1.94), (0, 1.37, -1.0, 1.77), (-.40, 1.13, -.8, 1.48), (-.70, .92, -.6, 1.22), (-1.0, .74, -.4, 1.02)])
def cap(phi, z, off=0.): f = np.cos(np.radians(np.asarray(phi, float))); return np.where((f > 0)[..., None] if np.ndim(f) else f > 0, sup(phi, z, CAP, 1.72, off, YC), sup(phi, z, CAP, 2.15, off, YC))
KNOT = V(0, 1.55, 2.42); AX = nrm(KNOT - V(0, .35, .70)); _a = nrm(np.cross(AX, V(1, 0, 0))); _b = np.cross(AX, _a)
def comb(P):
    """Combed towards the knot: (angle round the knot's axis, angle away from it), degrees."""
    d = nrm(np.asarray(P) - V(0, .35, .70)); return np.degrees(np.arctan2(d @ _b, d @ _a)), np.degrees(np.arccos(np.clip(d @ AX, -1, 1)))
EDGE = lambda phi: _edge(phi) - .35 * sm(-40, -52, phi_ := (np.asarray(phi, float) + 180) % 360 - 180) * sm(-74, -66, phi_)      # lower at her right temple, under the sweep
_edge = lambda phi: np.interp(np.abs((np.asarray(phi, float) + 180) % 360 - 180), [0, 30, 48, 56, 61, 66, 69, 72, 76, 82, 86, 88.5, 90.5, 92.5, 96, 101, 109, 115, 122, 134, 150, 180], [1.52, 1.50, 1.05, .30, -.10, -.15, .10, .48, .66, .65, .57, .36, .06, -.15, -.33, -.47, -.60, -.67, -.74, -.84, -.90, -.90])
# ---------------------------------------------------------------- torso, skirt
TT = table([(-1.70, .98, -.10, 1.40), (-1.95, 1.18, -.36, 1.54), (-2.25, 1.62, -.62, 1.68), (-2.55, 2.12, -.82, 1.80), (-2.9, 2.36, -1.05, 1.88), (-3.5, 2.34, -1.46, 1.92), (-4.2, 2.28, -1.84, 1.90), (-4.9, 2.20, -2.00, 1.82), (-5.5, 2.06, -1.98, 1.66), (-6.1, 1.90, -1.94, 1.50), (-7, 1.78, -1.93, 1.36), (-8.3, 1.86, -1.93, 1.42)])
torso = lambda t, z, off=0.: sup(t, z, TT, 2.3, off)
SK = table([(-7.9, 1.84, -1.90, 1.42), (-8.3, 1.98, -1.90, 1.55), (-8.96, 2.30, -1.90, 1.82), (-11.1, 3.05, -1.88, 2.45), (-13.3, 3.62, -1.80, 2.90), (-16, 4.10, -1.70, 3.32), (-20, 4.78, -1.60, 3.84), (-23.6, 5.40, -1.50, 4.35), (-24.8, 5.60, -1.46, 4.50)])
def skirt(t, z, off=0.):
    q = sup(t, z, SK, 2.05, 0); a = np.radians(np.asarray(t, float)); k = sm(-9.5, -21, z); f = np.cos(a * 13 + .9 * np.sin(a * 4)) * .026 * k * sm(60, 100, np.abs((np.asarray(t, float) + 180) % 360 - 180)); c = np.stack([0 * q[..., 0], np.full(q[..., 1].shape, .9), q[..., 2]], -1); d = q - c; r = np.linalg.norm(d, axis=-1, keepdims=True); return c + d * (1 + np.asarray(f)[..., None] + np.asarray(off)[..., None] / r)
XE = lambda z: np.interp(-np.asarray(z, float), [7.9, 8.5, 10.2, 12.4, 14.6, 19, 24.6], [.86, .97, 1.18, 1.58, 1.90, 2.48, 3.12])
_g = np.linspace(2, 90, 353)
def edge_deg(z):
    """Degrees of the open front edge at height z."""
    return np.array([np.interp(XE(q), skirt(_g, np.full(353, q))[:, 0], _g) for q in np.atleast_1d(z)])
HEM = lambda t: np.interp(np.abs((np.asarray(t, float) + 180) % 360 - 180), [30, 60, 90, 130, 180], [-24.5, -24.2, -23.8, -23.95, -24.15])
