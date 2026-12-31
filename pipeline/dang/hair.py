# the hair (run inside build.py, after head.py). Places are read off the turntable: front frame 224, left side 280, right side 330, back of the body 109
exec(open(PIPE + '/nam/hair.py').read().split('# ---- the fringe')[0])      # loft, lock, KN, MIR
from scipy.interpolate import CubicSpline
AX = V(0, .35, 1.0)
class Sheet_:
    """A sheet of hair through guide curves from root to tip; locks are cut out of it."""
    def __init__(s, G, n=80): s.G = np.array([even(spline(np.array(g, float), 160), n) for g in G]); s.f = CubicSpline(np.linspace(0, 1, len(G)), s.G); s.n = n
    def __call__(s, u, v):
        u, v = np.broadcast_arrays(np.clip(u, 0, 1), np.clip(v, 0, 1)); A = s.f(u.ravel()); x = v.ravel() * (s.n - 1); i = np.minimum(x.astype(int), s.n - 2); k = np.arange(len(x)); return (A[k, i] * (1 - (x - i))[:, None] + A[k, i + 1] * (x - i)[:, None]).reshape(u.shape + (3,))
    def cut(s, name, u0, w, mat, side=1, v0=0, v1=1, prof=(1, 1, 1, .8, .03), lift=.02, bulge=.05, drift=0., nv=46, nu=9, w8=HEAD, lw=.011, tip=None, sag=0., line='hair', off=.03, thick=.04):
        """One lock round the guide u0, half as wide as w, swelling in its middle and thinning towards its end."""
        t = KN(nv)[:, None]; q = np.linspace(-1, 1, nu)[None]; pr = np.interp(t, KN(len(prof)), prof); P = s(u0 + drift * t ** 2 + q * w * pr, v0 + (v1 - v0) * t); mid = P[:, nu // 2:nu // 2 + 1]; cu = np.clip(u0 + drift * t ** 2, 0, 1); 
        if tip is not None: P = P + (sm(.55, 1, t) ** 1.3)[..., None] * V(*tip)
        P = P + (np.sin(np.pi * t) ** 1.5 * sag)[..., None] * V(0, 0, 1); P = clear(P, off); N = nrm(P - AX - V(0, 0, 0)); wd = np.linalg.norm(P[:, -1] - P[:, 0], axis=1)[:, None]; P = P + N * (lift + bulge * np.minimum(1, wd / .5) * (1 - q ** 2))[..., None]; B = P - N * (thick * np.minimum(1, wd / .2) * np.ones_like(q))[..., None]
        P, B = P * V(side, 1, 1), B * V(side, 1, 1); X = P.reshape(-1, 3); T = tris(grid(nu, nv)); T = outward(X, T, AX); uv = np.stack(np.broadcast_arrays((q + 1) / 2, 1 - t), -1).reshape(-1, 2)
        return C.add(name, np.vstack([X, B.reshape(-1, 3)]), np.vstack([T, T[:, ::-1] + nu * nv]), mat, w8, np.tile(uv, (2, 1)), line, np.tile(np.repeat(lw * np.clip(wd[:, 0] / .15, .3, 1), nu), 2), fix=False)
# ---- the upper half combed back: from the parting down over the temple, above the ear and up again under the bun
SW = Sheet_([
    [(1.22, -1.16, .98), (1.52, -.62, .66), (1.76, -.02, .52), (1.86, .50, .58), (1.78, 1.02, .88), (1.48, 1.50, 1.36), (1.00, 1.80, 1.90), (.55, 1.86, 2.36)],
    [(1.12, -1.28, 1.36), (1.54, -.78, 1.02), (1.84, -.10, .84), (1.94, .48, .88), (1.85, 1.02, 1.16), (1.48, 1.46, 1.62), (.95, 1.72, 2.08), (.48, 1.76, 2.44)],
    [(1.00, -1.36, 1.72), (1.50, -.92, 1.42), (1.84, -.22, 1.18), (1.95, .42, 1.20), (1.84, .98, 1.48), (1.42, 1.38, 1.90), (.88, 1.58, 2.28), (.42, 1.62, 2.54)],
    [(.82, -1.38, 2.02), (1.36, -1.02, 1.84), (1.75, -.32, 1.58), (1.86, .36, 1.58), (1.70, .92, 1.84), (1.26, 1.24, 2.22), (.74, 1.38, 2.56), (.36, 1.42, 2.70)],
    [(.56, -1.34, 2.24), (1.05, -1.00, 2.28), (1.46, -.36, 2.12), (1.58, .30, 2.16), (1.40, .78, 2.40), (.98, 1.05, 2.68), (.56, 1.14, 2.86), (.28, 1.18, 2.92)],
    [(.28, -1.26, 2.34), (.62, -.92, 2.56), (.94, -.34, 2.66), (1.02, .22, 2.72), (.84, .60, 2.86), (.54, .82, 2.98), (.30, .92, 3.04), (.16, .95, 3.06)],
    [(.0, -1.18, 2.38), (.0, -.82, 2.74), (.0, -.34, 2.98), (.0, .16, 3.07), (.0, .46, 3.09), (.0, .66, 3.09), (.0, .82, 3.08), (.0, .90, 3.07)]])
SWS = {}
for s in (1, -1):
    S = 'L' if s > 0 else 'R'; r = np.random.default_rng(5 + s)
    base = SW(KN(52)[None], KN(50)[:, None]); base = clear(base, .015); X = (base * V(s, 1, 1)).reshape(-1, 3); C.add('Sweep' + S, X, outward(X, tris(grid(52, 50)), AX), 'Comb', HEAD, np.stack(np.broadcast_arrays(KN(52)[None], 1 - KN(50)[:, None]), -1).reshape(-1, 2), 'hair', .014, fix=False)
    # locks laid over it. The lower ones are single ropes that overlap like shingles, the upper ones are broad
    for i, (u, w, v0, v1, lf, mt, dr, sag) in enumerate(((.045, .050, .0, .97, .02, 'Rope', .0, .02), (.115, .050, .0, .98, .05, 'RopeB', .02, -.10), (.19, .050, .02, .98, .03, 'Rope', -.02, -.06), (.265, .055, .0, .97, .075, 'RopeB', .02, -.20), (.345, .050, .03, .98, .04, 'Rope', .0, -.08), (.42, .055, .0, .97, .065, 'RopeB', .02, -.16), (.51, .060, .02, .98, .025, 'Broad', 0, 0), (.61, .060, .0, .97, .04, 'Broad', .02, -.05), (.705, .060, .02, .98, .02, 'Broad', 0, 0), (.80, .055, .0, .97, .03, 'Broad', 0, 0), (.89, .050, .0, .98, .02, 'Broad', 0, 0))): SW.cut(f'Sw{i}{S}', u, w, mt, s, v0, v1, (.7, 1, 1, .95, .8, .35), lf, .055 if i < 6 else .03, dr, nv=54, line='hair', lw=.010 if i < 6 else .005, sag=sag)
# ---- the fringe: parted in the middle, an arch on each side that falls forward past the temple and ends in points beside the eye
FR = Sheet_([
    [(-.004, -1.50, 1.66), (.09, -1.66, 1.88), (.26, -1.78, 2.00), (.46, -1.84, 1.93), (.62, -1.85, 1.70), (.76, -1.78, 1.40), (.89, -1.66, 1.06), (1.00, -1.52, .74), (1.08, -1.38, .44), (1.12, -1.28, .18)],
    [(-.004, -1.46, 1.86), (.10, -1.62, 2.04), (.30, -1.74, 2.12), (.54, -1.80, 2.04), (.75, -1.79, 1.78), (.92, -1.68, 1.42), (1.07, -1.50, 1.04), (1.19, -1.30, .70), (1.27, -1.12, .40), (1.31, -1.02, .18)],
    [(-.004, -1.38, 2.06), (.13, -1.52, 2.18), (.36, -1.62, 2.24), (.66, -1.66, 2.13), (.92, -1.60, 1.84), (1.12, -1.46, 1.46), (1.28, -1.24, 1.08), (1.41, -1.00, .76), (1.49, -.82, .50), (1.53, -.72, .32)],
    [(-.004, -1.26, 2.22), (.16, -1.36, 2.31), (.44, -1.42, 2.34), (.80, -1.42, 2.20), (1.10, -1.33, 1.90), (1.33, -1.13, 1.52), (1.50, -.86, 1.16), (1.62, -.56, .88), (1.70, -.32, .70), (1.74, -.16, .60)]])
for s in (1, -1):
    S = 'L' if s > 0 else 'R'; b = .86; base = FR(KN(30)[None], KN(46)[:, None] * np.interp(KN(30), [0, .3, .7, 1], [.62, .74, .84, .92])[None]); X = (clear(base, .03) * V(s, 1, 1)).reshape(-1, 3); T = outward(X, tris(grid(30, 46)), AX); uv = np.stack(np.broadcast_arrays(KN(30)[None], 1 - .75 * KN(46)[:, None]), -1).reshape(-1, 2); Y = X - nrm(X - AX) * .05; C.add('Fringe' + S, np.vstack([X, Y]), np.vstack([T, T[:, ::-1] + len(X)]), 'Lock0', HEAD, np.tile(uv, (2, 1)), 'hair', .012, fix=False)
    for i, (u, w, v1, lf, dr, tip) in enumerate(((.07, .13, .86 if s > 0 else .80, .03, .04, (0, 0, -.05)), (.27, .17, 1.0, .055, .03, (.02, 0, -.16)), (.50, .15, .90, .03, .0, (0, -.02, -.05)), (.70, .17, 1.0, .055, .02, (.04, .04, -.22)), (.90, .13, 1.0, .035, .02, (.06, .20, -.10)))): FR.cut(f'Fr{i}{S}', u, w, f'Lock{i % 3}', s, .0, v1, (.55, .9, 1, 1, .95, .7, .02), lf, .05, dr, tip=tip, nv=50, lw=.010)
    # thin strands across the brow, beside the eye and in front of the ear
    skm = lambda x, z, o: float(skin(min(x, 1.18), z)) - o
    A = [(.80, -1.84, 1.45), (.90, skm(.90, 1.05, .24), 1.05), (.98, skm(.98, .60, .22), .60), (1.03, skm(1.03, .15, .20), .15), (1.02, skm(1.02, -.2, .20), -.20), (.90, skm(.9, -.48, .18), -.48)] if s > 0 else [(.82, -1.84, 1.40), (.93, skm(.93, 1.0, .24), 1.0), (.99, skm(.99, .55, .22), .55), (1.02, skm(1.02, .1, .20), .10), (1.00, skm(1.0, -.22, .20), -.22), (.94, skm(.94, -.42, .18), -.42)]
    lock('Eye1' + S, MIR(A, s), .044, .02, V(0, -1, 0), 'Wisp', [.4, 1, 1, .8, .5, .04], n=40, k=6, lw=.007)
    lock('Eye2' + S, MIR([(1.05, -1.40, .80), (1.12, skm(1.12, .35, .16), .35), (1.16, -1.06, -.05), (1.13, skm(1.13, -.35, .16), -.35)], s), .024, .012, V(0, -1, 0), 'Wisp', [.4, 1, .8, .04], n=26, k=5, lw=.005)
    for i, (L, w) in enumerate((([(1.52, -.70, .62), (1.62, -.42, .24), (1.70, -.12, .08), (1.80, .22, .12), (1.86, .48, .32)], .032), ([(1.50, -.62, .50), (1.56, -.30, .20), (1.60, -.05, -.05), (1.58, .06, -.40), (1.52, .02, -.72), (1.44, -.12, -.92)], .030), ([(1.40, -.86, .50), (1.38, -.72, .10), (1.36, -.52, -.12), (1.40, -.30, -.18)], .024), ([(1.58, -.42, .60), (1.60, -.30, .22), (1.62, -.24, -.06)], .050))): lock(f'Ear{i}{S}', MIR(L, s), w, .016, nrm(V(s * .9, -.4, 0)), 'Wisp', [.4, 1, .9, .6, .04], n=30, k=5, lw=.006)
    # ---- the long thin lock in front of the ear
    c_ = V(s, 1, 1) * spline([(1.30, -1.02, 1.00), (1.38, -.92, .55), (1.42, -.82, .0), (1.43, -.80, -.7), (1.42, -.90, -1.5), (1.44, -1.00, -2.3), (1.48, -1.16, -3.1), (1.50, -1.32, -3.8)], 60); R.chain('front_' + S, [c_[i] for i in (10, 24, 40, 59)], HEAD, kind='lock'); w8 = W.chain('front_' + S, (.1, .9), W.one(HEAD)); q = KN(60)
    for j, (o, w, e_, k0) in enumerate(((0, .085, 1.0, 0), (.06, .045, .88, .05), (-.07, .035, .72, .08))): d_ = spline(c_[int(k0 * 59):int(e_ * 59) + 1], 50) + np.outer(KN(50) ** 1.5, V(o * .8, o, 0)) + V(0, o * .5, 0); lock(f'Long{j}{S}', d_, w, .035, nrm(V(s * .75, -.65, 0)), 'Side', [.4, .9, 1, 1, .85, .55, .03], w8=w8, n=50, k=6, lw=.009)
# ---- the lower half falls free behind
ZB = [2.45, 2.0, 1.5, 1.0, .3, -.5, -1.2, -2.2, -3.4, -4.8, -6.0, -7.4]; HX = [.55, 1.05, 1.42, 1.62, 1.70, 1.78, 1.88, 2.06, 2.12, 1.98, 1.66, 1.1]; YF = [1.55, 1.35, 1.05, .86, .78, .92, 1.08, 1.36, 1.70, 2.0, 2.1, 2.1]; YB = [1.80, 2.02, 2.20, 2.32, 2.46, 2.66, 2.84, 3.02, 3.06, 2.94, 2.72, 2.4]
def shell(a, z, o=0.): hx_, yf_, yb_ = [mono(-np.asarray(z, float).ravel(), [-q for q in ZB], v).reshape(np.shape(z)) for v in (HX, YF, YB)]; return np.stack([(hx_ + o) * np.sign(a) * np.abs(np.sin(a)) ** .78, yf_ + (yb_ - yf_ + o) * np.maximum(0, np.cos(a)) ** .85, z], -1)
def wave(z): return sm(-.6, -2.6, z)      # how far the curls have set in
BK = shell(np.zeros(60), np.linspace(1.2, -7.0, 60)) - V(0, .2, 0); R.chain('back', [BK[i] for i in (0, 12, 24, 36, 48, 59)], HEAD, kind='lock'); bw = W.chain('back', (.1, .9), W.one(HEAD))
nu, nv = 97, 60; a_ = np.linspace(-1, 1, nu) + 1e-6; vv = KN(nv)[:, None]; z0_ = np.interp(np.abs(a_), [0, .3, .6, .85, 1], [2.42, 2.25, 1.60, 1.0, .75])[None]; saw = np.abs((a_ * 6.5 % 1) - .5) * 2; ln = -5.2 - .9 * (1 - np.abs(a_)) + 1.0 * saw; Z = z0_ + (ln[None] - z0_) * vv; A = np.broadcast_to(a_[None] * np.pi / 2, Z.shape); P = shell(A + .05 * np.sin(Z * 2.4 + a_ * 5) * wave(Z), Z); P = clear(P, -.03); k = np.abs(np.cos(a_ * np.pi * 7.5 + .8 * np.sin(a_ * 9))) ** .5 - .6; P = P + nrm(P * V(1, 1, 0) - V(0, .8, 0)) * (.07 * k[None] * sm(.02, .2, vv))[..., None]; X = P.reshape(-1, 3); T = outward(X, tris(grid(nu, nv)), V(0, 1.0, -2)); uv = np.stack(np.broadcast_arrays((a_[None] + 1) / 2, 1 - vv), -1).reshape(-1, 2)
C.add('Back', X, T, 'Back', bw, uv, 'hair', .016, fix=False); Y = X - nrm(X * V(1, 1, 0) - V(0, 1.0, 0)) * .14; C.add('BackIn', Y, T[:, ::-1], 'BackIn', bw, uv, None, 0, fix=False)
def fall(name, a, w, e_, z0=None, amp=.10, ph=0., o=.05, th=.09, mat='BackL', n=70, w8=None):
    """One wavy lock of the back hair at the angle a, curling more and more towards its end."""
    q = KN(n); z = (float(np.interp(abs(a), [0, 30, 60, 80, 95], [2.30, 2.05, 1.40, .90, .62])) if z0 is None else z0) * (1 - q) + e_ * q; k = wave(z); c_ = shell(np.radians(a) + amp * .62 * np.sin(z * 2.5 + ph) * k, z, o); n_ = nrm(c_ * V(1, 1, 0) - V(0, .8, 0)); c_ = clear(c_, .05) + n_ * (amp * 1.1 * np.cos(z * 2.5 + ph) * k + .10 * k)[:, None]; P_, F_, uv_ = strand(c_, w, th, n_, np.interp(q, [0, .06, .2, .5, .75, .9, 1], [.05, .5, .9, 1, .85, .5, .02]), 8, .5); return C.add(name, P_, F_, mat, w8 or bw, np.c_[uv_[:, 0], 1 - uv_[:, 1]], 'hair', .012)
for i, (a, w_, e_) in enumerate(((-86, .20, -5.0), (-72, .27, -6.2), (-54, .30, -5.6), (-37, .30, -6.8), (-19, .30, -6.2), (-2, .32, -7.1), (15, .30, -6.3), (33, .30, -6.8), (51, .29, -5.6), (69, .24, -6.0), (-63, .13, -6.9), (-28, .13, -7.3), (7, .13, -7.4), (24, .12, -7.2), (45, .12, -6.9), (-94, .10, -4.2))): fall(f'Fall{i}', a, w_, e_, mat=('BackL', 'BackM', 'BackN')[i * 2 % 3], amp=.13 + .03 * (i % 3), ph=i * 1.9, o=.05 + .03 * (i % 2))
for i, (a, w_, e_, z0, am) in enumerate(((-88, .035, -3.4, .9, .30), (-76, .040, -4.6, 1.0, .34), (88, .032, -2.6, .9, .30), (74, .038, -4.4, 1.1, .34), (40, .030, -6.0, 1.6, .26), (-40, .030, -5.8, 1.6, .26))): fall(f'Loose{i}', a, w_, e_, z0, am, i * 1.3, .10, .025, 'Wisp', 80)
# small loops that slip out over the ear
for s in (1, -1):
    for i, L in enumerate(([(1.80, .1, 1.35), (2.02, .22, 1.30), (2.12, .3, 1.05), (2.02, .36, .80)], [(1.86, .15, .85), (2.08, .3, .62), (2.16, .42, .35), (2.04, .5, .10), (1.86, .5, .12)], [(1.80, .55, .75), (2.02, .72, .2), (2.10, .85, -.35), (2.02, .9, -.85), (1.90, .9, -1.1)])[:3 if s < 0 else 2]): lock(f'Curl{i}{s}', MIR(L, s), .026, .016, nrm(V(s * .3, -1, .1)), 'Wisp', [.3, 1, 1, .8, .04], n=30, k=5, lw=.006)
for i, a in enumerate([x * s + 360 * (s < 0) for s in (1, -1) for x in np.arange(104, 180, 4)]):      # fine hair at the nape
    h2 = (i * .377) % 1; e = float(EDGE(a)); p0, p1 = cap(a, e + .20, -.10), cap(a, e + .02, -.05); d = nrm(V(p1[0] * .10, -.55 + .7 * ((i * .71) % 1), -1)); ln_ = .08 + .22 * h2; lock(f'Nape{i}', [p0, p1, p1 + d * ln_ * .55, p1 + d * ln_ + V(0, .05, -.05)], .026, .008, nrm(p1 - V(0, YC, p1[2])), 'Wisp', [.2, .9, .8, .45, .03], n=10, k=5, line=None, lw=0)
# ---- the thick plait: the hair behind her left ear gathers and comes forward over the shoulder
PC = even(spline([(1.42, 1.22, 1.35), (1.72, 1.08, .55), (1.88, .94, -.2), (1.98, .74, -.9), (2.08, .44, -1.6), (2.14, .02, -2.4), (2.18, -.46, -3.2), (2.22, -.86, -4.0), (2.27, -1.12, -4.9), (2.30, -1.22, -5.9), (2.30, -1.20, -6.9), (2.30, -1.12, -7.9)], 200), 200); R.chain('plait', [PC[i] for i in (36, 68, 98, 127, 155, 199)], HEAD, kind='lock'); pw = W.chain('plait', (.1, .9), W.one(HEAD))
pt = nrm(np.gradient(PC, axis=0)); po = nrm(V(.28, -1, .25) * np.ones((200, 1))); po = nrm(po - pt * np.sum(po * pt, 1, keepdims=True)); ps = np.cross(pt, po); ps *= np.sign(ps[60, 0]); q = KN(200); PQ = lambda k, A_: np.stack([np.interp(k, q, A_[:, i]) for i in range(3)], 1)
for i, (o, w, dy, e) in enumerate(((-.30, .30, .0, .34), (.02, .36, -.10, .36), (.40, .34, .05, .35), (-.05, .24, .30, .36), (.22, .20, .32, .34), (.12, .10, -.20, .33))):      # the hair on its way to the plait
    k = KN(46) * e; c_ = PQ(k, PC) + PQ(k, ps) * (o * np.interp(k, [0, .1, .24, e], [.9, 1.15, 1.0, .35]))[:, None] + PQ(k, po) * (-dy * np.interp(k, [0, .2, e], [1, 1, .4]))[:, None]; lock(f'Feed{i}', c_, w, .16, PQ(k, po) + PQ(k, ps) * o * 1.6, ('BackL', 'BackN', 'BackM')[i % 3], [.10, .6, 1, .95, .55], w8=pw, n=46, k=8, lw=.012)
k = np.linspace(.255, .90, 230); ww = np.interp(k, [.255, .31, .42, .6, .8, .90], [.50, .72, .78, .70, .52, .28]); c0, s0, o0 = PQ(k, PC), PQ(k, ps), PQ(k, po); TURN = 2.7
for i in range(3):
    a = (k - k[0]) / (k[-1] - k[0]) * 2 * np.pi * TURN + i * 2 * np.pi / 3; c_ = c0 + s0 * (np.sin(a) * ww * .50)[:, None] + o0 * (np.sin(2 * a) * ww * .27)[:, None]; tg = nrm(np.gradient(c_, axis=0)); fat = 1 + .14 * np.abs(np.sin(a)); C.tube(f'Plait{i}', c_, ww * .50 * fat, ww * .36 * fat, 'Plait', pw, 14, side=nrm(np.cross(tg, o0)), line='hair', lw=.014)
for i, (o, d_, l_, w) in enumerate(((-.10, .02, .97, .13), (.09, .03, 1.0, .14), (0, -.08, .99, .15), (.0, .10, .96, .12))): k = np.linspace(.885, l_, 24); c_ = PQ(k, PC) + PQ(k, ps) * (o * np.interp(KN(24), [0, .4, 1], [.4, 1.3, .8]))[:, None] - PQ(k, po) * d_; lock(f'Tuft{i}', c_, w, .09, po[-1] * (1 if d_ < .05 else -1), 'BackL', [.6, 1, .9, .6, .03], w8=pw, n=24, k=7)
c_ = PQ(np.linspace(.885, .915, 8), PC); C.tube('PlaitTie', c_, [.19, .21, .21, .19], [.17, .19, .19, .17], 'Silver', pw, 18, side=ps[180], line='dark', lw=.010)
# jade beads on a cord down the front of the plait
k = np.linspace(.335, .875, 60); bw_ = np.interp(k, [.255, .31, .42, .6, .8, .90], [.50, .72, .78, .70, .52, .28]); BL = PQ(k, PC) + PQ(k, po) * (bw_ * .62)[:, None] + PQ(k, ps) * (-.10 + .06 * np.sin(k * 30))[:, None]; C.tube('Cord', BL, .018, .018, 'Cord', pw, 6); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(BL, axis=0), axis=1))]; at = 0.
for i in range(40):
    r_ = (.150, .125, .090, 0, .155, .150, .085)[i % 7] * np.interp(at / L_[-1], [0, 1], [1.05, .85]); g = .20 if r_ == 0 else r_
    if at + 2 * g > L_[-1]: break
    if r_: C.ball(f'Bead{i}', V(*[np.interp(at + r_, L_, BL[:, j]) for j in range(3)]) + V(0, 0, 0), r_, 'Jade', pw, 16, 11, line='jade', lw=.010)
    at += 2 * g - .01
