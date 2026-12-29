"""The mender's blows. They are written in real seconds: hardly any wind-up, one or two pictures for the blow, a held breath on it, and always
the whole body: she drops to the floor, turns right round, goes over in the air. A pose may add to those of moves.py:
  tum=(pitch, roll, yaw)  the whole figure turned as one piece round `tc`, any number of degrees        up=(x,y,z)  the whole figure carried off
  go   how far she has come (the game moves her by it: marks['go'])     footL/footR stand in the world of the first picture while fw = 1
  gp   the right fist in the rest coordinates of the chest    dw, dn  where the point and the flat of the blade look in the world
  pal, palw   a place in the world where the left palm lies, and how much it does      spin  turns of the spear in the open hand, round `sax` (world), degrees"""
from kit import *; from motion import euler, rot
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
        M, q = A.trunk(o); o['gd'] = M.T @ R.T @ nrm(o['dw']); n = M.T @ R.T @ nrm(o['dn']); o['gn'] = n if abs(n @ o['gd']) < .97 else np.cross(o['gd'], V(.3, .9, .2)); o['gw'] = V(1.)[:1]; w = float(np.clip(o['palw'][0], 0, 1)); w = w * w * (3 - 2 * w)
        if w > 0: a = M.T @ (inv(o['pal']) - q) + hc; o['armL'] = o['armL'] * (1 - w) + a * w; o['hdL'] = nrm(nrm(o['hdL']) * (1 - w) + w * (M.T @ R.T @ nrm(V(.35, -1, -.1)))); o['hnL'] = nrm(nrm(o['hnL']) * (1 - w) + w * (M.T @ R.T @ V(0, 0, 1.)))
        o['raw'] = V(1.)[:1]; return o
    return g
