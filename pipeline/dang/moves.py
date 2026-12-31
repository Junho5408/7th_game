"""Motions of the daughter of the Tang clan. Both hands are free; what she throws comes out of her sleeves and is gone from her hand the moment it flies.
A pose may hold, beside the words of motion.py:
  tum, up, tc, go, fw   as in mender/combat.py: the whole figure turned round tc, carried off, how far she has come; footL/R stand in the world while fw = 1
  fxL, fxR = (index, middle, ring, little)   how much further each finger bends than curl says (degrees)
  fL, fR = 1            three knives fanned between the fingers of that hand; 0: none to be seen
The chain follows plum/swift.py: poses are struck within two pictures, being gone and the after-images are drawn by the game."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]
from kit import *; from motion import Animator, euler, rot, quat
s_ = lambda x: math.sin(2 * math.pi * x); c_ = lambda x: math.cos(2 * math.pi * x); UP = V(0, 0, 1)
def unquat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
V4 = np.array([0, 0, 0, 1.])
def frame3(d, f): d = nrm(d); f = nrm(f - d * (f @ d)); return np.stack([d, f, np.cross(d, f)], 1)
class Thrower(Animator):
    row0 = property(lambda s: {S: np.array(a) for S, a in s.C.extras['across'].items()})
    def trunk(s, p): h = s.R.head; H = euler(p['hips']); Sp = H @ euler(p['spine']); M = Sp @ euler(p['chest']); o = h['hips'] + p['move'] + H @ (h['spine'] - h['hips']); return M, o + Sp @ (h['chest'] - h['spine'])
    def keys(s, K, loop=0.): return super().keys([(t, {k: np.atleast_1d(np.array(v, float)) for k, v in p.items()}) for t, p in K], loop)
    def solve(s, p):
        p = {k: np.atleast_1d(np.asarray(v, float)) for k, v in {**s.base, **p}.items()}; R = euler(p['tum']); c = p['tc']; fw = float(p['fw'][0]); go = V(0, float(p['go'][0]), 0); h = s.R.head
        if fw > 0:
            inv = lambda x: c + R.T @ (x + go - p['up'] - c); y = float(p['tum'][2])
            for S in 'LR': p['foot' + S] = p['foot' + S] * (1 - fw) + inv(p['foot' + S]) * fw; p['fp' + S] = p['fp' + S] - np.array([0., y * fw]); p['kn' + S] = p['kn' + S] * (1 - fw) + rot((0, 0, 1), -y) @ p['kn' + S] * fw
        r, t = super().solve(p); s.slip = {}; e = []
        for S in 'LR':
            x = p['fx' + S]
            if np.abs(x).max() > 0:      # each finger by itself
                Hd = nrm(s.R.tail['hand_' + S] - s.L[S][2]); g = 1 if S == 'L' else -1; Ac = s.across * V(g, 1, 1); Hn = np.cross(Hd, nrm(Ac - Hd * (Ac @ Hd))); Hn *= np.sign(Hn[0]) * g; ax = nrm(np.cross(Hd, -Hn))
                for i in range(4):
                    for j, w in zip('abc', (.8, 1., .7)): r[f'finger{i + 1}{j}_{S}'] = r[f'finger{i + 1}{j}_{S}'] @ rot(ax, float(x[i]) * w)
            q_ = np.array(quat(r['upperarm_' + S]), float); q_ = q_ * (1 if q_[3] >= 0 else -1) + V4 * (1 - .62 * sm(.15, .85, (r['clavicle_' + S] @ r['upperarm_' + S] @ nrm(s.L[S][1] - s.L[S][0]))[2])); r['cap_' + S] = unquat(q_ / np.linalg.norm(q_))
            Cl = r['clavicle_' + S]; SH, EL, WR = s.L[S][:3]; G1 = Cl @ r['upperarm_' + S]; G2 = G1 @ r['forearm_' + S]; w = h['clavicle_' + S] + Cl @ (SH - h['clavicle_' + S]) + G1 @ (EL - SH) + G2 @ (WR - EL); G3 = G2 @ r['hand_' + S]; O = np.array(s.C.extras['fan'][S]) - WR; k = float(p['f' + S][0]) > .5; hx = nrm(s.R.tail['fan_' + S] - O - WR)      # out of sight they stand on their points within her waist
            s.slip['fan_' + S] = np.zeros(3) if k else G3.T @ (V(0, .25, -7.6) - w) - O; r['fan_' + S] = np.eye(3) if k else G3.T @ frame3(-UP, V(1, 0, 0)) @ frame3(hx, s.row0[S]).T; e += [np.linalg.norm(w - p['arm' + S]), math.degrees(math.acos(np.clip(nrm(G3 @ (s.R.tail['hand_' + S] - WR)) @ nrm(G2 @ (WR - EL)), -1, 1)))]
        s.last = e; H0 = h['hips']; at = H0 + t; at = c + R @ (at - c) + p['up']; r['hips'] = R @ r['hips']; return r, at - H0
    def clip(s, name, dur, fn, cyclic=False, **k):
        X, E = [], []; sv = s.solve
        def rec(p): o = sv(p); X.append(s.slip); E.append(s.last); return o
        s.solve = rec; super().clip(name, dur, fn, cyclic, **k); del s.solve; N = len(X) // 2; E = np.array(E[N:]); s.C.anims[name]['x'] = {b: np.array([x[b] for x in X[N:]]) for b in ('fan_L', 'fan_R')}; i = E.argmax(0); print(f'{name:10s}', '  '.join(f'{n} {E[:, j].max():.1f} at {i[j] / s.fps:.2f}' for j, n in enumerate(('left off', 'left wrist', 'right off', 'right wrist'))))
def mixp(a, b, w):
    """Between two poses. Knives are there or not."""
    if w <= 0: return a
    if w >= 1: return b
    o = {k: np.atleast_1d(np.asarray(a.get(k, BASE[k]), float)) * (1 - w) + np.atleast_1d(np.asarray(b.get(k, BASE[k]), float)) * w for k in {*a, *b}}
    for k in ('fL', 'fR'): o[k] = np.atleast_1d(np.asarray((a if w < .5 else b).get(k, BASE[k]), float))
    return o
def make(C):
    global BASE
    G = float(C.rig.head['foot_L'][2]); Thrower.twist = dict(L=-60., R=60.)
    B = dict(move=(0, 0, 0), hips=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), shL=(-3, 0), shR=(-3, 0), armL=(4.9, .2, -12.4), elbL=(.8, .8, 0), hdL=(.12, -.14, -1), hnL=(1, -.1, .1), armR=(-4.9, .2, -12.4), elbR=(-.8, .8, 0), hdR=(-.12, -.14, -1), hnR=(-1, -.1, .1), curlL=(18, 10, 3), curlR=(18, 10, 3),
             footL=(1.0, .45, G), footR=(-1.0, .45, G), fpL=(0, 8), fpR=(0, -8), knL=(.08, -1, 0), knR=(-.08, -1, 0), fL=0, fR=0, fxL=(0, 0, 0, 0), fxR=(0, 0, 0, 0), tum=(0, 0, 0), up=(0, 0, 0), tc=(0, 0, -9.8), go=0, fw=0)
    A = Thrower(C, B); A.base = {k: np.atleast_1d(v) for k, v in A.base.items()}; BASE = A.base; K = A.keys
    # at rest: one hip out, a hand on it; now and then the wide sleeve goes up before a smile
    rest = dict(move=(-.55, .1, -.16), hips=(-1, 4.5, 8), spine=(-1, -4, -3), chest=(-3, -3, -4), neck=(1, 1, -2), head=(3, 3, -3), footR=(-1.05, .5, G), fpR=(0, -10), footL=(1.35, -.75, G), fpL=(0, 20), knL=(.20, -1, 0), armR=(-4.05, -.35, -8.9), elbR=(-1, .55, -.1), hdR=(.62, -.42, -.55), hnR=(-.55, -.25, .65), curlR=(34, 22, 5), shR=(1, -4), armL=(4.9, -.1, -12.3))
    veil = dict(rest, armL=(-.35, -4.4, -3.15), elbL=(1, -.35, -.55), hdL=(-.80, .06, .42), hnL=(.10, -1, .1), curlL=(22, 14, 4), shL=(4, 10), chest=(-1, -1, -8), neck=(2, 2, 2), head=(7, 7, 4))
    A.clip('Idle', 9., K([(0, rest), (1.7, dict(rest, move=(-.62, .1, -.26), chest=(-5, -3, -4), shL=(-1, 0), shR=(3, -4))), (3.4, rest), (4.2, dict(rest, armL=(4.6, -4.0, -8.6), elbL=(1, .3, -.4), hdL=(-.3, -.8, .3), hnL=(.6, -.3, .6))), (4.8, veil), (6.4, dict(veil, head=(5, 10, -4), chest=(-2.5, -1, -8), armL=(-.35, -4.4, -3.3))), (7.2, dict(rest, armL=(5.4, -3.4, -8.9), elbL=(1, .3, -.4), hdL=(.2, -.8, -.2), hnL=(.7, -.2, .6))), (8.2, rest)], loop=9.), True)
    # on guard: side on and low, one fan of knives before her, the other drawn back beside her cheek
    kn = dict(fL=1, fR=1, curlL=(30, 34, 9), curlR=(30, 34, 9))
    bt = dict(kn, move=(.1, .7, -2.1), hips=(6, 0, -38), spine=(4, 0, -4), chest=(4, 0, -8), neck=(-4, 0, 22), head=(-7, 0, 24), footL=(1.7, -3.6, G), fpL=(0, 0), knL=(.15, -1, 0), footR=(-1.9, 4.0, G), fpR=(4, -58), knR=(-.75, -.8, 0), armL=(4.3, -6.6, -5.6), elbL=(.7, .1, -1), hdL=(-.35, -.80, .55), hnL=(.55, -.5, .5), shL=(0, 10), armR=(-4.9, .2, -3.2), elbR=(-1, .7, -.45), hdR=(.45, -.55, .72), hnR=(-.75, .15, .65), shR=(6, -10))
    A.clip('BattleIdle', 2.0, K([(0, bt), (.95, dict(bt, move=(.1, .8, -2.4), chest=(5.5, 0, -8), armL=(4.3, -6.5, -5.9), armR=(-4.9, .3, -3.5), head=(-8, 0, 24)))], loop=2.0), True)
    def walk(ph):
        # a line of steps, each foot set before the other; the hips lead, the rest comes a little later
        c, a = c_(2 * ph), c_(ph - .115); g = c_(2 * ph - .20); y = lambda k: s_(ph + .05 - k); h = c_(ph - .21)
        return dict(move=V(.40 * y(0), .1 * g, -.60 - .24 * c), hips=V(1.5 + .9 * g, -5.0 * y(0), -9.5 * c_(ph)), spine=V(1 + g, 3.8 * y(.03), 5 * c_(ph - .03)), chest=V(-4 + 1.6 * c_(2 * ph - .32), 3.4 * y(.06), 14 * c_(ph - .05)), neck=V(1.5 - 1.4 * c_(2 * ph - .32), -1.4 * y(.06), -6 * c_(ph - .05)), head=V(1.5 - 1.4 * c_(2 * ph - .42), -.8 * y(.10), -3.4 * c_(ph - .07)), shL=V(-3 - 1.5 * g, 3 * a), shR=V(-3 - 1.5 * g, 3 * a),
            armR=V(-5.0 - .15 * a, .4 - 4.2 * a, -12.0 + .5 * abs(a) + .8 * max(0, a)), elbR=V(-.5, 1, 0), hdR=V(-.10, -.02 - .20 * h, -1), curlR=V(28, 16, 5), armL=V(5.1 - .15 * a, .3 + 3.2 * a, -12.0 + .4 * abs(a) + .8 * max(0, -a)), elbL=V(.5, 1, 0), hdL=V(.10, -.02 + .20 * h, -1), curlL=V(24, 14, 5), toeout=5)
    A.clip('Walk', 1.12, A.gait(1.12, 17.2, .60, .85, .55, walk, heel=2.3, late=1.9, roll=1.5), True, props=dict(speed=17.2))
    free = [(.34, 11.0, 5.0, 72), (.42, 11.2, 7.8, 92), (.50, 9.8, 9.3, 100), (.58, 7.0, 9.6, 96), (.66, 3.2, 8.9, 84), (.72, .2, 7.4, 66), (.78, -2.6, 5.8, 48), (.85, -5.8, 4.0, 26), (.92, -8.4, 2.0, 4)]; dash = [(.40, 13.0, 3.4, 62), (.48, 13.8, 5.6, 84), (.56, 11.9, 7.0, 97), (.64, 8.2, 7.0, 92), (.71, 3.2, 6.1, 76), (.77, -1.6, 5.0, 56), (.84, -6.0, 3.6, 30), (.92, -10.0, 1.8, 4)]
    SA = {S: (A.L[S][0], sum(np.linalg.norm(A.L[S][k + 1] - A.L[S][k]) for k in (0, 1))) for S in 'LR'}
    def arm(o, S, d, r, hand):
        """An arm let go: where it hangs is told in upright axes (arm lengths from the shoulder), whatever the chest does under it."""
        M = (euler(o['hips']) @ euler(o['spine']) @ euler(o['chest'])).T; g = 1 if S == 'L' else -1; o['arm' + S] = SA[S][0] + M @ nrm(d) * r * SA[S][1]; o['hd' + S] = M @ nrm(hand); o['hn' + S] = M @ V(g, -.15, .35); d = nrm(d); o['elb' + S] = M @ V(g * .5, .2 - d[2], d[1] - .2)
    def run(ph, q):
        """The trunk goes first; both arms are long and loose, swinging from the shoulder behind her. Flat out they stream."""
        k = c_(ph + .055) - .10 * c_(2 * ph + .11); r = c_(ph + .09) - .12 * c_(2 * ph + .18); l = c_(ph + .02); h = c_(2 * ph + .30)
        if q: o = dict(move=V(.12 * s_(ph), 0, -4.0 + .60 * c_(2 * ph + .2)), hips=V(26, -3 * s_(ph), -10 * k), spine=V(14, 2 * s_(ph), 5.5 * k), chest=V(12, 1.5 * s_(ph), 8 * k), neck=V(-16, 0, -2 * k), head=V(-23, 2 * c_(ph + .2), -2 * k), shR=V(1, -12), shL=V(1, -12))
        else: o = dict(move=V(.14 * s_(ph), 0, -1.5 + .60 * c_(2 * ph + .22)), hips=V(17, -3 * s_(ph), -11 * k), spine=V(8, 2 * s_(ph), 6.5 * k), chest=V(6, 1.5 * s_(ph), 10 * k), neck=V(-10, 0, -2 * k), head=V(-17, 2.0 * c_(ph + .12), -2 * k), shR=V(-1, -5 + 5 * k), shL=V(-1, -5 - 5 * k))
        for S, g, w, lag in (('R', -1, r, l), ('L', 1, -r, -l)):
            if q: arm(o, S, V(g * .36, .88 - .07 * w, -.34 - .06 * w + .02 * h), .975, V(g * .30, .92 - .05 * lag, -.24 - .10 * lag))
            else: arm(o, S, V(g * .34, .44 - .46 * w, -.86 + .10 * abs(w)), .965 - .02 * max(0, w), V(g * .22, .46 - .52 * lag, -.80))
        o.update(curlR=V(20, 12, 5), curlL=V(20, 12, 5), toeout=3); return o
    A.clip('Run', .64, A.gait(.64, 86, .28, 0, .42, lambda ph: run(ph, 0), heel=2.4, roll=1.5, way=free), True, props=dict(speed=86)); A.clip('Sprint', .50, A.gait(.50, 110, .35, 0, .42, lambda ph: run(ph, 1), heel=2.4, roll=1.5, way=dash), True, props=dict(speed=110))
    arms = lambda y, z, **k: dict(armR=(-7.2, y, z), elbR=(-.4, .8, -.6), hdR=(-.8, .3, .2), hnR=(-.3, .2, 1), curlR=(14, 8, 6), armL=(7.2, y, z), elbL=(.4, .8, -.6), hdL=(.8, .3, .2), hnL=(.3, .2, 1), curlL=(14, 8, 6), **k)
    air = arms(1.4, -5.6, hips=(8, 0, -10), spine=(-2, 0, 2), chest=(-4, 0, 5), neck=(2, 0, 2), head=(6, 0, 3), footL=(1.0, 3.2, G + 1.0), fpL=(48, 4), footR=(-1.0, -1.8, G + 5.6), fpR=(34, -4)); low = arms(2.6, -10.6)
    A.clip('Jump', .5, K([(0, dict(low, move=(0, .3, -3.0), hips=(20, 0, 0), chest=(8, 0, 0), head=(-12, 0, 0))), (.12, dict(low, move=(0, 0, .2), hips=(2, 0, -4), fpL=(40, 4), fpR=(40, -4), footL=(1.0, .3, G + 1.6), footR=(-1.0, .3, G + 1.6))), (.34, air), (.5, air)]))
    A.clip('Fall', 1.2, K([(0, air), (.6, {**air, **arms(1.2, -4.4), 'footL': (1.0, 2.4, G + 2.0), 'footR': (-1.0, -1.2, G + 4.2), 'chest': (-2, 0, 5)})], loop=1.2), True)
    land = K([(0, arms(.8, -7.4, move=(0, .2, -.9), footL=(1.2, 1.4, G), footR=(-1.2, -1.0, G), hips=(8, 0, -6))), (.11, arms(2.4, -9.6, move=(0, .4, -4.4), hips=(24, 0, -8), spine=(6, 0, 0), head=(-13, 0, 4), footL=(1.4, 1.6, G), footR=(-1.3, -1.3, G))), (.60, rest)])
    def settle(t):
        o = land(t)
        for S, a, b in (('L', .14, .36), ('R', .30, .56)): u = float(np.clip((t - a) / (b - a), 0, 1)); o['foot' + S] = land(.11)['foot' + S] * (1 - float(sm(0, 1, u))) + land(.60)['foot' + S] * float(sm(0, 1, u)) + V(0, 0, .8 * math.sin(math.pi * u)) if t > .11 else o['foot' + S]
        return o
    A.clip('Land', .60, settle)
    HALT = 9.; gone = lambda t: HALT * math.exp(-t * 110 / HALT); h1 = arms(1.8, -9.4, move=(.2, 2.6, -5.4), hips=(19, 0, -28), spine=(6, 0, 4), chest=(6, 0, 6), neck=(-4, 0, 9), head=(-10, 0, 12)); halt = K([(0, arms(2.8, -8.6, move=(0, .6, -2.8), hips=(16, 0, -10), spine=(5, 0, 3), chest=(4, 0, 6), head=(-8, 0, 0))), (.13, h1), (.38, {**h1, 'move': (.2, 2.9, -5.8), 'hips': (20, 0, -30)}), (.95, rest)]); ef = [np.atleast_1d(np.array(rest[k], float)) for k in ('footL', 'footR', 'fpL', 'fpR')]
    def stop(t): o = halt(t); a = gone(t); u = sm(.50, .88, t); o['footR'] = V(-1.6, -2.2, G) * (1 - u) + ef[1] * u + V(0, -a, .8 * math.sin(math.pi * u)); u = sm(.42, .80, t); b = 5.8 - a * sm(0, .1, t); o['footL'] = V(2.2, b, G + .9 * sm(0, .1, t)) * (1 - u) + ef[0] * u + V(0, 0, .9 * math.sin(math.pi * u)); o['fpL'] = np.array([28., 30.]) * (1 - u) + ef[2] * u; o['fpR'] = np.array([-14. * sm(.12, 0, t), -8.]) * (1 - u) + ef[3] * u; return o
    A.clip('Stop', .95, stop)
    import throws; throws.make(A, C, G, bt, rest)