# ---- the bun: broad loops one behind the other over a coil that lies round its foot
def ring_(name, c, ax, up, ra, rb, w, th, mat='Bun', a0=0, a1=360, n=72, prof=None, tw=0.):
    """A loop of hair: centre, its two directions with their radii, half its width across the loop and its thickness."""
    ax = nrm(V(*ax)); up = nrm(V(*up) - ax * np.dot(V(*up), ax)); nn = np.cross(ax, up); g = np.radians(np.linspace(a0, a1, n)); o = np.outer(np.cos(g) * ra, ax) + np.outer(np.sin(g) * rb, up); c_ = V(*c) + o + np.outer(tw * np.sin(g / 2), nn); pr = np.interp(KN(n), KN(len(prof)), prof) if prof else np.ones(n); rd = nrm(np.outer(np.cos(g) / ra, ax) + np.outer(np.sin(g) / rb, up)); t_ = np.linspace(0, 2 * np.pi, 19); rib = 1 + .05 * np.cos(t_ * 7)
    P = c_[:, None] + nn * (np.cos(t_)[None] * w * pr[:, None])[..., None] + rd[:, None] * (np.sin(t_)[None] * th * pr[:, None] * rib)[..., None]; X = P.reshape(-1, 3); T = tris(grid(19, n)); ce = np.repeat(c_, 19, 0); fn = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); T = T if np.sum(fn * (X[T].mean(1) - ce[T[:, 0]])) > 0 else T[:, ::-1]
    return C.add(name, X, T, mat, HEAD, np.stack(np.broadcast_arrays((t_ / 2 / np.pi)[None], 1 - KN(n)[:, None]), -1).reshape(-1, 2), 'hair', .014, fix=False)
