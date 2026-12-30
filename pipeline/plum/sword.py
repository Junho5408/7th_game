"""The plum-blossom sword and its sheath (ref: sword sheet, .0151 units a pixel). Own axes: x across the blade, y through it, s towards the point; s = 0 is the middle of the grip."""
from kit import *
import paint as A
def frame(O, B): O = V(*O); X, Y, Z = np.asarray(B, float).T; return lambda x, y, s: O + X * x + Y * y + Z * s, X, Y, Z
def tassel(C, at, w, name, p0, cw, n1=1.0, down=V(0, 0, -1), k=1.):
    """Cord, two flower knots and the tassel, hanging from p0."""
    s0 = nrm(np.cross(down, V(0, 1, 0)) + V(1e-3, 0, 0)); f0 = np.cross(s0, down); q = lambda x, y, z: p0 + s0 * x * k + f0 * y * k + down * z * k
    for m in (-1, 1): C.tube(f'{name}C{m}', [q(m * .035, 0, z) for z in (0, .5, 1.1, 1.9, 2.5)], .034 * k, .034 * k, 'Cord', cw, 6, line='red', lw=.006)
    for j, z in enumerate((.85, 2.15)):
        for i in range(6): a = math.pi / 3 * i; C.ball(f'{name}K{j}{i}', q(.115 * math.cos(a), 0, z + .115 * math.sin(a)), .075 * k, 'Cord', cw, 8, 6, line='red', lw=.006)
        C.ball(f'{name}H{j}', q(0, 0, z), .085 * k, 'Cord', cw, 8, 6, line='red', lw=.006)
    zs = np.linspace(2.42, 5.0, 11); r = np.interp(zs, [2.42, 2.55, 2.7, 3.6, 5.0], [.06, .10, .11, .19, .27]) * k; C.tube(name + 'T', [q(0, 0, z) for z in zs], r, r, 'Cord', cw, 14, line='red', lw=.010); C.tube(name + 'B', [q(0, 0, 2.62), q(0, 0, 2.72)], .125 * k, .125 * k, 'Cord', cw, 10, line='red', lw=.006)
    for i in range(7): a = 2 * math.pi * i / 7; C.tube(f'{name}L{i}', [p0 + down * z * k + (s0 * math.cos(a) + f0 * math.sin(a)) * np.interp(z, [2.7, 3.6, 4.95], [.112, .192, .272]) * k for z in (2.9, 3.7, 4.9)], .009, .009, 'RedD', cw, 4)
def petal(C, at, name, c, d, ln, wd, w, lift=.10, thick=.07, tipb=0., lay=0.):
    """A silver petal in the plane of the blade: from c along d (x, s); a dished face inside a raised rim, the same on the other side."""
    d = np.array(d) / np.hypot(*d); sd = np.array([-d[1], d[0]]); n, m = 17, 11; us = np.array([-1, -.93, -.80, -.66, -.35, 0, .35, .66, .80, .93, 1])
    for sgn, f in ((1, 'F'), (-1, 'B')):
        P, T1, T2 = [], [], []
        for v in np.linspace(0, 1, n):
            hw = wd * (math.sin(math.pi * v ** .82) ** .70 if 0 < v < 1 else 0) + .004; h = thick + lay + lift * math.sin(math.pi * min(1, v * .72)) - tipb * v ** 3
            for u in us:
                e = max(abs(u), 1 - (1 - v) / .13 if v > .87 else 0); rim = .055 * float(sm(.62, .80, e)) * float(sm(1.02, .93, e)); p = np.array(c) + d * ln * v + sd * hw * u; P.append(at(p[0], sgn * (h + rim if abs(u) < .99 and v < .995 else h * .35), p[1]))
        for j in range(n - 1):
            for i in range(m - 1): q = j * m + i; t = (q, q + 1, q + m + 1, q + m); (T2 if 3 <= i <= 6 and 1 <= j < n - 3 else T1).append(t if sgn < 0 else t[::-1])
        ce = at(c[0] + d[0] * ln / 2, 0, c[1] + d[1] * ln / 2); C.add(name + f, np.array(P), T1, 'Silver', w, None, 'dark', .010, centre=ce); C.add(name + f + 'D', np.array(P), T2, 'SilverM', w, None, centre=ce)
        C.tube(name + 'V' + f, [at(*(lambda p, v: (p[0], sgn * (thick + lay + lift * math.sin(math.pi * v * .72) + .004), p[1]))(np.array(c) + d * ln * v, v)) for v in (.45, .6, .78)], [.014, .011, .004], .006, 'SilverD', w, 5)
