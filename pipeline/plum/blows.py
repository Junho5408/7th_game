"""The plum-blossom blows, in real seconds. Their bodies come from recorded moves (capture/*.json, Mesh2Motion, CC0); drawing and putting away the sword is keyed here."""
from kit import *; from motion import euler, rot; import moves as M_, capture, os
CAP = os.path.dirname(os.path.abspath(__file__)) + '/capture'
def make(A, C, G, bt, rest):
    BASE = M_.BASE; arr = lambda p: {k: np.atleast_1d(np.asarray(v, float)) for k, v in p.items()}; T = {n: capture.Take(A, n, G, CAP) for n in ('dash', 'combo', 'flurry')}; mix = M_.mixp
    root = lambda n, u: T[n].leg * float(np.interp(u, np.arange(len(T[n].root)) / 60, [q[1] for q in T[n].root]) - T[n].root[0][1])
    def look(p, w=.75):
        """Whatever the body does, her eyes stay on the foe before her."""
        R = euler(p['tum']) @ A.trunk({**BASE, **p})[0]; N = R @ euler(p['neck']) @ euler(p['head']); f = N @ V(0, -1, 0); y = math.degrees(math.atan2(f[0], -f[1])); pi = math.degrees(math.asin(np.clip(-f[2], -1, 1))); p['neck'] = p['neck'] + V(-.4 * w * np.clip(pi - 4, -50, 50), 0, -.4 * w * np.clip(y, -70, 70)); p['head'] = p['head'] + V(-.6 * w * np.clip(pi - 4, -45, 45), 0, -.6 * w * np.clip(y, -70, 70)); return p
    def take(n, u, go=0., eyes=.75, sheath=(.42, .70, -.58), **k):
        p = arr(T[n].pose(u, root=go, **k)); p['gl'] = p.pop('armL'); p = {q: v for q, v in p.items() if q in BASE}; p.update(arr(dict(sh=0, on=1, fw=1, curlR=(74, 48, 0), curlL=(64, 42, 0)))); p['sd'] = euler(p['tum']) @ A.trunk({**BASE, **p})[0] @ nrm(sheath); return look(p, eyes) if eyes else p
    def guard(go=0., p=bt, **k): p = arr({**{q: BASE[q] for q in BASE}, **p, 'fw': 1, 'go': go, **k}); p['footL'] = p['footL'] - V(0, go, 0); p['footR'] = p['footR'] - V(0, go, 0); return p
    def home(p, out):
        """Where fist and point are when the sword is `out` units drawn from the sheath of this pose."""
        q = arr({**BASE, **p}); d = nrm(q['sd']); m, _ = A.trunk(q); W = m.T @ euler(q['tum']).T; return dict(sh=0, on=1, gp=q['gl'] + W @ d * (M_.MOUTH - out), dw=d)
    def near(b, a):      # no turn unwinds: the later pose takes the round it is on
        b = dict(b); n = 360 * np.round((a['tum'][2] - b['tum'][2]) / 360)
        if n: b['tum'] = b['tum'] + V(0, 0, n); b['fpL'] = b['fpL'] + np.array([0, n]); b['fpR'] = b['fpR'] + np.array([0, n])
        for S in 'LR': b['fp' + S] = b['fp' + S] + np.array([0, 360 * np.round((a['fp' + S][1] - b['fp' + S][1]) / 360)])
        return b
    def line(*L):
        """[(from, fade, pose(t)), ...] one after the other."""
        def f(t):
            o = L[0][2](t)
            for t0, fade, g in L[1:]:
                if t > t0: o = mix(o, near(g(t), o), float(sm(0, 1, (t - t0) / max(1e-6, fade))))
            return o
        return f
    def away(t0, end, go, D=.46, p=bt):
        """The sword goes home: a turn of the wrist, the back of the blade along the mouth, in."""
        g = guard(go, p); g2 = dict(g); g2.update(arr(dict(gl=(3.3, -.6, -7.8), sd=(.55, .83, -.08), chest=(6, 0, 20), head=(2, 0, 4), neck=(2, 0, 4), on=1, curlR=(74, 48, 0)))); a, b, c, d = t0 + .20 * D, t0 + .50 * D, t0 + .58 * D, t0 + .92 * D
        fl = {**g, **arr(dict(sh=0, on=1, gp=(-4.2, -6.4, -7.0), dw=(-.55, -.55, -.62), curlR=(74, 48, 0)))}; m = {**g2, **arr(home(g2, 6.4))}; ins = lambda t: {**g2, **arr(dict(sh=1, out=6.4 * (1 - sm(c, d, t)), gl=(3.1, -.6 - 1.9 * sm(c, d, t), -7.5)))}
        return [(t0, .34 * D, lambda t: fl), (a, b - a, lambda t: m), (c, 1e-3, ins), (d, .30, lambda t: g)]
    def step(f, *L):      # a foot that changes its place is lifted
        def g(t):
            o = dict(f(t))
            for S, a, b, h in L:
                u = float(np.clip((t - a) / (b - a), 0, 1))
                if 0 < u < 1: o['foot' + S] = o['foot' + S] + V(0, 0, h * math.sin(math.pi * u)); o['fp' + S] = o['fp' + S] + np.array([16 * math.sin(math.pi * u), 0])
            return o
        return g
    def clip(n, D, f, go, **marks): A.clip(n, D, f, marks=dict(go=[[round(i / 60, 4), round(float(go(i / 60)), 3)] for i in range(round(D * 60) + 1)], **marks))
    ip = lambda t, *K: float(np.interp(t, [k[0] for k in K], [k[1] for k in K])); ez = lambda t, *K: (lambda i: K[i][1] + (K[i + 1][1] - K[i][1]) * float(sm(K[i][0], K[i + 1][0], t)))(max(0, min(len(K) - 2, int(np.searchsorted([k[0] for k in K], t)) - 1)))
    A.fps = 60
    low = lambda go, u=.20: (lambda p: {**p, **arr(dict(sh=1, on=1, gl=(3.0, -1.9, -7.4), elbL=(.9, .9, -.2), sd=(.62, .74, -.26)))})(take('dash', u, go))
    # 1 the draw: out of the sheath into a long low cut
    g1 = lambda t: ez(t, (.03, 0), (.15, 21), (.34, 24)); u1 = lambda t: ip(t, (0, .20), (.06, .24), (.10, .285), (.145, .36), (.40, .50), (.9, .55))
    clip('Draw', 1.05, step(line((0, 0, lambda t: guard(0)), (0, .05, lambda t: {**low(g1(t), .22), **arr(dict(out=7 * sm(.03, .085, t)))}), (.085, .03, lambda t: take('dash', u1(t), g1(t))), *away(.40, None, 24)), ('L', .46, .66, 1.6), ('R', .60, .80, 1.2)), g1, hit=.118, trail=[.085, .20])
    # 2 the rise: from the floor to the sky
    g2 = lambda t: ez(t, (0, 0), (.13, 11), (.3, 12)); u2 = lambda t: ip(t, (0, .10), (.05, .15), (.115, .27), (.16, .345), (.38, .42), (.9, .46))
    clip('Rise', 1.0, step(line((0, 0, lambda t: take('combo', u2(t), g2(t))), *away(.38, None, 12)), ('L', .44, .62, 1.6), ('R', .56, .76, 1.2)), g2, hit=.118, trail=[.05, .19])
    # 3 the whirl: once round on the ball of the foot, the blade level
    g3 = lambda t: ez(t, (0, 0), (.18, 12), (.35, 13)); u3 = lambda t: ip(t, (0, .47), (.08, .58), (.14, .67), (.20, .79), (.42, .95), (.9, .99)); w3 = lambda t: -360 * float(sm(.0, .19, t))
    clip('Whirl', 1.05, step(line((0, 0, lambda t: take('combo', u3(t), g3(t), turn=w3(t), eyes=.75 * float(sm(.14, .2, t)))), *away(.42, None, 13)), ('L', .02, .15, 1.6), ('L', .48, .66, 1.6), ('R', .60, .80, 1.2)), g3, hit=.165, trail=[.03, .25])
    # 4 falling petals: three cuts in one breath
    g4 = lambda t: ez(t, (0, 0), (.12, 5), (.28, 9), (.44, 13)); u4 = lambda t: ip(t, (0, .22), (.10, .47), (.15, .60), (.26, .84), (.40, 1.08), (.46, 1.17), (.62, 1.24), (1.2, 1.34))
    def sweep4(t, p):      # the hips go with the sword: a low lunge, a crossed twist, then up on the toes with the blade
        def V3(*K): return np.array([ez(t, *[(k[0], k[1][i]) for k in K]) for i in range(3)])
        p['move'] = p['move'] + V3((0, (0, 0, 0)), (.095, (1.2, -2.0, -4.0)), (.16, (.3, -.6, -2.6)), (.245, (-1.5, -1.0, -3.2)), (.30, (-.4, -.4, -2.2)), (.41, (.2, -.9, 1.1)), (.60, (0, 0, 0))); p['hips'] = p['hips'] + V3((0, (0, 0, 0)), (.095, (17, 9, -26)), (.245, (9, -10, 28)), (.41, (-8, 0, -18)), (.60, (0, 0, 0))); p['chest'] = p['chest'] + V3((0, (0, 0, 0)), (.095, (10, 11, -24)), (.245, (7, -12, 26)), (.41, (-18, 0, -14)), (.60, (0, 0, 0)))
        a = ez(t, (0, 0), (.08, 1), (.30, .8), (.41, .35), (.60, 0)); p['footL'] = p['footL'] + V(.5, -2.4, 0) * a; p['footR'] = p['footR'] + V(-.6, 2.6, .7) * a; p['fpR'] = p['fpR'] + np.array([22, 0]) * a; return look(p, .75)
    clip('Petals', 1.15, step(line((0, 0, lambda t: sweep4(t, take('flurry', u4(t), g4(t), wide=1.25, drop=1.6))), *away(.60, None, 13)), ('L', .02, .10, 1.2), ('R', .10, .20, 1.2), ('L', .20, .30, 1.2), ('R', .30, .40, 1.2), ('L', .66, .84, 1.4), ('R', .78, .96, 1.2)), g4, hit=.41, hits=[.095, .245, .41], trail=[.03, .48])
    # 5 the bough breaks: a turning leap and the whole weight on the edge
    g5 = lambda t: ez(t, (0, 0), (.36, 15.3), (.5, 16.2)); u5 = lambda t: ip(t, (0, 1.14), (.08, 1.24), (.18, 1.35), (.28, 1.45), (.345, 1.54), (.39, 1.64), (.80, 1.90), (1.4, 2.0)); h5 = lambda t: 9 * math.sin(math.pi * min(1, max(0, (t - .03) / .345))) ** .85
    def sink5(t, p): k = ez(t, (.36, 0), (.47, 1), (.62, .8), (.80, .1)); p['move'] = p['move'] + V(0, -.5, -1.5) * k; p['chest'] = p['chest'] + V(11, 0, -9) * k; p['hips'] = p['hips'] + V(4, 0, 0) * k; return p      # the weight comes after the edge, then she lets go
    clip('Bough', 1.45, step(line((0, 0, lambda t: sink5(t, take('combo', u5(t), g5(t), high=h5(t), eyes=.75 * float(sm(.24, .34, t))))), *away(.80, None, 16.2, .56)), ('L', .84, 1.04, 1.4), ('R', 1.0, 1.2, 1.2)), g5, hit=.375, trail=[.22, .42], click=1.29)
    # the skill: one breath with the hand on the grip, through the foe, and the sword goes home behind him; at the click everything blooms
    g6 = lambda t: ez(t, (.20, 0), (.30, 62), (.55, 68)); u6 = lambda t: ip(t, (0, .20), (.20, .24), (.235, .285), (.275, .36), (.80, .60), (2, .7))
    still = {**rest, **dict(move=(0, .2, -.5), hips=(0, 0, -16), chest=(0, 0, 6), neck=(6, 0, 4), head=(9, 0, 4), footL=(1.5, 1.5, G), footR=(-1.5, -1.6, G), fpL=(0, 26), fpR=(0, -4), gl=(3.2, -1.0, -8.4), sd=(.60, .79, -.12), sh=1, on=1, curlR=(74, 48, 0))}
    def slow(go):      # upright, without haste
        g = guard(go, still); m = {**g, **arr(home(g, 6.4))}; fl = {**g, **arr(dict(sh=0, on=1, gp=(-6.6, -4.6, -5.4), dw=(-.72, -.40, -.56)))}; return [(.62, .24, lambda t: fl), (.86, .20, lambda t: m), (1.06, 1e-3, lambda t: {**g, **arr(dict(sh=1, gl=(3.1, -1.0 - 1.8 * sm(1.06, 1.30, t), -8.3), out=6.4 - 4.9 * sm(1.06, 1.30, t) - 1.5 * sm(1.42, 1.455, t)))}), (1.80, .30, lambda t: guard(go))]
    clip('Thread', 2.15, step(line((0, 0, lambda t: guard(0)), (0, .13, lambda t: {**low(g6(t), .19), **arr(dict(out=1.2 * sm(.10, .14, t) + 6 * sm(.20, .235, t)))}), (.235, .03, lambda t: take('dash', u6(t), g6(t))), *slow(68)), ('L', .64, .86, 1.6), ('R', .82, 1.02, 1.2), ('L', 1.82, 2.05, 1.2), ('R', 1.9, 2.1, .9)), g6, hit=.27, trail=[.235, .36], click=1.45)
    import swift; swift.make(A, G, arr, look, away, line, clip, guard)
    A.fps = 30
