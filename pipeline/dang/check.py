"""Reads the finished motions back through the skeleton and looks for faults: python check.py
pop: a bone that turns too far between two pictures (struck poses are meant to: only the quiet clips and the quiet part of a blow are looked at); slide: a foot on the floor that moves; under: below the ground; body: an arm, a hand or a knife inside her."""
from kit import *
from moves import unquat
def report(C, names=None):
    R = C.rig; H = R.head; T = np.array(C.extras['torso']); G0 = float(H['foot_L'][2]); bad = 0; HT = R.tail
    for n, A in C.anims.items():
        if names and n not in names: continue
        N = len(A['t']); fps = A.get('fps', 30); W, P = {}, {}; go = np.zeros(N); out = []; hits = A['marks'].get('hits') or []; quiet = max([*hits, *[A['marks'][k] for k in ('click', 'pour', 'land') if k in A['marks']], *([.46] if n == 'Net' else [])], default=-1)
        if A['marks'].get('go'): g = np.array(A['marks']['go']); go = np.interp(np.arange(N) / fps, g[:, 0], g[:, 1])
        for b in R.names:
            p = R.par[b]; q = A['q'].get(b); L = np.array([unquat(x / np.linalg.norm(x)) for x in q]) if q is not None else np.repeat(np.eye(3)[None], N, 0); x = A.get('x', {}).get(b); t = (H[b] - (H[p] if p else 0)) + (x if x is not None else 0) + (A['t'] if b == 'hips' else 0); t = np.broadcast_to(t, (N, 3))
            if p: W[b] = W[p] @ L; P[b] = P[p] + np.einsum('nij,nj->ni', W[p], t)
            else: W[b] = L; P[b] = np.array(t)
        at = np.arange(1, N) / fps
        for b, q in A['q'].items():
            if b[:6] in ('finger', 'thumba', 'thumbb') or b[:3] == 'fan': continue
            d = np.degrees(2 * np.arccos(np.clip(np.abs(np.sum(q[1:] * q[:-1], 1)), 0, 1))) * fps / 60 * (at > quiet + .06); i = d.argmax()
            if d[i] > (44 if b[:4] in ('hand', 'fore', 'uppe', 'cap_', 'clav') else 28): out.append(f'pop {b} {d[i]:.0f} at {at[i]:.2f}')
        for S in 'LR':
            a = P['foot_' + S] - np.c_[go * 0, go, go * 0]; low = a[:, 2] < G0 + .12; m = low[1:] & low[:-1]; v = np.linalg.norm(np.diff(a[:, :2], axis=0), axis=1) * m * (at > quiet + .06)
            if not A['cyclic'] and v.max() > .22: out.append(f'slide {S} {v.sum():.1f} most {v.max():.2f} at {at[v.argmax()]:.2f}')
            if a[:, 2].min() < G0 - .5: out.append(f'under {S} {a[:, 2].min() - G0:.1f} at {a[:, 2].argmin() / fps:.2f}')
        hc = P['head'] + np.einsum('nij,j->ni', W['head'], V(0, -.1, 1.9))      # the ball of the head
        for S in 'LR':
            end = lambda b, z: P[b] + np.einsum('nij,j->ni', W[b], (HT[b] - H[b]) * z); seen = np.zeros(N, bool) if not A.get('x') else np.linalg.norm(A['x']['fan_' + S], axis=1) < .1
            for nm, a, b, r, on in ((f'forearm {S}', end('forearm_' + S, .35), end('forearm_' + S, 1.), .55, 1), (f'hand {S}', P['hand_' + S], end('hand_' + S, 1.2), .30, 1), (f'knife {S}', end('fan_' + S, .3), end('fan_' + S, 1.5), .10, seen)):
                w = (0, 0, '')
                for u in np.linspace(0, 1, 6):
                    Q = a + (b - a) * u; d = (2.15 + r - np.linalg.norm(Q - hc, axis=1)) * on; i = d.argmax(); w = max(w, (d[i], i / fps, 'head'))
                    q = np.einsum('nji,nj->ni', W['chest'], Q - P['chest']) + H['chest']; h = [np.interp(q[:, 2], T[:, 0], T[:, j]) for j in (1, 2, 3)]; ins = (q[:, 2] > T[0, 0]) & (q[:, 2] < T[-1, 0]); k = (1 - np.sqrt((q[:, 0] / (h[0] + r)) ** 2 + ((q[:, 1] - (h[1] + h[2]) / 2) / ((h[2] - h[1]) / 2 + r)) ** 2)) * ins * on * 2; i = k.argmax(); w = max(w, (k[i], i / fps, 'trunk'))
                if w[0] > .25: out.append(f'{nm} in {w[2]} {w[0]:.1f} at {w[1]:.2f}')
        bad += len(out); print(f'{n:11s}', '; '.join(out) or 'ok')
    print(bad, 'findings')
