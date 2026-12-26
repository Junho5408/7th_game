"""Motions of the star-clock mender after the eight figures of the pose sheet. The spear is keyed, the hands follow it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *; from motion import Animator, mirror, euler, rot
s_ = lambda x: math.sin(2 * math.pi * x); c_ = lambda x: math.cos(2 * math.pi * x)
class Spearman(Animator):
    """Adds to a pose:  gp = where the right fist holds the shaft, gd = where the point looks, gn = where the flat of the blade looks, in the space of the standing body (gw = 0: it stays put while she moves under it, `move` included when gm = 1)
    or in the rest coordinates of the chest (gw = 1: it moves with her).   gr = place of the right fist on the shaft (0 the ring, 5 the socket of the head, -9 the ribs at the foot)   gl = the left fist, counted from the right one
    lw = 1: the left hand holds the shaft, 0: it is free (armL, hdL, hnL)   tR/tL = 1: thumb towards the point, -1: towards the foot.  hdR/hdL still say where the fingers point."""
    def __init__(s, C, base, G):
        super().__init__(C, base); s.G = {k: np.array(v, float) for k, v in G.items()}; s.base.update({k: np.atleast_1d(v) for k, v in s.G.items()}); s.miss = []; h = s.R.head
        s.off = {}
        for S, g in (('L', 1), ('R', -1)):
            Hd = nrm(s.R.tail['hand_' + S] - h['hand_' + S]); Ac = s.across * V(g, 1, 1); Ha = nrm(Ac - Hd * (Ac @ Hd)); Hn = np.cross(Hd, Ha); Hn *= np.sign(Hn[0]) * g; s.off[S] = (np.linalg.norm(s.R.tail['hand_' + S] - h['hand_' + S]) / 1.2 * .98, -.42, frame3(Hd, Hn))
        s.rest = s.R.head['spear'] - h['hand_R']; z = nrm(s.R.tail['spear'] - s.R.head['spear']); y = s.off['R'][2][:, 1]; y = nrm(y - z * (y @ z)); s.S0 = np.stack([np.cross(y, z), y, z], 1)
    def trunk(s, p):
        h = s.R.head; H = euler(p['hips']); Sp = H @ euler(p['spine']); M = Sp @ euler(p['chest']); o = h['hips'] + p['move'] + H @ (h['spine'] - h['hips']); o = o + Sp @ (h['chest'] - h['spine']); return M, o
    def keys(s, K, loop=0.): return super().keys([(t, {k: np.atleast_1d(np.array(v, float)) for k, v in p.items()}) for t, p in K], loop)
    def solve(s, p):
        p = {k: np.atleast_1d(np.asarray(v, float)) for k, v in {**s.base, **p}.items()}; M, o = s.trunk(p); hc = s.R.head['chest']; w = float(p['gw'][0]); toC = lambda x: M.T @ (x - o) + hc; gp = np.asarray(p['gp'], float); gd = nrm(np.asarray(p['gd'], float)); gn = np.asarray(p['gn'], float)
        P0, D0, N0 = toC(gp + p['move'] * float(p['gm'][0])), M.T @ gd, M.T @ gn; gp = P0 * (1 - w) + gp * w; gd = nrm(D0 * (1 - w) + gd * w); gn = N0 * (1 - w) + gn * w; gn = nrm(gn - gd * (gn @ gd)); lw = float(np.clip(p['lw'][0], 0, 1))
        def hand(S, at):      # fingers round the shaft
            g = 1 if S == 'L' else -1; Hd = nrm(np.asarray(p['hd' + S], float)); Ha = gd * (1 if p['t' + S][0] > 0 else -1); Ha = nrm(Ha - Hd * (Ha @ Hd)) if abs(Ha @ Hd) < .97 else Ha; Hd = nrm(Hd - Ha * (Hd @ Ha)); d = gd * (1 if p['t' + S][0] > 0 else -1); Ha2 = d; sl = float(np.clip(nrm(np.asarray(p['hd' + S], float)) @ d, -.5, .5)); Hd = nrm(nrm(np.asarray(p['hd' + S], float) - d * (np.asarray(p['hd' + S], float) @ d)) + d * sl)
            Hn = nrm(np.cross(Hd, Ha2)) * (1 if S == 'R' else -1); a, b, _ = s.off[S]; return at - Hd * a - Hn * b, Hd, Hn
        q = dict(p); q['armR'], q['hdR'], q['hnR'] = hand('R', gp)
        gl = gp + gd * float(p['gl'][0]); a, d, n = hand('L', gl); k = lw * lw * (3 - 2 * lw); q['armL'] = p['armL'] * (1 - k) + a * k; q['hdL'] = nrm(nrm(p['hdL']) * (1 - k) + d * k); q['hnL'] = nrm(nrm(p['hnL']) * (1 - k) + n * k)
        r, t = super().solve(q); h = s.R.head
        def fist(S):
            Cl = r['clavicle_' + S]; SH, EL, WR = s.L[S][:3]; G1 = Cl @ r['upperarm_' + S]; G2 = G1 @ r['forearm_' + S]; G3 = G2 @ r['hand_' + S]; return h['clavicle_' + S] + Cl @ (SH - h['clavicle_' + S]) + G1 @ (EL - SH) + G2 @ (WR - EL), G3
        wr, G3 = fist('R'); at = wr + G3 @ s.rest; sp = np.stack([np.cross(gn, gd), gn, gd], 1); r['spear'] = G3.T @ sp @ s.S0.T; s.slip = G3.T @ (at - gd * float(p['gr'][0]) - wr) - s.rest
        wl, _ = fist('L'); s.err = (np.linalg.norm(wr - q['armR']), np.linalg.norm(wl - q['armL']) * lw, (M @ (at + gd * (17. - float(p['gr'][0])) - hc) + o)[2]); return r, t
    def clip(s, name, dur, fn, cyclic=False, **k):
        X, E = [], []
        def f(t): return fn(t)
        sv = s.solve
        def rec(p): o = sv(p); X.append(s.slip); E.append(s.err); return o
        s.solve = rec; super().clip(name, dur, f, cyclic, **k); del s.solve; s.C.anims[name]['x'] = dict(spear=np.array(X)); E = np.array(E); i = E.argmax(0); print(f'{name:11s} right hand off by {E[:, 0].max():.2f} at {i[0] / 30:.2f}, left {E[:, 1].max():.2f} at {i[1] / 30:.2f}, lowest point of the blade {E[:, 2].min():.1f}')
def frame3(d, f): d = nrm(d); f = nrm(f - d * (f @ d)); return np.stack([d, f, np.cross(d, f)], 1)
def make(C):
    G = -25.4
    B = dict(move=(0, 0, 0), hips=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), shL=(-6, 0), shR=(-4, 0), armL=(4.2, .5, -10.4), elbL=(.8, .8, 0), hdL=(.15, -.12, -1), hnL=(1, -.1, .1), armR=(-4.2, .5, -10.4), elbR=(-.6, .3, -1), hdR=(.1, -.2, 1), hnR=(-1, -.1, .1), curlL=(18, 8, 3), curlR=(64, 34, 0),
             footL=(2.0, .75, G), footR=(-2.0, .75, G), fpL=(0, 10), fpR=(0, -10), knL=(.15, -1, 0), knR=(-.15, -1, 0))
    A = Spearman(C, B, dict(gp=(-2.7, -2.9, -1.0), gd=(-.10, -.90, .36), gn=(-1, .1, .1), gw=1, gm=0, gr=3.6, gl=-5., lw=0, tR=-1, tL=1)); K = A.keys
    # resting: the spear on her right shoulder, weight on the left leg, the other arm hanging
    rest = dict(move=(.45, 0, -.12), hips=(0, -3.5, -4), spine=(-2, 2, 1), chest=(-1, 2.5, 2), neck=(1, -1, 1), head=(2, -3, 3), footL=(1.55, .6, G), fpL=(0, 8), footR=(-1.9, -.9, G), fpR=(0, -18), knR=(-.3, -1, 0))
    look = dict(rest, neck=(1, 2, 9), head=(-4, 5, 16), chest=(-2, 2.5, 4), armL=(4.4, .3, -10.4))
    tap = dict(rest, head=(8, 4, 12), neck=(4, 2, 6), armL=(2.3, -4.6, -5.6), elbL=(1, .4, -.4), hdL=(-.75, -.45, .35), hnL=(.25, -.6, .75), curlL=(30, 14, 2))       # a glance at the gauge on her wrist
    A.clip('Idle', 9., K([(0, rest), (1.7, dict(rest, move=(.50, 0, -.22), chest=(-3, 2.5, 2), shL=(-4, 0), shR=(-2.5, 0), gp=(-2.7, -2.95, -.9))), (3.3, rest), (3.9, look), (5.0, dict(look, move=(.50, 0, -.2), chest=(-3.5, 2.5, 4))), (5.6, rest), (6.2, tap), (7.6, dict(tap, head=(9, 6, 12), move=(.5, 0, -.2))), (8.2, rest)], loop=9.), True)
    # on guard: turned to her right, the spear level at the hip, both hands on it, knees soft and bouncing
    bt = dict(move=(.1, .5, -1.7), hips=(4, 0, -42), spine=(5, 0, -6), chest=(5, 0, -8), neck=(-2, 0, 18), head=(-3, 0, 34), footL=(1.5, -3.7, G), fpL=(0, -8), footR=(-1.7, 4.3, G), fpR=(0, -62), knL=(.25, -1, 0), knR=(-.8, -.6, 0), gw=0, gm=.6, tR=1, lw=1, gp=(-3.0, 1.6, -7.0), gd=(.16, -.98, -.10), gn=(1, .1, 0), gr=-5.5, gl=5.2, hdR=(.75, .1, -.75), elbR=(-.8, .8, .2), hdL=(-.75, -.1, -.5), elbL=(.8, .2, -.7), curlL=(64, 34, 0), shR=(2, -6), shL=(0, 8))
    A.clip('BattleIdle', 1.9, K([(0, bt), (.95, dict(move=(.15, .3, -2.15), chest=(8, 0, -8), head=(-4, 0, 34), gp=(-3.0, 1.5, -6.8), gd=(.14, -.98, -.06)))], loop=1.9), True)
    # walking: the spear stays on the shoulder, a spring in the step, the free arm swings
    def walk(ph):
        c, a = c_(2 * ph), c_(ph - .10); return dict(rest, move=V(.26 * s_(ph + .05), -.2, -.55 - .24 * c), hips=V(2, -3.5 * s_(ph + .05), -7 * c_(ph)), spine=V(1, 2.4 * s_(ph + .05), 4 * c_(ph)), chest=V(-2.5, 1.6 * s_(ph + .05), 7 * c_(ph)), neck=V(1, -1 * s_(ph), -2 * c_(ph)), head=V(1 - 1.3 * c_(2 * ph - .3), 2.2 * s_(ph + .05), -2 * c_(ph)),
            armL=V(4.0, .2 + 3.6 * a, -10.0 + .5 * abs(a)), elbL=V(.35, 1, 0), hdL=V(.10, .25 * a - .22, -1), gp=V(-2.7, -2.9, -1.0 - .10 * c), toeout=6)
    A.clip('Walk', 1.02, A.gait(1.02, 17.4, .60, 1.1, .75, walk, heel=2.0, late=1.7, roll=1.3), True, props=dict(speed=17.4))
    # running: the spear trails behind her in the right hand, blade low; the left arm pumps
    free = [(.36, 9.6, 4.2, 70), (.46, 9.9, 7.0, 90), (.56, 7.6, 8.2, 92), (.66, 3.2, 7.8, 78), (.74, -.6, 6.4, 54), (.82, -4.2, 4.4, 28), (.91, -6.9, 2.0, 2)]
    dash = [(.42, 11.0, 3.0, 62), (.50, 11.7, 5.4, 84), (.58, 9.6, 6.6, 94), (.66, 5.6, 6.8, 84), (.74, .4, 5.8, 60), (.83, -5.2, 4.0, 28), (.92, -8.6, 1.8, 4)]
    def run(ph, L=0.):
        k = c_(ph + .05) - .10 * c_(2 * ph + .1); b = c_(2 * ph + .2); return dict(move=V(.16 * s_(ph), 0, -1.5 - 1.5 * L + (.60 - .1 * L) * b), hips=V(20 + 9 * L, -3 * s_(ph), -11 * k), spine=V(11 + 6 * L, 2 * s_(ph), 5 * k), chest=V(9 + 6 * L, 1.5 * s_(ph), 9 * k - 6), neck=V(-13 - 6 * L, 0, 1 - 2 * k), head=V(-18 - 9 * L, 2.4 * c_(ph + .12), 5 - 3 * k), shL=V(-2, -6 * k), shR=V(4, -16 + 3 * k),
            armL=V(4.4 + 1.0 * k, -2.0 + (3.7 + .6 * L) * k, -6.6 - 3.0 * k), elbL=V(.4, .9, -.3 + .3 * k), hdL=V(-.05, -.75 + .7 * k, -.1 - .5 * k), hnL=V(1, 0, .2), curlL=V(66, 40, 0),
            gw=0, gm=.8, gr=-5.2 + 1.0 * L, gl=-4., lw=0, tR=-1, gp=V(-4.6 - .25 * k, 3.7 - .4 * L - .55 * k, -5.8 + 1.4 * L - .30 * b + .2 * k), gd=V(-.16 - .03 * k, .80 + .12 * L, -.56 + .27 * L - .02 * b), gn=V(-1, -.1, .1), elbR=V(-.5, .2, .9), hdR=V(.15, -.55, -.8), toeout=3)
    A.clip('Run', .62, A.gait(.62, 86, .28, 0, .55, run, heel=2.2, roll=1.4, way=free), True, props=dict(speed=86))
    A.clip('Sprint', .50, A.gait(.50, 108, .36, 0, .50, lambda ph: run(ph, 1.), heel=2.2, roll=1.4, way=dash), True, props=dict(speed=108))
    # in the air
    trail = dict(gw=0, gm=1, gr=-4.2, lw=0, tR=-1, gp=(-5.4, 3.0, -6.0), gd=(-.25, .86, -.45), gn=(-1, -.1, .1), elbR=(-.6, .5, .5), hdR=(.15, -.45, -.85))
    air = dict(trail, hips=(6, 0, -6), spine=(-3, 0, 2), chest=(-5, 0, 3), neck=(2, 0, 2), head=(2, 0, 3), footL=(1.6, -2.6, G + 6.2), fpL=(24, 6), knL=(.2, -1, 0), footR=(-1.4, 4.4, G + 2.6), fpR=(56, -6), armL=(7.0, -.6, -3.2), elbL=(.5, .8, -.5), hdL=(.85, -.2, .4), hnL=(-.1, -.4, 1), curlL=(14, 6, 10))
    A.clip('Jump', .5, K([(0, dict(trail, move=(0, .3, -3.0), hips=(18, 0, 0), chest=(8, 0, 0), head=(-14, 0, 0), armL=(4.2, 3.2, -8.8), hdL=(.2, .5, -.8))), (.13, dict(move=(0, 0, .2), hips=(2, 0, -4), chest=(-6, 0, 2), head=(-6, 0, 0), fpL=(42, 6), fpR=(44, -6), footL=(1.6, .5, G + 1.6), footR=(-1.6, 1.2, G + 1.8), armL=(5.6, -3.0, -3.6))), (.34, air), (.5, air)]))
    A.clip('Fall', 1.2, K([(0, air), (.6, dict(footL=(1.6, -1.8, G + 5.0), footR=(-1.4, 3.6, G + 3.2), armL=(7.0, -.2, -1.9), chest=(-3, 0, 3), gp=(-5.5, 2.8, -5.2)))], loop=1.2), True)
    A.clip('Land', .62, K([(0, dict(trail, move=(0, .2, -1.2), footL=(1.9, -1.2, G), footR=(-1.8, 1.8, G), hips=(10, 0, -4), armL=(6.4, .2, -4.6), hdL=(.8, 0, -.5))), (.12, dict(move=(0, .6, -4.2), hips=(24, 0, -4), spine=(8, 0, 0), chest=(4, 0, 0), head=(-18, 0, 2), armL=(6.0, -1.0, -7.6), gp=(-5.0, 3.0, -7.0), gd=(-.3, .93, -.2))), (.30, dict(move=(.2, .3, -2.0), hips=(12, 0, -4), gw=.3)), (.62, rest)]))
    # the halt after a sprint: right foot in front, she leans back against the slide and the spear swings up on the shoulder. The game carries her 9 on (`HALT`), a standing foot moves back by that much
    gone = lambda t: 9 * math.exp(-t * 108 / 9)
    halt = K([(0, dict(run(.52, 1.), move=(0, .6, -2.6), hips=(14, 0, -8), spine=(8, 0, 0), chest=(6, 0, -4), neck=(-6, 0, 2), head=(-10, 0, 4), armL=(6.0, .6, -7.4), hdL=(.6, -.2, -.6), fpR=(-14, -8), fpL=(36, 10), knL=(.1, -1, 0), knR=(-.15, -1, 0))),
              (.14, dict(move=(.1, 2.6, -4.6), hips=(6, 0, -26), spine=(6, 0, -4), chest=(8, 0, -8), neck=(-4, 0, 14), head=(-10, 0, 20), armL=(7.8, -1.6, -5.2), elbL=(.5, .8, -.5), hdL=(.85, -.3, .1), hnL=(-.1, -.2, 1), curlL=(12, 6, 10), fpR=(-4, -26), fpL=(26, 8), gp=(-5.4, 5.6, -5.8), gd=(-.30, .90, -.30))),
              (.42, dict(move=(.1, 3.0, -5.6), hips=(10, 0, -28), spine=(8, 0, -4), chest=(8, 0, -6), armL=(8.0, -2.0, -5.0), fpL=(34, 8), fpR=(0, -26))),
              (.66, dict(move=(.1, 1.9, -3.0), hips=(6, 0, -18), spine=(3, 0, -2), chest=(2, 0, -2), neck=(-2, 0, 8), head=(-4, 0, 12), armL=(6.6, -.6, -7.8), hdL=(.6, -.2, -.6), gp=(-5.6, .6, -7.4), gd=(-.55, .35, -.75), hdR=(.1, -.7, .1))),
              (.92, dict(rest, move=(.1, .9, -1.0), hips=(2, -1, -10), armL=(5.2, .2, -10.0), hdL=(.3, -.1, -.9), gw=.6, gp=(-4.6, -3.2, -2.6), gd=(-.50, -.80, .10), hdR=(.1, -.45, .7), fpL=(26, 8), hnL=(1, -.1, .2))), (1.12, dict(rest, gw=1, gp=(-2.7, -2.95, -.8), gd=(-.10, -.89, .40), hdR=(.1, -.2, 1))), (1.36, dict(rest, gp=(-2.7, -2.9, -1.0), gd=(-.10, -.90, .36)))])
    def stop(t):
        o = halt(t); a = gone(t); o['footR'] = V(-1.9, -.9 - a - 1.8 * (1 - sm(.7, 1.2, t)), G + .0); o['footR'][1] = -.9 - a; u = sm(.72, 1.16, t); b = 8.4 - a * sm(0, .1, t); o['footL'] = V(2.6 + (1.55 - 2.6) * u, b + (.6 - b) * u, G + 1.7 * (1 - u) + 1.5 * (1 - sm(0, .09, t)) + .9 * math.sin(math.pi * u)); return o
    A.clip('Stop', 1.36, stop)
    # ---------------------------------------------------------------- the spear: a wide sweep, a lunge, a spin overhead that comes down
    wide = dict(footL=(2.6, -7.6, G), fpL=(0, 6), footR=(-2.4, 7.4, G), fpR=(0, -74), knL=(.3, -1, 0), knR=(-1, -.35, 0))
    A.clip('Sweep', 1.05, K([(0, bt), (.17, dict(bt, move=(.5, .9, -2.0), hips=(4, 0, 12), spine=(4, 0, 12), chest=(4, 0, 26), neck=(0, 0, -14), head=(-2, 0, -26), gp=(1.4, -3.4, -5.0), gd=(.92, .34, .16), gn=(0, .1, 1), gr=-6.5, gl=4.6, hdR=(.55, -.65, -.4), elbR=(-.8, -.2, -.6), hdL=(.1, -.8, .3), elbL=(.8, .4, -.5), footL=(2.4, -4.6, G), fpL=(0, 24))),
        (.26, dict(wide, move=(.3, -.7, -4.2), hips=(5, 0, -26), spine=(4, 0, -2), chest=(6, 0, 2), neck=(0, 0, 8), head=(-3, 0, 16), gp=(-1.0, -1.6, -5.0), gd=(.62, -.78, .02), gn=(0, .1, 1), hdR=(.8, -.2, -.5), hdL=(-.3, -.8, .3))),
        (.33, dict(wide, move=(.0, -1.1, -4.8), hips=(5, 0, -48), spine=(4, 0, -8), chest=(6, 0, -12), neck=(0, 0, 18), head=(-3, 0, 38), gp=(-3.2, 1.0, -5.4), gd=(-.10, -.99, -.04), gn=(0, 0, 1), hdR=(.8, .1, -.5), elbR=(-.7, .9, .4), hdL=(-.8, -.3, .3), elbL=(.7, -.2, .5))),
        (.42, dict(wide, move=(-.2, -.9, -4.9), hips=(6, 0, -62), spine=(5, 0, -12), chest=(6, 0, -16), neck=(0, 0, 22), head=(-3, 0, 50), gp=(-3.9, 2.0, -5.7), gd=(-.62, -.78, -.06), gn=(0, 0, 1), gl=3.6)),
        (.60, dict(gp=(-4.0, 2.3, -5.9), gd=(-.72, -.68, -.09), move=(-.2, -.8, -4.7))), (1.05, bt)]), marks=dict(hit=.30, trail=[.18, .46]))
    A.clip('Lunge', 1.05, K([(0, dict(bt, **{k: v for k, v in wide.items()}, move=(-.1, .2, -3.4), hips=(5, 0, -56), spine=(4, 0, -8), chest=(5, 0, -12), head=(-3, 0, 44), gp=(-3.8, 2.3, -5.9), gd=(-.6, -.78, -.07), gn=(0, 0, 1), gl=4.)),
        (.16, dict(bt, move=(-.2, 2.6, -3.0), hips=(2, 0, -58), spine=(2, 0, -8), chest=(0, 0, -14), neck=(0, 0, 20), head=(-3, 0, 52), gp=(-3.4, 5.6, -4.4), gd=(.10, -.99, -.03), gn=(.3, 0, 1), gr=-6.5, gl=5.4, hdR=(.7, .3, -.6), elbR=(-.7, .9, .5), hdL=(-.8, -.1, .4), footL=(1.8, -3.2, G + .8), fpL=(12, 0), footR=(-2.2, 6.6, G), fpR=(0, -72), knR=(-1, -.4, 0))),
        (.25, dict(move=(.2, -3.4, -5.2), hips=(13, 0, -50), spine=(8, 0, -6), chest=(8, 0, -10), neck=(-6, 0, 18), head=(-10, 0, 42), gp=(-2.2, -2.6, -4.7), gd=(.05, -.998, .04), gl=6.4, footL=(2.0, -12.0, G), fpL=(0, 0), footR=(-2.6, 7.6, G), fpR=(8, -60), shL=(4, 22))),
        (.32, dict(move=(.2, -3.8, -5.5), gp=(-2.1, -3.2, -4.8), gl=6.6)), (.50, dict(move=(.2, -3.6, -5.3), gp=(-2.2, -2.8, -4.8))), (.72, dict(move=(.1, -1.4, -3.4), hips=(8, 0, -46), gp=(-2.8, 0, -6.0), gl=5.6, footL=(1.8, -7.6, G + .7), fpR=(0, -62), footR=(-2.0, 5.6, G))), (1.05, bt)]), marks=dict(hit=.25, trail=[.17, .34]))
    # overhead: the shaft turns once above her head and comes down in front
    T0, T1 = .30, .78
    over = K([(0, dict(bt, move=(.1, -1.0, -3.0), hips=(8, 0, -46), gp=(-2.8, 0, -6.0))), (.16, dict(move=(0, 0, -2.6), hips=(6, 0, -24), spine=(2, 0, -4), chest=(-2, 0, -4), neck=(-4, 0, 6), head=(-6, 0, 12), gp=(-2.0, -3.6, -3.0), gd=(-.5, -.8, .3), gn=(0, 0, 1), gr=-2.6, gl=2.2, footL=(3.0, -2.6, G), fpL=(0, 14), footR=(-3.4, 2.6, G), fpR=(0, -34), knL=(.4, -1, 0), knR=(-.5, -1, 0), curlR=(64, 34, 0), curlL=(64, 34, 0), tL=1)),
        (.30, dict(move=(0, .2, -1.7), hips=(-3, 0, -6), spine=(-3, 0, 0), chest=(-6, 0, 0), neck=(-4, 0, 0), head=(-4, 0, 4), gp=(-.8, -2.2, 4.9), gd=(-1, 0, .05), shR=(26, 6), shL=(26, 6), elbR=(-1, -.3, -.2), elbL=(1, -.3, -.2), hdR=(0, -.5, .8), hdL=(0, -.5, .8), gr=-1.0, gl=1.7)),
        (.78, dict(move=(0, .3, -1.5), hips=(-6, 0, -8), chest=(-8, 0, -4), gp=(-.6, -1.6, 5.0), gd=(0, 1, .08))), (.84, dict(gp=(-.6, -2.4, 4.4), gd=(0, .1, 1), gn=(1, 0, 0), move=(0, -.6, -2.0))),
        (.90, dict(move=(.1, -2.6, -4.6), hips=(22, 0, -18), spine=(14, 0, -2), chest=(14, 0, -4), neck=(-10, 0, 6), head=(-16, 0, 12), shR=(4, 10), shL=(4, 10), gp=(-.5, -5.4, -7.6), gd=(.03, -.90, -.44), gn=(1, 0, 0), gr=-5.6, gl=4.4, hdR=(.5, -.2, -.8), hdL=(-.5, -.2, -.8), elbR=(-1, .5, -.2), elbL=(1, .5, -.2), footL=(2.4, -8.6, G), fpL=(0, 6), footR=(-2.6, 6.4, G + .6), fpR=(22, -40))),
        (.98, dict(move=(.1, -2.8, -5.6), gp=(-.5, -5.6, -9.6), gd=(.03, -.88, -.48))), (1.22, dict(move=(.1, -2.6, -5.2), gp=(-.5, -5.5, -9.3))), (1.65, bt)])
    def spin(t):
        o = over(t)
        if T0 <= t < T1: a = math.pi - 1.5 * math.pi * ((t - T0) / (T1 - T0)) ** .9; o['gd'] = V(math.cos(a), math.sin(a) * -1, .06 * math.sin(a)); o['gn'] = V(0, 0, 1); o['chest'] = o['chest'] + V(0, 3 * math.sin(a), 6 * math.cos(a)); o['tL'] = V(1)
        return o
    A.clip('Whirl', 1.65, spin, marks=dict(hit=.92, trail=[.28, 1.0]))
    # skill: she leaps, hangs for a beat with the spear over her head, and drives it down
    A.clip('Skill', 2.1, K([(0, bt), (.20, dict(bt, move=(0, .6, -5.4), hips=(24, 0, -22), spine=(12, 0, -4), chest=(10, 0, -4), neck=(-8, 0, 8), head=(-14, 0, 16), gp=(-3.4, 2.6, -9.0), gd=(.1, -.9, -.4), footL=(1.8, -2.6, G), footR=(-1.8, 2.6, G))),
        (.36, dict(move=(0, -.2, 2.2), hips=(-2, 0, -12), spine=(-6, 0, 0), chest=(-8, 0, 0), neck=(2, 0, 4), head=(2, 0, 8), gp=(-1.6, -3.4, 1.6), gd=(.1, -.85, .5), gr=-5.6, gl=4.0, footL=(1.6, -.6, G + 3.0), fpL=(48, 6), footR=(-1.6, 1.6, G + 2.6), fpR=(54, -8), shR=(16, 0), shL=(16, 0), hdR=(.4, -.4, .6), hdL=(-.4, -.4, .6), elbR=(-1, .2, -.4), elbL=(1, .2, -.4))),
        (.54, dict(move=(0, -.4, 9.4), hips=(4, 0, -10), spine=(-8, 0, 0), chest=(-12, 0, 0), neck=(8, 0, 2), head=(14, 0, 8), gm=1, gp=(-.9, .6, 4.2), gd=(.08, -.62, .62), gn=(1, 0, 0), gr=-6.4, gl=3.0, footL=(1.5, 1.4, G + 13.6), fpL=(38, 6), knL=(.2, -1, 0), footR=(-1.5, 6.2, G + 14.2), fpR=(74, -8), knR=(-.2, -1, 0), shR=(24, -4), shL=(24, -4))),
        (.76, dict(move=(0, -.6, 10.4), gp=(-.9, 1.0, 4.4), gd=(.06, -.50, -.72), head=(18, 0, 8), footL=(1.5, 2.2, G + 14.0), footR=(-1.5, 6.6, G + 15.0))),
        (.92, dict(move=(0, -3.0, 2.0), hips=(20, 0, -10), spine=(10, 0, 0), chest=(14, 0, 0), neck=(-4, 0, 2), head=(-4, 0, 8), gm=1, gp=(-.6, -4.6, -5.0), gd=(.04, -.72, -.69), shR=(4, 8), shL=(4, 8), footL=(2.0, -5.6, G + 4.6), fpL=(20, 6), footR=(-2.0, 5.0, G + 5.0), fpR=(50, -20))),
        (.99, dict(move=(0, -3.2, -6.4), hips=(26, 0, -14), spine=(12, 0, 0), chest=(12, 0, 0), neck=(-10, 0, 4), head=(-16, 0, 8), gm=0, gp=(-.6, -8.0, -14.6), gd=(.04, -.78, -.60), gr=-6.4, gl=4.0, hdR=(.5, -.3, -.8), hdL=(-.5, -.3, -.8), elbR=(-1, .5, 0), elbL=(1, .5, 0), footL=(2.4, -8.2, G), fpL=(0, 8), footR=(-2.6, 6.0, G + 1.2), fpR=(46, -30), knR=(-.4, -1, 0))),
        (1.40, dict(move=(0, -3.1, -6.1), chest=(10, 0, 0), head=(-18, 0, 8))), (1.62, dict(move=(0, -1.4, -3.0), hips=(12, 0, -28), gp=(-2.0, -2.6, -9.0), gd=(.1, -.96, -.2), footL=(1.8, -5.4, G + .6), footR=(-2.0, 4.6, G), fpR=(6, -50))), (2.1, bt)]), marks=dict(hit=.97, up=.36, close=[.40, .86]))
    # ultimate: the spear planted, time stands still, the stars burst; then it goes back on her shoulder with a wink
    lift = dict(move=(0, .2, -.2), hips=(-4, 0, 0), spine=(-6, 0, 0), chest=(-8, 0, 0), neck=(4, 0, 0), head=(6, 0, 0), gw=0, gm=0, lw=1, tR=-1, tL=-1, gr=-5.0, gl=2.6, gp=(-3.3, -4.4, .4), gd=(0, .02, -1), gn=(0, -1, 0), elbR=(-1, 0, -.5), elbL=(1, 0, -.5), hdR=(.75, -.6, .1), hdL=(-.75, -.6, .1), shR=(16, 10), shL=(16, 10), footL=(1.8, -1.0, G), fpL=(0, 10), footR=(-1.9, 1.4, G), fpR=(0, -14), curlL=(64, 34, 0))
    knee = dict(lift, move=(0, .6, -8.2), hips=(5, 0, -8), spine=(8, 0, 2), chest=(8, 0, 4), neck=(5, 0, 2), head=(11, 0, 2), shR=(0, 12), shL=(0, 12), gp=(-.5, -8.0, -13.4), gr=3.0, gl=-2.6, gd=(0, .0, -1), elbR=(-1, .3, -.4), elbL=(1, .3, -.4), footL=(2.3, -5.6, G), fpL=(0, 8), knL=(.25, -1, 0), footR=(-2.0, 6.8, G + 1.3), fpR=(62, -6), knR=(-.15, -1, -.2))
    burst = dict(move=(0, 0, .1), hips=(-3, 0, 0), spine=(-4, 0, 0), chest=(-7, 0, 4), neck=(-2, 0, 0), head=(-3, 0, 2), gw=0, gm=0, tR=1, gp=(-4.6, -2.6, 5.0), gd=(-.30, -.12, .95), gn=(0, -1, 0), gr=1.5, elbR=(-1, .2, -.4), hdR=(.2, -.95, .1), shR=(24, 4), lw=0, armL=(8.4, -1.4, -2.0), elbL=(.4, .9, -.3), hdL=(.9, -.3, .4), hnL=(-.2, -.3, 1), curlL=(4, 2, 14), footL=(2.6, -1.4, G), fpL=(0, 16), footR=(-2.6, 1.6, G), fpR=(0, -22), knR=(-.3, -1, 0))
    wink = dict(rest, gw=1, gp=(-2.7, -2.9, -1.0), gd=(-.10, -.90, .36), gn=(-1, .1, .1), gr=3.6, tR=-1, lw=0, hdR=(.1, -.2, 1), elbR=(-.6, .3, -1), shR=(-4, 0), head=(4, 9, 6), neck=(2, 4, 2), armL=(6.3, -2.2, -2.3), elbL=(1, .5, -.6), hdL=(-.05, -.15, 1), hnL=(.35, .9, .2), curlL=(20, 10, 4))
    A.clip('Ult', 6.2, K([(0, bt), (.40, lift), (.60, dict(lift, move=(0, .1, .1), gp=(-3.2, -3.8, 3.0))), (.78, dict(lift, move=(0, .1, .1), gp=(-1.8, -4.8, 3.2))), (.94, knee), (1.10, dict(knee, move=(0, .6, -8.6))), (2.5, dict(knee, move=(0, .6, -8.4), head=(12, 0, 2))), (2.75, dict(knee, head=(-8, 0, 2), neck=(-2, 0, 2))), (3.05, dict(knee, head=(-10, 0, 2), neck=(-2, 0, 2), move=(0, .6, -7.8))),
        (3.34, dict(burst, move=(0, .3, -2.4), gp=(-4.6, -4.6, -3.0), gd=(-.30, -.75, .55), tR=-1)), (3.60, dict(burst, tR=-1, gd=(-.30, -.12, .95), hdR=(.3, -.2, .9))), (4.7, dict(burst, tR=-1, hdR=(.3, -.2, .9), move=(0, 0, .2), chest=(-13, 0, 4))), (5.15, wink), (5.8, dict(wink, head=(4, 11, 6))), (6.2, dict(rest, gw=1, gp=(-2.7, -2.9, -1.0), gd=(-.10, -.90, .36), gn=(-1, .1, .1), gr=3.6, tR=-1, lw=0))]), marks=dict(plant=.94, burst=3.55, wink=[5.1, 6.0]))
