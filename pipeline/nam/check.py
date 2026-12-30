"""Reads the finished motions back through the skeleton and looks for faults: python check.py (run after moves.make, given the character).
pop: a bone that turns too far between two pictures; slide: a foot on the floor that moves; body: the blade inside her; floor: below the ground."""
from kit import *
from moves import unquat
def report(C, names=None):
    R = C.rig; H = R.head; ex = C.extras; GO, GB = np.array(ex['sword'][0]), np.array(ex['sword'][1]).T; T = np.array(ex['torso']); G0 = float(H['foot_L'][2]); bad = 0
    limb = [('thigh_L', 'shin_L', .85), ('thigh_R', 'shin_R', .85), ('shin_L', 'foot_L', .6), ('shin_R', 'foot_R', .6), ('neck', 'head', .5)]
    for n, A in C.anims.items():
        if names and n not in names: continue
        N = len(A['t']); fps = A.get('fps', 30); order = [b for b in R.names if b in A['q'] or b in ('root',) or b in H]; W, P = {}, {}; go = np.zeros(N)
        if A['marks'].get('go'): g = np.array(A['marks']['go']); go = np.interp(np.arange(N) / fps, g[:, 0], g[:, 1])
        for b in order:
            p = R.par[b]; q = A['q'].get(b); L = np.array([unquat(x / np.linalg.norm(x)) for x in q]) if q is not None else np.repeat(np.eye(3)[None], N, 0); x = A.get('x', {}).get(b); t = (H[b] - (H[p] if p else 0)) + (x if x is not None else 0) + (A['t'] if b == 'hips' else 0); t = np.broadcast_to(t, (N, 3))
            if p: W[b] = W[p] @ L; P[b] = P[p] + np.einsum('nij,nj->ni', W[p], t)
            else: W[b] = L; P[b] = np.array(t)
        out = []
        for b, q in A['q'].items():
            if b[:6] in ('finger', 'thumba', 'thumbb') or b == 'sword': continue
            d = np.degrees(2 * np.arccos(np.clip(np.abs(np.sum(q[1:] * q[:-1], 1)), 0, 1))) * fps / 60; j = np.degrees(2 * np.arccos(np.clip(np.abs(np.sum(W and q[1:] * q[:-1], 1)), 0, 1))); i = d.argmax()
            if d[i] > (62 if b[:4] in ('hand', 'fore', 'uppe', 'cap_', 'clav') else 34): out.append(f'pop {b} {d[i]:.0f} at {i / fps:.2f}')
        for S in 'LR':
            a = P['foot_' + S] - np.c_[go * 0, go, go * 0]; low = a[:, 2] < G0 + .12; m = low[1:] & low[:-1]; v = np.linalg.norm(np.diff(a[:, :2], axis=0), axis=1) * m
            if not A['cyclic'] and v.max() > .22: out.append(f'slide {S} {v.sum():.1f} most {v.max():.2f} at {v.argmax() / fps:.2f}')
            if a[:, 2].min() < G0 - .5: out.append(f'under {S} {a[:, 2].min() - G0:.1f} at {a[:, 2].argmin() / fps:.2f}')
        O = P['sword'] + np.einsum('nij,j->ni', W['sword'], GO - H['sword']); Z = np.einsum('nij,j->ni', W['sword'], GB[:, 2]); drawn = np.abs(A['x']['edgeP']).sum(1) < 1e-6; w = (0, 0, 0)
        for s in np.linspace(2.4, 14.6, 26):
            Q = O + Z * s
            for a, b, r in limb:
                u = np.clip(np.einsum('ni,ni->n', Q - P[a], P[b] - P[a]) / np.maximum(1e-6, np.sum((P[b] - P[a]) ** 2, 1)), 0, 1); d = (r - np.linalg.norm(Q - P[a] - u[:, None] * (P[b] - P[a]), axis=1)) * drawn; i = d.argmax(); w = max(w, (d[i], a, i / fps), key=lambda q: q[0])
            q = np.einsum('nji,nj->ni', W['chest'], Q - P['chest']) + H['chest']; h = [np.interp(q[:, 2], T[:, 0], T[:, j]) for j in (1, 2, 3)]; inside = (q[:, 2] > T[0, 0]) & (q[:, 2] < T[-1, 0]); k = 1 - np.sqrt((q[:, 0] / h[0]) ** 2 + ((q[:, 1] - (h[1] + h[2]) / 2) / ((h[2] - h[1]) / 2)) ** 2); d = k * 1.9 * inside * drawn; i = d.argmax(); w = max(w, (d[i], 'chest', i / fps), key=lambda q: q[0])
        if w[0] > .15: out.append(f'body {w[1]} {w[0]:.2f} at {w[2]:.2f}')
        tip = (O + Z * 15)[:, 2] - (-31.); i = (tip + 99 * ~drawn).argmin()
        if (tip + 99 * ~drawn)[i] < 0: out.append(f'floor {tip[i]:.1f} at {i / fps:.2f}')
        bad += len(out); print(f'{n:11s}', '; '.join(out) or 'ok')
    print(bad, 'findings')
