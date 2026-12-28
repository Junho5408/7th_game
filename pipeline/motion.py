"""Keyframed body motion by hand and foot targets. Every bone of the kit rests unrotated, so all rotations are about the model axes
(x her left, y back, z up): +x bends forwards for the trunk, -x swings a limb forwards.
A pose is a dict; anything left out is taken from the key before it (or from the base pose):
  move=(x,y,z) hips offset   hips/spine/chest/neck/head=(pitch, roll, yaw) degrees, pitch + = bow, roll + = lean to her left, yaw + = turn to her left
  armL/armR=(x,y,z) wrist in rest coordinates of the chest   elbL/elbR = direction the elbow points   hdL/hdR = where the fingers point   hnL/hnR = where the back of the hand looks   shL/shR=(up, forward) shoulder degrees
  curlL/curlR=(finger, thumb, spread) degrees   footL/footR=(x,y,z) ankle in the world   fpL/fpR=(pitch, yaw) of the foot, pitch + = heel up   knL/knR = direction the knee points
Write left and right as seen by her. `mirror(pose)` swaps sides."""
import math, numpy as np
from kit import V, nrm, sm
def rot(ax, d):
    a = math.radians(d); c, s = math.cos(a), math.sin(a); x, y, z = ax; return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s], [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])
def euler(e): return rot((0, 0, 1), e[2]) @ rot((0, 1, 0), e[1]) @ rot((1, 0, 0), e[0])
def quat(M):
    m = M; t = np.trace(m)
    if t > 0: s = math.sqrt(t + 1) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-9, m[i, i] - m[j, j] - m[k, k] + 1)) * 2; q = [0] * 4; q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s; q[3] = (m[k, j] - m[j, k]) / s
    return np.array(q)
def frame(d, f): d = nrm(d); f = f - d * (f @ d); f = nrm(f); return np.stack([d, f, np.cross(d, f)], 1)
def twobone(h, t, l1, l2, pole):
    """Joint position and the two directions of a limb from h to t whose middle joint leans towards pole."""
    v = t - h; D = np.clip(np.linalg.norm(v), abs(l1 - l2) + .05, (l1 + l2) * .9985); d = nrm(v); a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); p = pole - d * (pole @ d); p = nrm(p); k = h + d * a + p * math.sqrt(max(0, l1 * l1 - a * a)); return k, nrm(k - h), nrm(h + d * D - k)
def folds(h, t, d1, pole):
    """The side to which the lower part of a limb folds, square to its upper part. Read in the plane of the limb, so that it holds when the upper part points straight along the pole."""
    d = nrm(t - h); p = nrm(pole - d * (pole @ d)); return nrm(d * (d1 @ p) - p * (d1 @ d))
def mirror(p):
    o = {}
    for k, v in p.items():
        v = np.array(v, float); n = k[:-1] + {'L': 'R', 'R': 'L'}[k[-1]] if k[-1] in 'LR' else k
        if k in ('move',) or k[:3] in ('arm', 'elb') or k[:2] in ('hd', 'hn', 'kn') or k[:4] == 'foot': v[0] = -v[0]
        elif k in ('hips', 'spine', 'chest', 'neck', 'head'): v[1:] = -v[1:]
        elif k[:2] == 'fp': v[1] = -v[1]
        o[n] = v
    return o