def make(A, bt, G, easywrist, stepping):
    install(A); g0 = guard(A, bt); A.fps = 60
    def clip(name, K, hold, **m):
        K = [(t, {**({} if i else {'raw': 1}), **p}) for i, (t, p) in enumerate(K)]; D = K[-1][0]; f = world(A, A.keys(K)); g = A.keys(K); n = int(D * 60) + 1
        A.clip(name, D, easywrist(A, f, 0, hold, n=int(hold * 44), soft=.5), marks=dict(m, go=[[round(i / 60, 4), round(float(g(i / 60)['go'][0]), 3)] for i in range(n)]))
    f = lambda x, y, z=0: (x, y, G + z)
    lf = dict(lw=0, curlL=(26, 14, 8), elbL=(1, .3, -.2))
    # ------------------------------------------------ 1: she swings her back to the foe, one long step, and the point comes down slantwise from behind her
    end1 = dict(tum=(0, 0, 18), move=(0, -.6, -8.0), hips=(20, 0, -4), spine=(10, 0, 4), chest=(10, 0, 8), neck=(-8, 0, -6), head=(-14, 0, -14), gp=(1.4, -6.6, -7.4), dw=(.72, .10, -.44), dn=(.3, .5, .8), gr=-6.5, footL=f(3.2, -20), fpL=(0, 16), footR=f(-3.4, -1.5), fpR=(8, -58), knR=(-.8, -.7, 0), armL=(8.6, .2, -2.4), hdL=(.8, .2, .4), hnL=(-.3, .3, 1))
    clip('Rend', [(0, dict(g0, **{k: v for k, v in lf.items()}, gr=-5.8)),
        (.05, dict(tum=(0, 0, -62), go=2.5, move=(0, .4, -4.2), hips=(10, 0, -14), spine=(8, 0, -8), chest=(4, 0, -16), neck=(0, 0, 20), head=(-4, 0, 34), gp=(-7.4, .8, -3.0), dw=(-.55, .45, .30), dn=(.2, .6, .7), elbR=(-.7, .6, -.3), footL=f(2.4, -8.5, 4.4), fpL=(-8, 0), knL=(.3, -1, .2), footR=f(-2.4, 1.6), fpR=(0, -70), armL=(5.6, -5.0, -5.0), hdL=(-.2, -1, .1))),
        (.10, dict(tum=(0, 0, -78), go=9.5, move=(0, .2, -7.4), hips=(14, 0, -12), spine=(8, 0, -10), chest=(2, 0, -20), head=(-6, 0, 38), gp=(-7.0, 3.6, .4), dw=(-.30, .72, .72), elbR=(-.9, .6, .1), footL=f(3.2, -20), fpL=(0, 4), footR=f(-3.4, 0), fpR=(8, -70), armL=(7.4, -4.2, -3.0))),
        (.135, dict(tum=(0, 0, -30), go=11, move=(0, -.4, -7.8), hips=(18, 0, -6), chest=(8, 0, -4), head=(-10, 0, 18), gp=(-4.8, -5.2, 2.2), dw=(-.36, -.62, .70), elbR=(-1, .2, .2), armL=(8.4, -2.0, -3.0))),
        (.165, dict(tum=(0, 0, 10), go=11.6, move=(0, -.8, -8.4), hips=(24, 0, -2), chest=(14, 0, 8), head=(-16, 0, -8), gp=(-.2, -7.0, -6.2), dw=(.30, -.82, -.50), elbR=(-1, 0, -.3), armL=(8.8, .4, -2.0), hdL=(.8, .3, .5))),
        (.20, end1), (.27, dict(end1, tum=(0, 0, 22), move=(0, -.7, -8.3), dw=(.82, .24, -.40))),
        (.44, dict(tum=(0, 0, 6), move=(0, .2, -5.0), hips=(10, 0, -16), spine=(6, 0, -2), chest=(6, 0, -2), neck=(-3, 0, 8), head=(-5, 0, 14), gp=(-3.4, -5.6, -7.6), dw=(.40, -.88, -.22), dn=(.8, .3, .4), footL=f(2.4, -18), armL=(5.8, -3.6, -6.8), hdL=(-.4, -.5, -.6))),
        (.62, dict(g0, go=11.6, tum=(0, 0, 0), lw=.3, footL=f(1.5, -15.3), footR=f(-1.7, -5.6, 1.2), fpR=(14, -62))), (.70, dict(g0, go=11.6, footL=f(1.5, -15.3), footR=f(-1.7, -7.3), fpR=(0, -62))), (1.0, dict(g0, go=11.6, footL=f(1.5, -15.3), footR=f(-1.7, -7.3)))], .66, hit=.155, trail=[.10, .23])
    # ------------------------------------------------ 2: bent double, the point sweeps level over the floor, and its weight takes her right round on one foot
    s2 = {k: v for k, v in end1.items()}; e = 11.6
    for k in ('footL', 'footR'): s2[k] = (s2[k][0], s2[k][1] + e, s2[k][2])
    low = dict(tum=(0, 0, -372), go=10, move=(0, .2, -11.6), hips=(38, 0, -8), spine=(14, 0, -4), chest=(8, 0, -6), neck=(-16, 0, 6), head=(-26, 0, 12), gp=(-7.6, 1.4, -6.0), dw=(-.58, .80, .26), dn=(0, .3, 1), gr=-4, footL=f(3.6, -15.5), fpL=(20, 10), footR=f(-3.4, -4.5), fpR=(44, -26), knL=(.6, -1, 0), knR=(-.7, -1, 0), pal=(2.0, -18.6, -26.0), palw=1, curlL=(4, 2, 16))
    clip('Reap', [(0, dict(g0, **{**lf, **s2}, go=0)),
        (.055, dict(tum=(0, 0, 44), go=2, move=(0, .2, -8.8), hips=(30, 0, 6), spine=(16, 0, 6), chest=(12, 0, 14), neck=(-12, 0, -14), head=(-20, 0, -34), gp=(3.6, -5.0, -6.8), dw=(.80, .60, -.06), dn=(0, 0, 1), gr=-6.8, elbR=(-.6, -.5, -.6), armL=(8.2, 2.4, -1.6), footR=f(-4.2, 9.0))),
        (.090, dict(tum=(0, 0, 4), go=5, hips=(34, 0, 0), chest=(14, 0, 2), head=(-24, 0, -4), gp=(-1.4, -7.0, -5.6), dw=(.42, -.90, -.10), elbR=(-1, 0, 0), footL=f(3.4, -11.5), fpL=(0, 14))),
        (.115, dict(tum=(0, 0, -34), go=7, hips=(36, 0, -4), chest=(12, 0, -10), head=(-22, 0, 24), gp=(-6.6, -4.6, -4.4), dw=(-.55, -.84, -.04))),
        (.145, dict(tum=(0, 0, -62), go=8, hips=(38, 0, -6), chest=(8, 0, -20), head=(-18, 0, 40), gp=(-8.6, -.4, -3.6), dw=(-1, .05, .10), elbR=(-.8, .6, .2), armL=(7.0, -4.6, -4.4))),
        (.205, dict(tum=(0, 0, -78), go=8.4, move=(0, .2, -8.2), chest=(6, 0, -24), head=(-16, 0, 44), gp=(-8.0, 2.6, -2.6), dw=(-.82, .56, .28))),
        (.275, dict(tum=(0, 0, -190), go=9.4, move=(0, .4, -5.0), hips=(42, 0, 0), spine=(10, 0, -4), chest=(2, 0, -12), head=(-20, 0, 22), gp=(-8.4, 1.0, -3.6), dw=(.42, .84, .40), footL=f(1.0, -10.5), fpL=(16, -60), footR=f(-1.8, -.5, 9.5), fpR=(58, -120), knR=(0, -1, -.4), armL=(8.6, .8, -4.4))),
        (.325, dict(tum=(0, 0, -286), go=9.8, move=(0, .3, -7.0), hips=(36, 0, -4), head=(-24, 0, 18), dw=(.72, -.55, .30), footL=f(2.6, -13.5, 1.0), fpL=(24, -20), footR=f(-3.0, -3.0, 5.0), fpR=(50, -60), palw=.5, pal=(2.0, -18.6, -24.0))),
        (.375, low), (.45, dict(low, tum=(0, 0, -376), move=(0, .2, -12.0), dw=(-.44, .84, .32))),
        (.62, dict(tum=(0, 0, -360), move=(0, .3, -6.0), hips=(16, 0, -24), spine=(8, 0, -4), chest=(6, 0, -4), neck=(-6, 0, 12), head=(-10, 0, 22), gp=(-6.8, -3.2, -7.0), dw=(-.50, -.74, .10), dn=(.8, .3, .3), gr=-5, palw=0, armL=(4.6, -6.0, -7.2), hdL=(-.5, -.7, -.3), footL=f(1.8, -13.7), fpL=(0, -8), footR=f(-2.0, -5.7), fpR=(10, -60), curlL=(60, 40, 2))),
        (.78, dict(g0, go=10, tum=(0, 0, -360), footL=f(1.5, -13.7), footR=f(-1.7, -5.7))), (1.05, dict(g0, go=10, tum=(0, 0, -360), footL=f(1.5, -13.7), footR=f(-1.7, -5.7)))], .74, hit=.110, trail=[.055, .25])
    # ------------------------------------------------ 3: out of the crouch one long low bound, then she stands crosswise while the spear goes round before her like the hand of a clock
    s3 = dict(low, tum=(0, 0, -12), go=0, footL=f(3.6, -5.5), footR=f(-3.4, 5.5), pal=(2.0, -8.6, -26.0))
    wheel = dict(tum=(0, 0, -40), go=20, move=(0, .8, -4.6), hips=(-6, 0, -6), spine=(-4, 0, 8), chest=(2, 0, 16), neck=(2, 0, 6), head=(2, 0, 14), gp=(-4.8, -7.6, -4.4), dw=(.10, .32, 1), dn=(0, 1, 0), sax=(.12, -1, .32), gr=3.0, elbR=(-1, .2, -.3), footL=f(-1.8, -20.5), fpL=(0, 8), footR=f(2.6, -15.0, .6), fpR=(26, -34), knL=(.1, -1, 0), knR=(.2, -1, 0), armL=(8.0, 2.2, -5.0), hdL=(.8, .4, -.1), hnL=(-.2, -.3, 1), curlR=(70, 46, 4), curlL=(8, 6, 14))
    fr = lambda t: dict(spin=1170 * (t - .27) / .33)
    clip('Wheel', [(0, dict(g0, **{**lf, **s3})),
        (.05, dict(tum=(0, 0, -30), go=2.5, move=(0, -.6, -12.4), hips=(50, 0, -8), spine=(16, 0, 0), chest=(10, 0, -4), head=(-34, 0, 10), gp=(-7.4, 2.0, -5.8), dw=(-.42, .86, .12), palw=1, footL=f(3.4, -10.5, 2.0), fpL=(0, 6))),
        (.11, dict(tum=(0, 0, -20), go=9, move=(0, -.6, -8.8), hips=(34, 0, -8), spine=(12, 0, 0), chest=(4, 0, -6), head=(-26, 0, 14), gp=(-6.8, -1.6, -7.4), dw=(-.30, .72, .48), palw=0, armL=(6.6, -5.8, -3.4), hdL=(.1, -.9, .4), footL=f(2.8, -19), fpL=(0, 4), footR=f(-2.8, 4.0, 2.6), fpR=(64, -10))),
        (.18, dict(tum=(0, 0, -34), go=15, up=(0, 0, 2.6), move=(0, 0, -3.6), hips=(14, 0, -6), spine=(4, 0, 0), chest=(0, 0, 4), head=(-10, 0, 10), gp=(-6.0, -5.6, -4.6), dw=(-.14, .20, .96), gr=1.0, fw=1, footL=f(1.0, -18, 6.0), fpL=(40, 0), footR=f(-1.6, -9.0, 9.0), fpR=(70, -16), armL=(8.2, -1.4, -3.6))),
        (.25, dict(wheel, go=19, up=(0, 0, .4), move=(0, .6, -4.0), footR=f(2.0, -14.4, 3.4), fpR=(40, -30), spin=0)), (.27, dict(wheel, **fr(.27))), (.33, dict(wheel, **fr(.33), tum=(0, 0, -26), move=(-.5, 1.0, -6.4), hips=(6, -4, 4), spine=(2, -3, 10), chest=(8, 0, 20), head=(-6, 4, 0), gp=(-4.4, -7.4, -5.2), armL=(8.4, 1.4, -3.4), hdL=(.8, .2, .3), footR=f(3.6, -13.8, 1.4), fpR=(30, -40))),
        (.41, dict(wheel, **fr(.41), tum=(0, 0, -52), move=(.6, .4, -3.6), hips=(-10, 5, -14), spine=(-6, 4, 0), chest=(-6, 0, 4), head=(4, -5, 28), gp=(-5.2, -7.4, -3.4), armL=(6.6, 4.4, -6.2), hdL=(.4, .8, -.3), footL=f(-1.4, -21.2, 1.6), fpL=(16, 4), footR=f(3.4, -13.0), fpR=(6, -46))),
        (.49, dict(wheel, **fr(.49), go=20.6, tum=(0, 0, -22), move=(-.8, 1.0, -6.8), hips=(8, -5, 6), spine=(4, -3, 10), chest=(10, 0, 20), head=(-8, 4, -2), gp=(-4.2, -7.4, -5.4), armL=(8.6, 1.0, -2.6), hdL=(.8, .1, .5), footL=f(-1.2, -23.0), fpL=(0, 6), footR=f(3.4, -13.2, 1.2), fpR=(36, -44))),
        (.55, dict(wheel, **fr(.55), go=20.8, tum=(0, 0, -40), move=(.3, .4, -4.6), hips=(-4, 3, -8), chest=(0, 0, 8), head=(0, 0, 18), footL=f(-1.2, -23.0), footR=f(2.8, -14.4, 1.0))),
        (.60, dict(wheel, **fr(.60), go=21, tum=(0, 0, -50), move=(.4, .2, -4.0), hips=(-6, 3, -10), chest=(-2, 0, 0), armL=(7.0, 3.0, -5.6), footL=f(-.6, -23.0), footR=f(1.4, -13.6, 1.0))),
        (.66, dict(wheel, spin=1260, go=22, tum=(0, 0, -58), move=(0, .4, -6.0), hips=(12, 0, -10), spine=(6, 0, -6), chest=(4, 0, -14), head=(-6, 0, 34), gp=(-7.4, -1.4, -4.6), gr=0, curlR=(100, 72, 0), dw=(-.1, .32, 1), footR=f(-2.6, -11.0, 1.0), fpR=(20, -60), footL=f(1.4, -23.0), armL=(6.0, -5.0, -4.2))),
        (.86, dict(wheel, spin=1440, go=22, tum=(0, 0, -20), move=(0, .3, -4.0), hips=(8, 0, -30), spine=(5, 0, -4), chest=(5, 0, -6), neck=(-2, 0, 12), head=(-4, 0, 24), gp=(-6.0, -4.0, -6.6), gr=-4, curlR=(100, 72, 0), dw=(.05, -.90, .42), footR=f(-1.7, -17.7), fpR=(0, -62), footL=f(1.5, -25.7), fpL=(0, -8), armL=(4.8, -6.4, -7.0), hdL=(-.6, -.5, -.3))),
        (1.02, dict(g0, spin=1440, go=22, footL=f(1.5, -25.7), footR=f(-1.7, -17.7))), (1.25, dict(g0, spin=1440, go=22, footL=f(1.5, -25.7), footR=f(-1.7, -17.7)))], .98, hit=.29, hits=[.29, .37, .45, .53, .60], trail=[.27, .62])
    # ------------------------------------------------ 4: a last turn down to one palm, over on that hand, the point struck into the floor from above, and a slow turn in the air before she lands on three points
    s4 = {**{k: v for k, v in wheel.items()}, **dict(go=0, tum=(0, 0, -58), move=(0, .4, -6.0), hips=(12, 0, -10), spine=(6, 0, -6), chest=(4, 0, -14), head=(-6, 0, 34), gp=(-7.4, -1.4, -4.6), gr=0, curlR=(100, 72, 0), dw=(-.1, .32, 1), footR=f(-2.6, 11.0, 1.0), fpR=(20, -60), footL=f(1.4, -1.0), armL=(6.0, -5.0, -4.2))}
    duck = dict(tum=(0, 0, -352), go=5, move=(0, .4, -12.2), hips=(46, 0, 6), spine=(16, 0, 4), chest=(10, 0, 6), neck=(-16, 0, -4), head=(-30, 0, -8), gp=(-7.8, 1.6, -5.4), gr=-3.5, dw=(-.55, .72, .42), footL=f(3.2, -4.0), fpL=(30, 16), footR=f(-3.6, 1.5), fpR=(46, -20), pal=(2.2, -9.6, -26.0), palw=1, curlL=(4, 2, 16))
    three = dict(fw=1, tum=(360, 0, -360), up=(0, 0, 0), go=26, move=(0, .6, -11.8), hips=(40, 0, -10), spine=(14, 0, -4), chest=(8, 0, -8), neck=(-14, 0, 8), head=(-28, 0, 16), gp=(-8.2, 1.6, -4.0), gr=-3.5, dw=(-.62, .60, .48), dn=(0, .3, 1), footL=f(4.4, -31), fpL=(0, 22), footR=f(-5.6, -19.5), fpR=(30, -48), knL=(.7, -1, 0), knR=(-.9, -.8, 0), pal=(1.6, -36.0, -26.0), palw=1, curlL=(4, 2, 16), curlR=(100, 72, 0))
    late = lambda K: [(t * 1.4 if t <= .10 else t + .04, p) for t, p in K]
    clip('Meteor', late([(0, dict(g0, **{**lf, **s4})),
        (.05, dict(tum=(0, 0, -200), go=2, move=(0, .6, -9.0), hips=(30, 0, 0), spine=(12, 0, 0), chest=(8, 0, 0), head=(-20, 0, 6), gp=(-7.8, 1.0, -4.8), gr=-2, dw=(.40, .60, .60), footL=f(2.6, -2.5, 1.0), fpL=(24, -60), footR=f(-3.0, 5.0, 1.6), fpR=(40, -90), palw=.3, pal=(2.2, -9.6, -24.0))),
        (.10, duck), (.17, dict(duck, tum=(0, 0, -356), go=5.6, move=(0, .2, -12.7), hips=(50, 0, 4), head=(-34, 0, -4), dw=(-.50, .80, .34))),
        (.22, dict(tum=(70, 0, -360), go=10, fw=0, up=(0, 0, 1.0), move=(0, 0, -7), hips=(30, 0, 0), spine=(8, 0, 0), chest=(0, 0, 0), neck=(-8, 0, 0), head=(-16, 0, 0), gp=(-7.6, .6, -2.0), dw=(-.40, .20, .90), footL=(2.4, 2.0, G + 3), fpL=(40, 6), footR=(-2.6, 8.0, G + 3), fpR=(60, -10), palw=1, pal=(2.0, -13.5, -26.0))),
        (.265, dict(tum=(150, 0, -360), go=14, up=(0, 0, 5.0), move=(0, 0, -3), hips=(10, 0, 0), chest=(-6, 0, 0), head=(-14, 0, 0), gp=(-6.0, 1.2, 1.6), gr=-6.0, dw=(-.1, -.50, .85), footL=(2.0, 3.0, G + 2.0), footR=(-3.0, -5.5, G + 3.0), fpR=(50, -10), palw=.4, armL=(8.0, -2.0, 1.0))),
        (.30, dict(tum=(186, 0, -360), go=17, up=(0, 0, 6.5), move=(0, 0, -2), hips=(16, 0, 0), spine=(10, 0, 0), chest=(10, 0, 0), head=(-10, 0, 0), gp=(-4.6, -3.6, 3.4), dw=(0, -.95, .10), palw=0, armL=(8.6, -1.6, -2.6), hdL=(.7, -.4, .4), hnL=(-.2, .2, 1), footL=(2.2, 4.5, G + 3.0), footR=(-2.6, -3.5, G + 4.0))),
        (.33, dict(tum=(204, 0, -360), go=18.5, up=(0, 0, 1.0), hips=(20, 0, 0), chest=(14, 0, 0), shR=(26, 8), gp=(-3.2, -4.0, 4.0), gr=-9.2, dw=(.02, -.42, -.91))),
        (.40, dict(tum=(214, 0, -360), go=19.5, up=(0, 0, 3.4), gp=(-3.2, -5.0, 2.8), dw=(-.05, -.30, -.95))),
        (.50, dict(tum=(262, 10, -360), go=21, up=(0, 0, 13.5), shR=(4, 0), hips=(24, 0, -4), spine=(12, 0, 0), chest=(6, 0, -6), head=(-10, 0, 6), gp=(-7.6, -2.0, -4.0), gr=-4.5, dw=(-.64, .30, -.62), footL=(2.4, -5.0, G + 7), fpL=(36, 6), footR=(-2.4, 4.0, G + 6), fpR=(60, -10), armL=(9.2, -1.0, -.6))),
        (.60, dict(tum=(326, 4, -360), go=23, up=(0, 0, 11.0), hips=(10, 0, -6), spine=(2, 0, 0), chest=(-4, 0, -4), gp=(-8.0, .8, -2.2), dw=(-.66, .56, .44), footL=(2.6, -4.0, G + 3), fpL=(26, 8), footR=(-2.8, 3.0, G + 5), fpR=(56, -12), armL=(9.4, .6, -1.2))),
        (.68, dict(tum=(358, 0, -360), go=25, up=(0, 0, 4.6), fw=0, move=(0, .2, -3.0), hips=(16, 0, -8), chest=(2, 0, -6), head=(-12, 0, 10), gp=(-8.2, 1.4, -2.2), dw=(-.60, .50, .62), footL=(3.4, -5.0, G + .4), fpL=(20, 12), footR=(-4.4, 5.0, G + 1.6), fpR=(44, -30))),
        (.73, dict(three, move=(0, .4, -8.4), palw=.4, hips=(30, 0, -10), head=(-20, 0, 14))), (.79, three), (.92, dict(three, move=(0, .7, -12.1), dw=(-.58, .66, .46), head=(-32, 0, 16))),
        (1.10, dict(three, palw=0, tum=(360, 0, -372), move=(0, .6, -8.0), hips=(24, 0, -16), spine=(10, 0, -4), chest=(6, 0, -8), head=(-16, 0, 22), gp=(-7.8, -1.8, -4.8), dw=(-.86, -.30, .34), armL=(7.6, -3.6, -6.0), hdL=(.4, -.7, -.5), footL=f(3.2, -30.2))),
        (1.30, dict(g0, tum=(360, 0, -360), go=26, lw=.2, gr=-5, move=(0, .6, -3.0), dw=(-.12, -.98, .06), footL=f(1.7, -29.7, .6), footR=f(-2.4, -22, 1.2), fpR=(12, -60))), (1.42, dict(g0, tum=(360, 0, -360), go=26, footL=f(1.5, -29.7), footR=f(-1.7, -21.7))), (1.65, dict(g0, tum=(360, 0, -360), go=26, footL=f(1.5, -29.7), footR=f(-1.7, -21.7)))]), 1.40, hit=.37, land=.79, trail=[.302, .41])
    # ------------------------------------------------ skill: the spear goes round overhead, she drops, time stands still; six stabs, each to another side, two pictures apart; one long one; she gathers herself on one leg, and turns up through the great cut
    both = dict(lw=0); hold_ = dict(curlR=(100, 72, 0))
    crouch = dict(tum=(0, 0, -8), go=0, up=(0, 0, 0), move=(0, .4, -11.6), hips=(36, 0, -10), spine=(14, 0, -4), chest=(8, 0, -8), neck=(-14, 0, 8), head=(-24, 0, 16), gp=(-7.6, 1.6, -5.0), gr=-4.5, dw=(-.50, .84, .30), dn=(0, .3, 1), footL=f(4.0, -5.0), fpL=(0, 18), footR=f(-3.8, 5.2), fpR=(40, -34), knL=(.6, -1, 0), knR=(-.8, -.9, 0), pal=(2.0, -9.4, -26.0), palw=1, curlL=(4, 2, 16))
    def st(yaw, dw, lean, drop, sw=0):      # the point goes out, her whole side behind it; then the arm is back
        a = dict(palw=0, tum=(0, 0, yaw), move=(0, -.8, -6.6 - drop), hips=(16 + lean, 0, -4), spine=(8, 0, -2), chest=(6 + lean * .5, 0, 16), neck=(-6, 0, -6), head=(-10 - lean, 0, -12), gp=(-2.0, -7.0, -3.4 + sw), gr=-6.6, dw=dw, dn=(.2, .2, 1), armL=(6.6, 3.0, -5.0), hdL=(.5, .7, -.2), hnL=(.6, -.3, .6), curlL=(20, 12, 12))
        b = dict(a, move=(0, .6, -5.8 - drop), hips=(8 + lean, 0, -10), chest=(4, 0, -20), head=(-8, 0, 22), gp=(-6.6, .8, -4.2 + sw), gr=-3.0, armL=(6.2, -5.4, -3.8), hdL=(-.1, -1, .2)); return b, a
    fL, fR = dict(footL=f(3.4, -8.2), fpL=(0, 8), footR=f(-3.4, 8.4), fpR=(20, -58), knL=(.3, -1, 0), knR=(-.8, -.7, 0)), dict(footL=f(4.8, -5.4), fpL=(0, 22), footR=f(-4.6, 7.0), fpR=(16, -52))
    six = [(.43, 24, (.42, -.88, .30), 0, 0, 1.0, fL), (.50, -34, (-.72, -.70, -.20), 12, 1.8, 0, fR), (.57, 6, (.08, -.80, .62), -8, -.6, 3.0, fL), (.64, 44, (.86, -.52, -.24), 14, 2.4, -.6, fR), (.71, -22, (-.44, -.80, .46), -4, -.4, 2.0, fL), (.78, 0, (0, -.99, -.10), 8, 1.4, 0, fL)]
    S = [(0, dict(g0, **lf)), (.055, dict(tum=(0, 0, 14), move=(0, 0, -.4), hips=(-4, 0, 0), spine=(-4, 0, 0), chest=(-6, 0, -10), head=(4, 0, 8), gp=(-3.6, -2.0, 4.2), shR=(26, 6), gr=2.4, dw=(.30, -.92, .24), dn=(0, 0, 1), sax=(0, 0, 1), spin=0, elbR=(-1, .1, -.2), armL=(7.4, -2.6, -5.4), curlR=(70, 46, 4))),
        (.13, dict(tum=(0, 0, -20), move=(0, 0, -2.6), spin=-330, hips=(8, 0, 0), chest=(0, 0, -6), gp=(-4.4, -1.6, 3.8))), (.185, dict(crouch, **hold_, spin=-360, shR=(0, 0), move=(0, .3, -10.4))), (.23, dict(crouch, **hold_)), (.36, dict(crouch, move=(0, .2, -12.2), hips=(40, 0, -10), head=(-28, 0, 16), dw=(-.44, .88, .26)))]
    for t, y, d, l, h, sw, ft in six: b, a = st(y, d, l, h, sw); S += [(t - .034, dict(b, **ft)), (t, dict(a, **ft)), (t + .012, dict(a, **ft))]
    b, a = st(-6, (.02, -.995, .02), 10, 2.4)
    S += [(.85, dict(b, tum=(0, 0, -70), hips=(20, 0, -14), move=(0, 1.2, -8.6), **fL)), (.905, dict(a, go=9, tum=(0, 0, 10), move=(0, -1.6, -9.4), hips=(28, 0, 0), gp=(-1.4, -7.4, -3.0), gr=-7.4, footL=f(3.2, -22), fpL=(0, 6), footR=f(-3.0, -1.0), fpR=(34, -40))), (1.00, dict(go=9.6, move=(0, -1.8, -9.8), armL=(7.0, 3.6, -3.4))),
        (1.10, dict(tum=(0, 0, 58), go=7, move=(0, .8, -5.6), hips=(22, 0, 14), spine=(12, 0, 8), chest=(10, 0, 18), neck=(-8, 0, -20), head=(-14, 0, -40), gp=(3.4, -4.6, -7.6), gr=-5.5, dw=(.62, .74, -.20), dn=(.3, .2, 1), footL=f(2.4, -13.5, 7.5), fpL=(20, 20), knL=(.3, -1, .4), footR=f(-1.6, -3.0), fpR=(0, -20), armL=(6.6, -5.2, -4.4), hdL=(-.4, -.9, .2))),
        (1.21, dict(tum=(0, 0, 66), go=6.6, move=(0, 1.0, -6.6), hips=(26, 0, 16), dw=(.56, .80, -.20), footL=f(2.4, -12.5, 8.5))),
        (1.25, dict(tum=(0, 0, 14), go=10, move=(0, 0, -5.0), hips=(14, 0, 4), chest=(8, 0, 4), head=(-10, 0, -8), gp=(-1.0, -7.2, -5.0), dw=(.36, -.90, -.20), footL=f(2.8, -20.5, 1.0), fpL=(4, 10))),
        (1.28, dict(tum=(0, 0, -44), go=12, up=(0, 0, .6), move=(0, -.4, -2.2), hips=(-2, 0, -4), spine=(-4, 0, -4), chest=(-4, 0, -14), neck=(0, 0, 6), head=(0, 0, 20), gp=(-5.8, -5.0, .8), dw=(-.36, -.58, .74), footL=f(2.8, -20.5), fpL=(0, 0), armL=(8.2, 0, -4.4), hdL=(.8, 0, .1))),
        (1.325, dict(tum=(0, 0, -112), go=13, up=(0, 0, 1.2), move=(0, 0, -.8), hips=(-8, 0, -4), spine=(-8, 0, -6), chest=(-8, 0, -16), head=(4, 0, 24), gp=(-6.4, -1.2, 3.4), shR=(24, 4), dw=(-.30, .28, .92), footL=f(1.8, -19.5, .6), fpL=(26, -60), footR=f(-1.4, -10.0, 3.0), fpR=(50, -90))),
        (1.42, dict(tum=(0, 0, -204), go=14, up=(0, 0, 0), move=(-.6, .4, -2.6), hips=(4, 0, -6), spine=(-2, 0, -6), chest=(-6, 0, -14), neck=(0, 0, 8), head=(-2, 0, 30), gp=(-6.6, -2.6, -.4), shR=(10, 0), gr=-4.4, dw=(-.10, .16, .98), footL=f(-3.6, -11.6), fpL=(0, -176), footR=f(3.4, -18.6), fpR=(0, -222), knL=(0, 1, 0), knR=(.4, 1, 0), armL=(5.6, 2.2, -8.8), hdL=(.4, .4, -.8), hnL=(.8, .3, .3), curlL=(30, 18, 6))),
        (1.52, dict(tum=(0, 0, -208), move=(-.8, .3, -3.6), hips=(6, 0, -6), chest=(-4, 0, -10), head=(-6, 0, 26), dw=(-.20, .20, .96), armL=(6.4, 2.6, -8.2))), (1.68, dict(tum=(0, 0, -212), move=(-.8, .3, -1.8), hips=(1, 0, -6), chest=(-10, 0, -14), head=(-2, 0, 36), dw=(-.06, .04, 1), armL=(5.4, 1.8, -9.2))), (1.86, dict(tum=(0, 0, -212), move=(-.9, .3, -2.2), head=(-3, 0, 36))),
        (2.02, dict(tum=(0, 0, -276), move=(0, .3, -2.8), hips=(6, 0, -20), chest=(-2, 0, -8), neck=(0, 0, 10), head=(-3, 0, 26), gp=(-6.6, -2.8, -3.6), dw=(-.50, -.30, .72), footL=f(-1.6, -17.8, 1.6), fpL=(10, -260), footR=f(2.4, -16.6), fpR=(0, -290), armL=(5.8, -3.0, -7.4))),
        (2.18, dict(g0, go=14, tum=(0, 0, -360), lw=.2, dw=(-.10, -.92, .30), footL=f(1.5, -17.7), fpL=(0, -368), footR=f(-1.4, -11.0, 1.4), fpR=(12, -420))), (2.30, dict(g0, go=14, tum=(0, 0, -360), footL=f(1.5, -17.7), fpL=(0, -368), footR=f(-1.7, -9.7), fpR=(0, -422))), (2.5, dict(g0, go=14, tum=(0, 0, -360), footL=f(1.5, -17.7), fpL=(0, -368), footR=f(-1.7, -9.7), fpR=(0, -422)))]
    S = [(t if t < 1.281 else t + .04, p) for t, p in S]; S.insert([t for t, p in S].index(1.325 + .04), (1.32, dict(tum=(0, 0, -58), go=12.4, move=(0, -.3, -1.6), gp=(-6.0, -4.6, 1.8), dw=(-.40, -.44, .82))))
    clip('Clockwork', S, 2.28, hit=1.27, hits=[q[0] for q in six] + [.90], freeze=.20, trail=[1.225, 1.36])
    # ------------------------------------------------ held: she goes up in a pillar of light and comes down with the point first
    knee = dict(tum=(0, 0, 0), go=0, move=(0, .6, -9.4), hips=(10, 0, -8), spine=(8, 0, 2), chest=(8, 0, 4), neck=(-2, 0, 2), head=(2, 0, 2), shR=(0, 12), shL=(0, 12), gp=(-1.2, -6.8, -6.2), gr=2.6, gl=2.4, lw=1, dw=(0, -.12, -1), dn=(0, -1, 0), tR=-1, tL=-1, elbR=(-1, .3, -.4), elbL=(1, .3, -.4), hdL=(-.75, -.6, .1), curlL=(104, 72, 0), footL=f(2.3, -5.6), fpL=(0, 8), knL=(.25, -1, 0), footR=f(-2.0, 6.8, 1.3), fpR=(62, -6), knR=(-.15, -1, -.2))
    clip('Star', [(0, dict(g0, **lf)), (.07, dict(crouch)), (.16, dict(crouch, move=(0, .2, -12.9), hips=(46, 0, -12), chest=(12, 0, -12), head=(-30, 0, 20), gp=(-7.8, 2.4, -3.8), dw=(-.36, .84, .50))), (.50, dict(knee, up=(0, 0, 60), move=(0, .4, -3.0), footL=f(2.3, -3.0, 5.0), footR=f(-2.0, 4.0, 6.0), fw=0)), (.60, dict(knee, up=(0, 0, 2.0), move=(0, .5, -7.0))), (.62, dict(knee, up=(0, 0, 0))), (.70, dict(knee, move=(0, .6, -10.6), chest=(14, 0, 4), head=(8, 0, 2))), (.86, dict(knee, move=(0, .6, -10.2), chest=(12, 0, 4), head=(4, 0, 2))),
        (1.00, dict(knee, move=(0, .4, -6.4), lw=0, chest=(2, 0, -6), head=(-6, 0, 10), armL=(8.4, -2.6, -4.0), hdL=(.8, -.2, .3), hnL=(-.2, .1, 1), curlL=(10, 8, 14), gp=(-4.2, -6.2, -4.4), dw=(-.30, -.40, -.86), gr=-1)),
        (1.12, dict(knee, tum=(0, 0, -60), move=(0, .2, -4.0), lw=0, hips=(4, 0, -6), chest=(-2, 0, -10), head=(-4, 0, 26), armL=(8.4, -.6, -4.6), hdL=(.8, 0, .2), hnL=(-.2, .1, 1), curlL=(10, 8, 14), gp=(-8.0, -1.8, -2.0), dw=(-.84, .20, .50), gr=-3, footL=f(2.0, -5.4), footR=f(-2.4, 4.8, .8), fpR=(30, -40))),
        (1.30, dict(g0, lw=.2, gr=-5, dw=(-.10, -.98, .14), footL=f(1.5, -3.7), footR=f(-1.7, 4.3), fpR=(4, -60))), (1.42, g0), (1.65, g0)], 1.38, hit=.62)
    A.fps = 30
    for n in ('Sweep', 'Lunge', 'Flurry', 'Whirl', 'Skill'): A.C.anims.pop(n, None)      # the blows before these
