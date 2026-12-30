"""One bare hand for every character: an implicit surface (palm, thumb, four fingers melted together), meshed once and placed by its frame.
Own frame: a = along the fingers, b = from the little finger to the thumb, n = out of the back of the hand. Lengths are those of a hand 2.8 units long; `k` scales it."""
import numpy as np, math
from kit import V, nrm, sm, spline, mixw, Paint
SG = {'L': 1, 'R': -1}
A_, B_ = 1.21, 1.10
FING = []
for i, (o, ln) in enumerate(((.38, 1.44), (.125, 1.60), (-.13, 1.47), (-.38, 1.16))):
    p = V(A_ * (1.14 - .05 * abs(i - 1.2)), B_ * o, 0); f = lambda s, t, n: p + V(A_ * s, B_ * o * t * s, B_ * n)
    L = ln * .93; FING.append((f'finger{i + 1}', [p, p + V(A_ * L * .42, B_ * (o * .13 * L * .42 - o * .06), B_ * (.02, -.02, -.07, -.12)[i]), p + V(A_ * L * (.75, .73, .72, .71)[i], B_ * o * .22 * L * .73, -B_ * (.12, .17, .20, .22)[i]), p + V(A_ * L * (1.0, .97, .94, .92)[i], B_ * o * .29 * L * .96, -B_ * (.32, .40, .44, .47)[i])]))
_t = V(A_ * .30, B_ * .24, 0); FING.append(('thumb', [_t, _t + V(A_ * .47, B_ * .25, -B_ * .32), _t + V(A_ * .90, B_ * .38, -B_ * .66), _t + V(A_ * 1.27, B_ * .44, -B_ * .97)]))
CL = [(n, spline(np.array(P), 46)) for n, P in FING]
RAD = lambda k: np.interp(np.linspace(0, 1, 46), [0, .16, .30, .42, .52, .66, .76, .88, 1], np.array([.190, .168, .146, .158, .134, .116, .124, .100, .066]) * k); FK = dict(finger1=1., finger2=1.02, finger3=1., finger4=.92, thumb=1.12)
smin = lambda x, y, k: np.minimum(x, y) - np.maximum(k - np.abs(x - y), 0) ** 2 / (4 * k)
beads = lambda P, c, r: np.min(np.stack([np.sqrt(np.sum((P - c_) ** 2, -1)) - r_ for c_, r_ in zip(c, r)]), 0)
def fingers(P):
    o = {}
    for n, c in CL: c = c.copy(); c[-1] = c[-1] * .75 + c[-4] * .25; o[n] = beads(P, c, RAD(FK[n]))
    return o
def palm(P):
    a, b, n = np.moveaxis(P, -1, 0); L = np.array([(-.60, .33, .33, 0), (-.05, .35, .33, 0), (.20, .40, .345, -.02), (.50, .49, .345, -.05), (.90, .55, .315, -.07), (1.22, .565, .262, -.05), (1.45, .54, .20, -.02)]); hw, ht, n0 = [np.interp(a, L[:, 0], L[:, i]) for i in (1, 2, 3)]; q = ((np.abs(b) / hw) ** 2.4 + (np.abs(n - n0) / ht) ** 2.4) ** (1 / 2.4); d = (q - 1) * np.minimum(hw, ht); return -smin(-d, -(a - 1.42), .10)
TH = np.array([(.04, .10, -.10), (.34, .21, -.26), (.66, .34, -.42), (.98, .45, -.58)])
def hand(P, parts=False):
    fs = fingers(P); d = smin(palm(P), beads(P, spline(TH, 16), np.interp(np.linspace(0, 1, 16), [0, .35, .7, 1], [.16, .25, .23, .17])), .20); d = smin(d, beads(P, spline(np.array([(.35, -.30, -.12), (.70, -.40, -.14), (1.05, -.42, -.10)]), 10), np.full(10, .16)), .16); o = smin(d, fs['thumb'], .16)
    if parts: return d, fs
    return np.minimum(np.min(np.stack([smin(d, fs[f'finger{i}'], .12) for i in (1, 2, 3, 4)]), 0), o)
def nets(f, lo, hi, h):
    """The surface f = 0 as a closed mesh of even quads (surface nets), drawn onto the surface."""
    ax = [np.arange(l_, h_ + h, h) for l_, h_ in zip(lo, hi)]; X = np.stack(np.meshgrid(*ax, indexing='ij'), -1); D = f(X); In = D < 0; nx, ny, nz = D.shape; cs = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; sub = lambda A, c: A[c[0]:nx - 1 + c[0], c[1]:ny - 1 + c[1], c[2]:nz - 1 + c[2]]; cnt = sum(sub(In, c).astype(int) for c in cs); act = (cnt > 0) & (cnt < 8); acc = np.zeros(act.shape + (3,)); num = np.zeros(act.shape)
    for c in cs:
        for d in range(3):
            if c[d]: continue
            e = list(c); e[d] = 1; e = tuple(e); a, b = sub(D, c), sub(D, e); x = (a < 0) != (b < 0); t = np.where(x, a / np.where(np.abs(a - b) < 1e-9, 1, a - b), 0); acc += np.where(x[..., None], sub(X, c) * (1 - t[..., None]) + sub(X, e) * t[..., None], 0); num += x
    idx = -np.ones(act.shape, int); idx[act] = np.arange(act.sum()); P = acc[act] / num[act][:, None]; Q = []
    for d in range(3):
        u, v = [(1, 2), (2, 0), (0, 1)][d]; a = np.take(In, range(D.shape[d] - 1), d); b = np.take(In, range(1, D.shape[d]), d); I = np.argwhere(a != b); I = I[(I[:, u] > 0) & (I[:, v] > 0) & (I[:, u] < D.shape[u] - 1) & (I[:, v] < D.shape[v] - 1)]; w = a[tuple(I.T)]; q = []
        for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)): J = I.copy(); J[:, u] -= du; J[:, v] -= dv; q.append(idx[tuple(J.T)])
        q = np.stack(q, -1); q[~w] = q[~w][:, ::-1]; Q.append(q)
    Q = np.vstack(Q); g = lambda P, e=.012: np.stack([(f(P + V(*[e * (i == k) for i in range(3)])) - f(P - V(*[e * (i == k) for i in range(3)]))) / (2 * e) for k in range(3)], -1)
    for _ in range(4): G = g(P); P = P - np.clip(f(P), -.03, .03)[:, None] * G / np.maximum(np.sum(G * G, -1, keepdims=True), .2)
    return P, Q, nrm(g(P, .02) + 2 * g(P, .10))