def mats(C, cached):
    C.mat('Blade', shade=(206, 212, 228), thr=-.35, soft=.05, tex=cached('bladepic'), cast=0, q=94); C.mat('Lacquer', shade=(206, 200, 214), thr=-.1, soft=.05, tex=cached('scabpic'), cast=.1, q=94); C.mat('Wrap', shade=(204, 198, 212), thr=-.1, tex=cached('wrap'), cast=.1); C.mat('Chased', shade=(170, 170, 182), thr=-.05, soft=.05, tex=cached('chased'), cast=.1); C.mat('SilverM', (138, 140, 150), (104, 105, 116), thr=.05, spec=((206, 208, 216), .86), cast=.1); C.mat('SilverD', (84, 85, 94), (70, 71, 80), cast=0)
def build(C, O, B, w='sword', cw='sword', down=V(0, 0, -1)):
    at, X, Y, Z = frame(O, B); ln = dict(line='dark', lw=.012)
    # blade: a lens with a ridge, narrowing a little towards the point
    ss = np.r_[2.05, np.linspace(2.3, 15.7, 22), 16.1, 16.5, 16.85, 17.08, 17.2]; hw = np.interp(ss, [2, 15.7, 16.1, 16.5, 16.85, 17.08, 17.2], [.375, .315, .285, .215, .125, .05, .004]); th = np.interp(ss, [2, 15.7, 17.2], [.085, .06, .01]); pr = [(1, 0), (.86, .55), (0, 1), (-.86, .55), (-1, 0), (-.86, -.55), (0, -1), (.86, -.55), (1, 0)]
    P = np.array([at(h * a, t * b, s) for s, h, t in zip(ss, hw, th) for a, b in pr]); uv = np.array([((a if b >= 0 else -a) * .5 + .5, (s - 2.0) / 15.3) for s in ss for a, b in pr]); C.add('Blade', P, grid(9, len(ss)), 'Blade', w, uv, 'dark', np.repeat(np.interp(ss, [2, 16.5, 17.2], [.014, .012, .004]), 9), centre=at(0, 0, 9))
    C.tube('Grip', [at(0, 0, s) for s in np.linspace(-1.05, 1.1, 12)], .325, .25, 'Wrap', w, 20, side=X, line='robe', lw=.012, caps=False);
    # pommel: a closed bud over a collar
    prof_ = [(-1.02, .275), (-1.07, .30), (-1.12, .275), (-1.22, .33), (-1.38, .375), (-1.55, .345), (-1.70, .26), (-1.79, .14), (-1.82, .01)]; C.tube('Pommel', [at(0, 0, s) for s, _ in prof_], [r * 1.18 for _, r in prof_], [r * .92 for _, r in prof_], 'Chased', w, 24, side=X, caps=False, **ln)
    for i in range(6): a = math.pi / 3 * i; c, s_ = math.cos(a), math.sin(a); C.tube(f'PomL{i}', [at(c * r, s_ * r * .80, s) for s, r in ((-1.14, .36), (-1.30, .45), (-1.48, .45), (-1.62, .37))], [.05, .10, .085, .01], .035, 'Silver', w, 8, side=nrm(X * -s_ + Y * c), line='dark', lw=.008)
    t = np.linspace(0, 2 * np.pi, 21); C.tube('PomRing', [at(.53 + .13 * math.cos(q), 0, -1.45 + .13 * math.sin(q)) for q in t], .032, .032, 'Silver', w, 7, caps=False, **ln); tassel(C, at, w, 'STas', at(.66, 0, -1.45), cw, down=down)
    # guard: two leaves bending to the blade, the open blossom on both faces
    for m in (-1, 1): L = spline(np.array([(0, 1.52), (.42, 1.44), (.78, 1.47), (.98, 1.68)]), 14); C.tube(f'Wing{m}', [at(m * x, 0, s) for x, s in L], np.interp(np.linspace(0, 1, 14), [0, .4, .75, 1], [.20, .24, .17, .015]), np.interp(np.linspace(0, 1, 14), [0, .4, .75, 1], [.20, .18, .13, .015]), 'Silver', w, 12, side=Z, p=2.6, **ln)
    for i in range(6): a = math.radians(60 * i + 90); petal(C, at, f'Guard{i}', (.05 * math.cos(a), 1.585 + .05 * math.sin(a)), (math.cos(a), math.sin(a)), .82 if i % 3 == 0 else .76, .285, w, thick=.19, lay=.05 * (i % 2), tipb=.06)
    for f in (1, -1):
        C.ball(f'Heart{f}', at(0, f * .37, 1.585), .115, 'Silver', w, 10, 8, **ln)
        for i in range(10): a = 2 * math.pi * i / 10; r = .46 if i % 2 else .30; e = at(r * math.cos(a), f * .43, 1.585 + r * math.sin(a)); C.tube(f'Sta{f}{i}', [at(0, f * .35, 1.585), e], .015, .015, 'Silver', w, 4); C.ball(f'StaB{f}{i}', e, .036, 'Silver', w, 6, 5)
    C.tube('Habaki', [at(0, 0, s) for s in (1.9, 2.15, 2.3)], [.40, .40, .385], [.11, .11, .10], 'Silver', w, 16, side=X, p=3, **ln)