C.ball('BunCore', V(.02, 1.50, 3.22), V(.60, .52, .62), 'HairIn', HEAD, 20, 12)
C.ball('BunBack', V(.02, 1.86, 3.36), V(.36, .30, .58), 'Bun', HEAD, 26, 16, line='hair', lw=.012)
ring_('BunCoil', (.02, 1.45, 2.80), (1, 0, 0), (0, 1, -.12), .56, .54, .27, .28, a0=-90, a1=270)
ring_('BunA', (-.16, .96, 3.52), (1, .08, 0), (0, .14, 1), .47, .40, .29, .26, a0=-80, a1=275)
ring_('BunB', (.50, 1.42, 3.46), (.30, 1, 0), (.10, 0, 1), .47, .42, .32, .25, a0=-85, a1=270)
ring_('BunC', (-.46, 1.56, 3.42), (-.24, 1, 0), (-.10, 0, 1), .46, .42, .32, .25, a0=-85, a1=270)
for i, (c, ax, ra, rb, a0, a1) in enumerate((((-.62, 1.0, 3.62), (1, .1, 0), .40, .44, 80, 270), ((.62, 1.35, 3.62), (1, .2, 0), .40, .44, 90, -90), ((-.70, 1.3, 3.16), (1, 0, 0), .34, .30, 70, 290), ((.80, 1.4, 3.2), (1, 0, 0), .32, .34, 100, -80), ((.1, 1.9, 3.7), (.4, .9, 0), .36, .42, 120, -70))): ring_(f'BunWisp{i}', c, ax, (0, 0, 1), ra, rb, .022, .016, 'Wisp', a0, a1, 30, (.3, 1, 1, .8, .1))
# ---- the silver band round the foot of the bun: high in front like a small crown, narrow behind
g = np.linspace(0, 2 * np.pi, 97); hgt = .02 + .15 * np.clip(np.cos(g), 0, 1) ** .7 * sm(-.05, .5, np.cos(g)) + .05 * np.clip(-np.cos(g), 0, 1); bx, by = (.80 - .10 * (1 - np.abs(np.cos(g)))) * np.sin(g), 1.40 - np.where(np.cos(g) > 0, .98, .86) * np.cos(g); bz = 2.76 + .34 * np.clip(np.cos(g), 0, 1) ** 1.3 + .24 * np.clip(-np.cos(g), 0, 1) ** 1.2; wob = .025 * np.cos(g * 11) * sm(.2, .6, np.cos(g)); ro = nrm(np.c_[np.sin(g), -np.cos(g), 0 * g]); ce = np.c_[bx, by, bz]; t_ = np.linspace(0, 2 * np.pi, 13); P = ce[:, None] + ro[:, None] * (np.sin(t_)[None] * .055)[..., None] + (nrm(V(0, 0, 1) + ro * .0)[:, None]) * (np.cos(t_)[None] * (hgt + wob * .5)[:, None])[..., None]; X = P.reshape(-1, 3); T = tris(grid(13, 97)); fn = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); T = T if np.sum(fn * (X[T].mean(1) - np.repeat(ce, 13, 0)[T[:, 0]])) > 0 else T[:, ::-1]
C.add('Band', X, T, 'SilverPic', HEAD, np.stack(np.broadcast_arrays((g / 2 / np.pi)[:, None], (.5 + .5 * np.cos(t_))[None]), -1).reshape(-1, 2), 'dark', .012, fix=False)
def on_band(a, h, o=.06): return V(np.interp(a, g, bx), np.interp(a, g, by), np.interp(a, g, bz)) + V(math.sin(a), -math.cos(a), 0) * o + V(0, 0, h * np.interp(a, g, hgt))
for s in (1, -1):
    for i, (a0, h0, r0, turn) in enumerate(((.24, .10, .12, 1), (.52, .25, .11, -1), (.82, .05, .09, 1), (1.12, .1, .06, -1))):
        th_ = np.linspace(0, 1.6 * 2 * np.pi, 40); rr = r0 * (1 - .75 * KN(40)); C.tube(f'Scroll{i}{s}', np.array([on_band((s * (a0 + rr[j] * np.cos(th_[j]) * 1.1)) % (2 * np.pi), h0 + turn * rr[j] * np.sin(th_[j]) * 6) for j in range(40)]), [.018, .026, .024, .016], [.018, .026, .024, .016], 'Silver', HEAD, 7, line='dark', lw=.006)
    C.tube(f'Crest{s}', np.array([on_band((s * a) % (2 * np.pi), 1.0 + .22 * abs(math.sin(a * 5.2)), .02) for a in np.linspace(.02, 1.35, 40)]), [.034, .034, .024, .012], [.034, .034, .024, .012], 'Silver', HEAD, 8, line='dark', lw=.008)
