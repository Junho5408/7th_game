"""Motions of the Namgung swordswoman: a heavy sword, held in both hands. At rest it hangs sheathed on her left hip; for a fight she draws it once and keeps it out.
A pose may hold, beside the words of motion.py:
  gp, dw     the right fist round the grip (rest coordinates of the chest) and where the point looks (world)
  sh = 1     the sword is in its sheath, `out` units drawn; on = 1: her right hand is on it, on = 0: that hand is free (armR, hdR, hnR)
  lh = 1     the left fist is round the grip too, below the right one;  ls = 1: it holds the sheath, lz units below its mouth;  0, 0: free (armL, hdL, hnL)
  gs         where along the grip the right fist sits (0 its middle, + towards the guard)
  tum, up, tc, go, fw   as in mender/combat.py: the whole figure turned round tc, carried off, how far she has come; footL/R stand in the world while fw = 1
The edge leads by itself: `clip` turns the grip in her fists so that the broad blade follows the way it travels."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]; sys.path.append(os.path.dirname(HERE) + '/mender')
from kit import *; from motion import Animator, euler, rot, quat, twobone
s_ = lambda x: math.sin(2 * math.pi * x); c_ = lambda x: math.cos(2 * math.pi * x); V4 = np.array([0, 0, 0, 1.]); SEP = 1.22
def frame3(d, f): d = nrm(d); f = nrm(f - d * (f @ d)); return np.stack([d, f, np.cross(d, f)], 1)
def unquat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
class Fencer(Animator):
    def __init__(s, C, base):
        super().__init__(C, base); h, t = s.R.head, s.R.tail; s.g = {}; O, B = C.extras['sword']; O, B = np.array(O), np.array(B).T; m = V(-1, 1, 1); s.B = B
        for S, g in (('R', -1), ('L', 1)):
            Hd = nrm(t['hand_' + S] - h['hand_' + S]); Ac = s.across * V(g, 1, 1); Ha = nrm(Ac - Hd * (Ac @ Hd)); Hn = np.cross(Hd, Ha); Hn *= np.sign(Hn[0]) * g; b = B if g < 0 else B * m[:, None]; s.g[S] = ((O if g < 0 else O * m) - h['hand_' + S], b, Hd, Hn)
        O, B = C.extras['scabbard']; s.SO, s.SB, s.OUT = np.array(O), np.array(B).T, float(C.extras['home']); s.LS = 16.3; s.tilt = np.eye(3)
    def trunk(s, p): h = s.R.head; H = euler(p['hips']); Sp = H @ euler(p['spine']); M = Sp @ euler(p['chest']); o = h['hips'] + p['move'] + H @ (h['spine'] - h['hips']); return M, o + Sp @ (h['chest'] - h['spine'])
    def sheath(s, p):
        """The mouth of the sheath and its axes, in the rest coordinates of the chest."""
        M, o = s.trunk(p); h = s.R.head; H = euler(p['hips']); m = h['hips'] + p['move'] + H @ (s.SO - h['hips']); R, c = euler(p['tum']), p['tc']; d = R @ H @ s.SB[:, 2]; z = (c + R @ (m - c) + p['up'])[2]; lo = max(min(.2, (-30.55 - z) / s.LS), float(np.atleast_1d(p['lv'])[0])); s.tilt = np.eye(3)
        lo = d[2] + .25 * math.log1p(math.exp(min(60, (lo - d[2]) / .25 * 4))) / 4 if lo - d[2] > -.4 else d[2]      # deep in a lunge the sheath swings up behind her, and its point stays off the ground
        if lo > d[2] + 1e-4: e = np.append(nrm(d[:2]) * math.sqrt(1 - min(.98, lo) ** 2), min(.98, lo)); a = np.cross(d, e); s.tilt = H.T @ R.T @ rot(nrm(a), math.degrees(math.atan2(np.linalg.norm(a), d @ e))) @ R @ H
        return h['chest'] + M.T @ (m - o), M.T @ H @ s.tilt @ s.SB
    def keys(s, K, loop=0.): return super().keys([(t, {k: np.atleast_1d(np.array(v, float)) for k, v in p.items()}) for t, p in K], loop)
    def grip(s, S, p, at, d, deep=0.):
        """The hand round a haft that runs along d through `at`: of all the ways to hold it, the one that bends the wrist least."""
        off, B, Hd0, Hn0 = s.g[S]; off = off - Hn0 * deep; SH, EL, WR = s.L[S][:3]; h = s.R.head; g = 1 if S == 'L' else -1; up, fw = p['sh' + S]; Cl = rot((0, 0, 1), -g * fw) @ rot((0, 1, 0), -g * up); sh = h['clavicle_' + S] + Cl @ (SH - h['clavicle_' + S]); w = at.copy(); A0 = frame3(B[:, 2], Hd0)
        for _ in range(4): _, _, f = twobone(sh, w, np.linalg.norm(EL - SH), np.linalg.norm(WR - EL), p['elb' + S]); q = f - d * (f @ d); G = frame3(d, q) @ A0.T; w = at - G @ off
        return w, G @ Hd0, G @ Hn0, math.degrees(math.acos(np.clip((G @ Hd0) @ f, -1, 1)))
    def lay(s, p, S, a, hd, hn, k): k = k * k * (3 - 2 * k); p['arm' + S] = p['arm' + S] * (1 - k) + a * k; p['hd' + S] = nrm(nrm(p['hd' + S]) * (1 - k) + hd * k); p['hn' + S] = nrm(nrm(p['hn' + S]) * (1 - k) + hn * k)
    def solve(s, p):
        p = {k: np.atleast_1d(np.asarray(v, float)) for k, v in {**s.base, **p}.items()}; one = lambda k: float(p[k][0]); R = euler(p['tum']); c = p['tc']; fw = one('fw'); go = V(0, one('go'), 0); h = s.R.head
        if fw > 0:
            inv = lambda x: c + R.T @ (x + go - p['up'] - c); y = float(p['tum'][2])
            for S in 'LR': p['foot' + S] = p['foot' + S] * (1 - fw) + inv(p['foot' + S]) * fw; p['fp' + S] = p['fp' + S] - np.array([0., y * fw]); p['kn' + S] = p['kn' + S] * (1 - fw) + rot((0, 0, 1), -y) @ p['kn' + S] * fw
        M, o0 = s.trunk(p); mo, Sb = s.sheath(p); on, sh, gs, ls, lh = one('on'), one('sh') > .5, one('gs'), one('ls'), one('lh'); dw = nrm(p['dw']); gp = p['gp']
        if not sh:      # the point stops at the ground, however hard the blow
            z = (c + R @ (o0 + M @ (gp - h['chest']) - c) + p['up'])[2]; lo = (-31.4 - z) / 14.5
            if dw[2] < lo: q = max(lo, -.98); dw = np.append(nrm(dw[:2]) * math.sqrt(1 - q * q), q)
        d = nrm(M.T @ R.T @ dw); bl = br = 0.
        if sh: d = Sb[:, 2]; hilt = mo - d * (s.OUT + one('out')); gp = hilt + d * gs
        if on > 0: a, hd, hn, br = s.grip('R', p, gp, d); s.lay(p, 'R', a, hd, hn, on)
        if ls > 0: a, hd, hn, bl = s.grip('L', p, mo + Sb[:, 2] * one('lz') - Sb[:, 0] * .10, -Sb[:, 2], .22); s.lay(p, 'L', a, hd, hn, ls)
        if lh > 0: a, hd, hn, bl = s.grip('L', p, gp - d * SEP, d); s.lay(p, 'L', a, hd, hn, lh)
        r, t = super().solve(p); s.sheath(p); r['scabbard'] = s.tilt
        def fist(S): Cl = r['clavicle_' + S]; SH, EL, WR = s.L[S][:3]; G1 = Cl @ r['upperarm_' + S]; G2 = G1 @ r['forearm_' + S]; return h['clavicle_' + S] + Cl @ (SH - h['clavicle_' + S]) + G1 @ (EL - SH) + G2 @ (WR - EL), G2 @ r['hand_' + S]
        wr, GR = fist('R'); wl, _ = fist('L'); off = s.g['R'][0]
        if sh: Sw, Ow = Sb, hilt
        else: Sw = GR @ s.B @ rot((0, 0, 1), one('roll')); Ow = wr + GR @ off - Sw[:, 2] * gs
        r['sword'] = GR.T @ Sw @ s.B.T; s.slip = GR.T @ (Ow - wr) - off; s.thin = float(sh)
        for S in 'LR': q_ = np.array(quat(r['upperarm_' + S]), float); q_ = q_ * (1 if q_[3] >= 0 else -1) + V4 * (1 - .62 * sm(.15, .85, (r['clavicle_' + S] @ r['upperarm_' + S] @ nrm(s.L[S][1] - s.L[S][0]))[2])); r['cap_' + S] = unquat(q_ / np.linalg.norm(q_))
        s.last = (np.linalg.norm(wr - p['armR']) * min(1, on), np.linalg.norm(wl - p['armL']) * max(lh, ls), br * on, bl); M2, o2 = s.trunk(p); wo = lambda x: c + R @ (o2 + M2 @ (x - h['chest']) - c) + p['up'] - go; s.edge = (R @ M2 @ Sw, wo(Ow + Sw[:, 2] * 9.), fw)
        H0 = h['hips']; at = c + R @ (H0 + t - c) + p['up']; r['hips'] = R @ r['hips']; return r, at - H0
    def clip(s, name, dur, fn, cyclic=False, roll=True, **k):
        N = max(2, round(dur * s.fps) + 1); P = [dict(fn(dur * i / (N - 1))) for i in range(N)]; s.asked = {'L': [], 'R': []}; E = []; X = []; sv = s.solve; T = []
        for p in P: p['roll'] = 0.; sv(p); E.append(s.edge); T.append(s.thin)
        s.asked = None
        if roll:      # which way the edge should look: along the way of the blade, the more the faster it goes
            Q = np.array([e[1] for e in E]); v = np.gradient(np.concatenate([Q[-4:-1], Q, Q[1:4]]) if cyclic else np.pad(Q, ((3, 3), (0, 0)), 'edge'), axis=0)[3:-3] * s.fps; z = []
            for (B, _, _), u, th in zip(E, v, T): a, b = u @ B[:, 0], u @ B[:, 1]; w = np.hypot(a, b); z.append(0 if th else (complex(a, b) / max(w, 1e-6)) ** 2 * (w / 90) ** 2)
            z = np.array(z); n = max(2, round(.045 * s.fps)); g = np.exp(-.5 * (np.arange(-3 * n, 3 * n + 1) / n) ** 2); g /= g.sum(); z = np.convolve(np.concatenate([z[-3 * n - 1:-1], z, z[1:3 * n + 1]]) if cyclic else np.pad(z, 3 * n), g, 'valid') + .25; a = np.unwrap(np.angle(z)) / 2; a = np.degrees(a)
            for p, r in zip(P, a): p['roll'] = 0. if float(np.atleast_1d(p.get('sh', s.base['sh']))[0]) > .5 else r
        L = []
        def rec(p): o = sv(p); X.append(s.slip); L.append(s.last); return o
        s.solve = rec; super().clip(name, dur, lambda t: P[int(round(t / dur * (N - 1)))], cyclic, **k); del s.solve; X, L = np.array(X[N:]), np.array(L[N:]); w = s.B[:, 0] * .165; T = np.array(T)[:, None]; s.C.anims[name]['x'] = dict(sword=X, edgeP=-w * T, edgeM=w * T)
        i = L.argmax(0); print(f'{name:10s}', '  '.join(f'{n} {L[:, j].max():.1f} at {i[j] / s.fps:.2f}' for j, n in enumerate(('right off', 'left off', 'right wrist', 'left wrist'))))
def mixp(a, b, w):
    """Between two poses."""
    if w <= 0: return a
    if w >= 1: return b
    o = {}
    for k in {*a, *b}: x, y = np.atleast_1d(np.asarray(a.get(k, BASE[k]), float)), np.atleast_1d(np.asarray(b.get(k, BASE[k]), float)); o[k] = nrm(nrm(x) * (1 - w) + nrm(y) * w) if k == 'dw' else x * (1 - w) + y * w
    o['sh'] = np.atleast_1d(np.asarray((a if w < .5 else b).get('sh', BASE['sh']), float)); return o
mixf = lambda a, b, k: a * (1 - k) + b * k
def make(C):
    global BASE
    G = float(C.rig.head['foot_L'][2]); Fencer.twist = dict(L=-60., R=60.)
    B = dict(move=(0, 0, 0), hips=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), shL=(-3, 0), shR=(-3, 0), armL=(4.8, .3, -12.4), elbL=(.8, .9, 0), hdL=(.15, -.10, -1), hnL=(1, -.1, .1), armR=(-4.9, .1, -12.5), elbR=(-.8, .8, 0), hdR=(-.10, -.18, -1), hnR=(-1, -.1, .1), curlL=(18, 10, 3), curlR=(18, 10, 3),
             footL=(1.0, .45, G), footR=(-1.0, .45, G), fpL=(0, 8), fpR=(0, -8), knL=(.08, -1, 0), knR=(-.08, -1, 0), gp=(-1.2, -6, -8), dw=(0, -1, .1), gs=.5, sh=1, on=0, out=0, lh=0, ls=0, lz=2.9, roll=0, tum=(0, 0, 0), up=(0, 0, 0), tc=(0, 0, -9.8), go=0, fw=0, lv=-1)
    A = Fencer(C, B); A.base = {k: np.atleast_1d(v) for k, v in A.base.items()}; BASE = A.base; K = A.keys
    hold = dict(ls=1, curlL=(58, 40, 0), elbL=(1, .55, -.1), shL=(-1, 0)); fist = dict(curlR=(76, 50, 0), curlL=(76, 50, 0))
    # at rest: upright as a pillar, the left hand on the sheath, the right behind her back now and then
    rest = dict(hold, move=(.25, .1, -.10), hips=(-1, -2, -8), spine=(-1, 1.5, 3), chest=(-3, 1, 4), neck=(1, 0, 2), head=(3, 0, 2), footL=(1.25, -.1, G), fpL=(0, 14), footR=(-1.05, .75, G), fpR=(0, -16), armR=(-4.8, .1, -12.3))
    back = dict(rest, armR=(-1.4, 3.6, -9.6), elbR=(-1, .5, -.1), hdR=(.9, .05, .15), hnR=(-.1, 1, .1), shR=(-1, -10), chest=(-6, 0, 5), head=(1, 0, -6), neck=(0, 0, -4))
    A.clip('Idle', 9., K([(0, rest), (1.6, dict(rest, move=(.3, .1, -.20), chest=(-5, 1, 4), shL=(1, 0), shR=(-1, 0))), (3.2, rest), (4.1, dict(rest, armR=(-5.6, 2.4, -10.8), hdR=(-.1, .5, -.8))), (4.9, back), (6.6, dict(back, chest=(-7.5, 0, 5), head=(0, 0, 8), neck=(0, 0, 5))), (7.4, dict(rest, armR=(-5.5, 2.6, -10.6), hdR=(-.1, .4, -.9))), (8.3, rest)], loop=9.), True)
    # on guard: both fists before the belt, the point at the foe's eyes, sunk into the hips
    bt = dict(fist, move=(0, .55, -2.0), hips=(5, 0, -30), spine=(2, 0, 6), chest=(2, 0, 10), neck=(-1, 0, 6), head=(-3, 0, 8), footL=(1.7, -2.6, G), fpL=(0, 6), knL=(.12, -1, 0), footR=(-1.6, 3.2, G), fpR=(8, -44), knR=(-.55, -1, 0), sh=0, on=1, lh=1, gp=(-1.0, -5.6, -8.6), dw=(.10, -.80, .60), elbR=(-.9, .3, -.6), elbL=(.9, .3, -.6), shL=(-2, 6), shR=(-2, 8))
    A.clip('BattleIdle', 2.8, K([(0, bt), (1.35, dict(bt, move=(0, .6, -2.3), chest=(3.5, 0, 10), gp=(-1.0, -5.5, -8.9), dw=(.13, -.82, .55), head=(-4, 0, 8)))], loop=2.8), True)
    drag = dict(fist, sh=0, on=1, gs=.35, elbR=(-.8, .7, 0), curlL=(26, 14, 4))      # the sword carried low behind her
    SR, EA, WA = A.L['R'][:3]; AL = np.linalg.norm(EA - SR) + np.linalg.norm(WA - EA)
    def carry(o, d, dw):
        """The sword arm on the way: a heavy blade is borne, not swung. The fist keeps its place beside and behind the shoulder (d in arm lengths, upright axes) whatever the chest does, and the blade goes on from it, clear of the skirt."""
        M = euler(o['hips']) @ euler(o['spine']) @ euler(o['chest']); o['gp'] = SR + M.T @ (d * AL); o['dw'] = dw
    def walk(ph, w):
        # the hips lead, the spine, the chest, the arm and the hand each come a little later; the weight sinks onto each foot and the breast bone gives with it
        c, a, h = c_(2 * ph), c_(ph - .115), c_(ph - .20); g = c_(2 * ph - .20); y = lambda k: s_(ph + .05 - k); o = dict(hold, move=V(.42 * y(0), .10 * g, -.58 - .24 * c), hips=V(2.0 + .9 * g, -4.6 * y(0), -8.5 * c_(ph)), spine=V(1.5 + 1.0 * g, 3.6 * y(.03), 4.5 * c_(ph - .03)), chest=V(-4.5 + 1.8 * c_(2 * ph - .32), 3.4 * y(.06), 15.5 * c_(ph - .05)), neck=V(1.5 - 1.6 * c_(2 * ph - .32), -1.6 * y(.06), -7.0 * c_(ph - .05)), head=V(1.2 - 1.6 * c_(2 * ph - .42), -.6 * y(.10), -3.6 * c_(ph - .07)), shL=V(-3 - 1.6 * g, 3.0 * a), shR=V(-3 - 1.6 * g, 3.0 * a), curlR=V(34, 20, 5), armR=V(-4.8 - .15 * a, .2 - 4.6 * a, -12.2 + .5 * abs(a) + .7 * max(0, a)), elbR=V(-.45, 1, 0), hdR=V(-.08, -.04 - .18 * h, -1), toeout=5)
        if w: o.update(drag, ls=0, chest=o['chest'] * V(1, 1, .80) + V(0, 0, -7), neck=o['neck'] + V(0, 0, 3), head=o['head'] + V(0, 0, 4), curlL=V(38, 24, 6), armL=V(4.9 - .35 * a, .1 + 4.9 * a, -12.0 + .5 * abs(a) + 1.0 * max(0, -a)), elbL=V(.45, 1, 0), hdL=V(.08, -.02 + .22 * h, -1), elbR=V(-.6, .8, 0), shR=V(-1.8 * g, -4 - 3 * a)); carry(o, V(-.40, .19 - .12 * a, -.84), V(-.42, .58 - .07 * h, -.70 + .02 * g))
        return o
    free = [(.34, 11.0, 5.0, 72), (.42, 11.2, 7.8, 92), (.50, 9.8, 9.3, 100), (.58, 7.0, 9.6, 96), (.66, 3.2, 8.9, 84), (.72, .2, 7.4, 66), (.78, -2.6, 5.8, 48), (.85, -5.8, 4.0, 26), (.92, -8.4, 2.0, 4)]; dash = [(.40, 13.0, 3.4, 62), (.48, 13.8, 5.6, 84), (.56, 11.9, 7.0, 97), (.64, 8.2, 7.0, 92), (.71, 3.2, 6.1, 76), (.77, -1.6, 5.0, 56), (.84, -6.0, 3.6, 30), (.92, -10.0, 1.8, 4)]
    def run(ph, q, w):
        k = c_(ph + .055) - .10 * c_(2 * ph + .11); r = c_(ph + .09) - .14 * c_(2 * ph + .18); o = dict(hold, move=V(.14 * s_(ph), 0, -1.2 + .60 * c_(2 * ph + .22)), hips=V(17, -3 * s_(ph), -11 * k), spine=V(8, 2 * s_(ph), 6.5 * k), chest=V(5, 1.5 * s_(ph), 9 * k), neck=V(-11, 0, -2 * k), head=V(-17, 2.0 * c_(ph + .12), -2 * k), shR=V(0, 5 * k), armR=V(-5.2 + .8 * k, -1.6 - 4.4 * r, -8.6 + 3.4 * r + .6 * r * r), elbR=V(-.16, .95, -.3 - .35 * k), hdR=V(-.05, -.6 - .4 * k, -.35 + .5 * k), hnR=V(-1, 0, .3), curlR=V(56, 32, 2), toeout=3)
        if q: o.update(hips=V(24, -3 * s_(ph), -10 * k), spine=V(13, 2 * s_(ph), 5.5 * k), chest=V(10, 1.5 * s_(ph), 8 * k), neck=V(-14, 0, -2 * k), head=V(-21, 2 * c_(ph + .2), -2 * k), move=V(.12 * s_(ph), 0, -3.6 + .65 * c_(2 * ph + .2)))
        if w: h = c_(2 * ph + .30); o.update(drag, ls=0, spine=o['spine'] + V(0, 0, -5), chest=o['chest'] * V(1, 1, .7) + V(0, 0, -14), neck=o['neck'] + V(0, 0, 8), head=o['head'] + V(0, 0, 11), armL=V(5.0 + .9 * k, -2.0 + 5.0 * r, -8.6 - 2.8 * r + .8 * r * r), elbL=V(.2, .95, -.3 + .35 * k), hdL=V(.05, -.6 + .4 * k, -.35 - .5 * k), hnL=V(1, 0, .3), curlL=V(56, 32, 2), elbR=V(-.8, .5, .35), shR=V(2 + 1.5 * h, -9 + 2 * k)); carry(o, V(-.64, .40 - .06 * r, -.52 + .035 * h) if not q else V(-.60, .56 - .06 * r, -.42 + .035 * h), V(-.52, .74, -.42 - .04 * h) if not q else V(-.44, .84, -.32 - .04 * h))
        return o
    air = dict(hold, hips=(6, 0, -10), spine=(-2, 0, 2), chest=(-4, 0, 5), neck=(2, 0, 2), head=(6, 0, 3), footL=(1.0, 3.2, G + 1.0), fpL=(48, 4), footR=(-1.0, -1.8, G + 5.4), fpR=(34, -4), armR=(-7.4, 1.0, -6.0), hdR=(-.8, .3, .2), hnR=(-.3, .2, 1), elbR=(-.4, .8, -.6), curlR=(14, 8, 6)); HALT = 9.; gone = lambda t: HALT * math.exp(-t * 108 / HALT)
    for w, x in ((0, ''), (1, 'B')):      # all of it twice: with the sword at home, and with the sword in her hand
        A.clip('Walk' + x, 1.16, A.gait(1.16, 16.8, .60, 1.2, .55, lambda ph: walk(ph, w), heel=2.2, late=1.9, roll=1.5), True, props=dict(speed=16.8)); A.clip('Run' + x, .68, A.gait(.68, 86, .28, 0, .42, lambda ph: run(ph, 0, w), heel=2.4, roll=1.5, way=free), True, props=dict(speed=86)); A.clip('Sprint' + x, .52, A.gait(.52, 108, .35, 0, .42, lambda ph: run(ph, 1, w), heel=2.4, roll=1.5, way=dash), True, props=dict(speed=108))
        e = (lambda p, **k: {**p, **drag, 'ls': 0, 'armL': (7.2, .8, -6.4), 'hdL': (.8, .3, .1), 'hnL': (.3, .2, 1), 'elbL': (.4, .8, -.6), 'gp': (-6.4, 1.6, -8.4), 'dw': (-.45, .85, -.05), **k}) if w else (lambda p, **k: p); a_ = e(air); end = bt if w else rest
        A.clip('Jump' + x, .5, K([(0, e(dict(hold, move=(0, .3, -2.8), hips=(17, 0, 0), chest=(7, 0, 0), armR=(-4.8, 2.6, -11.2), head=(-10, 0, 0)))), (.13, e(dict(hold, move=(0, 0, .2), hips=(2, 0, -4), fpL=(40, 4), fpR=(40, -4), footL=(1.0, .3, G + 1.6), footR=(-1.0, .3, G + 1.6)))), (.36, a_), (.5, a_)]))
        A.clip('Fall' + x, 1.2, K([(0, a_), (.6, e(dict(air, footL=(1.0, 2.4, G + 2.0), footR=(-1.0, -1.2, G + 4.2), armR=(-7.3, 1.0, -4.8), chest=(-2, 0, 5)), gp=(-6.6, 1.2, -7.6)))], loop=1.2), True)
        land = K([(0, e(dict(hold, move=(0, .2, -.9), footL=(1.2, 1.4, G), footR=(-1.2, -1.0, G), hips=(8, 0, -6), armR=(-6.9, .6, -7.6), hdR=(-.7, 0, -.7)))), (.12, e(dict(hold, move=(0, .4, -4.0), hips=(22, 0, -8), spine=(6, 0, 0), head=(-12, 0, 4), armR=(-6.2, 2.0, -9.8), footL=(1.4, 1.6, G), footR=(-1.3, -1.3, G)))), (.66, end)])
        def settle(t):      # both feet are lifted into the stance
            o = land(t)
            for S, a, b in (('L', .16, .38), ('R', .32, .60)): u = float(np.clip((t - a) / (b - a), 0, 1)); o['foot' + S] = (o['foot' + S] if w == 0 else mixf(land(.12)['foot' + S], land(.66)['foot' + S], float(sm(0, 1, u)))) + V(0, 0, .9 * math.sin(math.pi * u) * (t > .12))
            return o
        A.clip('Land' + x, .66, settle if w else land)
        low = dict(gp=(-6.3, 1.8, -10.7), dw=(-.44, .80, -.34)) if w else {}
        h1 = e(dict(hold, move=(.2, 2.6, -5.0), hips=(17, 0, -26), spine=(6, 0, 4), chest=(5, 0, 6), neck=(-4, 0, 8), head=(-9, 0, 10), armR=(-7.6, 1.2, -9.8), hdR=(-.7, .1, -.6)), **low); halt = K([(0, e(dict(hold, move=(0, .6, -2.6), hips=(14, 0, -10), spine=(5, 0, 3), chest=(3, 0, 6), head=(-6, 0, 0), armR=(-6.6, 2.4, -8.8), hdR=(-.5, .3, -.6)), **low)), (.14, h1), (.42, {**h1, 'move': (.2, 2.9, -5.4), 'hips': (18, 0, -28), 'head': (-9, 0, 12)}), (1.0, end)])
        ef = [np.atleast_1d(np.array(end[k], float)) for k in ('footL', 'footR', 'fpL', 'fpR')]
        def stop(t): o = halt(t); a = gone(t); u = sm(.54, .92, t); o['footR'] = V(-1.6, -2.2, G) * (1 - u) + ef[1] * u + V(0, -a, .8 * math.sin(math.pi * u)); u = sm(.46, .86, t); b = 5.8 - a * sm(0, .1, t); o['footL'] = V(2.2, b, G + .9 * sm(0, .1, t)) * (1 - u) + ef[0] * u + V(0, 0, .9 * math.sin(math.pi * u)); o['fpL'] = np.array([28., 30.]) * (1 - u) + ef[2] * u; o['fpR'] = np.array([-14. * sm(.12, 0, t), -8.]) * (1 - u) + ef[3] * u; return o
        A.clip('Stop' + x, 1.0, stop)
    import blows; blows.make(A, C, G, bt, rest)