def bones(R, S, WR, F, k):
    """F: rows a, b, n of the left hand. Adds the finger bones of side S."""
    m = V(SG[S], 1, 1)
    for n, P in FING: P = [(WR + p @ F * k) * m for p in P]; [R.bone(f'{n}{q}_{S}', P[j], P[j + 1], ('hand_' + S) if j == 0 else f'{n}{"abc"[j - 1]}_{S}') for j, q in enumerate('abc')]
def picture(skin, dim, nail, line):
    """Left half: the back of the hand; right half: the palm."""
    p = Paint(1024, 512, (0, 2, 0, 1), skin); HU = lambda b, a, pal: (np.clip((b + 1.6) / 3.2, .005, .995) + pal, (a + .65) / 4.45)
    for i, (n, c) in enumerate(CL[:4]):
        for pal in (0, 1):
            for j, w in ((20, .5), (33, .4)): t = np.linspace(-.6, .6, 5) * RAD(1)[j]; p.pen([HU(c[j][1] + x, c[j][0] + .02 * (1 - (x / .1) ** 2), pal) for x in t], [.0004, .0026, .0004], dim, alpha=.8 if pal else .45)
        q = c[40]; d = nrm((c[44] - c[36])[:2]); t = V(-d[1], d[0]); r = RAD(1)[40] * .70; p.poly([HU(q[1] + t[1] * x * r + d[1] * y, q[0] + t[0] * x * r + d[0] * y, 0) for x, y in ((-.75, -.10), (-1, .02), (-.85, .14), (0, .20), (.85, .14), (1, .02), (.75, -.10), (0, -.14))], nail, 4)
        if i < 3: m = (CL[i][1] + CL[i + 1][1]) / 2; p.pen([HU(m[j][1], m[j][0], 0) for j in (1, 4, 8)], [.001, .004, .001], dim, alpha=.5, blur=.002)
    for L in ([(.06, .30), (.14, .60), (.30, .90), (.50, 1.08)], [(-.36, .72), (-.10, .80), (.18, .96), (.44, 1.22)], [(-.40, 1.02), (-.18, 1.05), (.06, 1.18), (.20, 1.34)]): p.pen([HU(b, a, 1) for b, a in L], [.0006, .003, .0006], line, alpha=.5)
    return p.done()
_SK = []
def add(C, S, WR, F, k, mat, w8, line, lw=.014):
    """The skin of one hand. w8: weights of the wrist and palm (forearm and hand)."""
    if not _SK: _SK.append(nets(hand, (-.60, -1.60, -1.45), (3.75, 1.60, .60), .058))
    P, Q, N = _SK[0]; pal, fs = hand(P, True); back = N[Q].mean(1)[:, 2] < -.12; ix, T, U = [], [], []; n0 = 0; m = V(SG[S], 1, 1); R = C.rig
    for sd in (0, 1): q = Q[back == bool(sd)]; i = np.unique(q); r = -np.ones(len(P), int); r[i] = np.arange(len(i)); ix.append(i); U.append(np.c_[(np.clip((P[i, 1] + 1.6) / 3.2, .005, .995) + sd) / 2, (P[i, 0] + .65) / 4.45]); T.append(r[q] + n0); n0 += len(i)
    ix = np.concatenate(ix); q = np.vstack(T); X = (WR + P[ix] @ F * k) * m; nn = (N[ix] @ F) * m; T = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); fn = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); T = T if np.sum(fn * nn[T[:, 0]]) > 0 else T[:, ::-1]
    D = np.stack([fs[n] for n, _ in CL]); near = D.argmin(0)[ix]; g = sm(-.02, .10, pal - D.min(0) + .06)[ix]
    def w(X):
        o = {b: v * (1 - g) for b, v in w8(X).items()}; one = np.ones(len(X))
        for i, (n, _) in enumerate(CL):
            c = [R.head[f'{n}a_{S}'], R.head[f'{n}b_{S}'], R.head[f'{n}c_{S}'], R.tail[f'{n}c_{S}']]; u = C.w.poly(X, c); a = (X - c[0]) @ nrm(c[1] - c[0]) / k; q = mixw(mixw(mixw({'hand_' + S: one}, {f'{n}a_{S}': one}, sm(-.12, .14, a)), {f'{n}b_{S}': one}, sm(.72, 1.28, u)), {f'{n}c_{S}': one}, sm(1.72, 2.28, u))
            for b, v in q.items(): o[b] = o.get(b, 0) + v * (near == i) * g
        return o
    return C.add('Hand' + S, X, T, mat, w, np.vstack(U), line, lw, nor=nn, fix=False)
