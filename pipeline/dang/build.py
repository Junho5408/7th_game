"""The daughter of the Tang clan (an original character: hidden weapons and poison). Face shape and nose are the Namgung swordswoman's, the rest was read off her own sheets and turntable."""
import sys, os, hashlib, inspect, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
from shape import *; import paint as A
OUT = os.environ.get('OUT', HERE + '/out'); os.makedirs(OUT, exist_ok=True); _pre = repr((A.INK, A.INKD, A.INKL, A.SKIN))
def cached(n, *a, **k):
    """Pictures are only painted again when their code or their input changes."""
    f = f'{OUT}/{n}_{hashlib.md5((_pre + inspect.getsource(getattr(A, n)) + repr((a, k))).encode()).hexdigest()[:8]}.pkl'
    if not os.path.exists(f): p = getattr(A, n)(*a, **k); pickle.dump(p.done() if isinstance(p, Paint) else p, open(f, 'wb'))
    return pickle.load(open(f, 'rb'))
C = Character(); R = C.rig; W = C.w; FLOOR = -31.
R.bone('root', (0, 0, FLOOR), (0, 1, FLOOR)); R.bone('hips', (0, .1, -9.8), (0, .05, -7.9), 'root'); R.bone('spine', (0, .05, -7.9), (0, .15, -6.0), 'hips'); R.bone('chest', (0, .15, -6.0), (0, .55, -2.4), 'spine'); R.bone('neck', (0, .55, -2.4), (0, .45, -1.25), 'chest'); R.bone('head', (0, .45, -1.2), (0, .35, 2.6), 'neck')
for n, c in dict(dark=(20, 26, 26), skin=(112, 70, 64), hair=(8, 22, 19)).items(): C.line(n, c)
fs = dict(thr=-.55, soft=.02, cast=0, proxy=True); C.mat('Face', shade=(252, 226, 220), tex=cached('face'), q=95, **fs); C.mat('Lid', shade=(252, 226, 220), tex=cached('face', True), **fs); C.mat('Ear', shade=(248, 224, 218), thr=-.7, cast=0, tex=cached('ear'))
for n, c in dict(Lash=(24, 17, 19), MouthIn=(158, 74, 76), Tongue=(242, 160, 150), MouthInk=(112, 60, 60), Lip=(242, 194, 186), Teeth=(255, 253, 250), JawLine=(112, 70, 64), JawUnder=(219, 176, 166)).items(): C.mat(n, c, c, cast=0)
C.mat('Brow', shade=(255, 255, 255), cast=0, tex=cached('brow')); C.mat('Neck', shade=(248, 232, 228), thr=-.60, soft=.04, cast=0, tex=cached('neck')); C.mat('HairIn', (12, 28, 24), (10, 24, 21), cast=0)
sh = dict(shade=(178, 190, 192), thr=-.30, soft=.10); C.mat('Skull', tex=cached('skullpic'), cast=0, **sh)
exec(open(PIPE + '/nam/head.py').read())
sv = dict(thr=.36, soft=.50, cast=.1); C.mat('Silver', (206, 204, 206), (86, 84, 93), spec=((228, 228, 232), .965), **sv)
for s in (-1, 1): C.ball(f'Stud{s}', (s * 1.36, .36, -.38), .042, 'Silver', HEAD, 12, 8)      # ear studs
C.extras['warm'] = 0; C.extras['far'] = 0; C.extras['floor'] = 1.05; C.extras['room'] = .1
if __name__ == '__main__': C.glb(OUT + '/dang.glb')
