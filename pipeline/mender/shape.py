"""Shared measures of the star-clock mender: where a pixel of the reference sheets lies on the hair, and the hair's surface itself."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
HP = 110.                                    # head sheet: pixels per unit
hx = lambda px: (np.asarray(px, float) - 321) / HP            # front view
hy = lambda px: (np.asarray(px, float) - 1500) / HP           # side view (she looks to the left of the picture)
hb = lambda px: (2155 - np.asarray(px, float)) / HP           # back view
hz = lambda py: -1.36 - (np.asarray(py, float) - 826) / HP
YC = .30                                     # the hair is measured round the axis x = 0, y = YC; phi = 0 in front, 90 at her left
_T = table([(3.50, .02, .26, .34), (3.487, .20, .10, .50), (3.47, .33, -.02, .60), (3.42, .56, -.22, .78), (3.35, .81, -.42, .97), (3.24, 1.10, -.66, 1.23), (3.10, 1.38, -.93, 1.50), (2.96, 1.53, -1.13, 1.71), (2.67, 1.73, -1.42, 2.02), (2.38, 1.85, -1.66, 2.20), (2.08, 1.96, -1.84, 2.31),
            (1.79, 2.04, -1.96, 2.40), (1.36, 2.15, -2.03, 2.50), (1.07, 2.25, -2.03, 2.58), (.78, 2.37, -1.97, 2.66), (.48, 2.55, -1.88, 2.73), (.19, 2.70, -1.90, 2.78), (-.10, 2.79, -1.84, 2.78), (-.38, 2.79, -1.74, 2.70), (-.67, 2.69, -1.62, 2.48), (-1.0, 2.38, -1.5, 2.10), (-1.35, 1.92, -1.4, 1.90), (-1.75, 1.62, -1.3, 1.6)])
_WF = lambda z: mono(z, [3.46, 2.38, 2.08, 1.79, 1.36, 1.07, .78, .48, .19, -.10, -.38, -.70, -1.1], [0, -.08, -.15, -.20, -.28, -.34, -.45, -.60, -.82, -1.0, -1.1, -1.08, -.9])      # beside the face the hair hangs straight instead of flaring
_BX = lambda z: np.interp(z, [-1.25, -1.0, -.75, -.5, -.25, 0, .25, .5, .75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 3.0], [1.74, 2.05, 2.32, 2.45, 2.50, 2.50, 2.46, 2.41, 2.35, 2.29, 2.21, 2.12, 2.03, 1.96, 1.90, 1.82, 1.54])      # half the width of the bob seen from the front: one bell from the crown to the tips
_BN = [None]
def hair(phi, z, off=0.):
    """A point of the hair's surface; phi in degrees."""
    phi, z = np.broadcast_arrays(np.asarray(phi, float), np.asarray(z, float)); w, yf, yb = np.moveaxis(_T(z.ravel()).reshape(z.shape + (3,)), -1, 0); a = np.abs((phi + 180) % 360 - 180); e_ = sm(.3, 1.2, z); w = w + _WF(z.ravel()).reshape(z.shape) * sm(0, 1, (106 - 8 * e_ - a) / (18 + 2 * e_))
    s, c = np.sin(np.radians(phi)), np.cos(np.radians(phi)); L = np.where(c > 0, YC - yf, yb - YC); p = np.where(c > 0, np.interp(z, [-1, 1.6, 2.6, 3.3], [1.6, 1.58, 1.75, 2.0]), np.interp(z, [-1, 1.5, 3.3], [2.25, 2.3, 2.0])); r = ((np.abs(s) / w) ** p + (np.abs(c) / L) ** p) ** (-1 / p)
    r = r - .05 * np.exp(-((a - 31) / 24) ** 2 - ((z - 2.52) / .36) ** 2)        # the goggles press it in
    r = r + .06 * sm(97, 112, a) * sm(178, 140, a) * sm(2.75, 1.75, z) * sm(-.35, .65, z)      # the back hair falls outside the strap
    if _BN[0] is not None: r = r * (1 + (_BN[0](z) - 1) * sm(102, 113, a) * sm(178, 138, a))
    r = r * (1 + .012 * np.exp(-((z - 3.05) / .30) ** 2) * sm(62, 105, a)) * (1 + .015 * np.exp(-((z - 2.4) / .35) ** 2) * sm(62, 105, a))
    r = r - -.05 * np.exp(-(a / 26) ** 2) * sm(2.0, 1.1, z) - .16 * np.exp(-(a / 24) ** 2) * sm(1.35, .5, z)      # the fringe lies close to the brow
    r = r + np.asarray(off); return np.stack([r * s, YC - r * c, z], -1)
_bz = np.linspace(-1.25, 3.0, 60); _bk = np.array([_BX(q_) / hair(np.arange(103, 150.), q_)[:, 0].max() for q_ in _bz]); _BN[0] = lambda z: np.interp(z, _bz, _bk)
_g = np.linspace(-89, 89, 713); _k = np.linspace(1, 179, 713)
def fp(P, off=0.):
    """Front-view pixels -> (phi, z)."""
    o = []
    for px, py in P: z = float(hz(py)); o.append((float(np.interp(hx(px), hair(_g, z, off)[:, 0][_m(z)], _g[_m(z)])), z))
    return o
def _m(z): x = hair(_g, z)[:, 0]; return slice(int(x.argmin()), int(x.argmax()) + 1)
def sp(P, off=0.):
    """Side-view pixels -> (phi, z)."""
    o = []
    for px, py in P: z = float(hz(py)); y = hair(_k, z, off)[:, 1]; o.append((float(np.interp(hy(px), y, _k)), z))
    return o
def bp(P, off=0.):
    """Back-view pixels -> (phi, z); her left is phi < 180."""
    o = []; g = np.linspace(95, 265, 713)
    for px, py in P: z = float(hz(py)); x = hair(g, z, off)[:, 0]; o.append((float(np.interp(-hb(px), -x, g)), z))
    return o
_az = np.linspace(-2, 3.49, 400); _q = hair(180, _az); _al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_q, axis=0), axis=1))]
arc = lambda z: np.interp(z, _az, _al)        # length up the back of the head: the pictures of the hair are stretched evenly over the crown
mir = lambda L: [(-p, z) for p, z in L]
