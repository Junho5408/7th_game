"""The plum-blossom swordswoman (an original character). Measures were read off her sheets and her turntables, see shape.py."""
import sys, os, hashlib, inspect, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
from shape import *; import paint as A, hand
OUT = os.environ.get('OUT', HERE + '/out'); os.makedirs(OUT, exist_ok=True); _all = inspect.getsource(A) if 0 else ''
import shape as _S
def cached(n, *a, **k):
    """Pictures are only painted again when their code or their input changes."""
    src = inspect.getsource(getattr(A, n)) + repr((a, k, A.SKIN, A.INK, A.INKL)) + ''.join(inspect.getsource(getattr(A, q)) for q in getattr(getattr(A, n), 'uses', ())) + (inspect.getsource(_S) if n in ('cappic', 'dress') else ''); f = f'{OUT}/{n}_{hashlib.md5(src.encode()).hexdigest()[:8]}.pkl'
    if not os.path.exists(f): p = getattr(A, n)(*a, **k); pickle.dump(p.done() if isinstance(p, Paint) else p, open(f, 'wb'))
    return pickle.load(open(f, 'rb'))
C = Character(); R = C.rig; W = C.w; FLOOR = -30.; H_ = A.H
R.bone('root', (0, 0, FLOOR), (0, 1, FLOOR)); R.bone('hips', (0, .1, -9.8), (0, .05, -7.9), 'root'); R.bone('spine', (0, .05, -7.9), (0, .15, -6.0), 'hips'); R.bone('chest', (0, .15, -6.0), (0, .55, -2.4), 'spine'); R.bone('neck', (0, .55, -2.4), (0, .45, -1.25), 'chest'); R.bone('head', (0, .45, -1.2), (0, .35, 2.6), 'neck')
for n, c in dict(dark=(30, 28, 32), skin=(92, 58, 56), hair=(14, 13, 15), robe=(72, 66, 76), red=(82, 10, 22), black=(12, 12, 14)).items(): C.line(n, c)
C.mat('Face', shade=(250, 220, 212), thr=-.30, soft=.02, cast=0, proxy=True, tex=cached('face'), q=95); C.mat('Lid', shade=(250, 220, 212), thr=-.30, soft=.02, cast=0, proxy=True, tex=cached('face', True)); C.mat('Ear', shade=(246, 220, 214), thr=-.7, cast=0, tex=cached('ear'))
C.mat('Lash', (30, 18, 22), (30, 18, 22), cast=0); C.mat('Brow', (52, 44, 48), (52, 44, 48), cast=0); C.mat('MouthIn', (132, 44, 54), (132, 44, 54), cast=0); C.mat('Tongue', (226, 124, 124), (226, 124, 124), cast=0); C.mat('Teeth', (255, 253, 250), (255, 253, 250), cast=0); C.mat('Skin', A.SKIN, A.SKIN2, thr=.02, cast=.3); C.mat('NeckT', (236, 204, 195), (212, 170, 160), thr=-.30, soft=.04, cast=0); C.mat('NeckS', (222, 184, 174), (206, 162, 152), thr=-.30, soft=.04, cast=0); C.mat('JawLine', (92, 58, 56), (92, 58, 56), cast=0); C.mat('JawUnder', (208, 162, 152), (204, 156, 146), cast=0)
sh = dict(shade=(178, 176, 184), thr=-.12, soft=.05); C.mat('Cap', tex=cached('cappic'), cast=0, q=92, shade=(212, 211, 216), thr=-.12, soft=.34); C.mat('HairIn', (24, 23, 25), (22, 21, 23), cast=0); C.mat('HairS', A.INK, A.INKD, thr=-.1, cast=.1); C.mat('Bun', tex=cached('bunpic'), cast=.1, **sh)
for i in range(3): C.mat(f'Lock{i}', tex=cached('lockpic', 20 + i, bands=(), lines=3, halo=(.30, .085)), cast=0, **sh)
C.mat('LockS', tex=cached('lockpic', 31, bands=((.12, .03), (.56, .025)), lines=3), cast=.1, **sh); C.mat('Tail', tex=cached('lockpic', 40, bands=((.16, .03),), lines=16, tint=(70, 58, 68)), cast=.1, **sh); C.mat('TailI', tex=cached('lockpic', 41, base=(52, 42, 54), bands=(), tint=(122, 92, 118)), cast=0, **sh)
C.mat('Filigree', shade=(170, 170, 180), thr=-.05, soft=.05, tex=cached('filigree'), cast=.1); C.mat('Silver', (176, 178, 184), (112, 113, 122), thr=.05, soft=.05, spec=((240, 241, 244), .90), cast=.1); C.mat('Petal', shade=(176, 150, 164), thr=-.25, tex=cached('petal'), cast=.1); C.mat('BudS', (178, 26, 42), (124, 12, 28), thr=.1, spec=((230, 96, 104), .93), cast=.1); C.mat('Ribbon', (150, 26, 40), (98, 12, 26), thr=.0, cast=.2)
TAILC = [(0, 1.95, 2.30), (0, 2.30, 1.95), (0, 2.55, 1.0), (0, 2.80, -.8), (0, 3.15, -3.2), (0, 3.55, -6.0), (0, 3.92, -8.8), (0, 3.85, -10.2), (0, 3.62, -11.4)]
exec(open(HERE + '/head.py').read())
if os.path.exists(HERE + '/body.py'): exec(open(HERE + '/body.py').read())
SW = dict(coat=dict(w=12, rel=.95, air=.34, keep=.55, hang=0), charm=dict(w=10, rel=.8, air=.10, keep=.2, hang=.9), lock=dict(w=13, rel=.86, air=.26, keep=.40, hang=0), tail=dict(w=9, rel=.80, air=.26, keep=.35, hang=0), long=dict(w=10, rel=.72, air=.30, keep=.40, hang=0, flow=[34, 54, 66, 72, 76, 78, 80, 80]), rib=dict(w=9, rel=.62, air=.36, keep=.40, hang=0, flow=[40, 62, 74, 80]))
for n_, c in R.chains.items(): c['sway'] = SW['long' if n_ == 'tail' else 'rib' if n_[:3] == 'rib' else c['kind']]
C.extras['warm'] = 0; C.extras['torso'] = [[float(z_), *[float(v) for v in TT(np.array([z_]))[0]]] for z_ in np.arange(-8.4, -2.0, .4)]; C.extras['far'] = 1; C.extras['caps'] = [['thigh_L', 1.45, 2.45], ['thigh_R', 1.45, 2.45], ['shin_L', 2.4, 1.2], ['shin_R', 2.4, 1.2], ['hips', 1.9, 1.9]]
if __name__ == '__main__':
    if os.path.exists(HERE + '/moves.py') and '--still' not in sys.argv: import moves; moves.make(C)
    C.glb(OUT + ('/bare.glb' if '--nosword' in sys.argv else '/plum.glb'))
