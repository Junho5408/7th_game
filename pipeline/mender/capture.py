"""A move taken from recorded or free animation and laid on the mender: every picture of it becomes a pose of combat.py.
The data (capture/*.json) are joint places and turns, y up, facing +z; here she faces -y, z up. The figure is measured anew: legs by legs, arms by arms."""
from kit import *; from motion import euler, nrm; import json, math, os
C_ = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]); HERE = os.path.dirname(os.path.abspath(__file__))
def mat(q): x, y, z, w = np.asarray(q, float) / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def deuler(R): return np.degrees([math.atan2(R[2, 1], R[2, 2]), -math.asin(np.clip(R[2, 0], -1, 1)), math.atan2(R[1, 0], R[0, 0])])
class Take:
    def __init__(s, A, name, G, folder=None):
        d = json.load(open(f'{folder or HERE + "/capture"}/{name}.json')); s.A, s.G, s.rate, s.start = A, G, d['rate'], d.get('start', 0.); B = d['bones']; h = A.R.head; b = {k: v for k, v in zip(B, d['bind'])}
        P0 = {k: C_ @ np.array(v[:3]) for k, v in b.items()}; Q0 = {k: mat(v[3:]) for k, v in b.items()}; s.F = []; s.root = []; ln = lambda a, c: np.linalg.norm(P0[a] - P0[c])
        SH, EL, WR, HJ, KN, AN = A.L['R']; s.leg = (np.linalg.norm(KN - HJ) + np.linalg.norm(AN - KN)) / (ln('thigh_r', 'calf_r') + ln('calf_r', 'foot_r')); s.arm = (np.linalg.norm(EL - SH) + np.linalg.norm(WR - EL)) / (ln('upperarm_r', 'lowerarm_r') + ln('lowerarm_r', 'hand_r'))
        yaw = {}; hc = h['chest']
        def un(k, v): v = np.array(v, float); q = yaw.get(k, np.zeros(3) if k[:2] != 'fp' else 0 * v); v = v + 360 * np.round((q - v) / 360); yaw[k] = v; return v      # no turn jumps by a whole round
        for f in d['frames']:
            f = dict(zip(B, f)); s.root.append((f['root'][0], f['root'][2])); rt = np.array([f['root'][0], 0, f['root'][2]]); P = {k: C_ @ (np.array(v[:3]) - rt) for k, v in f.items()}; D = {k: C_ @ mat(f[k][3:]) @ Q0[k].T @ C_.T for k in B}; o = {}
            hp = deuler(D['pelvis']); y = un('tum', (0, 0, hp[2])); o['tum'] = y; o['hips'] = np.array([hp[0], hp[1], 0.]); M = D['spine_03']
            for k, a, c in (('spine', 'pelvis', 'spine_02'), ('chest', 'spine_02', 'spine_03'), ('neck', 'spine_03', 'neck_01'), ('head', 'neck_01', 'head')): o[k] = un(k, deuler(D[a].T @ D[c]))
            pel = .5 * (P['thigh_l'] + P['thigh_r']); pel0 = .5 * (P0['thigh_l'] + P0['thigh_r']); hj = .5 * (A.L['L'][3] + A.L['R'][3]); hipz = G + s.leg * (pel[2] - P0['foot_l'][2])
            o['hipz'] = hipz; o['pel'] = s.leg * pel; o['drop'] = D['pelvis'] @ (hj - h['hips'])
            for S, z in (('L', 'l'), ('R', 'r')):
                ft = D['foot_' + z]; v = ft @ V(0, -1, 0); o['foot' + S] = V(0, 0, 0) + s.leg * (P['foot_' + z] - V(0, 0, P0['foot_' + z][2])) + V(0, 0, G)
                pit = math.degrees(math.asin(np.clip(-v[2], -1, 1))); yw = math.degrees(math.atan2(v[0], -v[1])); o['fp' + S] = np.array([pit, un('fp' + S, [yw])[0]])
                k = P['calf_' + z] - .5 * (P['thigh_' + z] + P['foot_' + z]); ax = nrm(P['foot_' + z] - P['thigh_' + z]); k = k - ax * (k @ ax); o['kn' + S] = nrm(k + .02 * v)
                sh = M.T @ (P['upperarm_' + z] - P['spine_03']) - (P0['upperarm_' + z] - P0['spine_03']); kn = P['hand_' + z] + .8 * (P['middle_01_' + z] - P['hand_' + z]); at = kn if S == 'R' else P['hand_' + z]; o['gp' if S == 'R' else 'armL'] = A.L[S][0] + s.arm * (sh * .6 + M.T @ (at - P['upperarm_' + z]))
                e = P['lowerarm_' + z] - .5 * (P['upperarm_' + z] + P['hand_' + z]); ax = nrm(P['hand_' + z] - P['upperarm_' + z]); e = e - ax * (e @ ax); o['elb' + S] = nrm(M.T @ e + .01 * V(1 if S == 'L' else -1, .3, 0)); H = D['hand_' + z]; g = 1 if S == 'L' else -1; o['hd' + S] = nrm(M.T @ H @ V(g, 0, 0)); o['hn' + S] = nrm(M.T @ H @ V(0, 0, 1))
            H = D['hand_r']; o['dw'] = nrm(H @ V(-.22, -1, 0)); o['dn'] = H @ V(0, 0, 1); s.F.append(o)
        s.dur = (len(s.F) - 1) / s.rate
    def at(s, u):
        x = float(np.clip(u - s.start, 0, s.dur)) * s.rate; i = min(int(x), len(s.F) - 2); w = x - i; a, b = s.F[i], s.F[i + 1]; return {k: a[k] * (1 - w) + b[k] * w for k in a}
    def pose(s, u, root=0., gr=-6., turn=0., flip=0., side=0., mir=0, wide=1., tuck=0., **more):
        """The picture at u; root: how far she has come by then (she runs on the spot in the data). turn: the whole picture round the upright,
        flip: over forwards in the air, mir: the legs change sides, wide: a longer stance. `more` goes over the pose; `drop` lowers, `high` lifts her."""
        o = s.at(u); h = s.A.R.head; Z = euler((0, 0, turn)); T = o['tum'] + V(0, 0, turn); R = euler((0, 0, 1) * T); hip = Z @ np.array([o['pel'][0], o['pel'][1], 0.]); off = Z @ o['drop']
        p = {k: np.array(o[k]) for k in ('hips', 'spine', 'chest', 'neck', 'head', 'elbL', 'elbR', 'armL', 'gp', 'hdL', 'hnL', 'hdR', 'hnR')}; go = V(0, -root, 0) + V(side, 0, 0); p['tum'] = T; p['dw'], p['dn'] = Z @ o['dw'], Z @ o['dn']
        p['move'] = V(0, 0, o['hipz'] - off[2] - h['hips'][2] - more.pop('drop', 0.)); at = hip - V(off[0], off[1], 0) - R @ V(h['hips'][0], h['hips'][1], 0); p['up'] = V(at[0] + side, at[1], more.pop('high', 0.)); p['go'] = root; p['fw'] = 1.
        for S in 'LR':
            Q = S if not mir else 'LR'[S == 'L']; m = V(-1, 1, 1) if mir else V(1, 1, 1); x = o['foot' + Q] * m * V(wide, wide, 1); x[2] += p['up'][2]; x = x + tuck * V(0, -2.5 if S == 'L' else -4., 8. if S == 'L' else 6.); p['foot' + S] = Z @ x + go; p['kn' + S] = Z @ (o['kn' + Q] * m); y = o['fp' + Q]; p['fp' + S] = np.array([y[0], (-y[1] if mir else y[1]) + turn])
        p['hips'] = p['hips'] + V(16 * tuck, 0, 0); p['chest'] = p['chest'] + V(14 * tuck, 0, 0); p['head'] = p['head'] + V(10 * tuck, 0, 0)
        p.update(gr=gr, palw=0, spin=0, lw=0, raw=1, curlR=(100, 72, 0), curlL=(22, 14, 8), shL=(0, 0), shR=(0, 0))
        for k in ('dw', 'dn'):
            if k in more: more[k] = Z @ np.array(more[k], float)
        p.update(more)
        if flip:      # now the feet belong to her, not to the floor
            c = np.array(s.A.base['tc'], float); q = euler(T + V(flip, 0, 0)); g = V(0, root, 0)
            for S in 'LR': p['foot' + S] = c + R.T @ (p['foot' + S] + g - p['up'] - c); p['kn' + S] = R.T @ p['kn' + S]; p['fp' + S] = p['fp' + S] - np.array([0., T[2]])
            for k in ('dw', 'dn'): p[k] = q @ R.T @ np.asarray(p[k], float)
            p['tum'] = T + V(flip, 0, 0); p['fw'] = 0.
        return p
