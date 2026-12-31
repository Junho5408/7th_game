"""The swift chain: key poses that are struck, not travelled to. Every pose is reached within two pictures and then only settles,
so the eye sees pose, stroke, pose. What happens between two poses (the stroke, the after-images, her being gone) is drawn by game/js/plum/swift.js."""
from kit import *; from motion import euler
def make(A, G, arr, look, away, line, clip, guard):
    def P(go=0., air=0, eyes=.8, **k):
        """One key pose, sword out; feet are given beside her, not in the world."""
        b = dict(sh=0, on=1, curlR=(74, 48, 0), curlL=(58, 38, 0), gl=(4.6, 1.2, -9.4), elbL=(.9, .8, 0), sd=(.45, .88, .10), elbR=(-.7, .7, -.2), knL=(.35, -1, 0), knR=(-.35, -1, 0), fw=0 if air else 1, go=go); b.update(k)
        p = arr({**{q: A.base[q] for q in A.base}, **b}); return look(p, eyes) if eyes else p
    L = lambda x, y, z=0: (x, y, G + z)
    def struck(K, go=lambda t: 0.):
        """[(time of arrival, seconds it takes, pose), ...]: snaps into each pose, then leans a little towards the next."""
        import moves; mix = moves.mixp; K = [(t, d, p) for t, d, p in K]
        def f(t):
            i = max(j for j, (a, d, _) in enumerate(K) if j == 0 or t >= a - d); a, d, p = K[i]
            def rest(j, t):
                a, d, p = K[j]
                if j + 1 == len(K): return p
                n = K[j + 1]; u = min(1., max(0., (t - a) / max(1e-6, n[0] - n[1] - a))); return mix(p, n[2], .10 * (1 - (1 - u) ** 3))
            o = rest(i, t) if t >= a or i == 0 else mix(rest(i - 1, t), p, max(0., (t - a + d) / d)); o = dict(o); g = float(go(t))
            if float(o['fw'][0]) > 0: o['go'] = np.array([g]); o['footL'] = o['footL'] - V(0, g, 0); o['footR'] = o['footR'] - V(0, g, 0)
            return o
        return f
    F = 1 / 60; ease = lambda t, a, b: float(np.clip((t - a) / (b - a), 0, 1))
    # ---- the poses
    coil = P(sh=1, out=0, move=(.6, 2.2, -8.2), hips=(30, 6, 34), spine=(8, 0, 8), chest=(14, 0, 14), footL=L(3.0, 7.5, 1.4), footR=L(-2.6, -4.6), fpL=(34, 30), fpR=(0, -6), gl=(3.9, .6, -8.8), sd=(.34, .92, .16))
    dart = P(sh=1, out=4, move=(0, -2.5, -7.4), hips=(46, 0, 26), spine=(10, 0, 6), chest=(12, 0, 10), footL=L(2.4, 11.5, 4.0), footR=L(-1.8, -5.0, .6), fpL=(62, 12), fpR=(-8, 0), gl=(3.9, .8, -8.6), sd=(.22, .96, .10))
    wide = P(move=(-.6, -3.2, -8.0), hips=(20, -10, -34), spine=(4, -6, -14), chest=(2, -6, -20), footL=L(4.6, 8.4, 1.6), footR=L(-2.6, -7.8), fpL=(38, 46), fpR=(0, -14), gp=(-10.2, -2.2, -2.4), dw=(-.80, .52, .30), elbR=(-.4, .8, -.4), gl=(7.2, 2.4, -7.0), sd=(.80, .58, .16))
    back = P(move=(1.0, -2.2, -5.6), hips=(16, 10, 44), spine=(6, 6, 14), chest=(8, 6, 26), footL=L(3.4, -6.8), footR=L(-2.8, 6.8, 1.6), fpL=(0, 20), fpR=(36, -30), gp=(3.0, -7.2, -9.4), dw=(.86, .28, -.42), elbR=(-.7, -.2, -.7), gl=(6.0, 3.6, -8.2), sd=(.60, .78, .20))
    sink = P(move=(.4, 1.4, -10.5), hips=(38, 0, -52), spine=(10, 0, -10), chest=(12, 0, -14), footL=L(3.8, -3.4), footR=L(-3.4, 5.4, 1.4), fpL=(0, 30), fpR=(34, -36), gp=(-7.4, 1.8, -9.6), dw=(-.44, .86, -.26), gl=(5.6, -2.8, -8.6), sd=(.62, .76, .18))
    soar = P(move=(-.3, -1.2, .9), hips=(-12, -8, 30), spine=(-10, -4, 8), chest=(-18, -6, 14), footL=L(1.0, -.6, .9), footR=L(-2.2, 9.4, 7.0), fpL=(22, 6), fpR=(78, -10), knR=(-.35, -.8, -.4), gp=(-3.4, -5.0, 6.6), dw=(-.10, .30, .95), elbR=(-.9, -.1, .3), gl=(7.0, 2.8, -6.0), sd=(.78, .60, -.20))
    chop = P(move=(.5, -3.4, -9.2), hips=(40, 6, 26), spine=(12, 0, 6), chest=(16, 0, 12), footL=L(3.2, 8.0, 1.6), footR=L(-2.8, -7.0), fpL=(38, 24), fpR=(0, -10), gp=(1.0, -8.6, -9.2), dw=(.50, -.66, -.52), elbR=(-.9, .1, -.4), gl=(7.0, 3.4, -5.6), sd=(.66, .60, .46))
    s1 = P(move=(-1.8, -1.4, -9.8), hips=(22, -14, -40), spine=(6, -6, -10), chest=(4, -4, -18), footL=L(7.8, 2.6), footR=L(-4.0, -4.8), fpL=(0, 62), fpR=(0, -18), gp=(-9.8, -3.6, -1.2), dw=(-.86, -.20, .46), elbR=(-.4, .8, -.4), gl=(6.6, 3.0, -7.4), sd=(.72, .66, .20))
    s2 = P(move=(1.6, -1.6, -9.4), hips=(24, 14, 36), spine=(6, 6, 10), chest=(8, 4, 20), footL=L(4.4, -4.6), footR=L(-7.6, 2.8), fpL=(0, 18), fpR=(0, -60), gp=(2.4, -8.4, -5.6), dw=(.90, -.10, .40), elbR=(-.8, -.1, -.5), gl=(6.2, 3.2, -8.0), sd=(.60, .78, .16))
    s3 = P(move=(0, -4.6, -10.4), hips=(44, 0, -18), spine=(10, 0, -8), chest=(8, 0, -14), footL=L(3.4, 10.4, 2.0), footR=L(-2.6, -8.6), fpL=(44, 20), fpR=(0, -8), gp=(-3.6, -11.0, -3.6), dw=(-.04, -.99, .02), elbR=(-.8, .3, -.5), gl=(6.8, 3.8, -5.2), sd=(.55, .74, .40))
    dip = P(move=(0, .6, -11.0), hips=(42, 0, 30), spine=(14, 0, 8), chest=(16, 0, 12), footL=L(3.0, -2.8), footR=L(-3.2, 4.0, 1.2), fpL=(0, 14), fpR=(30, -22), gp=(1.2, -7.0, -10.6), dw=(.78, .42, -.46), gl=(6.0, 2.4, -8.6), sd=(.55, .80, .24))
    ball = lambda y, h: P(air=1, eyes=0, tum=(16, 24, y), up=(0, 0, h), move=(0, 0, 0), hips=(10, 0, 0), spine=(4, 0, -6), chest=(4, 0, -14), footL=(2.0, 1.0, -21.5), footR=(-1.6, 5.5, -20.0), fpL=(50, 0), fpR=(70, 0), gp=(-10.0, -2.8, -2.2), dw=(euler((16, 24, y)) @ V(-.90, -.40, .12)), elbR=(-.4, .8, -.4), gl=(7.0, 1.6, -6.0), sd=(euler((16, 24, y)) @ V(.72, .66, .22)))
    hang = P(air=1, eyes=.9, tum=(18, 0, -720), up=(0, 0, 13), move=(0, 0, 0), hips=(-6, 0, 24), spine=(-8, 0, 8), chest=(-14, 0, 16), footL=(1.6, -4.6, -20.5), footR=(-2.2, 7.0, -21.0), knL=(.1, -1, .2), fpL=(34, 0), fpR=(72, 0), gp=(-4.6, 1.0, 5.4), dw=(-.50, .74, .42), elbR=(-.9, .2, .5), gl=(6.6, -2.6, -4.6), sd=(.80, -.10, -.56))
    past = P(move=(0, -4.0, -11.4), hips=(34, 0, -36), spine=(10, 0, -10), chest=(8, 0, -16), eyes=0, neck=(-8, 0, 10), head=(-10, 0, 14), footL=L(4.8, 9.6, .6), footR=L(-3.0, -7.0), fpL=(16, 58), fpR=(0, -8), knL=(.8, -1, 0), gp=(-10.0, -3.4, -2.0), dw=(-.70, -.55, .34), elbR=(-.4, .8, -.4), gl=(6.6, 3.4, -6.6), sd=(.66, .70, .24))
    stay = P(move=(0, -2.6, -10.2), hips=(28, 0, -40), spine=(8, 0, -10), chest=(2, 0, -18), eyes=0, neck=(0, 0, 12), head=(4, 0, 14), footL=L(4.8, 9.6, .4), footR=L(-3.0, -7.0), fpL=(10, 58), fpR=(0, -8), knL=(.8, -1, 0), gp=(-10.4, -1.4, -3.6), dw=(-.84, -.10, -.36), elbR=(-.4, .8, -.4), gl=(6.0, 2.4, -7.6), sd=(.60, .76, .20))
    A.swift = dict(coil=coil, dart=dart, wide=wide, back=back, sink=sink, soar=soar, chop=chop, s1=s1, s2=s2, s3=s3, dip=dip, ball=ball(-300, 17), hang=hang, past=past, stay=stay)
    # ---- the chain. go = the way she comes; everything else about place is done by the game
    g1 = lambda t: 24 * ease(t, .05, .10)
    clip('Flit', 1.15, line((0, 0, struck([(F, F, coil), (.065, F, dart), (.10, F, wide), (.20, 2 * F, back)], g1)), *away(.44, None, 24)), g1, hits=[.10, .20])
    zero = lambda t: 0.
    clip('Ghost', 1.15, line((0, 0, struck([(F, F, coil | {k: sink[k] for k in ('sh', 'out', 'gp', 'dw', 'gl', 'sd')}), (.10, F, sink), (.15, F, soar), (.255, 2 * F, chop)], zero)), *away(.46, None, 0)), zero, hits=[.15, .255])
    clip('Storm', 1.35, line((0, 0, struck([(.03, 2 * F, s1), (.115, 2 * F, s2), (.20, 2 * F, s1), (.285, 2 * F, s2), (.36, 2 * F, sink), (.42, F, s3)], zero)), *away(.68, None, 0)), zero, hits=[.03, .08, .13, .18, .23, .28, .33, .42])
    def moon(t):
        if t < .05: return struck([(2 * F, 2 * F, dip)])(t)
        u = ease(t, .05, .27); h = 13 * (1 - (1 - min(1, u * 1.25)) ** 2)
        if t < .27: return ball(-720 * u, h)
        return moves_mix(ball(-720, 13), {**hang, 'up': hang['up'] + V(0, 0, 1.4 * ease(t, .30, .48) - 10 * max(0, t - .48) ** 2 * 6)}, ease(t, .27, .30))
    import moves; moves_mix = moves.mixp
    def land(t): p = dict(guard(0)); p['move'] = p['move'] + V(0, 0, -5 * (1 - ease(t, .70, .95))); return p
    clip('Moon', 1.05, line((0, 0, moon), (.58, .10, land)), zero, hits=[.10, .16, .22])
    g5 = lambda t: 26 * (1 - (1 - ease(t, .22, .52)) ** 3)
    clip('Pierce', 1.45, line((0, 0, struck([(F, F, hang), (.20, F, past), (.56, .30, stay)], g5)), *away(.60, None, 26, .50)), g5, hits=[.235], click=1.06)
    # the skill: five places round the foe, five ways through him; then her back to him, and the sword goes home at once
    clip('Star', 1.7, line((0, 0, struck([(F, F, coil), (.09, F, wide), (.16, F, chop), (.23, F, s2), (.30, F, s1), (.37, F, s3), (.46, F, past)], zero)), *away(.54, None, 0, .38)), zero, hits=[], click=.90)