def sheath(C, O, B, w='scabbard', cw='scabbard', down=V(0, 0, -1)):
    """s = 0 is where the left hand holds it; the mouth lies at s = -1.6 and the point at 15."""
    at, X, Y, Z = frame(O, B); ln = dict(line='dark', lw=.012); s0 = -1.7; n = 26; ss = np.linspace(s0, s0 + 16.6, n); r = np.interp(ss - s0, [0, 14, 15.4, 16.2, 16.6], [.53, .455, .40, .22, .02]); d = r * .50
    C.tube('Sheath', [at(0, 0, s) for s in ss], r, d, 'Lacquer', w, 28, side=X, p=2.3, line='robe', lw=.014); prt = C.parts[-1]; Q = (prt['P'] - at(0, 0, 0)); x, y, s = Q @ X, Q @ Y, Q @ Z; prt['uv'] = np.c_[(np.arctan2(x, y / .5) / 2 / np.pi) * .999 + .5, np.clip((s - s0) / 16.4, 0, 1)]
    for nm, L in (('Throat', [(-.02, .50), (0, .575), (.10, .59), (1.25, .575), (1.35, .56), (1.38, .50)]), ('Chape', [(14.35, .44), (14.40, .475), (15.0, .465), (15.6, .40), (16.2, .26), (16.6, .07), (16.68, .01)])): C.tube(nm, [at(0, 0, s0 + s) for s, _ in L], [q for _, q in L], [q * .52 for _, q in L], 'Chased', w, 28, side=X, p=2.3, caps=False, **ln)
    C.tube('Mouth', [at(0, 0, s0 + .02), at(0, 0, s0 + .03)], [.48, .01], [.24, .01], 'Black', w, 20, side=X); t = np.linspace(0, 2 * np.pi, 21); C.tube('SheRing', [at(-.70 + .13 * math.cos(q), 0, s0 + .7 + .13 * math.sin(q)) for q in t], .032, .032, 'Silver', w, 7, caps=False, **ln); tassel(C, at, w, 'CTas', at(-.83, 0, s0 + .7), cw, down=down, k=.85)
