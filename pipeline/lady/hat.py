"""The hat as it was measured from a full turn of it: the rim from its outline in 36 pictures, band and crown from their edges, the sweep of the brim from tracked points of its embroidery. Angles in degrees: 0 front, 90 her left."""
import numpy as np; from scipy.interpolate import CubicSpline
RIM = [5.938, -.221, -.021, -.684, -.06, .03, .008, .074, .014, -.003, .002, -.001, -.002, 0, -.001], [.686, .861, 1.066, -.251, .156, -.14, .062, .027, .029, 0, 0, -.002, -.011, .002, -.004], (-.003, .169)
BAND, TOP = [-.206, .373, 1.576, .212, -.24, 2.204, -.09, -.03, -.002, .08, .018, .025], [-.282, .206, 2.138, .204, -.198, 2.087, .011, -.141, .022, .101, -.03, -.006]
APEX, ROUND = [-.318, .778, 3.34], (.86, 1.36)
SAG = [(0, .03), (30, -.05), (60, -.11), (90, -.13), (120, -.04), (150, .02), (180, .03), (200, .05), (218, .02), (240, -.05), (260, -.09), (290, -.10), (310, -.08), (330, -.02), (345, .02), (360, .03)]      # how far the brim hangs under the straight way from band to rim, half way out
sag = CubicSpline(*np.array(SAG).T, bc_type='periodic')
def _wave(c, a): return c[0] + sum(c[2 * k - 1] * np.cos(k * a) + c[2 * k] * np.sin(k * a) for k in range(1, len(c) // 2 + 1))
def rim(d): a = np.radians(d); r = _wave(RIM[0], a); return np.stack([RIM[2][0] + r * np.sin(a), RIM[2][1] - r * np.cos(a), _wave(RIM[1], a)], -1)
def ring(p, d):
    a = np.radians(d); r = p[5] + p[6] * np.cos(2 * a) + p[7] * np.sin(2 * a) + p[8] * np.cos(3 * a) + p[9] * np.sin(3 * a); x, y = r * np.sin(a), -r * np.cos(a)
    return np.stack([p[0] + x, p[1] + y, p[2] + p[3] * x + p[4] * y + p[10] * np.cos(2 * a) + p[11] * np.sin(2 * a)], -1)
def brim(d, s):
    """s: 0 at the band .. 1 at the rim (below 0 it runs on under the crown)."""
    d, s = np.broadcast_arrays(np.asarray(d, float), np.asarray(s, float)); A, B = ring(BAND, d), rim(d); t = np.maximum(s, 0); P = A + (B - A) * t[..., None]; c = np.array(BAND[:3])
    P[..., 2] += sag(d % 360) * 4 * t * (1 - t); return P + (A - c) * np.minimum(s, 0)[..., None]
def dome(d, k):
    """k: 0 at the upper edge of the band .. 1 at the top."""
    d, k = np.broadcast_arrays(np.asarray(d, float), np.asarray(k, float)); q = k * np.pi / 2; c = np.array(TOP[:3]); return c + (ring(TOP, d) - c) * (np.cos(q) ** ROUND[0])[..., None] + (np.array(APEX) - c) * (np.sin(q) ** ROUND[1])[..., None]
