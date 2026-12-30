"""python outline.py model.glb out.jpg frames_dir "frame:az frame:az ..." [box x,z,h] [scale px] [axis px] [row of z=0] [axis y]
The outline of a turntable frame in green over our render of the same angle, tile by tile. Our own outline is drawn in red where the two part.
The silhouette and the edge of the skin (jaw, cheek, profile) are thick, the lines inside (eyes, locks, straps) thin."""
import sys, os, subprocess, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); glb, out, D, L = sys.argv[1:5]; box = sys.argv[5] if len(sys.argv) > 5 else '0,.55,7.6'; PX, CX, Z0, AY = [float(a) for a in (sys.argv[6:10] or (137, 384, 637, 0))]
x0, zc, h = map(float, box.split(',')); W = 600; K = W / h; L = [(int(a.split(':')[0]), float(a.split(':')[1])) for a in L.split()]
os.environ['BG'] = 'aaaaae'; subprocess.run(['node', HERE + '/shoot.cjs', glb, out + '.r.png', str(W), str(W), *[f'az={a},x={x0},y={AY},z={zc},h={h}' for _, a in L]], check=True); R = cv2.imread(out + '.r.png'); os.remove(out + '.r.png')
def skin(a):      # warm and bright
    q = cv2.cvtColor(cv2.GaussianBlur(a, (0, 0), 1.6), cv2.COLOR_BGR2LAB).astype(int); m = ((q[..., 0] > 150) & (q[..., 1] > 130) & (q[..., 2] > 132) & (q[..., 2] < 168)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9))); return big(m)
def big(m, k=700):
    n, l, s, _ = cv2.connectedComponentsWithStats(m); o = np.zeros_like(m)
    for i in range(1, n):
        if s[i, 4] > k: o[l == i] = 1
    return o
def body(a, bg): return big(cv2.morphologyEx((np.abs(cv2.GaussianBlur(a, (0, 0), 1.2).astype(int) - bg).max(2) > TH).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3))), 3000)
TH = int(os.environ.get('TH', 20))      # lower it for white clothes on a light backdrop
def edge(m): return cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0]
T = []
for i, (f, a) in enumerate(L):
    s = cv2.imread(f'{D}/{f:03d}.png'); M = np.float32([[K / PX, 0, W / 2 - (CX + x0 * PX) * K / PX], [0, K / PX, W / 2 - (Z0 - zc * PX) * K / PX]]); bg = np.median(np.r_[s[:260, :14].reshape(-1, 3), s[:260, -14:].reshape(-1, 3)], 0); s = cv2.warpAffine(s, M, (W, W), flags=cv2.INTER_AREA if K < PX else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); r = R[:, i * W:i * W + W].copy(); o = r.copy()
    kr = skin(r); mr = body(r, np.array([174, 170, 170])); q = lambda p, m: (p & m).sum() / max(1, (p | m).sum()); sh = lambda m, d: cv2.warpAffine(m, np.float32([[1, 0, d], [0, 1, 0]]), (W, W), borderMode=cv2.BORDER_REPLICATE); s0, b0 = skin(s), body(s, bg); d = max(range(-60, 61, 2), key=lambda d: 2 * q(sh(s0, d), kr) + q(sh(b0, d), mr)); s = sh(s, d)      # a turntable drifts sideways: slide the frame to its best place
    ms, mr = body(s, bg), body(r, np.array([174, 170, 170])); ks, kr = skin(s), skin(r); g = cv2.Canny(cv2.GaussianBlur(s, (0, 0), 1.5), 45, 110); o[g > 0] = (70, 200, 40)
    cv2.drawContours(o, edge(mr), -1, (60, 60, 240), 1); cv2.drawContours(o, edge(kr), -1, (60, 60, 240), 1); cv2.drawContours(o, edge(ms), -1, (20, 230, 20), 2); cv2.drawContours(o, edge(ks), -1, (20, 230, 20), 2); iou = lambda p, q: (p & q).sum() / max(1, (p | q).sum())
    cv2.putText(o, f'{a:.0f}  all {iou(ms, mr):.3f}  skin {iou(ks, kr):.3f}  dx {d}', (8, 22), 0, .6, (0, 0, 0), 2); T.append(np.vstack([s, o] if W < 700 else [o])); print(f, a, f'{iou(ms, mr):.3f} {iou(ks, kr):.3f}')
n = 4; T += [np.zeros_like(T[0])] * (-len(T) % n); cv2.imwrite(out, np.vstack([np.hstack(T[i:i + n]) for i in range(0, len(T), n)]), [1, 88])
