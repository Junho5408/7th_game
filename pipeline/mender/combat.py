"""The mender's blows. They are written in real seconds: hardly any wind-up, one or two pictures for the blow, a held breath on it, and always
the whole body: she drops to the floor, turns right round, goes over in the air. A pose may add to those of moves.py:
  tum=(pitch, roll, yaw)  the whole figure turned as one piece round `tc`, any number of degrees        up=(x,y,z)  the whole figure carried off
  go   how far she has come (the game moves her by it: marks['go'])     footL/footR stand in the world of the first picture while fw = 1
  gp   the right fist in the rest coordinates of the chest    dw, dn  where the point and the flat of the blade look in the world
  pal, palw   a place in the world where the left palm lies, and how much it does      spin  turns of the spear in the open hand, round `sax` (world), degrees"""
from kit import *; from motion import euler, rot, quat, twobone; from moves import unquat; import math, os, capture
H0 = V(0, -.3, -9.5); FLOOR = -27.45
def install(A):
    base = dict(tum=(0, 0, 0), up=(0, 0, 0), tc=(0, 0, -9.5), go=0, fw=1, dw=(0, -1, 0), dn=(0, 0, 1), pal=(0, 0, 0), palw=0, spin=0, sax=(0, -1, 0)); A.base.update({k: np.atleast_1d(np.array(v, float)) for k, v in base.items()})
    old = type(A).solve
    def solve(A, p):
        r, t = old(A, p); T = p.get('tum') if isinstance(p, dict) else None
        if T is None or 'raw' not in p: return r, t
        R = euler(T); c = np.asarray(p['tc'], float); at = H0 + t; at = c + R @ (at - c) + p['up']; r = dict(r); r['hips'] = R @ r['hips']; a = float(np.atleast_1d(p['spin'])[0])
        if abs(a) > 1e-3:      # the shaft goes round in the open hand
            M, _ = A.trunk({k: np.atleast_1d(np.asarray(v, float)) for k, v in {**A.base, **p}.items()}); ax = nrm(M.T @ R.T @ np.asarray(p['sax'], float)); G3 = A.R3; r['spear'] = G3.T @ rot(ax, a) @ G3 @ r['spear']; gr = float(np.atleast_1d(p['gr'])[0]); d0 = A.dir3; d1 = rot(ax, a) @ d0; A.slip = A.slip + G3.T @ ((d0 - d1) * gr)
        return r, at - H0
    type(A).solve = solve      # for every clip that follows; poses without `raw` go through unchanged
def guard(A, bt):
    p = {k: np.atleast_1d(np.asarray(v, float)) for k, v in {**A.base, **bt}.items()}; M, o = A.trunk(p); hc = A.R.head['chest']; return dict(bt, raw=1, gw=1, gm=0, gp=M.T @ (p['gp'] + p['move'] * p['gm'][0] - o) + hc, dw=p['gd'], dn=p['gn'])
def world(A, f):
    """Turns the keys that stand in the world into the terms of the figure."""
    hc = A.R.head['chest']
    def g(t):
        o = f(t); R = euler(o['tum']); c = o['tc']; fw = float(o['fw'][0]); go = V(0, float(o['go'][0]), 0); inv = lambda x: c + R.T @ (np.asarray(x, float) + go - o['up'] - c)
        for S in 'LR': o['foot' + S] = o['foot' + S] * (1 - fw) + inv(o['foot' + S]) * fw; o['fp' + S] = o['fp' + S] - np.array([0., o['tum'][2] * fw]); o['kn' + S] = o['kn' + S] * (1 - fw) + rot((0, 0, 1), -o['tum'][2]) @ o['kn' + S] * fw
        y = float(o['tum'][2]); w = sm(80., 140., abs((y + 180) % 360 - 180)) * fw
        if w > 0:
            for S in 'LR': o['kn' + S] = nrm(nrm(o['kn' + S]) * (1 - w) + w * nrm(rot((0, 0, 1), float(o['fp' + S][1])) @ V(0, -1, 0) + V(0, 0, .1)))      # the knees go with the feet while she turns right round
        M, q = A.trunk(o); o['gd'] = M.T @ R.T @ nrm(o['dw']); n = M.T @ R.T @ nrm(o['dn']); o['gn'] = n if abs(n @ o['gd']) < .97 else np.cross(o['gd'], V(.3, .9, .2)); o['gw'] = V(1.)[:1]; w = float(np.clip(o['palw'][0], 0, 1)); w = w * w * (3 - 2 * w)
        if w > 0: a = M.T @ (inv(o['pal']) - q) + hc; o['armL'] = o['armL'] * (1 - w) + a * w; o['hdL'] = nrm(nrm(o['hdL']) * (1 - w) + w * (M.T @ R.T @ nrm(V(.35, -1, -.1)))); o['hnL'] = nrm(nrm(o['hnL']) * (1 - w) + w * (M.T @ R.T @ V(0, 0, 1.)))
        clear(A, o); o['raw'] = V(1.)[:1]; return o
    return g
def follow(g, D, rate=240):
    """No part arrives alone: the chest comes a moment after the hips, the head and the free arm later still, and they swing a little past before they rest."""
    T = np.arange(0, D + .02, 1 / rate); P = [g(t) for t in T]; Y = {}; h = 1 / rate
    for ks, hz, z in ((('chest',), 12., .74), (('neck', 'head'), 8., .62), (('armL', 'elbL', 'hdL', 'hnL'), 7., .60), (('curlL',), 5., .70)):
        for k in ks:
            X = np.array([nrm(p[k]) if k[:2] in ('hd', 'hn') else p[k] for p in P], float); y, v = X[0].copy(), X[0] * 0; w = 2 * math.pi * hz; O = [y.copy()]
            for x in X[1:]: v += h * (w * w * (x - y) - 2 * z * w * v); y = y + h * v; O.append(y.copy())
            Y[k] = np.array(O)
    def f(t):
        o = g(t); w = float(np.clip(o['palw'][0], 0, 1)); w = w * w * (3 - 2 * w); O = dict(o)
        for k, y in Y.items(): x = np.array([np.interp(t, T, y[:, j]) for j in range(y.shape[1])]); O[k] = x * (1 - w) + o[k] * w if k in ('armL', 'elbL', 'hdL', 'hnL') else x      # a palm on the floor stays where it is
        return O
    return f
def nearest(a, b, c, d):      # of two lines: the way from the second to the first where they come closest
    U = np.linspace(0, 1, 27)[:, None, None]; W = np.linspace(0, 1, 11)[None, :, None]; q = (a + (b - a) * U) - (c + (d - c) * W); n = np.linalg.norm(q, axis=2); i = np.unravel_index(n.argmin(), n.shape); return q[i], n[i]
def clear(A, o):
    """The shaft goes round her, not through her: where it would touch the trunk, the head or a thigh, the fist gives way."""
    h = A.R.head; M, q = A.trunk(o); hc = h['chest']; H = euler(o['hips']); toC = lambda x: M.T @ (x - q) + hc; hp = h['hips'] + o['move']; L = [(toC(hp), h['neck'], 2.5), (h['neck'], h['head'] + V(0, 0, 3.4), 3.0)]
    for S in 'LR': HJ, KN, AN = A.L[S][3:]; a = H @ (HJ - h['hips']) + hp; k, _, _ = twobone(a, o['foot' + S], np.linalg.norm(KN - HJ), np.linalg.norm(AN - KN), o['kn' + S]); L.append((toC(a), toC(k), 1.7))
    gp = np.array(o['gp'], float); d = nrm(o['gd']); gr = float(o['gr'][0])
    for _ in range(4):
        for a, b, r in L:
            c0 = gp - d * gr; v, n = nearest(c0 - d * 10.5, c0 + d * 16.5, a, b)
            if n < r: v = nrm(v if n > .3 else V(-1, -.5, 0)); gp = gp + v * (r - n) * .8
        for a, b, r in L[:2]:      # the crescent at the butt is as wide as her face
            c0 = gp - d * gr; v, n = nearest(c0 - d * 11, c0 - d * 8.6, a, b)
            if n < r + 1.6: v = nrm(v if n > .3 else V(-1, -.5, 0)); gp = gp + v * (r + 1.6 - n) * .7
    o['gp'] = gp
def unspike(A, name, G=1.35):
    """A hand that turns over between two pictures is given its neighbours for it; the spear keeps its place and its direction."""
    C = A.C.anims[name]; Q = C['q']; n = len(C['t']); k = np.exp(-.5 * (np.arange(-4, 5) / G) ** 2); k /= k.sum(); m = lambda q: unquat(q / np.linalg.norm(q))
    old = [m(Q['clavicle_R'][i]) @ m(Q['upperarm_R'][i]) @ m(Q['forearm_R'][i]) @ m(Q['hand_R'][i]) for i in range(n)]; told = []
    for S in 'LR':
        W = np.zeros(n)
        for b in ('upperarm_', 'forearm_', 'hand_'):
            q = Q[b + S]; w = np.r_[0, 2 * np.degrees(np.arccos(np.clip(np.abs((q[1:] * q[:-1]).sum(1)), 0, 1)))]
            for i in range(1, n):
                e = max(w[max(0, i - 1)], w[min(n - 1, i + 1)])
                if w[i] > 26 and w[i] > 1.7 * e or w[i] > 75: W[max(0, i - 3):i + 3] = 1
        if W.max() == 0: continue
        told.append(f'{S}{int(W.sum())}'); W = np.convolve(np.pad(W, 4, 'edge'), np.ones(3) / 3, 'same')[4:-4]
        for b in ('upperarm_', 'forearm_', 'hand_'):
            q = np.array(Q[b + S])
            for _ in range(2):
                a = np.pad(q, ((4, 4), (0, 0)), 'edge'); f = np.stack([np.convolve(a[:, j], k, 'valid') for j in range(4)], 1); q = q * (1 - W[:, None]) + f * W[:, None]; q /= np.linalg.norm(q, axis=1, keepdims=True)
            Q[b + S] = q
    for S in 'LR':      # and a knee that would change sides at once
        W = np.zeros(n); B = ('thigh_', 'shin_', 'foot_')
        for b in B:
            q = Q[b + S]; w = np.r_[0, 2 * np.degrees(np.arccos(np.clip(np.abs((q[1:] * q[:-1]).sum(1)), 0, 1)))]
            for i in range(1, n):
                if w[i] > 50 and w[i] > 1.8 * max(w[i - 1], w[min(n - 1, i + 1)]): W[max(0, i - 2):i + 2] = 1
        if W.max() == 0: continue
        told.append(f'leg{S}{int(W.sum())}'); W = np.convolve(np.pad(W, 1, 'edge'), np.ones(3) / 3, 'valid')
        for b in B: q = np.array(Q[b + S]); a = np.pad(q, ((4, 4), (0, 0)), 'edge'); f = np.stack([np.convolve(a[:, j], k, 'valid') for j in range(4)], 1); q = q * (1 - W[:, None]) + f * W[:, None]; Q[b + S] = q / np.linalg.norm(q, axis=1, keepdims=True)
    x = C['x']['spear']; sp = []
    for i in range(n): N = m(Q['clavicle_R'][i]) @ m(Q['upperarm_R'][i]) @ m(Q['forearm_R'][i]) @ m(Q['hand_R'][i]); D = N.T @ old[i]; x[i] = D @ (x[i] + A.rest) - A.rest; sp.append(quat(D @ m(Q['spear'][i])))
    sp = np.array(sp)
    for i in range(1, n):
        if sp[i] @ sp[i - 1] < 0: sp[i] = -sp[i]
    Q['spear'] = sp; print(f'{name:11s} smoothed', *told)
