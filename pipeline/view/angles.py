"""python angles.py model.glb frames_dir first:last:step "from to step" box(x,z,h) px axis z0row [y] -> at which angle each frame of a turntable was seen: the one whose silhouette fits ours best."""
import sys, os, subprocess, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); glb, D, fr, az, box = sys.argv[1:6]; PX, CX, Z0 = map(float, sys.argv[6:9]); AY = float(sys.argv[9]) if len(sys.argv) > 9 else 0; x0, zc, h = map(float, box.split(',')); W = 160; K = W / h; A = np.arange(*map(float, az.split()))
os.environ['BG'] = 'aaaaae'; J = [subprocess.Popen(['node', HERE + '/shoot.cjs', glb, f'{D}/../_a{i}.png', str(W), str(W), *[f'az={a},x={x0},y={AY},z={zc},h={h}' for a in q]]) for i, q in enumerate(np.array_split(A, 2))]; [j.wait() for j in J]
R = np.hstack([cv2.imread(f'{D}/../_a{i}.png') for i in range(2)]); TH = int(os.environ.get('TH', 22)); mask = lambda a, bg: (np.abs(a.astype(int) - bg).max(2) > TH); M = [mask(R[:, i * W:i * W + W], np.array([174, 170, 170])) for i in range(len(A))]
for f in range(*map(int, fr.split(':'))):
    s = cv2.imread(f'{D}/{f:03d}.png'); bg = np.median(np.r_[s[:260, :14].reshape(-1, 3), s[:260, -14:].reshape(-1, 3)], 0); s = cv2.warpAffine(s, np.float32([[K / PX, 0, W / 2 - (CX + x0 * PX) * K / PX], [0, K / PX, W / 2 - (Z0 - zc * PX) * K / PX]]), (W, W), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); m = mask(s, bg); S = []
    for q in M: S.append(max(((np.roll(m, d, 1) & q).sum() / (np.roll(m, d, 1) | q).sum()) for d in range(-10, 11)))
    i = int(np.argmax(S)); print(f, A[i], round(S[i], 3), end=' | ')
