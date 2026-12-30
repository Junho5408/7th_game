"""Motions of the plum-blossom swordswoman. The sheath never leaves her left hand and she is at rest with the sword in it: every blow is drawn and put away again.
A pose may hold, beside the words of motion.py:
  gp, dw    the right fist round the grip (rest coordinates of the chest) and where the point looks (world)       gl, sd   the same for the left fist and the sheath
  sh = 1    the sword is in its sheath, `out` units drawn; on = 1: her right hand is on it, on = 0: that hand is free (armR, hdR, hnR)
  tum, up, tc, go, fw   as in mender/combat.py: the whole figure turned round tc, carried off, how far she has come; footL/R stand in the world while fw = 1"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]; sys.path.append(os.path.dirname(HERE) + '/mender')
from kit import *; from motion import Animator, mirror, euler, rot, quat, twobone; import capture
s_ = lambda x: math.sin(2 * math.pi * x); c_ = lambda x: math.cos(2 * math.pi * x)
def frame3(d, f): d = nrm(d); f = nrm(f - d * (f @ d)); return np.stack([d, f, np.cross(d, f)], 1)
def unquat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
MOUTH = -1.7 - 2.05      # where the grip's middle lies along the sheath when the sword is home
class Fencer(Animator):
    def __init__(s, C, base):
        super().__init__(C, base); h, t = s.R.head, s.R.tail; s.g = {}; s.err = []
        for S, nm, g in (('R', 'sword', -1), ('L', 'scabbard', 1)):
            O, B = C.extras[nm]; B = np.array(B).T; Hd = nrm(t['hand_' + S] - h['hand_' + S]); Ac = s.across * V(g, 1, 1); Ha = nrm(Ac - Hd * (Ac @ Hd)); Hn = np.cross(Hd, Ha); Hn *= np.sign(Hn[0]) * g; s.g[S] = (np.array(O) - h['hand_' + S], B, Hd, Hn)
    def trunk(s, p): h = s.R.head; H = euler(p['hips']); Sp = H @ euler(p['spine']); M = Sp @ euler(p['chest']); o = h['hips'] + p['move'] + H @ (h['spine'] - h['hips']); return M, o + Sp @ (h['chest'] - h['spine'])
    def keys(s, K, loop=0.): return super().keys([(t, {k: np.atleast_1d(np.array(v, float)) for k, v in p.items()}) for t, p in K], loop)
    def grip(s, S, p, at, d):
        """The hand round a haft that runs along d through `at`: of all the ways to hold it, the one that bends the wrist least."""
        off, B, Hd0, Hn0 = s.g[S]; SH, EL, WR = s.L[S][:3]; h = s.R.head; g = 1 if S == 'L' else -1; up, fw = p['sh' + S]; Cl = rot((0, 0, 1), -g * fw) @ rot((0, 1, 0), -g * up); sh = h['clavicle_' + S] + Cl @ (SH - h['clavicle_' + S]); w = at.copy(); A0 = frame3(B[:, 2], Hd0)
        for _ in range(4): _, _, f = twobone(sh, w, np.linalg.norm(EL - SH), np.linalg.norm(WR - EL), p['elb' + S]); q = f - d * (f @ d); G = frame3(d, q) @ A0.T; w = at - G @ off
        return w, G @ Hd0, G @ Hn0, math.degrees(math.acos(np.clip((G @ Hd0) @ f, -1, 1)))
    def solve(s, p):
        p = {k: np.atleast_1d(np.asarray(v, float)) for k, v in {**s.base, **p}.items()}; R = euler(p['tum']); c = p['tc']; fw = float(p['fw'][0]); go = V(0, float(p['go'][0]), 0); h = s.R.head
        if fw > 0:
            inv = lambda x: c + R.T @ (x + go - p['up'] - c); y = float(p['tum'][2])
            for S in 'LR': p['foot' + S] = p['foot' + S] * (1 - fw) + inv(p['foot' + S]) * fw; p['fp' + S] = p['fp' + S] - np.array([0., y * fw]); p['kn' + S] = p['kn' + S] * (1 - fw) + rot((0, 0, 1), -y) @ p['kn' + S] * fw
        M, o = s.trunk(p); W = M.T @ R.T; sd, dw = nrm(W @ p['sd']), nrm(W @ p['dw']); p['armL'], p['hdL'], p['hnL'], bl = s.grip('L', p, p['gl'], sd); on, sh = float(p['on'][0]), float(p['sh'][0]) > .5
        def fist(r, S): Cl = r['clavicle_' + S]; SH, EL, WR = s.L[S][:3]; G1 = Cl @ r['upperarm_' + S]; G2 = G1 @ r['forearm_' + S]; return h['clavicle_' + S] + Cl @ (SH - h['clavicle_' + S]) + G1 @ (EL - SH) + G2 @ (WR - EL), G2 @ r['hand_' + S]
        if sh or on < 1:
            r, _ = super().solve(p); wl, GL = fist(r, 'L'); Ss = GL @ s.g['L'][1]; Os = wl + GL @ s.g['L'][0] + Ss[:, 2] * (MOUTH - float(p['out'][0]))
        gp, d = p['gp'], dw
        if sh: gp, d = Os, Ss[:, 2]
        a, hd, hn, br = s.grip('R', p, gp, d); k = on * on * (3 - 2 * on); p['armR'] = p['armR'] * (1 - k) + a * k; p['hdR'] = nrm(nrm(p['hdR']) * (1 - k) + hd * k); p['hnR'] = nrm(nrm(p['hnR']) * (1 - k) + hn * k)
        r, t = super().solve(p); wr, GR = fist(r, 'R'); off, B = s.g['R'][:2]; wl, _ = fist(r, 'L')
        if sh: r['sword'] = GR.T @ Ss @ B.T; s.slip = GR.T @ (Os - wr) - off
        else: r['sword'] = np.eye(3); s.slip = np.zeros(3)
        for S in 'LR': q_ = np.array(quat(r['upperarm_' + S]), float); q_ = q_ * (1 if q_[3] >= 0 else -1) + V4 * (1 - .62 * sm(.15, .85, (r['clavicle_' + S] @ r['upperarm_' + S] @ nrm(s.L[S][1] - s.L[S][0]))[2])); r['cap_' + S] = unquat(q_ / np.linalg.norm(q_))
        s.last = (np.linalg.norm(wr - p['armR']) * k, np.linalg.norm(wl - p['armL']), br * k, bl); H0 = h['hips']; at = H0 + t; at = c + R @ (at - c) + p['up']; r['hips'] = R @ r['hips']; return r, at - H0
    def clip(s, name, dur, fn, cyclic=False, **k):
        X, E = [], []; sv = s.solve
        def rec(p): o = sv(p); X.append(s.slip); E.append(s.last); return o
        s.solve = rec; super().clip(name, dur, fn, cyclic, **k); del s.solve; N = len(X) // 2; X, E = np.array(X[N:]), np.array(E[N:]); s.C.anims[name]['x'] = dict(sword=X); i = E.argmax(0); print(f'{name:10s}', '  '.join(f'{n} {E[:, j].max():.1f} at {i[j] / s.fps:.2f}' for j, n in enumerate(('right off', 'left off', 'right wrist', 'left wrist'))))
V4 = np.array([0, 0, 0, 1.])
def mixp(a, b, w):
    """Between two poses."""
    if w <= 0: return a
    if w >= 1: return b
    o = {}
    for k in {*a, *b}: x, y = np.atleast_1d(np.asarray(a.get(k, BASE[k]), float)), np.atleast_1d(np.asarray(b.get(k, BASE[k]), float)); o[k] = nrm(nrm(x) * (1 - w) + nrm(y) * w) if k in ('dw', 'sd') else x * (1 - w) + y * w
    o['sh'] = np.atleast_1d(np.asarray((a if w < .5 else b).get('sh', BASE['sh']), float)); return o
def make(C):
    global BASE
    G = float(C.rig.head['foot_L'][2]); Fencer.twist = dict(L=-60., R=60.)
    B = dict(move=(0, 0, 0), hips=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), shL=(-3, 0), shR=(-4, 0), armL=(4.6, .3, -12.0), elbL=(.9, .8, 0), hdL=(.15, -.10, -1), hnL=(1, -.1, .1), armR=(-4.6, .5, -12.0), elbR=(-.8, .8, 0), hdR=(-.10, -.18, -1), hnR=(-1, -.1, .1), curlL=(64, 42, 0), curlR=(16, 8, 3),
             footL=(1.75, .55, G), footR=(-1.75, .55, G), fpL=(0, 8), fpR=(0, -8), knL=(.1, -1, 0), knR=(-.1, -1, 0), gp=(-3.2, -6, -8), dw=(0, -1, .1), gl=(4.0, -.9, -11.2), sd=(.10, .84, -.54), sh=1, on=0, out=0, tum=(0, 0, 0), up=(0, 0, 0), tc=(0, 0, -9.8), go=0, fw=0)
    A = Fencer(C, B); A.base = {k: np.atleast_1d(v) for k, v in A.base.items()}; BASE = A.base; K = A.keys
    # at rest: weight on her left leg, the sheath hanging in her left hand, once in a while two fingers to the lock before her ear
    rest = dict(move=(.45, 0, -.12), hips=(0, -3.5, -5), spine=(-2, 2.5, 2), chest=(-2, 2, 3), neck=(1, -1, 1), head=(2, -1.5, 2), footL=(1.45, .5, G), fpL=(0, 6), footR=(-1.75, -.5, G + .1), fpR=(4, -14), knR=(-.2, -1, 0))
    hair = dict(rest, armR=(-1.85, -3.1, -4.0), elbR=(-1, -.1, -.8), hdR=(.05, -.05, 1), hnR=(-.55, -.8, .1), curlR=(34, 20, 6), head=(6, 6, -4), neck=(3, 3, -2), chest=(-1, 3, 0))
    A.clip('Idle', 9., K([(0, rest), (1.7, dict(rest, move=(.55, 0, -.22), chest=(-3.5, 2, 3), shL=(-1.5, 0), shR=(-2.5, 0))), (3.4, rest), (4.6, dict(rest, armR=(-4.2, -2.6, -9.4), hdR=(.3, -.7, -.3), curlR=(26, 14, 4))), (5.2, hair), (5.9, dict(hair, armR=(-1.75, -3.2, -5.4))), (6.5, dict(hair, armR=(-2.0, -3.4, -6.4), curlR=(28, 16, 5))), (7.3, dict(rest, armR=(-4.4, -2.0, -9.8), hdR=(.1, -.6, -.6))), (8.1, rest)], loop=9.), True)
    # on guard: low, the sheath at her hip, the thumb on the guard, the right hand hovering at the grip
    bt = dict(move=(-.15, .5, -2.1), hips=(9, 0, -34), spine=(4, 0, 4), chest=(5, 0, 6), neck=(-4, 0, 12), head=(-7, 0, 15), footL=(1.9, 2.9, G), fpL=(0, 42), knL=(.55, -1, 0), footR=(-1.5, -2.5, G), fpR=(0, -4), knR=(-.12, -1, 0), gl=(3.3, -1.2, -7.6), elbL=(.9, .9, -.2), sd=(.50, .80, -.30), on=.82, curlR=(48, 30, 0), elbR=(-1, .1, -.5), shR=(2, 8), armR=(-.8, -4.6, -7.6), hdR=(.9, -.3, .1), hnR=(-.3, -.9, .3))
    A.clip('BattleIdle', 2.2, K([(0, bt), (1.05, dict(bt, move=(-.05, .6, -2.35), chest=(6.5, 0, 6), head=(-8, 0, 15), on=.90))], loop=2.2), True)
    held = dict(gl=(3.6, -.6, -9.4), sd=(.16, .88, -.44), elbL=(.8, .9, 0))
    def walk(ph):
        c, a = c_(2 * ph), c_(ph - .105); return dict(held, move=V(.26 * s_(ph + .05), -.5, -.62 - .24 * c), hips=V(1, -4.0 * s_(ph + .05), -8 * c_(ph)), spine=V(1, 3. * s_(ph + .05), 4 * c_(ph)), chest=V(-2.5, 2.2 * s_(ph + .05), 8 * c_(ph)), neck=V(1.5, -1 * s_(ph), -2 * c_(ph)), head=V(1.5 - 1.4 * c_(2 * ph - .32), 1.4 * s_(ph + .05), -2 * c_(ph)),
            gl=V(3.95, -.7 + 1.2 * a, -10.7 + .3 * abs(a)), sd=V(.12, .84, -.54 + .08 * a), armR=V(-5.0, .5 - 3.3 * a, -11.7 + .5 * abs(a) + .7 * max(0, -a)), elbR=V(-.35, 1, 0), hdR=V(-.10, -.12 * a - .2, -1), toeout=5)
    A.clip('Walk', 1.12, A.gait(1.12, 17.4, .60, 1.2, .55, walk, heel=2.4, late=1.9, roll=1.5), True, props=dict(speed=17.4))
    free = [(.34, 11.0, 5.0, 72), (.42, 11.2, 7.8, 92), (.50, 9.8, 9.3, 100), (.58, 7.0, 9.6, 96), (.66, 3.2, 8.9, 84), (.72, .2, 7.4, 66), (.78, -2.6, 5.8, 48), (.85, -5.8, 4.0, 26), (.92, -8.4, 2.0, 4)]; dash = [(.40, 13.0, 3.4, 62), (.48, 13.8, 5.6, 84), (.56, 11.9, 7.0, 97), (.64, 8.2, 7.0, 92), (.71, 3.2, 6.1, 76), (.77, -1.6, 5.0, 56), (.84, -6.0, 3.6, 30), (.92, -10.0, 1.8, 4)]
    def run(ph, q=0.):      # a swordswoman's run: the sheath steady at her hip, the free arm working (q = 1: flat out, the arm streaming behind)
        k = c_(ph + .055) - .10 * c_(2 * ph + .11); r = c_(ph + .09) - .14 * c_(2 * ph + .18); o = dict(move=V(.16 * s_(ph), 0, -1.1 + .60 * c_(2 * ph + .22)), hips=V(14, -3 * s_(ph), -12 * k), spine=V(6, 2 * s_(ph), 7 * k), chest=V(1, 1.5 * s_(ph), 11 * k), neck=V(-7, 0, -3 * k), head=V(-12, 2.4 * c_(ph + .12), -3 * k), shR=V(0, 6 * k), gl=V(3.5 + .15 * k, -.5 + .7 * k, -9.0 - .3 * k), sd=V(.20, .92, -.22 + .05 * c_(2 * ph)), elbL=V(.75, .95, 0),
            armR=V(-5.0 + .8 * k, -1.8 - 4.5 * r, -8.2 + 3.4 * r + .6 * r * r), elbR=V(-.16, .95, -.3 - .35 * k), hdR=V(-.05, -.6 - .4 * k, -.35 + .5 * k), hnR=V(-1, 0, .3), curlR=V(40, 24, 6), toeout=3)
        if q < 1: o.update(hips=o['hips'] + V(5, 0, 0), spine=o['spine'] + V(4, 0, 0), chest=o['chest'] + V(5, 0, 0), neck=o['neck'] + V(-5, 0, 0), head=o['head'] + V(-7, 0, 0), armR=V(-5.5 + .4 * k, 1.9 - 3.0 * r, -8.9 + 1.7 * r), elbR=V(-.5, .8, 0), hdR=V(-.15, .25 - .6 * k, -.75))      # the sword arm low and back
        else: o.update(hips=V(24, -3 * s_(ph), -11 * k), spine=V(13, 2 * s_(ph), 6 * k), chest=V(10, 1.5 * s_(ph), 9 * k), neck=V(-14, 0, -3 * k), head=V(-20, 2 * c_(ph + .2), -3 * k), move=V(.14 * s_(ph), 0, -4.0 + .65 * c_(2 * ph + .2)), armR=V(-5.6 - .3 * k, 4.6 - 1.2 * k, -7.6 + .7 * k), elbR=V(-.7, .5, .3), hdR=V(-.25, .85, -.25), hnR=V(-.6, .2, .8), curlR=V(20, 12, 4), shR=V(3, -10), gl=V(3.4, -.2 + .4 * k, -8.6), sd=V(.18, .97, .02 + .06 * c_(2 * ph)))
        return o
    A.clip('Run', .66, A.gait(.66, 86, .28, 0, .42, run, heel=2.4, roll=1.5, way=free), True, props=dict(speed=86)); A.clip('Sprint', .52, A.gait(.52, 108, .35, 0, .42, lambda ph: run(ph, 1), heel=2.4, roll=1.5, way=dash), True, props=dict(speed=108))
    air = dict(held, hips=(6, 0, -10), spine=(-2, 0, 2), chest=(-4, 0, 5), neck=(2, 0, 2), head=(6, 0, 3), footL=(1.2, 3.6, G + 1.0), fpL=(48, 4), footR=(-1.2, -1.8, G + 5.4), fpR=(34, -4), gl=(4.2, .5, -8.2), sd=(.45, .84, .10), armR=(-7.4, 1.2, -5.6), hdR=(-.8, .3, .2), hnR=(-.3, .2, 1), elbR=(-.4, .8, -.6), curlR=(12, 6, 6))
    A.clip('Jump', .5, K([(0, dict(held, move=(0, .3, -2.6), hips=(16, 0, 0), chest=(6, 0, 0), armR=(-4.6, 2.6, -11), head=(-10, 0, 0))), (.13, dict(held, move=(0, 0, .2), hips=(2, 0, -4), fpL=(40, 4), fpR=(40, -4), footL=(1.6, .3, G + 1.6), footR=(-1.6, .3, G + 1.6))), (.36, air), (.5, air)]))
    A.clip('Fall', 1.2, K([(0, air), (.6, dict(air, footL=(1.2, 2.6, G + 2.0), footR=(-1.2, -1.2, G + 4.2), armR=(-7.3, 1.0, -4.2), chest=(-2, 0, 5)))], loop=1.2), True)
    A.clip('Land', .62, K([(0, dict(held, move=(0, .2, -.9), footL=(1.5, 1.4, G), footR=(-1.5, -1.0, G), hips=(8, 0, -6), armR=(-6.9, .6, -7.2), hdR=(-.7, 0, -.7))), (.12, dict(held, move=(0, .4, -3.4), hips=(19, 0, -8), spine=(5, 0, 0), head=(-10, 0, 4), armR=(-6.2, 2.0, -9.4), footL=(1.6, 1.6, G), footR=(-1.5, -1.3, G))), (.62, rest)]))
    HALT = 9.; gone = lambda t: HALT * math.exp(-t * 108 / HALT)
    halt = K([(0, dict(held, move=(0, .6, -2.6), hips=(12, 0, -10), spine=(4, 0, 3), chest=(2, 0, 6), head=(-4, 0, 0), armR=(-6.6, 2.4, -8.6), hdR=(-.5, .3, -.6))), (.14, dict(held, move=(.2, 2.6, -5.0), hips=(17, 0, -26), spine=(6, 0, 4), chest=(5, 0, 6), neck=(-4, 0, 8), head=(-9, 0, 10), armR=(-7.6, 1.2, -9.6), hdR=(-.7, .1, -.6))), (.40, dict(held, move=(.2, 2.9, -5.4), hips=(18, 0, -28), spine=(6, 0, 4), chest=(5, 0, 6), neck=(-4, 0, 8), head=(-9, 0, 12), armR=(-7.0, 1.0, -9.9), hdR=(-.6, .1, -.7))), (.98, rest)])
    def stop(t): o = halt(t); a = gone(t); u = sm(.52, .90, t); o['footR'] = V(-1.75, -2.2 * (1 - u) - .5 * u - a, G + .8 * math.sin(math.pi * u) + .1 * u); u = sm(.46, .84, t); b = 5.8 - a * sm(0, .1, t); o['footL'] = V(2.6 + (1.45 - 2.6) * u, b + (.5 - b) * u, G + 2.0 * (1 - u) * sm(0, .1, t) * .45 + .9 * math.sin(math.pi * u)); o['fpL'] = np.array([28. * (1 - u), 30 - 24 * u]); o['fpR'] = np.array([-14. * sm(.12, 0, t), -8.]); return o
    A.clip('Stop', .98, stop)
    import blows; blows.make(A, C, G, bt, rest)