def make(A, bt, G, easywrist, stepping):
    install(A); g0 = guard(A, bt); A.fps = 60
    fists = {}
    def clip(name, K, hold, **m):
        K = [(t, {**({} if i else {'raw': 1}), **p}) for i, (t, p) in enumerate(K)]; D = K[-1][0]; g = A.keys(K); tak = m.pop('taken', 0); f = world(A, g if tak else follow(g, D)); n = int(D * 60) + 1
        t0 = 0
        if name == 'Star':      # it grows out of the crouch of the other clip: the fist holds the shaft just as it did there
            t0, f1, h0 = .0775, f, np.asarray(fists['Clockwork'](.31)['hdR'], float); f = lambda t: {**f1(t), 'hdR': h0} if t <= t0 + 1e-6 else f1(t)
        g1 = fists[name] = easywrist(A, f, t0, hold, n=int(hold * 44), soft=.5)
        A.clip(name, D, g1, marks=dict(m, go=[[round(i / 60, 4), round(float(g(i / 60)['go'][0]), 3)] for i in range(n)])); unspike(A, name)
    f = lambda x, y, z=0: (x, y, G + z)
    lf = dict(lw=0, curlL=(26, 14, 8), elbL=(1, .3, -.2))
    # ------------------------------------------------ 1: she swings her back to the foe, one long step, and the point comes down slantwise from behind her
    end1 = dict(tum=(0, 0, 18), move=(0, -.6, -8.0), hips=(20, 0, -4), spine=(10, 0, 4), chest=(10, 0, 8), neck=(-8, 0, -6), head=(-14, 0, -14), gp=(2.6, -6.6, -7.2), dw=(.84, .44, -.36), dn=(.3, .5, .8), gr=-6.5, footL=f(3.2, -20), fpL=(0, 16), footR=f(-3.4, -1.5), fpR=(8, -58), knR=(-.8, -.7, 0), armL=(8.6, .2, -2.4), hdL=(.8, .2, .4), hnL=(-.3, .3, 1))
    clip('Rend', [(0, dict(g0, **{k: v for k, v in lf.items()}, gr=-5.8)),
        (.068, dict(tum=(0, 0, -62), go=2.5, move=(0, .4, -4.2), hips=(10, 0, -14), spine=(8, 0, -8), chest=(4, 0, -16), neck=(0, 0, 20), head=(-4, 0, 34), gp=(-7.4, .8, -3.0), dw=(-.55, .45, .30), dn=(.2, .6, .7), elbR=(-.7, .6, -.3), footL=f(2.4, -8.5, 4.4), fpL=(-8, 0), knL=(.3, -1, .2), footR=f(-2.4, 1.6), fpR=(0, -70), armL=(5.6, -5.0, -5.0), hdL=(-.2, -1, .1))),
        (.110, dict(tum=(0, 0, -78), go=9.5, move=(0, .2, -7.4), hips=(14, 0, -12), spine=(8, 0, -10), chest=(2, 0, -20), head=(-6, 0, 38), gp=(-7.0, 3.6, .4), dw=(-.30, .72, .72), elbR=(-.9, .6, .1), footL=f(3.2, -20), fpL=(0, 4), footR=f(-3.4, 0), fpR=(8, -70), armL=(7.4, -4.2, -3.0))),
        (.133, dict(tum=(0, 0, -97), go=10.2, move=(0, .5, -9.6), hips=(20, 0, -8), chest=(-2, 0, -26), gp=(-6.6, 4.4, 1.4), dw=(-.16, .92, .44), head=(-4, 0, 54), armL=(8.6, -2.6, -2.2))),
        (.150, dict(tum=(0, 0, -70), go=10.6, head=(-8, 0, 30), armL=(8.8, .4, -2.8))),
        (.168, dict(tum=(0, 0, -30), go=11, move=(0, -.4, -7.8), hips=(18, 0, -6), chest=(8, 0, -4), head=(-10, 0, 18), gp=(-4.8, -5.2, 2.2), dw=(-.36, -.62, .70), elbR=(-1, .2, .2), armL=(8.4, -2.0, -3.0))),
        (.198, dict(tum=(0, 0, 10), go=11.6, move=(0, -.8, -8.4), hips=(24, 0, -2), chest=(14, 0, 8), head=(-16, 0, -8), gp=(-.2, -7.0, -6.2), dw=(.30, -.82, -.50), elbR=(-1, 0, -.3), armL=(8.8, .4, -2.0), hdL=(.8, .3, .5))),
        (.233, end1), (.31, dict(end1, tum=(0, 0, 26), move=(0, -.7, -9.6), hips=(26, 0, -4), chest=(11, 0, 12), armL=(9.2, .8, -1.2), dw=(.84, .56, -.30))),
        (.48, dict(tum=(0, 0, 6), move=(0, .2, -5.0), hips=(10, 0, -16), spine=(6, 0, -2), chest=(6, 0, -2), neck=(-3, 0, 8), head=(-5, 0, 14), gp=(-3.4, -5.6, -7.6), dw=(.40, -.88, -.22), dn=(.8, .3, .4), footL=f(2.4, -18), armL=(5.8, -3.6, -6.8), hdL=(-.4, -.5, -.6))),
        (.66, dict(g0, go=11.6, tum=(0, 0, 0), lw=.3, footL=f(1.5, -15.3), footR=f(-1.7, -5.6, 1.2), fpR=(14, -62))), (.74, dict(g0, go=11.6, footL=f(1.5, -15.3), footR=f(-1.7, -7.3), fpR=(0, -62))), (1.04, dict(g0, go=11.6, footL=f(1.5, -15.3), footR=f(-1.7, -7.3)))], .70, hit=.188, trail=[.133, .26])
    if not os.environ.get('NOTAKE'):      # 1, taken from free animation: she drops under the blow, drives off the back foot and the point tears up through the foe
        tk = capture.Take(A, 'sword_combo', G); ends = {}; TK = {k: capture.Take(A, k, G) for k in ('jump_attack', 'sword_dash', 'kick_spin', 'overhand_throw')}; TK['sword_combo'] = tk; FEET = [(0, .35, 'L'), (.35, 1.36, 'R'), (1.49, 1.9, 'L')]
        def root(u, u0=0.):      # the foot that stands does not slide: what it runs back in the data is what she comes forward
            r = 0.
            for a, b, S in FEET:
                x, y = np.clip([max(a, u0), min(b, u)], 0, 9)
                if y > x: n = max(2, int((y - x) * 120)); q = [tk.at(v)['foot' + S][1] for v in np.linspace(x, y, n)]; r += float(q[-1] - q[0])
            return r
        def taken(name, W, u0, tail, hold, grip=-6., base=0., **m):
            T, U = zip(*W); K = []; n = round(T[-1] * 60); g = A.keys([(t, dict(u=u)) for t, u in W])
            for i in range(n + 1): t = i / 60; u = float(g(t)['u'][0]); p = tk.pose(u, root(u, u0) - base, gr=grip); K.append((t, p))
            ends[name] = K[-1][1]; clip(name, [(t, {**({} if t else dict(g0, **lf)), **p}) for t, p in K] + tail(K[-1][1]), hold, taken=1, **m); return K
        def film(name, segs, tail, hold, **m):
            """A clip out of several pieces of data: (take, [(t, u, how), ...]); every number in `how` runs from key to key, and between two pieces she passes over by herself."""
            K = []; z = 0.
            for tkn, W in segs:
                T = TK[tkn]; mr = W[0][2].get('mir', 0); W = [(t, u, {k: v for k, v in h.items() if k != 'mir'}) for t, u, h in W]; al = {k: next(h[k] for _, _, h in W if k in h) if k in ('gr', 'dw', 'dn', 'armL', 'wide', 'root') else 0. for k in {k for w in W for k in w[2]}}; W[0] = (*W[0][:2], {**al, **W[0][2]}); g = A.keys([(t, dict(u=u, **{k: v for k, v in h.items()})) for t, u, h in W]); a, b = W[0][0], W[-1][0]; ts = sorted({round(a, 4), round(b, 4), *[i / 60 for i in range(math.ceil(a * 60), int(b * 60) + 1)]}); d = None
                for t in ts:
                    o = g(t); h = {k: (float(o[k][0]) if len(o[k]) == 1 else np.array(o[k])) for k in {k for w in W for k in w[2]}}; h['mir'] = mr; p = T.pose(float(o['u'][0]), **h)
                    if K and d is None: d = 360 * round((float(K[-1][1]['tum'][2]) - p['tum'][2]) / 360)
                    d = d or 0; p['tum'] = p['tum'] + V(0, 0, d)
                    if p['fw']:
                        for S in 'LR':
                            y = p['fp' + S]; y[1] += d + (360 * round((p['tum'][2] - y[1] - d) / 360))
                    if name == 'Meteor' and t > .38: w = min(1., (t - .38) / .04); p['dw'] = nrm(p['dw'] * (1 - w) + w * V(-.10, -.80, -.60)); p['armL'] = p['armL'] * (1 - w) + w * V(8.4, 1.6, -1.6)      # the point goes into the floor before her, the free arm out behind
                    K.append((t, p))
            ends[name] = K[-1][1]; clip(name, [(t, {**({} if i else dict(g0, **lf)), **p}) for i, (t, p) in enumerate(K)] + tail(K[-1][1]), hold, taken=1, **m)
        def up_again(e, t0, step=1.0, z=1.0, pitch=0.):
            """Out of any low pose back into the guard: she rises over the front foot and brings the other one under her."""
            r = e['go']; Y = 360 * round(float(e['tum'][2]) / 360); L, R_ = e['footL'], e['footR']; q = r + z; end = dict(g0, tum=(pitch, 0, Y), up=(0, 0, 0), go=q, footL=f(1.5, -q - 3.7), footR=f(-1.7, -q + 4.3), fpR=(0, Y - 62), fpL=(0, Y)); k = step
            n0, n1 = nrm(np.asarray(e['dn'], float)), nrm(np.asarray(g0['dn'], float)); m0 = np.cross(nrm(np.asarray(e['dw'], float) + np.asarray(g0['dw'], float)), n1); m0 = nrm(m0 if m0 @ n0 > 0 else -m0); half = dict(dn=m0) if n0 @ n1 < .3 else {}      # the flat of the blade turns over by quarters, never at once
            return [(t0, dict(**half, move=e['move'] + V(0, 0, 2.6), footL=((L[0] + 1.5) / 2, (L[1] - q - 3.7) / 2, G + 3.4), fpL=(30, Y))), (t0 + .10 * k, dict({a: b for a, b in end.items() if a not in ('footR', 'fpR')}, move=np.array(g0['move']) - V(0, 0, 2.2), go=r + .7 * z)), (t0 + .18 * k, dict(end, footR=((R_[0] - 1.7) / 2, (R_[1] - q + 4.3) / 2, G + 1.6), fpR=(16, Y - 40))), (t0 + .28 * k, end), (t0 + .56 * k, end)]
        def rise(e):
            r = e['go']; L, R_ = e['footL'], e['footR']; z = r + 1.0; end = dict(g0, tum=(0, 0, 0), up=(0, 0, 0), go=z, footL=f(1.5, -z - 3.7), footR=f(-1.7, -z + 4.3), fpR=(0, -62), fpL=(0, 0))
            return [(.44, dict(move=e['move'] + V(0, 0, 2.6), footL=((L[0] + 1.5) / 2, (L[1] - z - 3.7) / 2, G + 3.4), fpL=(30, 0))), (.54, dict({k: v for k, v in end.items() if k not in ('footR', 'fpR')}, move=np.array(g0['move']) - V(0, 0, 2.2), go=r + .7)), (.62, dict(end, footR=((R_[0] - 1.7) / 2, (R_[1] - z + 4.3) / 2, G + 1.6), fpR=(16, -40))), (.72, end), (1.04, end)]
        taken('Rend', [(0, .02), (.045, .10), (.085, .155), (.115, .178), (.150, .208), (.188, .25), (.225, .30), (.30, .365), (.35, .40)], .02, rise, .70, hit=.188, trail=[.133, .26])
    # ------------------------------------------------ 2: bent double, the point sweeps level over the floor, and its weight takes her right round on one foot
    s2 = {k: v for k, v in end1.items()}; e = 11.6
    for k in ('footL', 'footR'): s2[k] = (s2[k][0], s2[k][1] + e, s2[k][2])
    low = dict(tum=(0, 0, -372), go=10, move=(0, .2, -11.6), hips=(38, 0, -8), spine=(14, 0, -4), chest=(8, 0, -6), neck=(-16, 0, 6), head=(-26, 0, 12), gp=(-7.6, 1.4, -6.0), dw=(-.62, .80, .22), dn=(0, .3, 1), gr=-8, footL=f(3.6, -15.5), fpL=(20, -350), footR=f(-3.4, -4.5), fpR=(44, -386), knL=(.6, -1, 0), knR=(-.7, -1, 0), pal=(2.0, -18.6, -26.0), palw=1, curlL=(4, 2, 16))
    clip('Reap', [(0, dict(g0, **{**lf, **s2}, go=0)),
        (.055, dict(tum=(0, 0, 44), go=2, move=(0, .2, -8.8), hips=(30, 0, 6), spine=(16, 0, 6), chest=(12, 0, 14), neck=(-12, 0, -14), head=(-20, 0, -34), gp=(3.6, -5.0, -6.8), dw=(.80, .60, -.06), dn=(0, 0, 1), gr=-6.8, elbR=(-.6, -.5, -.6), armL=(8.2, 2.4, -1.6), footR=f(-4.2, 9.0))),
        (.090, dict(tum=(0, 0, 4), go=5, hips=(34, 0, 0), chest=(14, 0, 2), head=(-24, 0, -4), gp=(-1.4, -7.0, -5.6), dw=(.42, -.90, -.10), gr=-8.6, elbR=(-1, 0, 0), footL=f(3.4, -11.5), fpL=(0, 14), move=(0, 0, -9.8), footR=f(-4.6, 7.0, 1.0), fpR=(48, -50))),
        (.115, dict(tum=(0, 0, -34), go=7, hips=(36, 0, -4), chest=(12, 0, -10), head=(-22, 0, 24), gp=(-7.6, -5.6, -4.4), gr=-9.6, move=(.8, -.6, -10.6), footR=f(-5.0, 5.0, .6), fpR=(44, -74), dw=(-.55, -.84, -.04))),
        (.145, dict(tum=(0, 0, -62), go=8, hips=(38, 0, -6), chest=(8, 0, -20), head=(-18, 0, 40), gp=(-9.6, -1.2, -3.6), move=(1.2, -.8, -10.2), fpL=(0, -12), footR=f(-5.2, 3.4), fpR=(40, -98), dw=(-1, .05, .10), elbR=(-.8, .6, .2), armL=(7.0, -4.6, -4.4))),
        (.205, dict(tum=(0, 0, -78), go=8.4, move=(0, .2, -8.2), chest=(6, 0, -24), head=(-16, 0, 44), gp=(-9.0, 2.0, -2.6), dw=(-.82, .56, .28))),
        (.275, dict(tum=(0, 0, -190), go=9.4, move=(0, .4, -8.0), hips=(42, 0, 0), spine=(10, 0, -4), chest=(2, 0, -12), head=(-20, 0, 22), gp=(-10.8, .2, -2.6), dw=(.42, .84, .30), footL=f(1.0, -11.0), fpL=(16, -170), footR=f(-1.8, -.5, 9.5), fpR=(58, -230), knR=(0, -1, -.4), armL=(8.6, .8, -4.4))),
        (.322, dict(tum=(0, 0, -290), go=9.8, move=(0, .3, -8.6), hips=(36, 0, -4), head=(-24, 0, 18), dw=(.72, -.55, .30), footL=f(2.6, -13.5, 1.0), fpL=(24, -270), footR=f(-3.0, -3.0, 5.0), fpR=(50, -330), palw=.5, pal=(2.0, -18.6, -24.0))),
        (.352, dict(tum=(0, 0, -338), move=(0, .2, -9.6), dw=(.10, .52, .85), head=(-25, 0, 15), footL=f(3.3, -14.8), fpL=(20, -318), footR=f(-3.4, -4.2, 1.8), fpR=(48, -364))), (.385, low), (.45, dict(low, tum=(0, 0, -376), move=(0, .2, -12.0), dw=(-.44, .84, .32))),
        (.62, dict(tum=(0, 0, -360), move=(0, .3, -6.0), hips=(16, 0, -24), spine=(8, 0, -4), chest=(6, 0, -4), neck=(-6, 0, 12), head=(-10, 0, 22), gp=(-6.8, -3.2, -7.0), dw=(-.50, -.74, .10), dn=(.8, .3, .3), gr=-5, palw=0, armL=(4.6, -6.0, -7.2), hdL=(-.5, -.7, -.3), footL=f(1.8, -13.7), fpL=(0, -368), footR=f(-2.0, -5.7), fpR=(10, -420), curlL=(60, 40, 2))),
        (.78, dict(g0, go=10, tum=(0, 0, -360), footL=f(1.5, -13.7), fpL=(0, -368), footR=f(-1.7, -5.7), fpR=(0, -422))), (1.05, dict(g0, go=10, tum=(0, 0, -360), footL=f(1.5, -13.7), fpL=(0, -368), footR=f(-1.7, -5.7), fpR=(0, -422)))], .74, hit=.110, trail=[.055, .25])
    if not os.environ.get('NOTAKE'):      # 2: out of the raised blade she winds across herself, throws her whole length into a level cut and stays there, arm flung back
        def rise2(e):
            r = e['go']; L, R_ = e['footL'], e['footR']; z = r + 1.0; end = dict(g0, tum=(0, 0, 0), up=(0, 0, 0), go=z, footL=f(1.5, -z - 3.7), footR=f(-1.7, -z + 4.3), fpR=(0, -62), fpL=(0, 0))
            return [(.58, dict(move=e['move'] + V(0, 0, 2.6), footL=((L[0] + 1.5) / 2, (L[1] - z - 3.7) / 2, G + 3.4), fpL=(30, 0))), (.68, dict({k: v for k, v in end.items() if k not in ('footR', 'fpR')}, move=np.array(g0['move']) - V(0, 0, 2.2), go=r + .7)), (.76, dict(end, footR=((R_[0] - 1.7) / 2, (R_[1] - z + 4.3) / 2, G + 1.6), fpR=(16, -40))), (.86, end), (1.05, end)]
        taken('Reap', [(0, .40), (.045, .52), (.085, .625), (.115, .675), (.145, .71), (.172, .75), (.21, .80), (.32, .92), (.43, 1.03), (.47, 1.06)], .02, rise2, .86, hit=.145, trail=[.085, .23], base=root(.355, .02))
    # ------------------------------------------------ 3: out of the crouch one long low bound, then she stands crosswise while the spear goes round before her like the hand of a clock
    s3 = dict(low, tum=(0, 0, -12), go=0, footL=f(3.6, -5.5), fpL=(20, 10), footR=f(-3.4, 5.5), fpR=(44, -26), pal=(2.0, -8.6, -26.0))
    wheel = dict(tum=(0, 0, -40), go=20, move=(0, .8, -4.6), hips=(-6, 0, -6), spine=(-4, 0, 8), chest=(2, 0, 16), neck=(2, 0, 6), head=(2, 0, 14), gp=(-6.2, -9.2, -4.2), dw=(.10, .32, 1), dn=(0, 1, 0), sax=(.12, -1, .32), gr=3.0, elbR=(-1, .2, -.3), footL=f(-1.8, -20.5), fpL=(0, 8), footR=f(2.6, -15.0, .6), fpR=(26, -34), knL=(.1, -1, 0), knR=(.2, -1, 0), armL=(8.0, 2.2, -5.0), hdL=(.8, .4, -.1), hnL=(-.2, -.3, 1), curlR=(70, 46, 4), curlL=(8, 6, 14))
    fr = lambda t: dict(spin=360 + 740 * (t - .27) / .33)
    turn = dict(spin=1260, tum=(0, 0, -128), move=(0, .4, -10.2), hips=(30, 0, -10), spine=(10, 0, -4), chest=(6, 0, -14), neck=(-8, 0, 6), head=(-16, 0, 30), gp=(-11.2, -4.6, -2.8), gr=0, curlR=(100, 72, 0), dw=(-.1, .32, 1), footR=f(-3.4, -13.6, 2.2), fpR=(34, -130), footL=f(1.4, -24.6), fpL=(16, -100), armL=(7.4, -3.6, -3.4), hdL=(.4, -.6, .3))
    clip('Wheel', [(0, dict(g0, **{**lf, **s3, 'spin': 360, 'tum': (0, 0, 348), 'fpL': (20, 370), 'fpR': (44, 334)})),
        (.05, dict(spin=360, tum=(0, 0, 330), go=2.5, move=(0, -.6, -12.4), hips=(50, 0, -8), spine=(16, 0, 0), chest=(10, 0, -4), head=(-34, 0, 10), gp=(-7.4, 2.0, -5.8), dw=(-.42, .86, .12), palw=1, footL=f(3.4, -10.5, 2.0), fpL=(0, 366))),
        (.11, dict(tum=(0, 0, 340), go=9, move=(0, -.6, -8.8), hips=(34, 0, -8), spine=(12, 0, 0), chest=(4, 0, -6), head=(-26, 0, 14), gp=(-6.8, -1.6, -7.4), dw=(-.30, .72, .48), palw=0, armL=(6.6, -5.8, -3.4), hdL=(.1, -.9, .4), footL=f(2.8, -19), fpL=(0, 364), footR=f(-2.8, 4.0, 2.6), fpR=(64, 350))),
        (.18, dict(tum=(0, 0, 326), go=15, up=(0, 0, 2.6), move=(0, 0, -3.6), hips=(14, 0, -6), spine=(4, 0, 0), chest=(0, 0, 4), head=(-10, 0, 10), gp=(-6.0, -5.6, -4.6), dw=(-.14, .20, .96), dn=(0, 1, 0), gr=1.0, fw=1, footL=f(1.0, -18, 6.0), fpL=(40, 360), footR=f(-1.6, -9.0, 9.0), fpR=(70, 344), armL=(8.2, -1.4, -3.6))),
        (.235, dict(wheel, go=18.6, tum=(0, 0, 306), fpL=(6, 360), up=(0, 0, .4), move=(0, .6, -5.4), footR=f(2.0, -14.4, 3.4), fpR=(40, 330), spin=336)), (.27, dict(wheel, **fr(.27), tum=(0, 0, 268), fpL=(14, 300), fpR=(30, 268), move=(0, .8, -7.0))),
        (.305, dict(wheel, **fr(.305), go=19.6, tum=(0, 0, 200), move=(0, .2, -4.6), hips=(4, 0, 0), spine=(2, 0, 0), chest=(2, 0, -8), head=(-2, 0, -20), gp=(-11.0, -9.2, .2), armL=(8.8, -1.0, -3.4), hdL=(.8, -.2, .2), footL=f(-1.4, -21.4), fpL=(24, 224), footR=f(3.6, -25.6, 3.2), fpR=(40, 160))),
        (.345, dict(wheel, **fr(.345), go=20.2, tum=(0, 0, 105), move=(-.8, .4, -7.2), hips=(12, 0, 4), spine=(6, 0, 4), chest=(6, 0, 8), head=(-8, 0, -4), gp=(-11.6, -9.2, .8), armL=(8.8, .4, -2.4), hdL=(.8, 0, .4), footL=f(-1.8, -23.2), fpL=(20, 110), footR=f(-3.0, -27.4, 2.6), fpR=(38, 70))),
        (.375, dict(wheel, **fr(.375), go=20.8, tum=(0, 0, 20), move=(-1.2, .5, -9.4), hips=(18, 0, 6), chest=(10, 0, 14), head=(-14, 0, -8), gp=(-10.8, -8.2, -1.4), armL=(8.8, .6, -2.0), hdL=(.8, 0, .5), footL=f(-2.0, -24.6), fpL=(8, 22), footR=f(3.0, -24.0, 3.0), fpR=(36, 0))),
        (.405, dict(wheel, **fr(.405), go=21, tum=(0, 0, -8), move=(-1.6, .6, -10.4), hips=(26, -10, 8), spine=(10, -4, 10), chest=(12, -4, 22), neck=(-6, 4, -2), head=(-20, 6, -14), gp=(-11.4, -9.2, 3.2), armL=(9.0, 1.6, -3.8), hdL=(.8, 0, .6), footL=f(-2.2, -25.4), fpL=(0, 4), footR=f(3.8, -14.8), fpR=(34, -44))),
        (.445, dict(wheel, **fr(.445), go=21.2, tum=(0, 0, -26), move=(-1.4, .6, -13.0), hips=(33, -10, 6), spine=(11, -4, 8), chest=(12, -4, 18), neck=(-6, 4, 0), head=(-20, 6, 4), gp=(-12.0, -8.6, 3.4), armL=(9.2, 1.6, -4.2), hdL=(.9, 0, .5), footL=f(-2.2, -25.4), fpL=(0, 0), footR=f(3.8, -14.8), fpR=(40, -50))),
        (.480, dict(wheel, **fr(.480), go=21.3, tum=(0, 0, -36), move=(-1.4, .6, -9.8), hips=(27, -10, 6), spine=(8, -4, 6), chest=(8, -4, 22), neck=(-6, 4, 2), head=(-16, 6, 14), gp=(-12.2, -8.4, 3.0), armL=(9.2, 1.2, -4.0), hdL=(.9, -.1, .5), footL=f(-2.2, -25.4), fpL=(1, -8), footR=f(3.7, -14.8), fpR=(41, -54))),
        # and out of the crouch straight up on one leg, the last round drawn from up there
        (.522, dict(wheel, **fr(.522), go=22.6, tum=(0, 0, -56), move=(-1.0, .2, -5.2), hips=(12, -2, 2), spine=(0, 0, 0), chest=(-2, 0, 4), neck=(0, 0, 6), head=(-4, 0, 22), gp=(-12.0, -7.6, 1.0), armL=(8.4, 2.4, -3.6), hdL=(.6, .6, .2), footL=f(-1.8, -25.4), fpL=(2, -26), footR=f(1.6, -21.0, 6.0), fpR=(48, -60), knR=(.1, -1, .4))),
        (.555, dict(wheel, **fr(.555), go=23.2, tum=(0, 0, -74), move=(-.4, 0, -.5), hips=(-5, 2, -4), spine=(-6, 0, -2), chest=(-9, 0, 0), neck=(2, 0, 8), head=(4, 0, 26), gp=(-10.8, -6.6, 2.4), armL=(9.0, 1.8, .4), hdL=(.8, .2, .6), footL=f(-1.4, -25.4), fpL=(4, -44), footR=f(-1.8, -26.0, 12.0), fpR=(44, -70), knR=(0, -1, .8))),
        (.618, dict(wheel, **fr(.618), go=23, tum=(0, 0, -98), move=(0, 0, -.7), hips=(-4, 2, -8), spine=(-5, 0, -3), chest=(-8, 0, -6), neck=(2, 0, 8), head=(3, 0, 34), gp=(-11.2, -5.8, 1.4), armL=(9.0, .8, -.2), hdL=(.8, .1, .5), footL=f(-1.0, -25.4), fpL=(8, -64), footR=f(-3.4, -24.6, 11.0), fpR=(44, -94), knR=(-.1, -1, .8))),
        (.658, dict(wheel, **fr(.658), go=22.8, tum=(0, 0, -108), move=(0, .4, -4.2), hips=(14, 0, -10), spine=(0, 0, -4), chest=(-5, 0, -12), neck=(-2, 0, 8), head=(-4, 0, 34), gp=(-11.4, -5.4, .6), armL=(8.8, -.8, -1.0), hdL=(.8, -.1, .4), footL=f(-.4, -25.2), fpL=(8, -78), footR=f(-3.6, -20.4, 7.4), fpR=(44, -108), knR=(-.2, -1, .5))), (.712, dict(wheel, go=22, **turn)),
        (.785, dict(turn, spin=1420, tum=(0, 0, -250), move=(0, .3, -7.0), dw=(0, -.40, .90), footL=f(1.6, -24.4, 1.4), fpL=(10, -260), footR=f(-2.6, -18.6, 1.4), fpR=(20, -300))),
        (.92, dict(wheel, spin=1440, go=22, tum=(0, 0, -370), move=(0, .3, -4.4), hips=(10, 0, -26), spine=(5, 0, -4), chest=(5, 0, -6), neck=(-2, 0, 12), head=(-4, 0, 24), gp=(-6.0, -4.0, -6.6), gr=-4, curlR=(100, 72, 0), dw=(.05, -.90, .42), footR=f(-1.7, -17.7), fpR=(0, -422), footL=f(1.5, -25.7), fpL=(0, -368), armL=(4.8, -6.4, -7.0), hdL=(-.6, -.5, -.3))),
        (1.06, dict(g0, spin=1440, go=22, tum=(0, 0, -360), footL=f(1.5, -25.7), fpL=(0, -368), footR=f(-1.7, -17.7), fpR=(0, -422))), (1.29, dict(g0, spin=1440, go=22, tum=(0, 0, -360), footL=f(1.5, -25.7), fpL=(0, -368), footR=f(-1.7, -17.7), fpR=(0, -422)))], 1.02, hit=.29, hits=[.29, .37, .45, .53, .60], trail=[.27, .66])
    if not os.environ.get('NOTAKE'):      # 3: out of the lunge she whips right round on the front foot, up off the floor with the spear circling over her, and brings it down across the foe
        b0 = root(1.0); jump = lambda u: root(u) - b0 + 5.0 * float(np.clip((u - 1.36) / .13, 0, 1)); W3 = [(0, 1.0), (.05, 1.09), (.10, 1.17), (.15, 1.235), (.20, 1.30), (.25, 1.37), (.29, 1.43), (.325, 1.49), (.355, 1.535), (.385, 1.58), (.42, 1.63), (.54, 1.72), (.66, 1.80)]
        film('Wheel', [('sword_combo', [(t, u, dict(root=jump(u), gr=-5.0 if t < .33 else -6.5, high=[0, 0, 0, 0, .6, 2.6, 4.0, 1.6, 0, 0, 0, 0, 0][i])) for i, (t, u) in enumerate(W3)])], lambda e: up_again(e, .78), 1.05, hit=.12, hits=[.12, .21, .29, .37], trail=[.06, .46])
    # ------------------------------------------------ 4: a last turn down to one palm, over on that hand, the point struck into the floor from above, and a slow turn in the air before she lands on three points
    s4 = {**{k: v for k, v in wheel.items()}, **turn, **dict(go=0, spin=180, footR=f(-3.4, 8.4, 2.2), footL=f(1.4, -2.6))}
    duck = dict(tum=(0, 0, -352), go=5, move=(0, .4, -12.2), hips=(46, 0, 6), spine=(16, 0, 4), chest=(10, 0, 6), neck=(-16, 0, -4), head=(-30, 0, -8), gp=(-10.0, .6, -5.2), gr=-7.6, dw=(-.60, .72, .36), spin=360, footL=f(3.2, -4.0), fpL=(30, -344), footR=f(-3.6, 1.5), fpR=(46, -380), pal=(2.2, -11.5, -26.0), palw=1, curlL=(4, 2, 16))
    three = dict(fw=1, tum=(360, 0, -360), up=(0, 0, 0), go=26, move=(0, .6, -11.8), hips=(40, 0, -10), spine=(14, 0, -4), chest=(8, 0, -8), neck=(-14, 0, 8), head=(-28, 0, 16), gp=(-8.4, 1.8, -4.0), gr=-8, dw=(-.62, .60, .48), dn=(0, .3, 1), footL=f(4.4, -31), fpL=(0, -338), footR=f(-5.6, -19.5), fpR=(30, -408), knL=(.7, -1, 0), knR=(-.9, -.8, 0), pal=(1.6, -36.0, -26.0), palw=1, curlL=(4, 2, 16), curlR=(100, 72, 0))
    late = lambda K: [(t * 1.8 if t <= .10 else t + .04 if t <= 1.04 else 1.08 + (t - 1.04) * 1.38, p) for t, p in K]
    clip('Meteor', late([(0, dict(g0, **{**lf, **s4})),
        (.05, dict(tum=(0, 0, -236), go=2, spin=300, move=(0, .6, -11.2), hips=(30, 0, 0), spine=(12, 0, 0), chest=(8, 0, 0), head=(-20, 0, 6), gp=(-11.0, -1.2, -4.2), gr=-6.5, dw=(.40, .60, .60), footL=f(2.8, -3.0, .8), fpL=(24, -210), footR=f(-3.4, 4.0, 1.8), fpR=(44, -250), palw=.3, pal=(2.2, -9.6, -24.0))),
        (.10, duck), (.17, dict(duck, tum=(0, 0, -356), go=5.6, move=(0, .2, -12.7), hips=(50, 0, 4), head=(-34, 0, -4), dw=(-.50, .80, .34))),
        (.215, dict(tum=(58, 0, -360), go=8.0, fw=0, up=(0, 0, -5.5), move=(0, 0, -6), hips=(30, 0, 0), spine=(8, 0, 0), chest=(0, 0, 0), neck=(-8, 0, 0), head=(-16, 0, 0), gp=(-7.6, .6, -2.0), dw=(-.40, .20, .90), footL=(2.4, -4.0, G + 5), fpL=(30, 6), footR=(-2.6, 11.0, G + 5), fpR=(60, -10), palw=1, pal=(2.2, -11.5, -26.0))),
        (.255, dict(tum=(140, 0, -360), go=11.0, up=(1.2, 0, -7.0), move=(0, 0, -2), hips=(10, 0, 0), chest=(-6, 0, 0), head=(-14, 0, 0), gp=(-10.6, .8, 1.6), gr=-6.0, dw=(-.22, -.50, .85), footL=(2.0, -6.0, G + 4.0), footR=(-3.0, 7.5, G + 2.0), fpR=(60, -10))),
        (.272, dict(tum=(160, 4, -360), go=12.4, up=(2.0, 0, -4.4), dw=(-.05, -.92, .40))),
        (.288, dict(tum=(174, 8, -360), go=14.6, up=(3.2, 0, -.8), palw=1, gp=(-10.0, -3.6, 2.4), dw=(-.1, -.98, -.18))),
        (.305, dict(tum=(190, 12, -360), go=17, up=(4.5, 0, 2.6), move=(0, 0, -2), hips=(16, 0, 0), spine=(10, 0, 0), chest=(10, 0, 0), head=(-10, 0, 0), gp=(-7.0, -3.8, 3.2), dw=(0, -.80, -.60), palw=.7, armL=(8.6, -1.6, -2.6), hdL=(.7, -.4, .4), hnL=(-.2, .2, 1), footL=(2.2, 4.5, G + 3.0), footR=(-2.6, -3.5, G + 4.0))),
        (.33, dict(palw=0, tum=(204, 16, -360), go=18.5, up=(5.5, 0, 2.2), hips=(20, 0, 0), chest=(14, 0, 0), shR=(26, 8), gp=(-5.6, -4.0, 4.0), gr=-9.2, dw=(.02, -.42, -.91))),
        (.40, dict(tum=(222, 18, -360), go=19.5, up=(6, 0, 4.2), footL=(2.6, -3.8, G + 5.5), footR=(-2.8, 3.8, G + 2.6), gp=(-5.6, -5.0, 2.8), dw=(-.05, -.30, -.95), armL=(9.6, .6, .6))),
        (.50, dict(tum=(262, 10, -360), go=21, up=(5.5, 0, 13.5), shR=(4, 0), hips=(24, 0, -4), spine=(12, 0, 0), chest=(6, 0, -6), head=(-10, 0, 6), gp=(-7.6, -2.0, -4.0), gr=-4.5, dw=(-.64, .30, -.62), dn=(0, .3, 1), footL=(2.4, -5.0, G + 7), fpL=(36, 6), footR=(-2.4, 4.0, G + 6), fpR=(60, -10), armL=(9.2, -1.0, -.6))),
        (.60, dict(tum=(326, 4, -360), go=23, up=(4, 0, 11.0), hips=(10, 0, -6), spine=(2, 0, 0), chest=(-4, 0, -4), gp=(-10.0, .6, -2.8), dw=(-.72, .52, .40), dn=(0, .3, 1), footL=(2.6, -4.0, G + 3), fpL=(26, 8), footR=(-2.8, 3.0, G + 5), fpR=(56, -12), armL=(9.4, .6, -1.2))),
        (.68, dict(tum=(358, 0, -440), go=25, up=(1.0, 0, 4.6), fw=0, move=(0, .2, -3.0), hips=(16, 0, -8), chest=(2, 0, -6), head=(-12, 0, 24), gp=(-8.2, 1.4, -2.2), dw=(-.20, .72, .60), dn=(0, .3, 1), footL=(3.4, -5.0, G + .4), fpL=(20, 12), footR=(-4.4, 5.0, G + 1.6), fpR=(44, -30))),
        # she comes down side-on, sinks onto one hand, and the spear carries her round over the floor to a wide stand with her back to the foe
        (.73, dict(three, tum=(360, 0, -452), move=(0, .4, -8.4), palw=.4, pal=(-8.4, -27, -26), hips=(30, 0, -10), head=(-20, 0, 30), dw=(-.46, .78, .44), footL=f(-2.6, -31.4), fpL=(0, -428), footR=f(3.0, -20.0, .6), fpR=(30, -498))),
        (.768, dict(three, tum=(360, 0, -464), pal=(-8.4, -27, -26), move=(0, .5, -13.8), hips=(48, 0, -10), chest=(14, 0, -8), head=(-22, 0, 34), dw=(-.66, .74, .14), footL=f(-2.6, -31.4), fpL=(0, -430), footR=f(3.2, -19.8), fpR=(34, -500))),
        (.800, dict(three, tum=(360, 0, -478), palw=.4, pal=(-8.0, -26, -25), move=(0, .3, -13.2), hips=(42, 0, -12), chest=(10, 0, -14), head=(-20, 0, 24), gp=(-9.6, -.6, -5.0), gr=-9.4, dw=(-.10, .98, .02), footL=f(-2.8, -31.3), fpL=(0, -446), footR=f(6.2, -19.8, 1.4), fpR=(24, -514))),
        (.830, dict(three, tum=(360, 0, -504), palw=0, go=26.8, up=(.6, 0, 0), move=(0, .2, -11.6), hips=(33, 0, -10), spine=(10, 0, -6), chest=(6, 0, -18), neck=(-10, 0, -2), head=(-16, 0, 0), gp=(-10.0, -2.4, -5.2), gr=-10.2, dw=(.56, .82, -.12), armL=(8.6, -1.6, -2.6), hdL=(.9, .1, .1), footL=f(-3.0, -31.1), fpL=(0, -472), footR=f(9.0, -22.2, 1.6), fpR=(16, -534))),
        (.862, dict(three, tum=(360, 0, -532), palw=0, go=27.8, up=(1.4, 0, 0), move=(0, .2, -11.2), hips=(30, 0, -6), spine=(7, 0, -6), chest=(4, 0, -20), neck=(-6, 0, -10), head=(-10, 0, -22), gp=(-10.4, -3.2, -5.0), gr=-10.4, dw=(.95, .26, -.14), armL=(9.0, -1.2, -1.8), hdL=(.9, .1, .2), footL=f(-3.4, -30.8), fpL=(0, -504), footR=f(9.6, -26.0, .6), fpR=(8, -556))),
        (.895, dict(tum=(360, 0, -550), go=28.4, up=(2.0, 0, 0), move=(0, .2, -12.0), hips=(31, 0, -4), spine=(6, 0, -6), chest=(5, 0, -22), neck=(-4, 0, -16), head=(-6, 0, -38), gp=(-10.4, -3.0, -5.0), gr=-10.4, dw=(.96, -.24, -.14), armL=(9.2, -.6, -1.4), hdL=(.9, 0, .3), footL=f(-3.6, -30.6), fpL=(0, -520), footR=f(9.0, -28.2), fpR=(0, -566))),
        # it carries on a little past, and comes back
        (.935, dict(tum=(360, 0, -560), move=(0, .2, -13.2), hips=(34, 0, -4), chest=(8, 0, -28), head=(-14, 0, -44), dw=(.89, -.42, -.18), armL=(8.8, 1.6, -3.6))),
        (.985, dict(tum=(360, 0, -549), move=(0, .2, -12.7), hips=(32, 0, -4), chest=(5, 0, -25), dw=(.93, -.34, -.13), armL=(9.2, .4, -1.8))),
        (1.04, dict(tum=(360, 0, -546), move=(0, .2, -11.6), hips=(28, 0, -4), spine=(5, 0, -6), chest=(2, 0, -22), head=(-9, 0, -34), dw=(.95, -.30, -.10), armL=(9.0, -.8, -2.6))),
        (1.12, dict(tum=(360, 0, -500), go=27.6, up=(1.6, 0, 0), move=(0, .2, -9.6), hips=(24, 0, -6), spine=(5, 0, -4), chest=(3, 0, -20), neck=(-3, 0, -8), head=(-10, 0, -20), armL=(6.8, -3.0, -4.4), hdL=(.5, -.6, -.1), gp=(-9.8, -4.0, -4.6), gr=-9.4, dw=(.66, -.74, -.06), footL=f(-3.5, -30.5), fpL=(0, -484), footR=f(3.6, -22.0, 3.0), fpR=(26, -500))),
        (1.21, dict(tum=(360, 0, -428), go=26.2, up=(-.6, 0, 0), move=(0, .4, -6.0), hips=(15, 0, -10), spine=(4, 0, -4), chest=(3, 0, -8), neck=(-3, 0, 2), head=(-8, 0, 6), gp=(-8.8, -4.6, -4.4), gr=-7.4, dw=(.24, -.96, .02), armL=(5.6, -4.2, -5.8), hdL=(.1, -.7, -.3), footL=f(-3.0, -31.0, .8), fpL=(14, -452), footR=f(-2.4, -20.8), fpR=(0, -440))),
        (1.30, dict(g0, tum=(360, 0, -360), go=26, lw=.2, gr=-5, move=(0, .6, -4.0), dw=(-.12, -.98, .06), footL=f(1.9, -29.8, 1.2), fpL=(8, -366), footR=f(-1.9, -21.8), fpR=(0, -421))), (1.40, dict(g0, tum=(360, 0, -360), go=26, move=(0, .5, -4.6), chest=(9, 0, 4), dw=(-.10, -.96, -.18), footL=f(1.5, -29.7), fpL=(0, -368), footR=f(-1.7, -21.7), fpR=(0, -422))), (1.53, dict(g0, tum=(360, 0, -360), go=26, footL=f(1.5, -29.7), fpL=(0, -368), footR=f(-1.7, -21.7), fpR=(0, -422))), (1.65, dict(g0, tum=(360, 0, -360), go=26, footL=f(1.5, -29.7), fpL=(0, -368), footR=f(-1.7, -21.7), fpR=(0, -422)))]), 1.55, hit=.37, land=.79, trail=[.302, .41])
    if not os.environ.get('NOTAKE'):      # 4: down, up off both feet, once over forwards with the spear drawn back, and the whole fall goes into the blow
        w = ends['Wheel']; J = lambda **k: dict(dict(root=0., gr=-6., high=0., flip=0.), **k)
        film('Meteor', [('sword_combo', [(0, 1.62, dict(root=0., gr=-6.5)), (.02, 1.66, dict(root=0., gr=-6.5))]), ('jump_attack', [(.075, .42, J(root=1.5, drop=2.)), (.105, .52, J(root=2.5, drop=1.)), (.145, .62, J(root=6)), (.185, .72, J(root=10, high=5., flip=70, tuck=.8)), (.25, .84, J(root=15, high=9., flip=190, tuck=1.)), (.315, .95, J(root=19, high=7., flip=318, tuck=.6)), (.345, 1.03, J(root=20.5, high=4., flip=352)), (.362, 1.08, J(root=21.2, high=2.5, flip=360))]),
            ('jump_attack', [(.366, 1.09, dict(root=21.4, gr=-6., high=2.)), (.39, 1.17, dict(root=22.5, gr=-6.5, high=0., wide=1.25)), (.415, 1.25, dict(root=23.2, gr=-6., high=0., wide=1.6)), (.44, 1.32, dict(root=23.5, gr=-5., high=0., drop=.4, wide=1.75)), (.52, 1.36, dict(root=23.5, gr=-5., high=0., drop=.8, wide=1.75)), (.80, 1.52, dict(root=23.5, gr=-5., high=0., wide=1.75))])], lambda e: up_again(e, .98, 1.3, 1.5), 1.55, hit=.415, land=.56, trail=[.345, .46])
    # ------------------------------------------------ skill: the spear goes round overhead, she drops, time stands still; six stabs, each to another side, two pictures apart; one long one; she gathers herself on one leg, and turns up through the great cut
    both = dict(lw=0); hold_ = dict(curlR=(100, 72, 0))
    crouch = dict(tum=(0, 0, -8), go=0, up=(0, 0, 0), move=(0, .4, -11.6), hips=(36, 0, -10), spine=(14, 0, -4), chest=(8, 0, -8), neck=(-14, 0, 8), head=(-24, 0, 16), gp=(-8.0, 1.8, -5.0), gr=-8.4, dw=(-.50, .84, .30), dn=(0, .3, 1), footL=f(4.0, -5.0), fpL=(0, 18), footR=f(-3.8, 5.2), fpR=(40, -34), knL=(.6, -1, 0), knR=(-.8, -.9, 0), pal=(2.0, -9.4, -26.0), palw=1, curlL=(4, 2, 16))
    aim = dict(crouch, move=(0, .3, -8.2), hips=(24, 0, -10), spine=(10, 0, -4), chest=(4, 0, -8), neck=(-10, 0, 8), head=(-16, 0, 16), palw=0, armL=(4.8, -7.6, 2.8), elbL=(1, .3, -.3), hdL=(0, -.8, .55), hnL=(.6, .4, .6))      # the free hand takes aim at the foe
    def st(yaw, dw, lean, drop, sw=0):      # the point goes out, her whole side behind it; then the arm is back
        a = dict(palw=0, tum=(0, 0, yaw), move=(0, -.8, -6.6 - drop), hips=(16 + lean, 0, -4), spine=(8, 0, -2), chest=(6 + lean * .5, 0, 16), neck=(-6, 0, -6), head=(-10 - lean, 0, -12), gp=(-4.4, -8.0, -3.4 + sw), gr=-6.6, dw=dw, dn=(.2, .2, 1), armL=(6.6, 3.0, -5.0), hdL=(.5, .7, -.2), hnL=(.6, -.3, .6), curlL=(20, 12, 12))
        b = dict(a, move=(0, .6, -5.8 - drop), hips=(8 + lean, 0, -10), chest=(4, 0, -20), head=(-8, 0, 22), gp=(-6.6, .8, -4.2 + sw), gr=-3.0, armL=(6.2, -5.4, -3.8), hdL=(-.1, -1, .2))
        if dw[0] > .5: a.update(gp=(2.8, -9.4, -3.2 + sw), gr=-9.0, elbR=(-.9, -.2, -.4)); b.update(gp=(-1.6, -7.6, -4.2 + sw), gr=-5.0, elbR=(-1, .1, -.4))      # to her left the arm goes across before her, so that the spear stands clear of her
        return b, a
    fL, fR = dict(footL=f(3.4, -8.2), fpL=(0, 8), footR=f(-3.4, 8.4), fpR=(20, -58), knL=(.3, -1, 0), knR=(-.8, -.7, 0)), dict(footL=f(4.8, -5.4), fpL=(0, 22), footR=f(-4.6, 7.0), fpR=(16, -52))
    f2 = dict(fL, footR=f(-4.6, 5.0), fpR=(16, -44)); f3 = dict(fL, footL=f(2.6, -7.0, .7), fpL=(26, 6), footR=f(-2.4, 1.8, 1.0), fpR=(44, -36)); f4 = dict(footL=f(3.8, 5.4), fpL=(22, 52), footR=f(-2.6, -12.0), fpR=(0, 2), knL=(.8, -.7, 0), knR=(-.3, -1, 0)); f5 = dict(f4, footL=f(3.0, -.6, .8), fpL=(40, 40)); f6 = dict(fL, footL=f(3.4, -12.6), footR=f(-3.6, 4.6), fpR=(24, -50))
    six = [(.43, 32, (.68, -.62, .40), -4, -1.6, 3.4, fL), (.54, -42, (-.74, -.65, -.14), 14, 4.4, 0, f2), (.65, 52, (.78, -.60, -.15), 22, 6.0, -.8, f4), (.755, -20, (-.64, -.60, .48), -12, -3.4, 3.4, f5)]      # few and large: each has its own height and side, and stands for three pictures
    S = [(0, dict(g0, **lf)), (.055, dict(tum=(0, 0, 14), move=(0, 0, -.4), hips=(-4, 0, 0), spine=(-4, 0, 0), chest=(-6, 0, -10), head=(4, 0, 8), gp=(-3.6, -2.0, 4.2), shR=(26, 6), gr=2.4, dw=(.30, -.92, .24), dn=(0, 0, 1), sax=(0, 0, 1), spin=0, elbR=(-1, .1, -.2), armL=(7.4, -2.6, -5.4), curlR=(70, 46, 4))),
        (.13, dict(tum=(0, 0, -20), move=(0, 0, -2.6), spin=-330, hips=(8, 0, 0), chest=(0, 0, -6), gp=(-4.4, -1.6, 3.8))), (.185, dict(aim, **hold_, spin=-360, shR=(0, 0))), (.23, dict(aim, **hold_)), (.31, dict(aim, **hold_)), (.36, dict(crouch, move=(0, .2, -12.2), hips=(40, 0, -10), head=(-28, 0, 16), dw=(-.44, .88, .26))), (.378, dict(up=(0, 0, 1.0), footL=f(3.7, -6.8, 2.4), footR=f(-3.6, 6.9, 1.8), palw=.3, tum=(0, 0, -4), move=(0, .3, -8.6), hips=(22, 0, -8), head=(-18, 0, 12), gp=(-8.0, -1.2, -1.6), gr=-6, dw=(-.86, -.02, .52)))]
    was = None; low = -11.0; pre = None
    for t, y, d, l, h, sw, ft in six:
        b, a = st(y, d, l, h, sw); was = ft if was is None else was; new = ft is not was; lift = dict(ft, up=(0, 0, 1.6 if ft in (f4, f6) else 1.0 if ft in (f3, f5) else .5), **{k: .5 * (np.array(was[k]) + np.array(ft[k])) + V(0, 0, 3.6) for k in ('footL', 'footR') if np.linalg.norm(np.array(was[k]) - np.array(ft[k])) > .5}) if new else ft; was = ft; z = b['move'][2]; b['move'] = (0, .6, .55 * z + .45 * low); low = a['move'][2]; b['hips'] = (b['hips'][0], 6 if ft in (f4, f5) else -4, 16 if ft in (f4, f5) else -12); a['up'] = (0, 0, 0)
        if pre:      # the body comes round over the whole way, the point sweeping past the foe: not all at once at the start
            b['tum'] = (0, 0, .42 * pre[0] + .58 * y); q = .5 * np.array(pre[1]) + .5 * np.array(d) + V(0, -.45, .10); b['dw'] = tuple(q / np.linalg.norm(q)); b['gp'] = tuple(.35 * np.array(pre[2]) + .65 * np.array(b['gp'])); b['gr'] = .4 * pre[3] + .6 * b['gr']
        pre = (y, d, a['gp'], a['gr'])
        S += [(t - (.034 if t < .44 else .046), dict(b, **lift)), (t, dict(a, **ft)), (t + .021, dict(a, **ft, chest=(a['chest'][0] + 3, 0, a['chest'][2] + 5), move=(0, -1.3, a['move'][2] - .5)))]
    b, a = st(-34, (-.86, -.50, .10), 10, 2.8)
    S += [(.818, dict(b, tum=(0, 0, -44), move=(0, .8, -5.6), up=(0, 0, .8), **dict(f6, footL=f(3.4, -7.0, 3.2), fpL=(14, 20), footR=f(-3.4, -3.0, 2.6), fpR=(26, -30)))), (.85, dict(b, tum=(0, 0, -70), hips=(20, 0, -14), move=(0, 1.2, -9.4), gp=(-7.4, .4, -6.8), up=(0, 0, 0), **f6)), (.878, dict(go=8, tum=(0, 0, -30), move=(0, -.4, -8.2), gp=(-6.0, -3.0, -6.2), footL=f(3.4, -17.6, 2.6), fpL=(-10, 6))), (.905, dict(a, go=9, tum=(0, 0, -16), move=(0, -1.6, -9.4), hips=(28, 0, 0), gp=(-4.6, -8.4, -1.6), gr=-7.4, spine=(8, -10, 0), footL=f(3.2, -22), fpL=(0, 6), footR=f(-3.4, 1.4), fpR=(36, -44))), (.985, dict(go=9.6, tum=(0, 0, -10), chest=(8, 0, 20), move=(0, -1.8, -9.8), armL=(7.0, 3.6, -3.4))),
        (1.058, dict(tum=(0, 0, 38), go=7.6, move=(0, -.2, -8.0), hips=(22, 0, 8), chest=(6, 0, 16), head=(-12, 0, -34), gp=(2.4, -9.8, -1.6), gr=-8.8, elbR=(-.9, -.2, -.4), dw=(.93, -.30, .20), footL=f(3.4, -18.6, 2.6), fpL=(20, 14), footR=f(-3.0, 0, .4), fpR=(26, -36))),
        (1.10, dict(tum=(0, 0, 50), go=6, move=(0, .8, -9.4), hips=(28, 0, 14), spine=(12, 0, 14), chest=(8, 0, 28), neck=(-8, 0, -22), head=(-14, 0, -50), gp=(4.6, -9.4, -5.8), gr=-10.2, elbR=(-.7, -.5, -.6), dw=(.84, .50, -.20), dn=(.3, .2, 1), footL=f(4.4, -12.6, 1.2), fpL=(6, 42), knL=(.7, -.8, 0), footR=f(-3.4, .8), fpR=(34, -30), armL=(7.6, -3.0, -3.0), hdL=(.4, -.8, .4))),
        (1.16, dict(tum=(0, 0, 60), go=4.4, move=(0, 1.0, -12.6), hips=(34, 0, 18), footL=f(4.8, -9.6), fpL=(0, 50))), (1.21, dict(tum=(0, 0, 66), go=4.0, move=(0, 1.2, -13.6), hips=(38, 0, 18), chest=(8, 0, 32), head=(-16, 0, -58), dw=(.80, .58, -.18))),
        (1.243, dict(tum=(0, 0, 34), go=10.4, move=(0, -.6, -10.2), hips=(36, 0, 8), spine=(14, 0, 4), chest=(14, 0, 14), neck=(-10, 0, -10), head=(-22, 0, -22), gp=(2.6, -9.2, -6.0), gr=-9.0, dw=(.84, .22, -.24), footL=f(2.4, -18.0, 1.6), fpL=(8, 14), knL=(.4, -1, 0), footR=f(-2.4, -2.6), fpR=(40, -34), armL=(8.4, .6, -2.0), hdL=(.8, .3, .4))),
        (1.27, dict(tum=(0, 0, -6), go=12.6, move=(0, -.8, -8.6), hips=(26, 0, 0), spine=(10, 0, 0), chest=(12, 0, 2), head=(-18, 0, 2), gp=(-1.6, -8.4, -5.0), gr=-7.0, elbR=(-1, .1, -.2), dw=(.36, -.88, -.18), footL=f(1.4, -20.5), fpL=(0, 8), knL=(.3, -1, 0), footR=f(-2.2, -4.6), fpR=(50, -44))),
        (1.295, dict(tum=(0, 0, -44), go=14, up=(0, 0, .4), move=(0, -.4, -2.6), hips=(-2, 0, -4), spine=(-4, 0, -4), chest=(-4, 0, -14), neck=(0, 0, 6), head=(0, 0, 20), gp=(-5.8, -5.0, .8), dw=(-.36, -.58, .74), footR=f(-2.4, -7.0, .6), fpR=(58, -60), armL=(8.4, -.6, -4.0), hdL=(.8, 0, .1))),
        (1.335, dict(tum=(0, 0, -62), go=14.8, up=(0, 0, .8), move=(0, -.3, -1.6), gp=(-6.0, -4.6, 1.8), dw=(-.40, -.44, .82), footR=f(-2.4, -9.0, 1.6), fpR=(60, -80))),
        (1.385, dict(tum=(0, 0, -122), go=16.6, up=(.8, 0, .6), move=(0, 0, -1.6), hips=(-6, 0, -4), spine=(-6, 0, -6), chest=(-6, 0, -16), head=(4, 0, 24), gp=(-6.4, -1.2, 3.4), shR=(24, 4), dw=(-.30, .28, .92), footL=f(1.2, -20.5, .5), fpL=(28, -76), footR=f(-3.0, -14.6, 3.6), fpR=(44, -130), armL=(8.8, -1.4, -3.0))),
        (1.435, dict(tum=(0, 0, -178), go=18.4, up=(2.2, 0, .2), move=(0, -.6, -2.6), gp=(-6.6, -2.0, 1.4), dw=(-.20, .24, .95), footL=f(.2, -19.2, 1.2), fpL=(20, -140), footR=f(4.6, -18.6, 2.4), fpR=(24, -186))),
        (1.49, dict(tum=(0, 0, -206), go=20, up=(4.2, -.6, 0), move=(-.8, -1.4, -6.0), hips=(8, 0, -6), spine=(-2, 0, -6), chest=(-4, 0, -12), neck=(0, 0, 8), head=(-6, 0, 28), gp=(-6.6, -2.6, -.4), shR=(10, 0), gr=-7.4, dw=(-.16, .18, .97), footL=f(-2.4, -16.2), fpL=(0, -164), footR=f(8.6, -25.6), fpR=(0, -236), armL=(9.6, 1.6, -5.4), hdL=(.85, .1, -.45), hnL=(.4, .3, .8), curlL=(12, 8, 12))),
        (1.545, dict(tum=(0, 0, -218), move=(-1.4, -1.5, -6.8), hips=(12, 0, -8), chest=(2, 0, -18), head=(-10, 0, 32))), (1.62, dict(tum=(0, 0, -209), move=(-1.0, -1.4, -3.0), hips=(1, 0, -6), chest=(-11, 0, -13), head=(-1, 0, 34), dw=(-.02, .02, 1), armL=(9.8, 1.0, -4.6))), (1.76, dict(tum=(0, 0, -212), move=(-2.4, -1.4, -2.0), hips=(-3, 4, -8), chest=(-19, -4, -17), head=(5, 9, 42), dw=(.30, -.16, 1), armL=(10.0, -.4, -4.0))), (1.92, dict(tum=(0, 0, -213), move=(.2, -1.4, -4.4), hips=(5, -3, -6), chest=(-7, 2, -13), head=(-4, -5, 34), dw=(-.24, .12, 1), armL=(5.6, 1.8, -9.2))),
        *((t + .13, p) for t, p in [(1.99, dict(tum=(0, 0, -224), go=19, up=(2.4, 0, 0), move=(0, -.4, -6.6), hips=(12, 0, -10), footL=f(-2.4, -16.2), fpL=(0, -182), footR=f(8.2, -24.8), fpR=(22, -240))), (2.06, dict(tum=(0, 0, -276), go=17.2, up=(-.2, 0, 0), move=(0, 0, -2.8), hips=(12, 0, -20), chest=(-2, 0, -8), neck=(0, 0, 10), head=(-3, 0, 26), gp=(-6.6, -2.8, -3.6), dw=(-.50, -.30, .72), footL=f(-2.4, -16.6, .4), fpL=(20, -262), footR=f(6.4, -12.6, 4.6), fpR=(24, -300), armL=(5.8, -3.0, -7.4))),
        (2.14, dict(tum=(0, 0, -330), go=17.4, up=(-.4, 0, 0), move=(0, .4, -3.0), dw=(-.34, -.70, .56), footL=f(.9, -21.4, 3.0), fpL=(18, -336), footR=f(-1.7, -15.7), fpR=(4, -408), armL=(5.2, -5.0, -7.2))),
        (2.24, dict(g0, go=20, tum=(0, 0, -360), lw=.2, dw=(-.10, -.92, .30), footL=f(1.5, -23.7), fpL=(0, -368), footR=f(-1.7, -15.7), fpR=(6, -420))), (2.36, dict(g0, go=20, tum=(0, 0, -360), footL=f(1.5, -23.7), fpL=(0, -368), footR=f(-1.7, -15.7), fpR=(0, -422))), (2.56, dict(g0, go=20, tum=(0, 0, -360), footL=f(1.5, -23.7), fpL=(0, -368), footR=f(-1.7, -15.7), fpR=(0, -422)))])]
    clip('Clockwork', S, 2.45, hit=1.295, hits=[q[0] for q in six] + [.90], freeze=.20, trail=[1.23, 1.40])
    if not os.environ.get('NOTAKE'):
        # a coil with the spear over her shoulder while time stops; one cut as she bursts out of it; three stabs to three sides; the whole body thrown behind the long one; then down to the floor and up through the great cut
        D = lambda **k: dict(dict(root=0., gr=-6.5, high=0., drop=0., turn=0., wide=1.), **k); segs = [('sword_dash', [(0, .01, D()), (.05, .05, D()), (.10, .10, D()), (.15, .15, D(drop=.8)), (.33, .215, D(drop=1.2)), (.37, .255, D(root=2., high=.8)), (.40, .285, D(root=4., high=.6)), (.43, .335, D(root=5.5, gr=-7.)), (.455, .36, D(root=6., gr=-7.5))])]
        segs.append(('kick_spin', [(.495, .20, D(root=6.4, drop=1.6)), (.54, .32, D(root=7., drop=.6, high=.6)), (.59, .44, D(root=7.4, high=1.6)), (.65, .60, D(root=7.8, high=.6)), (.70, .72, D(root=8., drop=.6)), (.755, .84, D(root=8., drop=1.6, gr=-7.5)), (.775, .88, D(root=8., drop=1.8, gr=-7.5))]))
        O = lambda **k: dict(dict(root=8., gr=-3., high=0., turn=0., drop=0., dw=(-.08, -.98, .16), dn=(-.2, .16, 1)), **k)
        segs += [('overhand_throw', [(.818, .19, O()), (.85, .27, O(drop=1.)), (.88, .335, O(root=10.5, gr=-5.)), (.905, .375, O(root=12., gr=-8., dw=(-.04, -.99, .10))), (.985, .40, O(root=12.4, gr=-8.6, dw=(-.04, -.99, .06)))]),
            ('sword_combo', [(1.06, .09, D(root=10., turn=-14.)), (1.12, .135, D(root=9.4, turn=-24., drop=1.)), (1.21, .175, D(root=9.2, turn=-30., drop=2.)), (1.245, .21, D(root=11., turn=-20., drop=1.2)), (1.272, .24, D(root=12.6, turn=0.)), (1.295, .27, D(root=13.8, turn=14.)), (1.335, .30, D(root=15., turn=34., high=.8)), (1.385, .32, D(root=16.4, turn=84., high=1.4))]), ('sword_combo', [(1.435, .335, D(root=17.6, turn=126., high=.6, wide=1.08, armL=(8., -1., -3.6))), (1.49, .355, D(root=18.4, turn=146., wide=1.3, armL=(9.0, 1.2, -3.4), drop=1.)), (1.545, .36, D(root=18.4, turn=152., wide=1.3, armL=(9.0, 1.2, -3.4), drop=2.0)), (1.62, .365, D(root=18.4, turn=147., wide=1.3, armL=(9.0, 1.2, -3.4), drop=.4)), (1.92, .375, D(root=18.4, turn=148., wide=1.3, armL=(9.0, 1.2, -3.4), drop=1.))])]
        q3 = lambda p: {k: ((v[0], v[1], v[2] + 360) if k == 'tum' else (v[0], v[1] + 360) if k in ('fpL', 'fpR') else v) for k, v in p.items()}
        film('Clockwork', segs, lambda e: [(t, q3(p)) for t, p in S if t > 2.0], 2.45, hit=1.295, hits=[.43, .54, .65, .755, .90], freeze=.20, trail=[1.23, 1.40])
    # ------------------------------------------------ held: she goes up in a pillar of light and comes down with the point first
    knee = dict(tum=(0, 0, 0), go=0, move=(0, .6, -9.4), hips=(10, 0, -8), spine=(8, 0, 2), chest=(8, 0, 4), neck=(-2, 0, 2), head=(2, 0, 2), shR=(0, 12), shL=(0, 12), gp=(-3.0, -8.2, -6.2), gr=2.6, gl=2.4, lw=1, dw=(0, -.12, -1), dn=(0, -1, 0), tR=-1, tL=-1, elbR=(-1, .3, -.4), elbL=(1, .3, -.4), hdL=(-.75, -.6, .1), curlL=(104, 72, 0), footL=f(2.3, -5.6), fpL=(0, 8), knL=(.25, -1, 0), footR=f(-2.0, 6.8, 1.3), fpR=(62, -6), knR=(-.15, -1, -.2))
    star_tail = []; slow = lambda K: [(t if t <= .98 else .98 + (t - .98) * 1.30, p) for t, p in K]
    STAR = slow([(0, dict(aim, **hold_, raw=1, spin=0)), (.05, dict(aim, **hold_, spin=0)), (.078, dict(aim, **hold_, move=(0, .3, -8.4), dw=(-.46, .87, .27))),
        # up on her back leg with the free hand held out to the foe; then down, turning away; then wound right up behind the spear
        (.104, dict(crouch, tum=(0, 0, 6), move=(.2, .5, -11.6), hips=(35, 0, -12), spine=(13, 0, -6), chest=(6, 0, -10), neck=(-14, 0, 10), head=(-24, 0, 24), gp=(-10.4, 1.4, -4.0), gr=-8.6, dw=(-.42, .80, .42), palw=0, armL=(4.6, -6.0, 6.4), elbL=(1, .3, -.3), hdL=(0, -.65, .75), hnL=(.6, .4, .6), curlL=(6, 4, 14))),
        (.130, dict(crouch, tum=(0, 0, -6), move=(0, .2, -13.4), hips=(46, 0, -14), spine=(16, 0, -8), chest=(10, 0, -14), neck=(-16, 0, 12), head=(-34, 0, 26), gp=(-10.8, .8, -5.0), gr=-9.0, dw=(-.46, .70, .54), palw=0, elbL=(1, .3, -.3), hdL=(0, -.65, .75), hnL=(.6, .4, .6), curlL=(6, 4, 14), armL=(4.2, -5.6, 7.2))),
        (.16, dict(crouch, tum=(0, 0, -10), move=(0, .5, -14.6), palw=0, elbL=(1, .3, -.3), hdL=(0, -.65, .75), hnL=(.6, .4, .6), curlL=(6, 4, 14), armL=(3.4, -4.6, 8.2), hips=(50, 0, -20), spine=(19, 0, -10), chest=(10, 0, -24), neck=(-16, 0, 10), head=(-32, 0, 22), gp=(-11.0, .8, -5.6), gr=-9.0, dw=(-.42, .56, .70))),
        (.174, dict(move=(0, .5, -14.9), hips=(54, 0, -20), chest=(15, 0, -24), head=(-38, 0, 22), dw=(-.44, .62, .64))),
        (.195, dict(tum=(14, 0, -8), up=(0, 0, .5), move=(0, -.2, -5.0), hips=(16, 0, -10), spine=(-6, 0, -4), chest=(-14, 0, -10), neck=(2, 0, 0), head=(14, 0, 4), gp=(-6.6, -4.0, 1.6), shR=(24, 6), gr=-4, dw=(-.16, -.34, .93), palw=0, armL=(6.2, 2.0, -9.0), hdL=(.3, .3, -.9), footL=f(2.4, -3.6, 1.2), fpL=(34, 8), footR=f(-2.2, 3.2, 1.6), fpR=(44, -20))),
        (.235, dict(tum=(10, 0, 0), up=(0, 0, 13), fw=0, move=(0, 0, .4), hips=(-8, 0, -6), spine=(-10, 0, -4), chest=(-14, 0, -6), head=(18, 0, 0), gp=(-4.6, -3.6, 4.4), shR=(34, 6), dw=(0, -.10, 1), armL=(5.4, 2.8, -9.4), footL=(1.8, .4, G - 1.0), fpL=(66, 4), knL=(.1, -1, 0), footR=(-2.4, 7.0, G + 4.0), fpR=(70, -4), knR=(-.1, -1, 0))),
        (.29, dict(up=(0, 0, 44))), (.485, dict(knee, up=(0, 0, 60), move=(0, .4, -3.0), footL=f(2.3, -3.0, 5.0), footR=f(-2.0, 4.0, 6.0), fw=0)), (.545, dict(knee, tum=(58, 0, 0), up=(0, 0, 27.0), move=(0, .2, -1.0), hips=(6, 0, -4), spine=(4, 0, 0), chest=(6, 0, 0), head=(-10, 0, 2), gp=(-3.0, -8.4, -4.4), footL=f(2.4, -3.4, 7.5), fpL=(56, 8), footR=f(-2.0, 5.0, 4.0), fpR=(80, -6), fw=0)), (.598, dict(knee, tum=(46, 0, 0), up=(0, 0, 8.0), move=(0, .2, -1.0), hips=(10, 0, -4), spine=(10, 0, 0), chest=(14, 0, 0), head=(-6, 0, 2), gp=(-3.0, -8.4, -4.4), footL=f(2.4, -3.4, 7.5), fpL=(40, 8), footR=f(-2.0, 7.0, .8), fpR=(80, -6), fw=0)), (.618, dict(knee, tum=(32, 0, 0), up=(0, 0, 1.0), move=(0, .4, -6.6), hips=(8, 0, -6), chest=(10, 0, 0), head=(8, 0, 4), gp=(-3.6, -8.0, -4.4), footL=f(2.8, -6.6), footR=f(-2.6, 7.6, 1.2))), (.640, dict(knee, tum=(16, 0, 0), up=(0, 0, 0), move=(0, .4, -11.2), hips=(22, 0, -8), spine=(12, 0, 0), chest=(14, 0, 0), neck=(-4, 0, 2), head=(-4, 0, 4), gp=(-5.0, -8.6, -4.4), gr=4.4, dw=(-.10, -.30, -.95), footL=f(3.2, -8.0), fpL=(0, 14), footR=f(-3.2, 9.6, .6), fpR=(58, -20))), (.700, dict(knee, move=(0, .4, -13.0), hips=(40, 0, -10), spine=(18, 0, 2), chest=(17, 0, -4), neck=(-2, 0, 6), head=(4, 0, 8), lw=0, gp=(-9.6, -6.8, -3.6), gr=5, dw=(-.20, -.62, -.76), armL=(8.6, -1.0, -1.4), hdL=(.9, .2, .3), curlL=(8, 6, 14), footL=f(3.4, -8.4), fpL=(0, 14), footR=f(-3.4, 10.6, 0), fpR=(52, -24))), (.78, dict(knee, move=(0, .4, -12.7), hips=(37, 0, -11), spine=(17, 0, 2), chest=(15, 0, -7), neck=(-5, 0, 7), head=(-4, 0, 10), lw=0, gp=(-9.6, -6.6, -3.6), gr=5, dw=(-.22, -.62, -.75), armL=(9.0, -.2, -.2), hdL=(.9, .2, .4), curlL=(8, 6, 14), footL=f(3.4, -8.4), fpL=(0, 14), footR=f(-3.4, 10.6, 0), fpR=(52, -24))), (.90, dict(knee, move=(0, .5, -12.3), hips=(31, 0, -10), spine=(14, 0, 0), chest=(14, 0, -7), neck=(-4, 0, 6), head=(-8, 0, 12), lw=0, gp=(-9.6, -6.2, -3.4), gr=5, dw=(-.22, -.62, -.75), armL=(8.8, -1.6, -2.4), hdL=(.8, 0, .1), curlL=(10, 8, 14), footL=f(3.4, -8.4), fpL=(0, 14), footR=f(-3.4, 10.6, 0), fpR=(52, -24))),
        (.98, dict(knee, tum=(0, 0, 3), move=(0, .6, -10.0), hips=(25, 0, -8), spine=(8, 0, 0), chest=(10, 0, -4), neck=(-4, 0, 6), head=(-8, 0, 4), lw=0, gp=(-9.8, -5.6, -3.4), gr=4, dw=(-.36, -.52, -.76), armL=(8.4, -2.0, -3.0), hdL=(.8, -.2, .1), curlL=(10, 8, 14), footL=f(3.2, -8.0), fpL=(0, 14), footR=f(-3.2, 9.4, 1.0), fpR=(54, -28))),
        (1.02, dict(tum=(0, 0, -8), move=(0, 1.4, -8.4), hips=(12, 0, -6), chest=(2, 0, -2), head=(-2, 0, 0), gp=(-9.6, -7.0, -4.6), dw=(-.40, -.50, -.76))),      # the point does not let go at once: she leans back and pulls
        # out of the crater she turns once round herself, and the spear goes round with her, low, then rising into the guard
        (1.078, dict(knee, tum=(0, 0, -58), move=(0, .4, -8.8), hips=(20, 0, -6), spine=(6, 0, -4), chest=(4, 0, -16), neck=(-4, 0, 10), head=(-10, 0, 30), lw=0, gp=(-10.4, -2.4, -4.8), gr=-10.2, dw=(-.55, .80, -.24), dn=(0, .3, 1), elbR=(-1, .1, -.2), armL=(8.6, -1.8, -2.4), hdL=(.9, 0, .2), curlL=(8, 6, 14), curlR=(100, 72, 0), footL=f(3.0, -7.6), fpL=(4, -30), footR=f(1.6, 7.4, 2.4), fpR=(34, -90))),
        (1.16, dict(tum=(0, 0, -172), up=(1.8, 0, 0), move=(0, .2, -7.4), hips=(20, 0, -4), spine=(6, 0, -4), chest=(3, 0, -20), neck=(-4, 0, -8), head=(-10, 0, -26), dw=(.88, .44, -.16), armL=(6.2, -3.6, -4.6), footL=f(-.2, -7.0, 1.2), fpL=(30, -120), footR=f(6.4, 1.4), fpR=(6, -186))),
        (1.232, dict(tum=(0, 0, -268), up=(1.8, 0, 0), move=(0, .2, -4.6), hips=(13, 0, -4), chest=(0, 0, -16), armL=(5.4, -4.6, -5.2), hdL=(.2, -.8, -.2), neck=(0, 0, 6), head=(-4, 0, 14), dw=(.50, -.86, .0), gr=-9.4, footL=f(-3.6, -7.2, 2.8), fpL=(16, -266), footR=f(5.6, 2.0), fpR=(10, -240))),
        (1.268, dict(tum=(0, 0, -306), footL=f(-1.0, -6.6, .6), fpL=(6, -310), footR=f(2.4, 4.8, 3.2), fpR=(30, -320))),
        (1.31, dict(tum=(0, 0, -338), up=(.4, 0, 0), move=(0, .4, -5.0), hips=(8, 0, -10), spine=(2, 0, -2), chest=(2, 0, -4), head=(-5, 0, 20), gp=(-9.0, -3.6, -4.0), gr=-6.6, dw=(-.50, -.80, .24), armL=(6.6, -3.0, -5.4), hdL=(.7, -.4, .1), footL=f(1.6, -4.4), fpL=(0, -352), footR=f(-1.6, 4.4), fpR=(4, -404))),
        (1.39, dict(g0, up=(0, 0, 0), tum=(0, 0, -360), lw=.1, gr=-4, move=(0, .6, -5.2), hips=(14, 0, -22), gp=(-7.8, -3.4, -4.6), dw=(-.40, -.90, .16), footL=f(1.5, -3.7), fpL=(0, -368), footR=f(-1.7, 4.3), fpR=(0, -420))), (1.54, dict(g0, tum=(0, 0, -360), move=(0, .5, -4.4), dw=(-.10, -.98, .06), footL=f(1.5, -3.7), fpL=(0, -368), footR=f(-1.7, 4.3), fpR=(0, -422))), (1.66, dict(g0, tum=(0, 0, -360), footL=f(1.5, -3.7), fpL=(0, -368), footR=f(-1.7, 4.3), fpR=(0, -422))), (1.86, dict(g0, tum=(0, 0, -360), footL=f(1.5, -3.7), fpL=(0, -368), footR=f(-1.7, 4.3), fpR=(0, -422)))]); clip('Star', STAR, 1.80, hit=.62); star_tail = [(t, p) for t, p in STAR if t > 1.02]
    if not os.environ.get('NOTAKE'):      # held: the same coil, deeper; off both feet; at the top she draws the spear back over her head and hurls herself down behind it
        tail0 = star_tail; D = lambda **k: dict(dict(root=0., gr=-6.5, high=0., drop=1.2, turn=0.), **k); O = lambda **k: dict(dict(root=0., gr=-3., high=0., drop=0., dw=(-.05, -.42, -.90), dn=(0, -1, 0)), **k)
        film('Star', [('sword_dash', [(0, .17, D(drop=1.)), (.078, .20, D()), (.13, .215, D(drop=2.2)), (.16, .22, D(drop=3.)), (.174, .225, D(drop=3.6))]), ('jump_attack', [(.200, .57, dict(root=0., gr=-5., high=0.)), (.235, .66, dict(root=0., gr=-5., high=10.)), (.29, .76, dict(root=0., gr=-5., high=38.)), (.39, .86, dict(root=0., gr=-5., high=47.))]),
            ('overhand_throw', [(.485, .24, O(high=58., dw=(-.10, -.75, .66))), (.545, .285, O(high=27., dw=(-.06, -.60, -.80))), (.598, .33, O(high=6.)), (.62, .37, O(gr=1.)), (.645, .41, O(gr=3., drop=1.2)), (.98, .62, O(gr=3., drop=.4))])], lambda e: tail0, 1.80, hit=.62)
    if not os.environ.get('NOTAKE'):      # the ultimate: the leap that brings the stars down on the stage, laid over the acting of moves.py
        def lay(t0, t1, W, **o):
            """Puts a piece of data over [t0, t1] of the ultimate, softly at both ends."""
            film('Lay', [('jump_attack', [(t - t0, u, dict(dict(root=0., gr=1.5, high=0., drop=0., wide=1.3), **o, **h)) for t, u, h in W])], lambda e: [], t1 - t0); a, b = A.C.anims.pop('Lay'), A.C.anims['Ult']; T = np.arange(len(b['t'])) / b['fps']; Ta = np.arange(len(a['t'])) / a['fps']; Z = np.array([np.interp(T - t0, Ta, np.asarray(a['t'], float)[:, j]) for j in range(3)]).T; b['t'] = np.array(b['t'], float)
            for i, t in enumerate(T):
                w = float(sm(t0, t0 + .06, t) * sm(t1, t1 - .09, t)) if t0 < t < t1 else 0.
                if w <= 0: continue
                b['t'][i] = b['t'][i] * (1 - w) + Z[i] * w
                for k in ('q', 'x'):
                    for n, y in b[k].items():
                        if n not in a[k]: continue
                        z = np.array([np.interp(t - t0, Ta, np.asarray(a[k][n])[:, j]) for j in range(len(y[i]))])
                        if k == 'q':
                            z = z / np.linalg.norm(z); z = z if z @ y[i] > 0 else -z; v = y[i] * (1 - w) + z * w; y[i] = v / np.linalg.norm(v)
                        else: y[i] = y[i] * (1 - w) + z * w
        lay(6.20, 6.70, [(6.20, .50, {}), (6.25, .60, {}), (6.30, .76, dict(high=-1.5)), (6.35, .95, dict(high=-1.5)), (6.39, 1.12, dict(high=0.)), (6.42, 1.30, {}), (6.55, 1.36, dict(drop=.8)), (6.70, 1.46, {})], dw=(-.30, -.16, .94), dn=(0, -1, 0), armL=(8.6, 1.2, -1.2))
    A.fps = 30
    for n in ('Sweep', 'Lunge', 'Flurry', 'Whirl', 'Skill'): A.C.anims.pop(n, None)      # the blows before these
