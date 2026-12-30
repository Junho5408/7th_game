"""python stick.py out.png DUMP_DIR name:t0:t1 [name:t0:t1 ...]   stick figures out of dump.mjs, each piece from the side and from the front.
Blue is her left, orange her right, red the weapon in the right hand (yellow = its point). Look at a move here before any of it goes on the character."""
import json, math, os, sys, numpy as np; from PIL import Image, ImageDraw
def mat(q): x, y, z, w = np.array(q) / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
HERE = os.path.dirname(os.path.abspath(__file__)); REF = json.load(open(HERE + '/../mender/capture/sword_combo.json')); C = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])
ALONG = mat(REF['bind'][REF['bones'].index('hand_r')][3:]).T @ C.T @ (np.array([-.22, -1, 0]) / 1.024)      # the weapon's line in the hand, the same as in capture.py
LINES = [('pelvis', 'spine_01'), ('spine_01', 'spine_02'), ('spine_02', 'spine_03'), ('spine_03', 'neck_01'), ('neck_01', 'head')] + [(a + (s if a != 'spine_03' and a != 'pelvis' else ''), b + s) for s in ('_l', '_r') for a, b in (('spine_03', 'upperarm'), ('upperarm', 'lowerarm'), ('lowerarm', 'hand'), ('pelvis', 'thigh'), ('thigh', 'calf'), ('calf', 'foot'), ('foot', 'ball'))]
def row(d, name, t0, t1, yaw, n=20, W=120, H=250):
    F = d['F']; im = Image.new('RGB', (W * n, H), '#262a36'); D = ImageDraw.Draw(im); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for k in range(n):
        t = t0 + (t1 - t0) * k / (n - 1); f = F[min(len(F) - 1, round(t * d['rate']))]; o = f['pelvis']; P = lambda p: (W * k + W / 2 + ((p[0] - o[0]) * c - (p[2] - o[2]) * s) * 85, H - 28 - p[1] * 85)
        D.line([(W * k, H - 28), (W * k + W - 4, H - 28)], fill='#555')
        for a, b in LINES: D.line([P(f[a]), P(f[b])], fill='#6cf' if b.endswith('_l') else '#fa5' if b.endswith('_r') else '#eee', width=4)
        h = f['hand_r']; v = mat(h[3:]) @ ALONG; a = np.array(h[:3]); x, y = P(a + v); D.line([P(a - v * .5), (x, y)], fill='#f46', width=3); D.ellipse([x - 3, y - 3, x + 3, y + 3], fill='#ff4')
        x, y = P(f['head']); D.ellipse([x - 8, y - 14, x + 8, y + 4], outline='#eee', width=3); D.text((W * k + 3, H - 14), f'{name[:12]} {t:.2f}', fill='#ccc')
    return im
if __name__ == '__main__':
    I = []
    for a in sys.argv[3:]:
        n, *t = a.split(':'); d = json.load(open(f'{sys.argv[2]}/{n}.json')); t0, t1 = (float(t[0]), float(t[1])) if len(t) > 1 else (0., d['dur']); I += [row(d, n, t0, t1, y) for y in (-60, 0)]
    o = Image.new('RGB', (I[0].width, sum(i.height for i in I))); y = 0
    for i in I: o.paste(i, (0, y)); y += i.height
    o.save(sys.argv[1])
