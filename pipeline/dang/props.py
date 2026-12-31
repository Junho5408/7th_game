# the hidden weapons: three leaf knives fanned between the fingers of each hand (run inside build.py, after robe.py). A bone of their own holds them, so a motion can make them vanish into the sleeve
C.mat('Steel', (196, 200, 204), (70, 74, 82), spec=((246, 250, 252), .95), thr=.30, soft=.40, cast=0); C.mat('Venom', (120, 60, 200), (70, 34, 128), cast=0)
C.extras['fan'] = {}; C.extras['across'] = {}
for S, s in SG.items():
    m = V(s, 1, 1); O = (WR + V(1.55, -.06, -.16) * HK @ HF) * m; ax, ay, az = HF[0] * m, HF[1] * m, HF[2] * m; R.bone('fan_' + S, O, O + ax * 2, 'hand_' + S); C.extras['fan'][S] = O.tolist(); C.extras['across'][S] = ay.tolist()
    for k, a in enumerate((-24, 0, 24)):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); d = ax * c + ay * q; e = ay * c - ax * q; M = np.stack([d, e, np.cross(d, e)], 1); o = O + ay * (.40 * (k - 1)); L = [(.55, .09), (.72, .20), (1.35, .235), (2.25, .15), (3.05, 0), (2.25, -.15), (1.35, -.235), (.72, -.20), (.55, -.09), (-.55, -.055), (-.55, .055)]
        C.slab(f'Knife{S}{k}', L, M, o, .035, 'Steel', 'fan_' + S, line='dark', lw=.012); C.slab(f'KnifeV{S}{k}', [(1.0, .035), (2.35, .03), (2.75, 0), (2.35, -.03), (1.0, -.035)], M, o, .045, 'Venom', 'fan_' + S); a_ = np.linspace(0, 2 * np.pi, 13); C.tube(f'KnifeR{S}{k}', o - d * .70 + np.outer(np.cos(a_), d) * .15 + np.outer(np.sin(a_), e) * .15, .035, .035, 'Steel', 'fan_' + S, 6, caps=False)
