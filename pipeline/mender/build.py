"""The star-clock mender (an original character). Measures were read off the head sheet (110 px a unit) and the body sheet (49.5 px a unit)."""
import sys, os, hashlib, inspect, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
from shape import *; import paint as A
OUT = os.environ.get('OUT', HERE + '/out'); os.makedirs(OUT, exist_ok=True)
def cached(n, *a, key=''):
    """Pictures are only painted again when their code or their input changes."""
    src = inspect.getsource(getattr(A, n)) + inspect.getsource(A.tress) * (n in ('hairpic', 'teal')) + str((A.SKIN, A.HA, A.TA)) + repr(a); k = f'{OUT}/{n}{key}_{hashlib.md5(src.encode()).hexdigest()[:8]}.pkl'
    if not os.path.exists(k): p = getattr(A, n)(*a); pickle.dump((p.box, p.done()) if isinstance(p, Paint) else (None, p), open(k, 'wb'))
    return pickle.load(open(k, 'rb'))
C = Character(); R = C.rig; W = C.w; SG = {'L': 1, 'R': -1}
FLOOR = -27.45
R.bone('root', (0, 0, FLOOR), (0, 1, FLOOR)); R.bone('hips', (0, -.3, -9.5), (0, -.35, -7.6), 'root'); R.bone('spine', (0, -.35, -7.6), (0, -.25, -5.8), 'hips'); R.bone('chest', (0, -.2, -5.8), (0, .25, -2.5), 'spine'); R.bone('neck', (0, .30, -2.5), (0, .20, -1.3), 'chest'); R.bone('head', (0, .2, -1.25), (0, .2, 2.6), 'neck')
C.line('dark', (34, 28, 34)); C.line('skin', (58, 38, 38)); C.line('hair', (54, 58, 76)); C.line('lock', (50, 54, 78)); C.line('navy', (16, 18, 36)); C.line('brown', (34, 20, 16))
C.mat('Face', shade=(250, 214, 200), thr=-.30, soft=.02, cast=0, proxy=True, tex=cached('face')[1], q=95); C.mat('Lid', shade=(250, 214, 200), thr=-.30, soft=.02, cast=0, proxy=True, tex=cached('face', True, key='lid')[1]); C.mat('Ear', shade=(250, 226, 216), thr=-.6, cast=0, tex=cached('ear')[1])
C.mat('Lash', (32, 16, 16), (32, 16, 16), cast=0); C.mat('Brow', (128, 137, 157), (128, 137, 157), cast=0); C.mat('MouthIn', (156, 58, 62), (156, 58, 62), cast=0); C.mat('Tongue', (242, 142, 132), (242, 142, 132), cast=0); C.mat('Teeth', (255, 253, 250), (255, 253, 250), cast=0)
C.mat('Skin', A.SKIN, A.SKIN2, thr=.02, cast=1.); C.mat('SkinDim', (240, 184, 162), A.SKIN2, thr=-.82, cast=0); C.mat('JawUnder', (204, 144, 122), (200, 140, 118), cast=0)
C.mat('HairIn', (176, 184, 203), (150, 160, 186), cast=0); C.mat('HairS', A.HA, A.HD, thr=-.30, cast=.1); C.mat('TealD', (16, 78, 102), (14, 66, 90), cast=0)
C.mat('Strap', shade=(168, 160, 166), thr=-.05, tex=cached('strap')[1], cast=.25); C.mat('GearT', shade=(190, 170, 160), thr=-.1, tex=cached('gear')[1], cast=.1); C.mat('StarB', shade=(190, 170, 160), thr=-.1, tex=cached('starbtn')[1], cast=.1); C.mat('Leather', (68, 48, 38), (43, 31, 26), thr=-.25, soft=.04, spec=((124, 92, 70), .965), cast=.15); C.mat('BrassT', shade=(176, 160, 150), thr=-.05, soft=.05, tex=cached('brass')[1], cast=.1); C.mat('BrassDark', (98, 66, 28), (74, 48, 22), cast=0); C.mat('StrapL', (98, 73, 55), (62, 46, 36), thr=-.45, cast=.1); C.mat('GearG', (146, 104, 50), (96, 65, 31), thr=-.25, cast=0); C.mat('HoleD', (36, 24, 20), (36, 24, 20), cast=0); C.mat('GoldN', (164, 124, 66), (116, 82, 42), thr=-.30, soft=.30, spec=((232, 200, 132), .93), cast=0); C.mat('LeaHi', (98, 72, 57), (82, 60, 47), thr=-.3, soft=.1, cast=0); C.mat('Gold', (158, 120, 65), (94, 66, 34), thr=.10, spec=((226, 192, 122), .925), cast=.2); C.mat('GoldB', (156, 116, 58), (100, 70, 34), thr=-.10, soft=.05, spec=((246, 216, 146), .80), cast=.1); C.mat('BadgeT', (150, 109, 53), (98, 66, 30), thr=.1, spec=((255, 232, 150), .90), cast=.2)
C.mat('LensT', shade=(210, 220, 224), thr=-.2, soft=.2, tex=cached('lens')[1], cast=0)
C.mat('JawLine', (62, 38, 36), (52, 32, 32), cast=0); C.mat('NavyIn', (34, 38, 58), (24, 26, 42), cast=0); C.mat('ScarfD', (30, 74, 86), (24, 60, 72), cast=0); C.mat('DialT', shade=(206, 204, 212), thr=-.1, tex=cached('dial')[1], cast=.1)
exec(open(HERE + '/head.py').read())
if os.path.exists(HERE + '/body.py'): exec(open(HERE + '/body.py').read())
# the spear: in her right hand, along the fold of the fingers; `grip` is the point of the shaft inside the fist
import spear; mr = V(-1, 1, 1); GRIP = (WR + FD * .98 - Hn * .42) * mr; SPZ = nrm(Ha * mr); SPY = nrm(Hn * mr); R.bone('spear', GRIP, GRIP + SPZ * 2, 'hand_R')
if '--spear' in sys.argv: C.parts = [p for p in C.parts if p['name'] in ('Face', 'Fringe0')]; spear.build(C, (0, 0, -14), np.eye(3), 'head')
elif '--nospear' not in sys.argv: spear.build(C, GRIP, np.stack([np.cross(SPY, SPZ), SPY, SPZ], 1))
SW = dict(coat=dict(w=12, rel=.95, air=.34, keep=.55, hang=0), charm=dict(w=10, rel=.8, air=.10, keep=.2, hang=.9), lock=dict(w=12, rel=.70, air=.20, keep=.30, hang=0))
for c in R.chains.values(): c['sway'] = SW[c['kind']]
C.extras['warm'] = 0; C.extras['far'] = 1; C.extras['caps'] = [['thigh_L', 1.35, 1.0], ['thigh_R', 1.35, 1.0], ['shin_L', 1.0, .8], ['shin_R', 1.0, .8], ['hips', 1.9, 1.9]]
if __name__ == '__main__':
    if os.path.exists(HERE + '/moves.py') and '--still' not in sys.argv: import moves; moves.make(C)
    C.glb(OUT + ('/spear.glb' if '--spear' in sys.argv else '/mender.glb'))
