"""Hidden weapons thrown from afar, in real seconds. She never goes to the foe: she gives ground, turns and throws. Every throw is drawn back, let go and followed through; `hits` are the moments
they leave the hand, `hands` which hand. The pace is that of plum/swift.py: poses are struck within two pictures, the one stillness is the snap of her fingers at the end, when the poison bursts."""
from kit import *; from motion import euler, rot, mirror
def make(A, C, G, bt, rest):
    import moves as M_; BASE = M_.BASE; mix = M_.mixp; UP = V(0, 0, 1); arr = lambda p: {k: np.atleast_1d(np.asarray(v, float)) for k, v in p.items()}; ease = lambda t, a, b: float(np.clip((t - a) / (b - a), 0, 1)); L = lambda x, y, z=0: (x, y, G + z)
    def look(p, w=.8, down=0.):
        """Whatever the body does, her eyes stay on the foe before her."""
        R = euler(p['tum']) @ A.trunk(p)[0]; f = R @ euler(p['neck']) @ euler(p['head']) @ V(0, -1, 0); y = math.degrees(math.atan2(f[0], -f[1])); pi = math.degrees(math.asin(np.clip(-f[2], -1, 1))) - down; p['neck'] = p['neck'] + V(-.4 * w * np.clip(pi - 4, -50, 50), 0, -.4 * w * np.clip(y, -75, 75)); p['head'] = p['head'] + V(-.6 * w * np.clip(pi - 4, -45, 45), 0, -.6 * w * np.clip(y, -75, 75)); return p
    HOLD, OPEN = (30, 34, 9), (6, 4, 12)
    def P(aR=None, aL=None, eyes=.8, down=0., air=0, **k):
        """One key pose. aR, aL: where that arm reaches, seen in the world: (direction, how straight, back of the hand, elbow); feet are given beside her."""
        p = arr({**BASE, 'fw': 0 if air else 1, 'curlL': HOLD, 'curlR': HOLD, 'knL': (.35, -1, 0), 'knR': (-.35, -1, 0), **k}); W = (euler(p['tum']) @ A.trunk(p)[0]).T
        for S, a, g in (('R', aR, -1), ('L', aL, 1)):
            if a is None: continue
            d, r, hn, el = (*a, .97, None, None)[:4] if len(a) == 1 else (*a, None, None)[:4]; d = nrm(V(*d)); SH, EL, WR = A.L[S][:3]; p['arm' + S] = SH + W @ d * r * (np.linalg.norm(EL - SH) + np.linalg.norm(WR - EL)); p['hd' + S] = W @ d; p['hn' + S] = W @ (UP if hn is None else V(*hn)); p['elb' + S] = W @ (V(g * .5, .3 - d[2], d[1] - .3) if el is None else V(*el))      # hanging, the elbow points back; before her, down; behind her, up
        return look(p, eyes, down) if eyes else p
    def struck(K, go=lambda t: 0.):
        """[(time of arrival, seconds it takes, pose), ...]: snaps into each pose, then leans a little towards the next."""
        def f(t):
            i = max(j for j, (a, d, _) in enumerate(K) if j == 0 or t >= a - d); a, d, p = K[i]
            def rest_(j, t):
                a, d, p = K[j]
                if j + 1 == len(K): return p
                n = K[j + 1]; u = min(1., max(0., (t - a) / max(1e-6, n[0] - n[1] - a))); o = mix(p, n[2], .10 * (1 - (1 - u) ** 3)); return {**o, 'fL': p['fL'], 'fR': p['fR']}
            o = dict(rest_(i, t) if t >= a or i == 0 else mix(rest_(i - 1, t), p, max(0., (t - a + d) / d))); g = float(go(t))
            if float(o['fw'][0]) > 0: o['go'] = np.array([g]); o['footL'] = o['footL'] - V(0, g, 0); o['footR'] = o['footR'] - V(0, g, 0)
            return o
        return f
    def line(*S):
        def f(t):
            o = S[0][2](t)
            for t0, fade, g in S[1:]:
                if t > t0: o = mix(o, g(t), float(sm(0, 1, (t - t0) / max(1e-6, fade))))
            return o
        return f
    def step(f, *S):
        """Feet change their place one after the other and lifted: each (foot, from, to, height) takes it from where it stood to where f has it by the next step."""
        E = .03; W = {Q: sorted((min(v[1] for v in S if abs(v[1] - w[1]) < .25) - E, *w[1:]) for w in S if w[0] == Q) for Q in 'LR'}
        def g(t):
            o = dict(f(t))
            for Q, L_ in W.items():
                for i, (z, a, b, h) in enumerate(L_):
                    if t < z or i + 1 < len(L_) and t >= L_[i + 1][0]: continue
                    p, q = f(z), f(L_[i + 1][0] if i + 1 < len(L_) else 9.); u = float(np.clip((t - a) / (b - a), 0, 1)); e = float(sm(0, 1, u))
                    for k in ('foot' + Q, 'fp' + Q): o[k] = p[k] * (1 - e) + q[k] * e
                    o['foot' + Q] = o['foot' + Q] + V(0, 0, h * math.sin(math.pi * u)); o['fp' + Q] = o['fp' + Q] + np.array([14 * math.sin(math.pi * u), 0])
            return o
        return g
    def guard(go=0., p=bt, **k): p = arr({**BASE, **p, 'fw': 1, 'go': go, **k}); p['footL'] = p['footL'] - V(0, go, 0); p['footR'] = p['footR'] - V(0, go, 0); return p
    def turned(p, z=0., x=0.):
        """The same pose with the whole of her turned round on the spot."""
        p = dict(p); R = rot((0, 0, 1), z); p['tum'] = V(x, 0, z)
        for S in 'LR': p['foot' + S] = R @ p['foot' + S]; p['fp' + S] = p['fp' + S] + np.array([0, z]); p['kn' + S] = R @ p['kn' + S]
        return p
    def calm(t0, go=0., D=.44, z=0., x=0.):      # the sleeves fall; a turn of both wrists and there are knives again
        place = lambda p: (lambda o: {**o, 'footL': o['footL'] - V(0, go, 0), 'footR': o['footR'] - V(0, go, 0)})(turned(p, z, x)); g = arr({**BASE, **bt, 'fw': 1, 'go': go}); m = {**g, **arr(dict(fL=0, fR=0, armL=(6.2, -5.4, -8.2), hdL=(.4, -.8, -.4), elbL=(.9, .3, -.6), armR=(-8.6, -1.4, -9.0), elbR=(-.6, .8, -.4), hdR=(-.7, -.3, -.6), curlL=(14, 10, 6), curlR=(14, 10, 6)))}; m, g = place(m), place(g); return [(t0, .6 * D, lambda t: m), (t0 + .6 * D, .7 * D, lambda t: g)]
    clip = lambda n, D, f, go=lambda t: 0., **marks: A.clip(n, D, f, marks=dict(go=[[round(i / 60, 4), round(float(go(i / 60)), 3)] for i in range(round(D * 60) + 1)], **marks))
    A.fps = 60; F = 1 / 60; zero = lambda t: 0.
    # ---------------------------------------------------------------- the poses
    A_ = dict(footL=L(1.9, -4.0), footR=L(-2.0, 4.4), fpL=(0, 4), fpR=(6, -52)); up = dict(armR=(-4.7, 1.8, -2.2), elbR=(-1, .5, .15), hdR=(.30, .30, .95), hnR=(-.6, -.6, .3), shR=(8, -14)); M = lambda p: arr(mirror(p))
    # over the shoulder: the weight back and the other hand towards him; the arm like a whip; then it goes on across her
    ovA = P(None, ((.16, -.97, .16), .97), **up, **A_, fR=1, fL=1, move=(-.5, 2.2, -3.4), hips=(-7, -5, -44), spine=(-4, -3, -10), chest=(-10, -4, -22), knR=(-.7, -.8, 0))
    ovB = P(((-.06, -.97, .24), .985, (-.2, .2, 1)), ((.66, .60, -.44), .86), **{**A_, 'footR': L(-2.0, 4.6, 1.2), 'fpR': (30, -34)}, curlR=OPEN, fL=1, move=(.3, -1.8, -2.9), hips=(12, 3, 14), spine=(6, 2, 8), chest=(8, 0, 24), shR=(4, 18))
    ovC = P(((.50, -.62, -.60), .97, (-.5, -.3, .8)), ((.70, .70, .10), .92), **{**A_, 'footR': L(-1.8, 4.2, 2.0), 'fpR': (44, -20)}, curlR=OPEN, fL=1, move=(.4, -2.4, -3.8), hips=(24, 4, 30), spine=(9, 2, 10), chest=(14, 0, 26), shR=(0, 16))
    # the back of the hand: from the far shoulder, flicked open
    bkA = P(None, ((.62, .62, -.48), .90), **A_, armR=(2.6, -4.0, -3.4), elbR=(-.7, -.7, -.2), hdR=(.80, .40, .45), hnR=(.1, -1, .2), fR=1, fL=1, move=(.5, 1.6, -3.0), hips=(2, 5, 30), spine=(2, 3, 10), chest=(4, 3, 30), shR=(2, 16))
    bkB = P(((-.30, -.94, .14), .985, (-.7, .3, .6)), ((.70, .66, -.28), .92), **A_, curlR=OPEN, fL=1, move=(-.2, -.6, -2.5), hips=(4, -2, -8), spine=(1, -2, -4), chest=(-2, -2, -6), shR=(4, 8))
    bkC = P(((-.96, -.16, .22), .985, (-.1, .5, .9)), ((.80, .50, -.34), .92), **A_, curlR=OPEN, fL=1, move=(-.6, .6, -2.7), hips=(-3, -5, -34), spine=(-3, -3, -10), chest=(-9, -4, -18), shR=(3, -8))
    # from the hip, upwards
    unA = P(((-.40, .80, -.45), .96, (-.8, -.4, .3)), ((.20, -.92, .20), .80), **A_, fR=1, fL=1, move=(-.4, 1.8, -4.2), hips=(12, -4, -40), spine=(5, -2, -10), chest=(6, -3, -20))
    unB = P(((-.08, -.98, -.10), .985, (0, -.2, -1)), ((.70, .60, -.40), .9), **{**A_, 'footR': L(-2.0, 4.6, 1.0), 'fpR': (26, -36)}, curlR=OPEN, fL=1, move=(.2, -1.4, -3.0), hips=(8, 2, 10), spine=(2, 2, 6), chest=(0, 0, 20), shR=(0, 16))
    unC = P(((-.10, -.62, .78), .985, (0, -.8, -.6)), ((.74, .62, -.26), .94), **{**A_, 'footR': L(-1.9, 4.4, 1.8), 'fpR': (42, -26)}, curlR=OPEN, fL=1, move=(.2, -1.8, -1.6), hips=(-2, 3, 22), spine=(-4, 2, 8), chest=(-10, 0, 20), shR=(8, 14))
    ovLA, ovLB, ovLC, bkLA, bkLB, bkLC, unLA, unLB, unLC = map(M, (ovA, ovB, ovC, bkA, bkB, bkC, unA, unB, unC))
    def twirl(y, h, th): R = euler((0, 10, y)); d = lambda x, y_, z: R @ V(x, y_, z); return P((d(-.90, -.30, .30), .97), (d(.90, .34, -.20), .97), eyes=0, air=1, fR=1 - th, fL=1, curlR=OPEN if th else HOLD, tum=(0, 10, y), up=(0, 0, h), hips=(-4, 0, 0), spine=(-3, 0, -8), chest=(-6, 0, -12), footL=(.5, .3, -28.0), footR=(-.7, 4.2, -23.5), fpL=(56, 0), fpR=(70, 0), knL=(.1, -1, 0), knR=(-.3, -1, 0))
    # over backwards, away from him, throwing as the world is upside down
    spring = P(((-.16, .30, .94), .97), ((.16, .30, .94), .97), fL=1, fR=1, move=(0, 1.4, -4.6), hips=(-10, 0, 0), spine=(-8, 0, 0), chest=(-14, 0, 0), footL=L(1.4, -.6, .8), footR=L(-1.4, .8, .8), fpL=(22, 6), fpR=(22, -6))
    def flip(x, h, aR, aL, th): R = euler((x, 0, 0)); s = math.sin(math.pi * min(1, -x / 360)); return P((aR, .985), (aL, .985), eyes=.6 * s, air=1, fR=1 - th, fL=1 - th, curlR=OPEN if th else HOLD, curlL=OPEN if th else HOLD, tum=(x, 0, 0), up=(0, 0, h), hips=(-8, 0, 8), spine=(-9, 0, 2), chest=(-14, 0, 4), footL=(1.0, -8.0 * s, -26.0 + 6 * s), footR=(-1.2, 6.5 * s, -26.5 + 5 * s), fpL=(56, 0), fpR=(66, 0), knL=(.1, -1, .1), knR=(-.2, -1, 0))
    skid = P(((-.76, .62, -.12), .96), None, armL=(2.2, -6.6, -10.2), elbL=(.9, 0, -.5), hdL=(-.1, -.5, -.9), hnL=(.6, -.7, .3), curlR=OPEN, curlL=(8, 6, 10), down=-4, move=(0, -.4, -9.6), hips=(38, 0, -14), spine=(12, 0, -4), chest=(12, 0, -4), footL=L(3.0, -5.6), footR=L(-3.2, 6.8, 1.6), fpL=(0, 16), fpR=(40, -30), knR=(-.6, -1, -.2))
    # everything at once: both arms from the breast, open like wings
    fold = P(None, None, armR=(2.3, -4.6, -4.4), elbR=(-.9, -.2, -.6), hdR=(.62, .1, .78), hnR=(-.1, -1, .1), armL=(-2.1, -5.4, -5.2), elbL=(.9, -.2, -.6), hdL=(-.62, .1, .78), hnL=(.1, -1, .1), fL=1, fR=1, move=(0, 2.0, -5.4), hips=(20, 0, -20), spine=(8, 0, 0), chest=(14, 0, 4), footL=L(2.6, -4.4), footR=L(-2.6, 5.0), fpL=(0, 8), fpR=(4, -50))
    castB = P(((-.34, -.93, .14), .985, (-.6, .2, .8)), ((.34, -.93, .14), .985, (.6, .2, .8)), curlR=OPEN, curlL=OPEN, move=(0, -1.8, -4.0), hips=(8, 0, -8), spine=(0, 0, 0), chest=(-4, 0, 2), footL=L(2.4, -4.6), footR=L(-2.4, 5.0, 1.0), fpL=(0, 8), fpR=(26, -44), shR=(2, 14), shL=(2, 14))
    wing = P(((-.90, -.30, .32), .985, (-.2, .5, .8)), ((.90, -.30, .32), .985, (.2, .5, .8)), curlR=OPEN, curlL=OPEN, move=(0, -.8, -2.8), hips=(-4, 0, -14), spine=(-4, 0, 0), chest=(-13, 0, 4), footL=L(2.4, -4.6), footR=L(-2.4, 5.0, 1.0), fpL=(0, 8), fpR=(26, -44), shR=(6, -4), shL=(6, -4))
    up_ = dict(eyes=0, move=(-.3, -.4, -1.4), hips=(1, 2, -14), spine=(-1, 0, -4), chest=(-5, -2, -6), neck=(1, 0, 10), head=(2, 4, 14), footL=L(1.7, 1.6), footR=L(-1.3, -2.2), fpL=(0, 30), fpR=(0, -8), knL=(.4, -1, 0), armL=(4.6, 2.0, -11.6), elbL=(.9, .8, 0), hdL=(.2, .1, -1), hnL=(1, 0, .1), curlL=(20, 12, 4))
    press = P(((-.50, -.42, .60), .62, (-.75, .2, .5), (-.6, .1, -1)), curlR=(50, 58, 0), fxR=(-36, 6, 24, 24), **up_); snap = P(((-.52, -.42, .62), .64, (-.75, .2, .5), (-.6, .1, -1)), curlR=(74, 14, 0), fxR=(-66, 12, 6, 4), **{**up_, 'chest': (-7, -2, -6), 'head': (4, 5, 15)})      # finger on thumb, and then not
    for q in (press, snap): W = (euler(q['tum']) @ A.trunk(q)[0]).T; q['hdR'] = W @ V(-.10, -.35, 1); q['hnR'] = W @ V(-.80, .45, .1)
    dip = P(None, None, armR=(2.3, -4.6, -5.6), elbR=(-.9, -.1, -.8), hdR=(.55, -.35, .80), hnR=(-.3, -.9, .0), armL=(-2.1, -5.4, -6.4), elbL=(.9, -.1, -.8), hdL=(-.55, -.35, .80), hnL=(.3, -.9, .0), fL=1, fR=1, move=(0, .6, -11.0), hips=(42, 0, 20), spine=(14, 0, 4), chest=(16, 0, 6), footL=L(3.0, -2.8), footR=L(-3.2, 4.0, 1.2), fpL=(0, 14), fpR=(30, -22))
    knees = P(((-.70, .62, -.20), .95), None, eyes=0, armL=(2.4, -6.0, -8.8), elbL=(.9, 0, -.5), hdL=(-.5, -.5, -.7), hnL=(.6, -.6, .3), curlR=OPEN, curlL=(10, 8, 6), move=(0, .4, -12.4), hips=(30, 0, -20), spine=(10, 0, -4), chest=(8, 0, -4), neck=(4, 0, 4), head=(8, 0, 8), footL=L(2.4, -5.2), footR=L(-2.2, 6.6, 2.2), fpL=(0, 14), fpR=(52, -12), knR=(-.45, -1, -.4))
    A.poses = dict(ovA=ovA, ovB=ovB, ovC=ovC, bkA=bkA, bkB=bkB, bkC=bkC, unA=unA, unB=unB, unC=unC, fold=fold, castB=castB, wing=wing, skid=skid, press=press, snap=snap)
    # ---------------------------------------------------------------- the chain. go < 0: she gives ground
    out = lambda D, a, b: (lambda t: -D * (1 - (1 - ease(t, a, b)) ** 2.4))
    g1 = out(8, .04, .34)
    clip('Swallow', 1.0, step(line((0, 0, struck([(F, F, ovA), (.075, F, ovB), (.125, 2 * F, ovC), (.175, 2 * F, bkLA), (.215, F, bkLB), (.27, 2 * F, bkLC)], g1)), *calm(.46, -8)), ('L', .48, .64, 1.2), ('R', .56, .74, 1.2)), g1, hits=[.075, .215], hands='RL')
    def veil_(t):
        y = -360 * float(sm(.02, .20, t)); h = 4.5 * math.sin(math.pi * ease(t, .02, .22)); o = twirl(y, h, t >= .12)
        if t < .033: return mix(ovA, o, t / .033)
        return o if t < .20 else struck([(0, 0, turned(ovLA, -360)), (.235, F, turned(ovLB, -360)), (.29, 2 * F, turned(ovLC, -360))])(t)
    clip('Veil', 1.05, step(line((0, 0, veil_), *calm(.48, 0, .44, -360)), ('L', .50, .66, 1.2), ('R', .58, .76, 1.2)), zero, hits=[.12, .235], hands='RL')
    clip('Swarm', 1.25, step(line((0, 0, struck([(.03, 2 * F, ovB), (.08, F, bkLB), (.13, F, unB), (.18, F, ovLB), (.23, F, bkB), (.28, F, unLB), (.33, F, ovB), (.36, F, fold), (.42, F, castB), (.50, 3 * F, wing)])), *calm(.70)), ('L', .72, .90, 1.2), ('R', .80, .98, 1.2)), zero, hits=[.03, .08, .13, .18, .23, .28, .33, .42], hands='RLRLRLRB')
    g4 = out(22, .05, .70)
    def tumble(t):
        if t < .05: return struck([(2 * F, 2 * F, spring)], g4)(t)
        x = -360 * ease(t, .05, .50); u = ease(t, .05, .50); h = 13 * 4 * u * (1 - u); aim = V(-.14, -.96, -.22); wait = V(-.90, .15, .05); k = lambda a, b: float(ease(t, a, a + F) - ease(t, b, b + .05)); r, l = k(.12, .20) + k(.32, .36), k(.215, .30) + k(.32, .36); m_ = V(-1, 1, 1)
        o = flip(x, h, nrm(wait * (1 - r) + aim * r), nrm(wait * m_ * (1 - l) + aim * m_ * l), t > .32); o['curlR'] = np.array(OPEN if r > .5 else HOLD, float); o['curlL'] = np.array(OPEN if l > .5 else HOLD, float)
        return mix(spring, o, ease(t, .05, .083)) if t < .50 else o
    def landed(t): p = turned(skid, 0, -360); g = g4(t); p['go'] = np.array([g]); p['footL'] = p['footL'] - V(0, g, 0); p['footR'] = p['footR'] - V(0, g, 0); return p
    clip('Tumble', 1.2, step(line((0, 0, tumble), (.48, .07, landed), *calm(.76, -22, .42, 0, -360)), ('L', .82, .98, 1.0), ('R', .90, 1.08, 1.2)), g4, hits=[.13, .225, .33], hands='RLB')
    g5 = out(5, .19, .45)
    clip('Snap', 1.95, step(line((0, 0, struck([(F, F, unA), (.07, 2 * F, fold), (.20, F, castB), (.26, 3 * F, wing)], g5)), (.50, .26, lambda t: struck([(0, 0, turned(press, -150))], g5)(t)), (.95, 2 * F, lambda t: struck([(0, 0, turned(snap, -150))], g5)(t)), *calm(1.20, -5, .56, -360)), ('L', .50, .68, 1.4), ('R', .60, .78, 1.2), ('R', 1.20, 1.46, 1.4), ('L', 1.36, 1.64, 1.4)), g5, hits=[.20], hands='B', click=.96)
    # the skill: a net thrown out of five places far round him; then the threads are pulled
    pull = P(None, None, eyes=.8, armR=(1.6, -3.6, -4.2), elbR=(-1, .2, -.5), hdR=(.75, -.1, .65), hnR=(-.2, -1, 0), armL=(-1.6, -4.4, -5.0), elbL=(1, .2, -.5), hdL=(-.75, -.1, .65), hnL=(.2, -1, 0), curlR=(82, 52, 0), curlL=(82, 52, 0), move=(0, 2.4, -4.4), hips=(-2, 0, -16), spine=(-2, 0, -4), chest=(-8, 0, -6), footL=L(3.0, -4.6), footR=L(-3.0, 5.4), fpL=(0, 10), fpR=(0, -48)); reach = P(((-.50, -.85, .14), .97), ((.50, -.85, .14), .97), curlR=(40, 24, 8), curlL=(40, 24, 8), move=(0, -1.2, -4.6), hips=(12, 0, -14), spine=(4, 0, -2), chest=(2, 0, -2), footL=L(3.0, -4.6), footR=L(-3.0, 5.4), fpL=(0, 10), fpR=(0, -48))
    clip('Net', 1.6, step(line((0, 0, struck([(F, F, ovA), (.09, F, ovB), (.16, F, bkLB), (.23, F, unB), (.30, F, ovLB), (.37, F, bkB), (.40, F, fold), (.46, F, reach), (.90, 2 * F, pull)])), *calm(1.16)), ('L', 1.18, 1.34, 1.0), ('R', 1.26, 1.44, 1.0)), zero, hits=[.09, .16, .23, .30, .37, .46], hands='RLRLRB', click=.90)
    # ---------------------------------------------------------------- rain that fills the sky
    float_ = lambda h, o, **k: P(((-1, .10 - .25 * o, -.35 + .75 * o), .97, (-.2, .3, 1)), ((1, .10 - .25 * o, -.35 + .75 * o), .97, (.2, .3, 1)), eyes=.35, air=1, curlR=OPEN, curlL=OPEN, up=(0, 0, h), hips=(-4 - 6 * o, 0, 10), spine=(-4 - 6 * o, 0, 2), chest=(-6 - 12 * o, 0, 0), footL=(1.0, .6, -28.4), footR=(-1.0, 4.6, -25.4), fpL=(58, 0), fpR=(68, 0), knL=(.1, -1, 0), knR=(-.2, -1, 0), **k)
    fall = P(((-.16, -.80, -.58), .985), ((.16, -.80, -.58), .985), down=24, air=1, curlR=(-4, 0, 14), curlL=(-4, 0, 14), up=(0, 0, 18), hips=(26, 0, 6), spine=(12, 0, 0), chest=(16, 0, 0), footL=(1.2, 5.0, -26.0), footR=(-1.2, 8.8, -21.0), fpL=(60, 0), fpR=(72, 0), shR=(0, 16), shL=(0, 16))
    def rain(t):
        if t < .16: return struck([(2 * F, 2 * F, dip)])(t)
        if t < 1.70: u = ease(t, .16, .52); h = 18 * (1 - (1 - u) ** 3); o = float(sm(.40, 1.45, t)); a = float_(h + .7 * math.sin((t - .5) * 2.2) * ease(t, .5, .9), o); return a if t > .26 else mix(dip | {'fw': a['fw']} if 0 else dip, a, float(sm(.16, .26, t)))
        q = {**fall, 'up': fall['up'] + V(0, 0, .8 * ease(t, 1.72, 2.4))}
        if t < 1.70 + 2 * F: return mix(float_(18, 1), q, ease(t, 1.70, 1.70 + 2 * F))
        return q
    def down(t): h = 18.8 * (1 - ease(t, 2.45, 2.72) ** 1.8); q = {**knees, 'up': V(0, 0, max(0, h))}; q['footL'] = q['footL'] + V(0, 0, max(0, h)); q['footR'] = q['footR'] + V(0, 0, max(0, h)); return q
    clip('Rain', 4.6, step(line((0, 0, rain), (2.45, .16, down), (3.02, .30, lambda t: press), (3.52, 2 * F, lambda t: snap), *calm(3.92, 0, .34)), ('L', 3.04, 3.24, 1.2), ('R', 3.12, 3.34, 1.0), ('L', 3.94, 4.12, 1.0), ('R', 4.04, 4.24, 1.0)), zero, hits=[], rise=.16, open=1.45, pour=1.73, land=2.72, click=3.53)
