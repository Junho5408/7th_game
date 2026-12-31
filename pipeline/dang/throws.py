"""Hidden weapons from everywhere at once, in real seconds. Poses are struck, not travelled to; where she is, and that she is gone, is drawn by the game.
The fast chain of plum/swift.py is the measure: most throws fall within a third of a second, the one stillness is the snap of her fingers at the end, when the poison bursts."""
from kit import *; from motion import euler, rot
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
            d, r, hn, el = (*a, .97, None, None)[:4] if len(a) == 1 else (*a, None, None)[:4]; d = nrm(V(*d)); SH, EL, WR = A.L[S][:3]; p['arm' + S] = SH + W @ d * r * (np.linalg.norm(EL - SH) + np.linalg.norm(WR - EL)); p['hd' + S] = W @ d; p['hn' + S] = W @ (UP if hn is None else V(*hn)); p['elb' + S] = W @ (V(g * .7, .3, -.7) if el is None else V(*el))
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
    def calm(t0, go=0., D=.30):      # the sleeves fall; a turn of both wrists and there are knives again
        m = guard(go, fL=0, fR=0, armL=(6.2, -5.4, -8.2), hdL=(.4, -.8, -.4), armR=(-6.6, -2.2, -7.2), hdR=(-.5, -.6, .3), curlL=(14, 10, 6), curlR=(14, 10, 6)); return [(t0, .6 * D, lambda t: m), (t0 + .6 * D, .7 * D, lambda t: guard(go))]
    clip = lambda n, D, f, go=lambda t: 0., **marks: A.clip(n, D, f, marks=dict(go=[[round(i / 60, 4), round(float(go(i / 60)), 3)] for i in range(round(D * 60) + 1)], **marks))
    A.fps = 60; F = 1 / 60; zero = lambda t: 0.
    # ---------------------------------------------------------------- the poses
    cross = dict(armR=(2.3, -4.6, -5.6), elbR=(-.9, -.1, -.8), hdR=(.55, -.35, .80), hnR=(-.3, -.9, .0), armL=(-2.1, -5.4, -6.4), elbL=(.9, -.1, -.8), hdL=(-.55, -.35, .80), hnL=(.3, -.9, .0)); cock = dict(armR=(-4.6, 1.4, -2.0), elbR=(-1, .5, .1), hdR=(.35, -.25, .95), hnR=(-.6, .6, .3), shR=(6, -14)); cockL = dict(armL=(4.6, 1.2, -2.2), elbL=(1, .5, .1), hdL=(-.35, -.25, .95), hnL=(.6, .6, .3), shL=(6, -14))
    coil = P(**cross, fL=1, fR=1, move=(.4, 2.0, -8.4), hips=(32, 0, 30), spine=(8, 0, 6), chest=(12, 0, 10), footL=L(3.0, 7.2, 1.4), footR=L(-2.6, -4.6), fpL=(34, 30), fpR=(0, -6))
    dart = P(((-.34, .92, .06), .95), ((.34, .92, .10), .95), fL=1, fR=1, move=(0, -2.5, -7.6), hips=(48, 0, 18), spine=(12, 0, 4), chest=(14, 0, 6), footL=L(2.4, 11.5, 4.0), footR=L(-1.8, -5.0, .6), fpL=(62, 12), fpR=(-8, 0))
    castR = P(((-.10, -.99, .10), .985, (-.25, 0, 1)), ((.72, .66, .22), .95), curlR=OPEN, fL=1, move=(0, -3.6, -8.6), hips=(24, 4, 34), spine=(6, 2, 12), chest=(6, 0, 22), footL=L(4.2, 8.2, 1.6), footR=L(-2.4, -7.6), fpL=(36, 46), fpR=(0, -4), shR=(2, 16))      # the right arm, straight at him
    castL = P(None, ((.20, -.96, .16), .985, (.5, 0, 1)), **cock, curlL=OPEN, fR=1, move=(.6, -2.2, -6.6), hips=(16, -8, -40), spine=(4, -4, -12), chest=(4, -4, -24), footL=L(2.8, -7.2), footR=L(-3.0, 6.6, 1.6), fpL=(0, 6), fpR=(36, -44), shL=(2, 16))      # the wide sleeve goes over
    veil = P(((-.60, .72, -.34), .92), None, armL=(-.6, -5.2, -1.9), elbL=(1, -.3, -.25), hdL=(-.94, .05, .12), hnL=(.0, -1, .15), shL=(6, 12), fR=1, move=(.4, 1.4, -10.2), hips=(30, 0, -40), spine=(8, 0, 2), chest=(8, 0, 4), footL=L(3.6, -3.4), footR=L(-3.4, 5.4, 1.4), fpL=(0, 26), fpR=(34, -40))      # she sinks behind the sleeve
    rise = P(((-.12, -.62, .78), .985, (-.4, .7, .5)), ((.66, .60, -.44), .95), curlR=OPEN, fL=1, move=(-.3, -1.2, .8), hips=(-10, -6, 32), spine=(-8, -4, 10), chest=(-14, -4, 18), footL=L(1.0, -.6, .9), footR=L(-2.2, 9.4, 7.0), fpL=(22, 6), fpR=(78, -10), knR=(-.35, -.8, -.4))
    slam = P(((-.24, -.82, -.52), .985), ((.24, -.84, -.48), .985), curlR=OPEN, curlL=OPEN, move=(.3, -3.4, -8.8), hips=(40, 0, 14), spine=(12, 0, 2), chest=(16, 0, 2), footL=L(3.2, 8.0, 1.6), footR=L(-2.8, -7.0), fpL=(38, 24), fpR=(0, -10), shR=(0, 14), shL=(0, 14))
    s1 = P(((-.40, -.90, -.16), .985, (-.5, 0, 1)), ((.80, .44, .40), .94), curlR=OPEN, fL=1, move=(-1.6, -1.6, -9.8), hips=(24, -12, 26), spine=(6, -6, 8), chest=(4, -4, 18), footL=L(5.6, 5.4, 1.2), footR=L(-4.6, -5.6), fpL=(28, 58), fpR=(0, -22), shR=(0, 16))
    s2 = P(((-.62, .62, .48), .94), ((-.16, -.97, .16), .985, (.3, 0, 1)), curlL=OPEN, fR=1, move=(1.6, -1.6, -8.4), hips=(20, 12, -34), spine=(6, 6, -10), chest=(8, 4, -26), footL=L(4.8, -5.4), footR=L(-6.4, 4.6, 1.2), fpL=(0, 16), fpR=(28, -58), shL=(0, 16))
    s4 = P(((.30, -.94, .20), .985, (.1, .2, 1)), ((.50, .70, -.50), .94), curlR=OPEN, fL=1, move=(-.6, -1.6, -5.2), hips=(10, 6, 46), spine=(4, 4, 12), chest=(4, 6, 26), footL=L(2.6, 6.0, 1.8), footR=L(-2.2, -5.8), fpL=(44, 40), fpR=(0, 2), shR=(4, 16))
    both = P(((-.10, -.99, .06), .985, (-.9, 0, .5)), ((.10, -.99, .06), .985, (.9, 0, .5)), curlR=(-4, 0, 14), curlL=(-4, 0, 14), move=(0, -4.8, -10.2), hips=(34, 0, 4), spine=(8, 0, 0), chest=(6, 0, 0), footL=L(3.4, 10.4, 2.0), footR=L(-2.6, -8.6), fpL=(44, 20), fpR=(0, -8), shR=(0, 18), shL=(0, 18))      # both palms: everything that was left in the sleeves
    dip = P(**cross, fL=1, fR=1, move=(0, .6, -11.0), hips=(42, 0, 20), spine=(14, 0, 4), chest=(16, 0, 6), footL=L(3.0, -2.8), footR=L(-3.2, 4.0, 1.2), fpL=(0, 14), fpR=(30, -22))
    def ball(y, h, th=0): R = euler((16, 24, y)); d = lambda x, y_, z: R @ V(x, y_, z); return P((d(-.95, -.20, -.15), .95), (d(.95, .20, .05), .95), eyes=0, air=1, fL=1 - th, fR=1 - th, curlL=OPEN if th else HOLD, curlR=OPEN if th else HOLD, tum=(16, 24, y), up=(0, 0, h), hips=(12, 0, 0), spine=(6, 0, -6), chest=(6, 0, -10), footL=(2.0, 1.0, -21.5), footR=(-1.6, 5.5, -20.0), fpL=(50, 0), fpR=(70, 0))
    hang = P(((-.30, -.34, -.89), .985), ((.30, -.34, -.89), .985), eyes=.9, down=62, air=1, curlR=OPEN, curlL=OPEN, tum=(150, 0, -720), up=(0, 0, 15), hips=(-10, 0, 14), spine=(-10, 0, 4), chest=(-16, 0, 6), footL=(1.4, -3.6, -21.5), footR=(-2.0, 6.0, -18.5), knR=(-.2, -1, .3), fpL=(56, 0), fpR=(70, 0))      # head down over him, both hands emptied
    past = P(((-.86, .40, .10), .985, (-.1, .2, 1)), None, eyes=0, armL=(1.2, -5.2, -4.2), elbL=(1, -.2, -.6), hdL=(-.90, .05, .35), hnL=(.2, -1, .2), curlR=OPEN, curlL=(18, 12, 5), move=(0, -4.0, -11.2), hips=(34, 0, -26), spine=(10, 0, -8), chest=(8, 0, -12), neck=(-6, 0, 10), head=(-8, 0, 14), footL=L(4.8, 9.6, .6), footR=L(-3.0, -7.0), fpL=(16, 58), fpR=(0, -8), knL=(.8, -1, 0))
    up_ = dict(eyes=0, move=(-.3, -1.4, -2.6), hips=(4, 2, -22), spine=(-1, 0, -6), chest=(-5, -2, -10), neck=(1, 0, 10), head=(2, 4, 14), footL=L(2.4, 3.6), footR=L(-1.4, -3.4), fpL=(0, 40), fpR=(0, -8), knL=(.5, -1, 0), armL=(4.6, 2.0, -11.4), elbL=(.9, .8, 0), hdL=(.2, .1, -1), hnL=(1, 0, .1), curlL=(20, 12, 4))
    press = P(((-.50, -.42, .60), .62, (-.75, .2, .5), (-.6, .1, -1)), curlR=(50, 58, 0), fxR=(-36, 6, 24, 24), **up_); snap = P(((-.52, -.42, .62), .64, (-.75, .2, .5), (-.6, .1, -1)), curlR=(74, 14, 0), fxR=(-66, 12, 6, 4), **{**up_, 'chest': (-7, -2, -10), 'head': (4, 5, 15)})      # her back to him: finger on thumb, and then not
    for q in (press, snap): W = (euler(q['tum']) @ A.trunk(q)[0]).T; q['hdR'] = W @ V(-.10, -.35, 1); q['hnR'] = W @ V(-.80, .45, .1)
    knees = P(((-.70, .62, -.20), .95), None, eyes=0, armL=(2.4, -6.0, -8.8), elbL=(.9, 0, -.5), hdL=(-.5, -.5, -.7), hnL=(.6, -.6, .3), curlR=OPEN, curlL=(10, 8, 6), move=(0, .4, -12.4), hips=(30, 0, -20), spine=(10, 0, -4), chest=(8, 0, -4), neck=(4, 0, 4), head=(8, 0, 8), footL=L(2.4, -5.2), footR=L(-2.2, 6.6, 2.2), fpL=(0, 14), fpR=(52, -12), knR=(-.45, -1, -.4))
    A.poses = dict(coil=coil, dart=dart, castR=castR, castL=castL, veil=veil, rise=rise, slam=slam, s1=s1, s2=s2, s4=s4, both=both, dip=dip, spin=ball(-300, 15), hang=hang, past=past, press=press, snap=snap, knees=knees)
    # ---------------------------------------------------------------- the chain
    g1 = lambda t: 20 * ease(t, .04, .09)
    clip('Swallow', 1.0, step(line((0, 0, struck([(F, F, coil), (.06, F, dart), (.10, F, castR), (.20, 2 * F, castL)], g1)), *calm(.42, 20)), ('L', .44, .60, 1.2), ('R', .52, .70, 1.2)), g1, hits=[.10, .20])
    clip('Veil', 1.05, step(line((0, 0, struck([(F, F, veil), (.10, F, dip), (.15, F, rise), (.255, 2 * F, slam)])), *calm(.46)), ('L', .48, .66, 1.2), ('R', .56, .74, 1.2)), zero, hits=[.15, .255])
    clip('Swarm', 1.25, step(line((0, 0, struck([(.03, 2 * F, s1), (.08, F, s2), (.13, F, s4), (.18, F, s2), (.23, F, s1), (.28, F, castL), (.33, F, dip), (.42, F, both)])), *calm(.66)), ('L', .68, .86, 1.2), ('R', .76, .94, 1.2)), zero, hits=[.03, .08, .13, .18, .23, .28, .33, .42])
    def tumble(t):
        if t < .05: return struck([(2 * F, 2 * F, dip)])(t)
        u = ease(t, .05, .25); h = 15 * (1 - (1 - min(1, u * 1.25)) ** 2)
        if t < .25: return ball(-720 * u, h, int(t * 60) % 4 < 2)
        e = ease(t, .25, .27); o = mix(ball(-720, 15, 1), {**hang, 'up': hang['up'] + V(0, 0, 1.0 * ease(t, .30, .46))}, e)
        if t > .46: o = mix(o, {**ball(-720, 15 - 15 * ease(t, .46, .64) ** 1.6, 0), 'tum': arr(dict(a=(360, 0, -720)))['a']}, float(sm(.46, .60, t)))      # on over, feet first
        return o
    def land(t): u = ease(t, .64, .92); p = guard(0, move=np.array(bt['move']) + V(0, 0, -5.5 * (1 - sm(0, 1, u))), tum=(360, 0, -720)); p['fpL'] = p['fpL'] - np.array([0, 720.]); p['fpR'] = p['fpR'] - np.array([0, 720.]); return p
    clip('Tumble', 1.05, line((0, 0, tumble), (.56, .10, land)), zero, hits=[.10, .17, .28])
    g5 = lambda t: 22 * (1 - (1 - ease(t, .20, .46)) ** 3)
    clip('Snap', 1.55, step(line((0, 0, struck([(F, F, hang), (.20, F, past)], g5)), (.50, .26, lambda t: struck([(0, 0, press)], g5)(t)), (.95, 2 * F, lambda t: struck([(0, 0, snap)], g5)(t)), *calm(1.16, 22, .26)), ('L', .52, .72, 1.4), ('R', .60, .80, 1.2), ('L', 1.18, 1.34, 1.0), ('R', 1.26, 1.44, 1.0)), g5, hits=[.235], click=.96)
    # the skill: a net out of five places round him; then the threads are pulled
    pull = P(None, None, eyes=.8, armR=(1.6, -3.6, -4.2), elbR=(-1, .2, -.5), hdR=(.75, -.1, .65), hnR=(-.2, -1, 0), armL=(-1.6, -4.4, -5.0), elbL=(1, .2, -.5), hdL=(-.75, -.1, .65), hnL=(.2, -1, 0), curlR=(82, 52, 0), curlL=(82, 52, 0), move=(0, 2.4, -6.4), hips=(4, 0, -16), spine=(-2, 0, -4), chest=(-8, 0, -6), footL=L(3.2, -5.0), footR=L(-3.2, 5.4), fpL=(0, 10), fpR=(0, -48)); reach = P(((-.62, -.76, .14), .97), ((.62, -.76, .14), .97), curlR=(40, 24, 8), curlL=(40, 24, 8), move=(0, -.8, -7.2), hips=(16, 0, -14), spine=(4, 0, -2), chest=(2, 0, -2), footL=L(3.2, -5.0), footR=L(-3.2, 5.4), fpL=(0, 10), fpR=(0, -48))
    clip('Net', 1.6, step(line((0, 0, struck([(F, F, coil), (.09, F, castR), (.16, F, castL), (.23, F, slam), (.30, F, s1), (.37, F, s2), (.46, F, reach), (.90, 2 * F, pull)])), *calm(1.16)), ('L', 1.18, 1.34, 1.0), ('R', 1.26, 1.44, 1.0)), zero, hits=[], click=.90)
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
