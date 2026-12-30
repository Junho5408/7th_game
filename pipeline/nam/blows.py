"""The blows of the Emperor's Sword (제왕검형), in real seconds: few, wide, with the whole body behind the edge and a held breath after each.
Their bodies come from recorded moves (capture/*.json, Mesh2Motion, CC0); the salute, the sword raised to the sky and the ways back to the guard are keyed here."""
from kit import *; from motion import euler, rot; import moves as M_, capture, os
CAP = os.path.dirname(os.path.abspath(__file__)) + '/capture'
def make(A, C, G, bt, rest):
    BASE = M_.BASE; arr = lambda p: {k: np.atleast_1d(np.asarray(v, float)) for k, v in p.items()}; T = {n[:-5]: capture.Take(A, n[:-5], G, CAP) for n in sorted(os.listdir(CAP))}; mix = M_.mixp; FIST = dict(curlR=(76, 50, 0), curlL=(76, 50, 0))
    def part(M, k):      # a share of a turn
        q = np.asarray(M_.quat(M), float); q = q if q[3] >= 0 else -q; a = 2 * math.acos(np.clip(q[3], -1, 1)); s_ = np.linalg.norm(q[:3]); return np.eye(3) if s_ < 1e-7 else M_.unquat(np.append(q[:3] / s_ * math.sin(a * k / 2), math.cos(a * k / 2)))
    angles = lambda M: V(math.degrees(math.atan2(M[2, 1], M[2, 2])), math.degrees(math.asin(np.clip(-M[2, 0], -1, 1))), math.degrees(math.atan2(M[1, 0], M[0, 0])))
    def look(p, w=.75):
        """Whatever the body does, her eyes stay on the foe before her."""
        R = euler(p['tum']) @ A.trunk({**BASE, **p})[0]; N = R @ euler(p['neck']) @ euler(p['head']); f = N @ V(0, -1, 0); y = math.degrees(math.atan2(f[0], -f[1])); pi = math.degrees(math.asin(np.clip(-f[2], -1, 1)))
        L = part(N.T @ euler((np.clip(.15 * pi - 9, -13, 3), 0, .15 * np.clip(y, -80, 80))), w); q = R.T @ N @ L; a = math.degrees(math.acos(np.clip((np.trace(q) - 1) / 2, -1, 1))); q = part(q, min(1, 80 / max(a, 1e-6)))      # level, toward the foe, as far as a neck goes
        n = part(q, .42); p['neck'] = angles(n); p['head'] = angles(n.T @ q); return p
    def take(n, u, go=0., eyes=.9, lh=1, add=None, ls=0, lv=-1, **k):
        p = arr(T[n].pose(u, root=go, **k)); p = {q: v for q, v in p.items() if q in BASE}; p.update(arr(dict(FIST, sh=0, on=1, lh=lh, fw=1, lv=lv)))
        for q, v in (add or {}).items(): p[q] = p[q] + np.asarray(v, float)
        p.update(arr(dict(ls=ls))); return look(p, eyes) if eyes else p
    def world(p, go=0., **k): p = arr({**{q: BASE[q] for q in BASE}, **p, 'fw': 1, 'go': go, **k}); p['footL'] = p['footL'] - V(0, go, 0); p['footR'] = p['footR'] - V(0, go, 0); return p
    guard = lambda go=0., **k: world(bt, go, **k)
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
    v3 = lambda t, *K: V(*[ez(t, *[(k[0], k[1][i]) for k in K]) for i in range(3)])
    A.fps = 60
    # 0 the draw, out of the walk of life: a low gathering over the sheath, one long cut with one hand, and the second hand closes round the grip
    g0 = lambda t: ez(t, (.10, 0), (.31, 17), (.54, 20)); u0 = lambda t: ip(t, (0, .19), (.15, .215), (.21, .262), (.245, .30), (.295, .365), (.60, .50), (1.06, .56))
    lv0 = lambda t: -1 + .82 * float(sm(.02, .13, t) * sm(.62, .36, t))      # the sheath is laid level, its mouth to the foe
    def gather(t): q = take('dash', u0(t), g0(t), lh=0); q.update(arr(dict(sh=1, on=1, ls=1, curlL=(58, 40, 0), elbL=(1, .55, -.1), lv=lv0(t), out=10.5 * sm(.11, .235, t), elbR=(-1, .2, -.3)))); return q
    clip('Draw', 1.16, step(line((0, 0, lambda t: world(rest)), (0, .17, gather), (.225, .07, lambda t: take('dash', u0(t), g0(t), lh=0, lv=lv0(t), ls=1 - float(sm(.28, .48, t)))), (.56, .42, lambda t: guard(20))), ('L', 0, .22, 2.4), ('R', .08, .31, 1.6), ('L', .62, .82, 1.5), ('R', .76, .98, 1.2)), g0, hit=.265, trail=[.225, .36])
    late = lambda f, d=.06: (lambda t: f(max(0., t - d)))      # a blow in a chain grows out of the held end of the one before it, and that takes four or five frames
    # 1 the cleaving: the shoulders wind up, a step, and the blade goes flat through everything
    g1 = lambda t: ez(t, (.12, 0), (.27, 11), (.45, 12.5)); u1 = lambda t: ip(t, (0, .22), (.12, .36), (.19, .45), (.235, .53), (.275, .64), (.33, .74), (.55, .90), (1, 1.05))
    a1 = lambda t: dict(hips=v3(t, (0, (0, 0, 0)), (.17, (2, 5, -20)), (.29, (8, -5, 22)), (.55, (6, -3, 24)), (.9, (0, 0, 0))), chest=v3(t, (0, (0, 0, 0)), (.18, (-3, 6, -20)), (.31, (7, -5, 24)), (.55, (5, -3, 24)), (.9, (0, 0, 0))), move=v3(t, (0, (0, 0, -.6)), (.17, (-.5, .8, -1.8)), (.30, (.5, -1.2, -3.0)), (.55, (.4, -1.0, -3.0)), (.9, (0, 0, 0))))
    clip('Cleave', 1.18, step(line((0, 0, lambda t: take('dash', u0(.56), 0, lh=0)), (0, .19, late(lambda t: take('sweep', u1(t), g1(t), wide=1.25, add=a1(t)))), (.64, .40, lambda t: guard(12.5))), ('R', .02, .19, 1.8), ('L', .15, .31, 1.8), ('L', .68, .88, 1.4), ('R', .80, 1.02, 1.2)), late(g1), hit=.315, trail=[.23, .405])
    # 2 the rending: from beside her heel up to the sky
    g2 = lambda t: ez(t, (.02, 0), (.24, 10), (.42, 11)); u2 = lambda t: ip(t, (0, .06), (.12, .16), (.17, .205), (.215, .25), (.255, .30), (.50, .37), (1, .41))
    a2 = lambda t: dict(move=v3(t, (0, (0, 0, 0)), (.15, (0, .6, -1.6)), (.27, (0, -.5, .9)), (.5, (0, -.4, .7)), (.85, (0, 0, 0))), chest=v3(t, (0, (0, 0, 0)), (.15, (10, 4, -12)), (.27, (-12, -4, 8)), (.5, (-10, -3, 8)), (.85, (0, 0, 0))))
    clip('Rend', 1.14, step(line((0, 0, lambda t: take('sweep', u1(.5 + .3 * t), 0, wide=1.25, add=a1(.5))), (0, .14, lambda t: take('combo', u2(max(0, t - .06)), g2(max(0, t - .06)), wide=1.15, add=a2(max(0, t - .06)), lh=1 - .999 * float(sm(.02, .12, t) - sm(.26, .32, t)))), (.60, .40, lambda t: guard(11))), ('R', .05, .26, 1.5), ('L', .03, .20, 1.0), ('L', .66, .86, 1.4), ('R', .78, 1.0, 1.2)), lambda t: g2(max(0, t - .06)), hit=.285, trail=[.20, .36])
    # 3 the whirl: once round behind the weight of it
    g3 = lambda t: ez(t, (0, 0), (.34, 12), (.5, 13)); u3 = lambda t: ip(t, (0, .34), (.12, .44), (.20, .53), (.30, .62), (.37, .74), (.60, .90), (1.1, 1.05)); w3 = lambda t: 360 * float(sm(.06, .35, t)); a3 = lambda t: dict(hips=v3(t, (0, (0, 0, 0)), (.12, (4, 6, -18)), (.36, (9, -6, 20)), (.58, (6, -3, 22)), (.95, (0, 0, 0))), chest=v3(t, (0, (0, 0, 0)), (.12, (0, 4, -20)), (.36, (8, -5, 22)), (.58, (5, -3, 22)), (.95, (0, 0, 0))), move=v3(t, (0, (0, 0, 0)), (.12, (0, 0, -2.0)), (.24, (0, 0, -.4)), (.38, (0, -.8, -3.4)), (.58, (0, -.8, -3.2)), (.95, (0, 0, 0))))
    def whirl(t, go=None):
        k = float(sm(.30, .42, t)); p = take('sweep', u3(t), g3(t) if go is None else go, turn=w3(t), wide=1.15 + .45 * k, eyes=.9 * float(1 - sm(.04, .10, t) + sm(.28, .36, t)), add=a3(t)); p['move'] = p['move'] + V(0, 0, -1.7 * k); p['chest'] = p['chest'] + V(-6, 0, 14) * k; p['gp'] = p['gp'] * (1 - k) + k * V(1.9, -5.9, -3.9); p['dw'] = nrm(p['dw'] * (1 - k) + k * nrm(V(.86, .42, .30))); return p
    clip('Whirl', 1.24, step(line((0, 0, lambda t: take('combo', u2(.49), 0, wide=1.15, add=a2(.49), lh=.001)), (0, .18, late(whirl)), (.68, .42, lambda t: guard(13))), ('R', .02, .28, 2.6), ('L', .26, .42, 2.0), ('L', .74, .94, 1.4), ('R', .86, 1.10, 1.2)), late(g3), hit=.375, trail=[.18, .46])
    def toes(p, k, up):      # off the ground: the toes point down, the leading knee comes up
        p['fpL'] = p['fpL'] + np.array([34. * k, 0]); p['fpR'] = p['fpR'] + np.array([46. * k, 0]); p['footL'] = p['footL'] + V(0, .3, up) * k * (p['footL'][2] > G + .5); return p
    # 4 the fall of the sky: both fists over her head, the breath held, and down
    g4 = lambda t: ez(t, (.05, 0), (.42, 14), (.6, 15)); u4 = lambda t: ip(t, (0, .22), (.14, .34), (.28, .41), (.36, .46), (.395, .53), (.43, .64), (.48, .76), (.86, .92), (1.3, 1.0)); h4 = lambda t: 5.5 * math.sin(math.pi * min(1, max(0, (t - .10) / .32))) ** .9
    a4 = lambda t: dict(move=v3(t, (0, (0, 0, -.6)), (.08, (0, 0, -2.6)), (.17, (0, 0, .3)), (.40, (0, 0, 0)), (.50, (0, -.6, -1.8)), (.86, (0, -.5, -1.5)), (1.2, (0, 0, 0))), chest=v3(t, (0, (0, 0, 0)), (.28, (-14, 0, 0)), (.38, (-8, 0, 0)), (.50, (12, 0, 4)), (.62, (-2, 0, 3)), (.86, (-4, 0, 3)), (1.2, (0, 0, 0))), gp=v3(t, (0, (0, 0, 0)), (.24, (2.4, -.4, 1.0)), (.37, (2.0, -.6, .6)), (.46, (.6, 0, 0)), (1.2, (0, 0, 0))))
    clip('Crash', 1.56, step(line((0, 0, lambda t: whirl(.58, 0)), (0, .19, late(lambda t: toes(take('lunge', u4(t), g4(t), high=h4(t), tuck=.10 * float(sm(.12, .24, t) * sm(.40, .32, t)), add=a4(t)), float(sm(.09, .15, t) * sm(.42, .36, t)), 3.0))), (.98, .46, lambda t: guard(15))), ('R', .01, .15, 1.4), ('L', 1.04, 1.24, 1.5), ('R', 1.18, 1.42, 1.2)), late(g4), hit=.49, trail=[.39, .56])
    # the skill: she sinks behind her shoulder with the sword drawn back, and is through the line before the dust rises
    g5 = lambda t: ez(t, (.30, 0), (.44, 46), (.72, 52)); b5 = lambda t: ip(t, (0, .10), (.30, .30)); u5 = lambda t: ip(t, (.30, .42), (.355, .52), (.42, .64), (.50, .76), (.80, .92), (1.4, 1.0)); a5 = lambda t: dict(hips=v3(t, (.28, (6, 6, -24)), (.44, (12, -6, 26)), (.85, (8, -4, 26)), (1.3, (0, 0, 0))), chest=v3(t, (.28, (4, 6, -24)), (.45, (10, -6, 28)), (.85, (7, -4, 28)), (1.3, (0, 0, 0))), move=v3(t, (.28, (0, 0, -4)), (.45, (0, -1.2, -5.2)), (.85, (0, -1.0, -4.8)), (1.3, (0, 0, 0))))
    coil = lambda t: take('brace', b5(t), g5(t), wide=1.1, add=dict(move=V(0, 0, -.5 * float(sm(.1, .3, t))), chest=V(4, 0, -14)), lv=-1 + .5 * float(sm(.02, .16, t)))
    clip('March', 1.6, step(line((0, 0, lambda t: guard()), (0, .16, coil), (.29, .09, lambda t: take('sweep', u5(t), g5(t), wide=1.55, add=a5(t), lv=-1 + .5 * float(sm(1.0, .8, t)))), (.94, .50, lambda t: guard(52))), ('L', .03, .17, 1.4), ('L', .28, .44, 1.0), ('R', .30, .47, 1.6), ('L', 1.0, 1.22, 1.5), ('R', 1.16, 1.42, 1.2)), g5, hit=.385, trail=[.31, .50])
    # held: the mountain. The sword goes up without haste, stands, and comes down with everything above it
    g6 = lambda t: ez(t, (.50, 0), (.74, 12), (1.0, 13)); u6 = lambda t: ip(t, (0, .05), (.34, .40), (.56, .54), (.66, .60), (.715, .68), (.75, .76), (.80, .90), (1.25, 1.10), (1.9, 1.25)); h6 = lambda t: 9 * math.sin(math.pi * min(1, max(0, (t - .475) / .255))) ** .9
    a6 = lambda t: dict(gp=v3(t, (0, (0, 0, 0)), (.30, (0, -1.0, 1.5)), (.66, (0, -1.0, 1.5)), (.76, (0, 0, 0))), chest=v3(t, (0, (0, 0, 0)), (.36, (2, 0, 0)), (.60, (-3, 0, 0)), (.78, (12, 0, 0)), (.90, (0, 0, 0)), (1.25, (-3, 0, 0)), (1.75, (0, 0, 0))), move=v3(t, (0, (0, 0, 0)), (.20, (0, -.6, -.6)), (.36, (0, -.7, -4.4)), (.42, (0, -.7, -4.4)), (.50, (0, -.6, .7)), (.60, (0, -.6, .3)), (.72, (0, 0, 0)), (.82, (0, -.8, -3.2)), (1.25, (0, -.7, -2.9)), (1.75, (0, 0, 0))), hips=v3(t, (0, (0, 0, 0)), (.70, (0, 0, 0)), (.80, (10, 0, 0)), (1.25, (8, 0, 0)), (1.75, (0, 0, 0))))
    clip('Mountain', 2.0, step(line((0, 0, lambda t: guard()), (0, .22, lambda t: toes(take('slam', u6(t), g6(t), high=h6(t), tuck=.16 * float(sm(.48, .56, t) * sm(.72, .62, t)), wide=1.3, add=a6(t)), float(sm(.42, .50, t) * sm(.74, .66, t)), 3.4)), (1.34, .52, lambda t: guard(13))), ('L', .04, .20, 1.4), ('L', 1.42, 1.64, 1.5), ('R', 1.58, 1.84, 1.2)), g6, hit=.76, trail=[.64, .81])
    # the great art: a salute, the sword to the sky, the leap, and the sky comes down with her
    base = dict(FIST, sh=0, on=1, lh=1, footL=(1.35, -.4, G), fpL=(0, 14), footR=(-1.35, .9, G), fpR=(0, -18), knL=(.1, -1, 0), knR=(-.3, -1, 0), elbL=(1, .2, -.5), elbR=(-1, .2, -.5))
    salute = world(dict(base, move=(0, .2, -.35), chest=(-2, 0, 0), head=(6, 0, 0), gp=(-.45, -4.7, -5.4), dw=(.02, -.06, 1))); sky = world(dict(base, move=(0, .1, .35), hips=(-3, 0, 0), spine=(-5, 0, 0), chest=(-10, 0, 0), neck=(-6, 0, 0), head=(-12, 0, 0), gp=(-.35, -4.6, 4.3), dw=(.0, -.05, 1), elbL=(.45, 1, 0), elbR=(-1, .25, 0), shL=(24, 0), shR=(24, 0), fpL=(10, 14), fpR=(14, -18), footL=(1.35, -.4, G + .35), footR=(-1.35, .9, G + .45)))
    g7 = lambda t: ez(t, (1.55, 0), (2.14, 26), (2.5, 27)); u7 = lambda t: ip(t, (1.20, .30), (1.44, .44), (1.58, .60), (1.74, .78), (1.98, .97), (2.08, 1.08), (2.15, 1.20), (2.21, 1.32), (2.9, 1.50), (4, 1.6)); h7 = lambda t: 19 * math.sin(math.pi * min(1, max(0, (t - 1.51) / .65))) ** .75
    a7 = lambda t: dict(gp=v3(t, (1.2, (0, 0, 0)), (3.0, (0, 0, 0))), chest=v3(t, (1.2, (0, 0, 0)), (1.60, (-10, 0, 0)), (2.04, (-16, 0, 0)), (2.20, (10, 0, 0)), (2.34, (-5, 0, 0)), (3.0, (-7, 0, 0))), move=v3(t, (1.2, (0, 0, -1.2)), (1.36, (0, 0, -4.6)), (1.46, (0, 0, -4.8)), (1.535, (0, -.2, .9)), (1.66, (0, 0, 0)), (2.12, (0, 0, 0)), (2.24, (0, -.6, -2.6)), (3.0, (0, -.5, -2.2))))
    def leap(t):
        p = take('leap', u7(t), g7(t), high=h7(t), wide=1.15, add=a7(t)); k = float(sm(1.50, 1.74, t)); q = float(sm(2.02, 2.17, t))      # in the air both fists stand over her head; then they come down before her
        up_ = nrm(V(0, .42 * (1 - q) - .80 * q, .90 * (1 - q) - .42 * q) + V(0, -.95, .25) * math.sin(math.pi * q)); g_ = V(-.45, -4.5, 4.2) * (1 - q) + V(-.7, -7.0, -8.9) * q + V(0, -4.4, 1.6) * math.sin(math.pi * q)
        p['dw'] = nrm(p['dw'] * (1 - k) + k * up_); p['gp'] = p['gp'] * (1 - k) + k * g_; e_ = nrm(V(1, .2, -.5 * q)); p['elbL'] = nrm(p['elbL'] * (1 - k) + k * nrm(e_ * q + V(.45, 1, 0) * (1 - q))); p['elbR'] = nrm(p['elbR'] * (1 - k) + k * e_ * V(-1, 1, 1)); p['shL'] = p['shL'] + np.array([22., 0]) * k * (1 - q); p['shR'] = p['shR'] + np.array([22., 0]) * k * (1 - q)
        k = float(sm(1.62, 1.80, t) * sm(2.13, 2.02, t)); p['footL'] = p['footL'] + V(0, -1.2, 2.8) * k; p['footR'] = p['footR'] * (1 - k) + k * (p['footL'] + V(-2.5, 11.0, -2.6)); p['fpR'] = p['fpR'] + np.array([22. * k, 0]); return toes(p, float(sm(1.46, 1.53, t) * sm(2.16, 2.08, t)), 1.5)
    clip('Heaven', 3.7, step(line((0, 0, lambda t: guard()), (0, .34, lambda t: salute), (.46, .52, lambda t: sky), (1.16, .26, leap), (2.92, .60, lambda t: guard(27))), ('L', .04, .26, 1.2), ('R', .10, .34, 1.2), ('L', 1.18, 1.36, 1.3), ('R', 1.24, 1.42, 1.2), ('L', 2.98, 3.24, 1.6), ('R', 3.16, 3.46, 1.3)), g7, hit=2.17, trail=[2.03, 2.23], raise_=.98)
    # home: the point along the mouth, the blade in, the hand stays on the guard a moment
    def there(t, out): q = world(dict(rest, chest=(4, 0, 14), hips=(0, 0, -4), head=(12, 0, 10), neck=(6, 0, 6), on=1, curlR=(76, 50, 0), elbR=(-1, .1, -.3), shR=(0, 8), out=out, sh=1)); return q
    def poise(t): q = there(t, 0); mo, B = A.sheath({**BASE, **q}); M = A.trunk({**BASE, **q})[0]; q.update(arr(dict(sh=0, gp=mo - B[:, 2] * (A.OUT + 7.0) + B[:, 2] * .5, dw=M @ B[:, 2]))); return q
    aside = world(dict(FIST, **{k: v for k, v in rest.items() if k not in FIST}, sh=0, on=1, gp=(-5.0, -4.6, -8.0), dw=(-.72, -.45, -.52), elbR=(-.9, .5, -.3)))
    clip('Sheathe', 1.7, step(line((0, 0, lambda t: world(bt)), (0, .40, lambda t: aside), (.42, .36, poise), (.80, 1e-3, lambda t: there(t, 7.0 * (1 - float(sm(.80, 1.16, t))) )), (1.24, .42, lambda t: world(rest))), ('L', .06, .32, 1.5), ('R', .20, .48, 1.2)), lambda t: 0., click=1.16)
    A.fps = 30