C.ball('Boss', on_band(0, .15, .05), V(.13, .05, .11), 'Silver', HEAD, 16, 10, line='dark', lw=.008); C.ball('BossIn', on_band(0, .15, .095), V(.065, .035, .055), 'Silver', HEAD, 12, 8, line='dark', lw=.006)
# ---- five long needles
for i, (p0, p1) in enumerate((((.35, 1.35, 3.12), (2.20, 2.10, 3.92)), ((.30, 1.45, 2.92), (2.68, 2.05, 3.14)), ((.40, 1.20, 2.86), (2.72, 2.08, 1.98)), ((-.30, 1.35, 2.92), (-2.42, 1.42, 3.44)), ((-.30, 1.30, 2.86), (-2.86, 1.46, 2.02)))):
    p0, p1 = V(*p0), V(*p1); d = nrm(p1 - p0); L = np.linalg.norm(p1 - p0); sd = nrm(np.cross(d, V(0, -1, 0))); at = lambda q_: p0 + d * (L - q_)
    C.tube(f'Pin{i}', np.array([at(L), at(.52)]), .036, .036, 'Silver', HEAD, 10, side=sd, line='dark', lw=.010)
    C.tube(f'PinNeck{i}', np.array([at(x) for x in (.60, .58, .55, .52, .50, .47, .44, .42)]), [.040, .062, .066, .044, .044, .066, .060, .040], [.040, .062, .066, .044, .044, .066, .060, .040], 'Silver', HEAD, 12, side=sd, line='dark', lw=.009)
    for nm, x0, x1, r0, r1 in (('A', .43, .27, .046, .100), ('B', .27, .0, .100, .004)):      # the head: a flat four-sided spear point with hard edges
        E = [(np.cos(t) * sd + np.sin(t) * .62 * np.cross(d, sd)) for t in np.arange(4) * np.pi / 2]; X = np.array([p for j in range(4) for p in (at(x0) + E[j] * r0, at(x0) + E[(j + 1) % 4] * r0, at(x1) + E[(j + 1) % 4] * r1, at(x1) + E[j] * r1)]); C.add(f'PinTip{nm}{i}', X, tris([(4 * j, 4 * j + 1, 4 * j + 2, 4 * j + 3) for j in range(4)]), 'Silver', HEAD, None, 'dark', .010, centre=at((x0 + x1) / 2))