class Animator:
    def __init__(s, C, base, across=(0, -1, 0)):   # across: from the little finger towards the thumb, left hand at rest
        s.across = V(*across); s.C = C; s.R = C.rig; s.base = {k: np.array(v, float) for k, v in base.items()}; H, T = s.R.head, s.R.tail; s.L = {S: [H[f'{a}_{S}'] for a in ('upperarm', 'forearm', 'hand', 'thigh', 'shin', 'foot')] for S in 'LR'}
    fps = 30; twist = {}; asked = plan = None      # twist: the middle of the range in which each wrist may turn (degrees)
    def near(s, S, a):
        """How far the forearm goes along with the hand. The hand itself does not depend on it, so where the angle wraps round, `clip` spreads the turn over a few pictures."""
        c = s.twist.get(S, 0.); a = (a - c + 180) % 360 - 180 + c
        if s.asked is not None: s.asked[S].append(a)
        return a if s.plan is None else s.plan[S][s.at]
    def calmed(s, a, cyclic):
        a = np.array(a); n = 5; k = np.exp(-.5 * (np.arange(-n, n + 1) / 2.4) ** 2); k /= k.sum()
        if np.abs(np.diff(a)).max() < 60: return a
        return np.convolve(np.concatenate([a[-n - 1:-1], a, a[1:n + 1]]) if cyclic else np.pad(a, n, 'edge'), k, 'valid')
    def solve(s, p):
        """Pose -> local rotation matrices, hips offset."""
        o = {}; p = {**s.base, **p}; H = euler(p['hips']); o['hips'] = H; o['spine'] = euler(p['spine']); o['chest'] = euler(p['chest']); o['neck'] = euler(p['neck']); o['head'] = euler(p['head']); hd = s.R.head
        for S, g in (('L', 1), ('R', -1)):
            up, fw = p['sh' + S]; Cl = rot((0, 0, 1), -g * fw) @ rot((0, 1, 0), -g * up); o['clavicle_' + S] = Cl; SH, EL, WR, HJ, KN, AN = s.L[S]; h = hd['clavicle_' + S] + Cl @ (SH - hd['clavicle_' + S])
            l1, l2 = np.linalg.norm(EL - SH), np.linalg.norm(WR - EL); k, d1, d2 = twobone(h, p['arm' + S], l1, l2, p['elb' + S]); f0 = V(0, -1, 0); r1, r2 = nrm(EL - SH), nrm(WR - EL); f = folds(h, p['arm' + S], d1, p['elb' + S]); ax = np.cross(d1, f)     # the arm folds away from the elbow
            G1 = frame(d1, f) @ frame(r1, f0).T; G2 = frame(d2, np.cross(ax, d2)) @ frame(r2, f0).T; o['upperarm_' + S] = Cl.T @ G1; Hd = nrm(s.R.tail['hand_' + S] - WR); Ac = s.across * V(g, 1, 1); Ha = nrm(Ac - Hd * (Ac @ Hd)); Hn = np.cross(Hd, Ha); Hn *= np.sign(Hn[0]) * g; G3 = frame(p['hd' + S], p['hn' + S]) @ frame(Hd, Hn).T
            tw = G2.T @ G3; w = tw @ r2; a = nrm(np.cross(r2, w)) if np.linalg.norm(np.cross(r2, w)) > 1e-4 else V(1, 0, 0); B = rot(a, math.degrees(math.acos(np.clip(r2 @ w, -1, 1)))); T = B.T @ tw; ang = math.degrees(math.atan2(T[:, :] @ nrm(np.cross(r2, V(0, 0, 1))) @ np.cross(r2, nrm(np.cross(r2, V(0, 0, 1)))), T @ nrm(np.cross(r2, V(0, 0, 1))) @ nrm(np.cross(r2, V(0, 0, 1)))))
            ang = s.near(S, ang); G2 = G2 @ rot(r2, ang * .55); o['forearm_' + S] = G1.T @ G2; o['hand_' + S] = G2.T @ G3                    # half of the wrist's twist is taken by the forearm
            c, th, sp = p['curl' + S]; Hn = getattr(s, 'row', {}).get(S, Hn); ax = np.cross(Hd, -Hn); ax = nrm(ax)
            for i, n in enumerate(('finger1', 'finger2', 'finger3', 'finger4')):
                q = c * (1 + .10 * i); o[f'{n}a_{S}'] = rot(Hn, g * sp * (1.5 - i) * -1) @ rot(ax, q * .8); o[f'{n}b_{S}'] = rot(ax, q * p.get('mid' + S, 1.)); o[f'{n}c_{S}'] = rot(ax, q * .7)
            o['thumba_' + S] = rot(nrm(np.cross(nrm(s.R.tail['thumba_' + S] - hd['thumba_' + S]), Hd)), th); o['thumbb_' + S] = rot(ax, th * .8)
            h = H @ (HJ - hd['hips']) + hd['hips'] + p['move']; l1, l2 = np.linalg.norm(KN - HJ), np.linalg.norm(AN - KN); k, d1, d2 = twobone(h, p['foot' + S], l1, l2, p['kn' + S]); r1, r2 = nrm(KN - HJ), nrm(AN - KN); f = -folds(h, p['foot' + S], d1, p['kn' + S]); ax = np.cross(d1, f)
            G1 = frame(d1, f) @ frame(r1, f0).T; G2 = frame(d2, np.cross(ax, d2)) @ frame(r2, f0).T; o['thigh_' + S] = H.T @ G1; o['shin_' + S] = G1.T @ G2; pi, yw = p['fp' + S]; G3 = rot((0, 0, 1), yw) @ rot((1, 0, 0), pi); o['foot_' + S] = G2.T @ G3; o['toe_' + S] = rot((1, 0, 0), -max(0, pi) * .8)
        return o, p['move']
    def clip(s, name, dur, fn, cyclic=False, props=None, marks=None):
        """fn(t) -> pose, sampled at `fps` frames a second."""
        F = max(2, round(dur * s.fps) + 1); Q = {}; T = []; P = [fn(dur * i / (F - 1)) for i in range(F)]; s.asked = {'L': [], 'R': []}
        for p in P: s.solve(p)
        s.plan = {S: s.calmed(a, cyclic) for S, a in s.asked.items()}; s.asked = None
        for i in range(F):
            s.at = i
            o, t = s.solve(P[i]); T.append(t)
            for n, M in o.items(): Q.setdefault(n, []).append(quat(M))
        s.plan = None
        for n, q in Q.items():
            q = np.array(q)
            for i in range(1, F):
                if q[i] @ q[i - 1] < 0: q[i] = -q[i]
            Q[n] = q
        s.C.anims[name] = dict(fps=s.fps, q=Q, t=np.array(T), cyclic=cyclic, props=props or {}, marks=marks or {})
    def keys(s, K, loop=0.):
        """[(time, pose), ...] -> fn(t). Smooth through the keys, no overshoot. loop = length of a cycle."""
        full = []; cur = dict(s.base)
        for t, p in K: cur = {**cur, **{k: np.array(v, float) for k, v in p.items()}}; full.append((t, cur))
        ts = np.array([t for t, _ in full]); names = list(cur)
        if loop: full = [(t - loop, p) for t, p in full] + full + [(t + loop, p) for t, p in full]; ts = np.array([t for t, _ in full])
        Y = {k: np.array([p[k] for _, p in full]) for k in names}; D = {}
        for k, y in Y.items():
            h = np.diff(ts)[:, None]; d = np.diff(y, axis=0) / h; m = np.zeros_like(y); a, b = d[:-1], d[1:]; m[1:-1] = np.where(a * b > 0, 2 * a * b / np.where(np.abs(a + b) < 1e-9, 1, a + b), 0); D[k] = m
        def f(t):
            i = int(np.clip(np.searchsorted(ts, t) - 1, 0, len(ts) - 2)); h = ts[i + 1] - ts[i]; u = min(1, max(0, (t - ts[i]) / h)); a, b, c, d = 2 * u ** 3 - 3 * u * u + 1, u ** 3 - 2 * u * u + u, -2 * u ** 3 + 3 * u * u, u ** 3 - u * u; return {k: a * Y[k][i] + b * h * D[k][i] + c * Y[k][i + 1] + d * h * D[k][i + 1] for k in names}
        return f
    def gait(s, dur, speed, stance, lift, width, pose, bob=0., heel=0., kick=0., reach=0., late=1., roll=.5, way=None):
        """A walk or run on the spot at `speed`: pose(phase, foot swing) adds the upper body. The planted foot moves back exactly as fast as the ground. late > 1: the free leg lingers behind and swings through late. roll: how far the ankle travels forward over the toes as the heel lifts. way: the free leg read from pictures, (phase, back, up, toe-down) at each."""
        if way:
            W = np.array([(stance, speed * dur * stance / 2 - roll, heel, 42)] + list(way) + [(1., -speed * dur * stance / 2, 0, -14)], float); wt, W = W[:, 0], W[:, 1:]; M = np.gradient(W, wt, axis=0); M[0, 0] = M[-1, 0] = speed * dur; M[-1, 1:] = 0
        A = s.L['L'][5]; half = speed * dur * stance / 2
        def leg(ph):
            ph %= 1.
            if ph < stance: u = ph / stance; y = -half + 2 * half * u; z = 0; p = (-14 if way else -22) * (1 - sm(0, .22, u)) + 42 * sm(.55, 1, u); z = 2.0 * sm(.6, 1, u) if heel == 0 else heel * sm(.6, 1, u); y -= roll * sm(.6, 1, u)
            elif way: i = int(np.clip(np.searchsorted(wt, ph) - 1, 0, len(wt) - 2)); h = wt[i + 1] - wt[i]; u = (ph - wt[i]) / h; y, z, p = (2 * u ** 3 - 3 * u * u + 1) * W[i] + (u ** 3 - 2 * u * u + u) * h * M[i] + (3 * u * u - 2 * u ** 3) * W[i + 1] + (u ** 3 - u * u) * h * M[i + 1]
            else: u = ((ph - stance) / (1 - stance)) ** late; e = u * u * (3 - 2 * u); y = half - 2 * half * e - roll * (1 - e) - reach * math.sin(math.pi * sm(.42, 1, u)) + reach * .5 * math.sin(math.pi * min(1, u * 2.4)); z = 2.0 * (1 - u) ** 2 + lift * math.sin(math.pi * min(1, u * 1.02)) ** 1.2 * (1 - .35 * u); p = 42 + kick * math.sin(math.pi * min(1, u * 1.5)) - (64 + 0) * sm(.2 if late == 1 else .45, .95 if late == 1 else 1, u)
            return y, max(0, z), p
        def f(t):
            ph = t / dur; o = pose(ph)
            for S, g, q in (('L', 1, 0.), ('R', -1, .5)): y, z, p = leg(ph + q); o['foot' + S] = V(g * width, A[1] + y, A[2] + z); o['fp' + S] = V(p, o.get('toeout', 0) * g); o.setdefault('kn' + S, V(g * .08, -1, 0))
            o.pop('toeout', 0); return o
        return f
