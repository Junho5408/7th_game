"""The Namgung swordswoman (an original character). Her face starts from the white-hat lady's; the changes were read off her own turntable, see shape.py."""
import sys, os, hashlib, inspect, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
from shape import *; import paint as A
OUT = os.environ.get('OUT', HERE + '/out'); os.makedirs(OUT, exist_ok=True); _pre = open(A.__file__).read(); _pre = _pre[:_pre.index('def face(')]
def cached(n, *a, **k):
    """Pictures are only painted again when their code or their input changes."""
    f = f'{OUT}/{n}_{hashlib.md5((_pre + inspect.getsource(getattr(A, n)) + repr((a, k))).encode()).hexdigest()[:8]}.pkl'
    if not os.path.exists(f): p = getattr(A, n)(*a, **k); pickle.dump(p.done() if isinstance(p, Paint) else p, open(f, 'wb'))
    return pickle.load(open(f, 'rb'))
C = Character(); R = C.rig; W = C.w; FLOOR = -31.
R.bone('root', (0, 0, FLOOR), (0, 1, FLOOR)); R.bone('hips', (0, .1, -9.8), (0, .05, -7.9), 'root'); R.bone('spine', (0, .05, -7.9), (0, .15, -6.0), 'hips'); R.bone('chest', (0, .15, -6.0), (0, .55, -2.4), 'spine'); R.bone('neck', (0, .55, -2.4), (0, .45, -1.25), 'chest'); R.bone('head', (0, .45, -1.2), (0, .35, 2.6), 'neck')
for n, c in dict(dark=(30, 30, 40), skin=(112, 70, 64), hair=(17, 18, 34)).items(): C.line(n, c)
fs = dict(thr=-.55, soft=.02, cast=0, proxy=True); C.mat('Face', shade=(252, 226, 220), tex=cached('face'), q=95, **fs); C.mat('Lid', shade=(252, 226, 220), tex=cached('face', True), **fs); C.mat('Ear', shade=(248, 224, 218), thr=-.7, cast=0, tex=cached('ear'))
C.mat('Lash', (22, 17, 22), (22, 17, 22), cast=0); C.mat('Brow', shade=(255, 255, 255), cast=0, tex=cached('brow')); C.mat('MouthIn', (158, 74, 76), (158, 74, 76), cast=0); C.mat('Tongue', (242, 160, 150), (242, 160, 150), cast=0); C.mat('MouthInk', (112, 60, 60), (112, 60, 60), cast=0); C.mat('Lip', (246, 206, 199), (246, 206, 199), cast=0); C.mat('Teeth', (255, 253, 250), (255, 253, 250), cast=0)
C.mat('Neck', shade=(248, 232, 228), thr=-.60, soft=.04, cast=0, tex=cached('neck')); C.mat('JawLine', (112, 70, 64), (112, 70, 64), cast=0); C.mat('JawUnder', (219, 176, 166), (219, 176, 166), cast=0); C.mat('Hair', (46, 48, 76), (30, 31, 54), thr=.05, soft=.05, cast=.1); C.mat('HairIn', (26, 27, 46), (24, 25, 42), cast=0)
exec(open(HERE + '/head.py').read())
C.extras['warm'] = 0; C.extras['far'] = 0
if __name__ == '__main__': C.glb(OUT + '/nam.glb')
