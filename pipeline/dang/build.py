"""The daughter of the Tang clan (an original character: hidden weapons and poison). Face shape and nose are the Namgung swordswoman's, the rest was read off her own sheets and turntable."""
import re, sys, os, hashlib, inspect, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
from shape import *; import paint as A; PA = A
OUT = os.environ.get('OUT', HERE + '/out'); os.makedirs(OUT, exist_ok=True); _pre = repr((A.INK, A.INKD, A.INKL, A.SKIN)); _cl = _pre + repr((A.GREEN, A.BLACK, A.TH, A.THD)) + ''.join(inspect.getsource(getattr(A, q)) for q in ('leaf', 'curl', 'flower', 'butterfly', 'cloth')); CLOTH = ('vine', 'sleevepic', 'bodicepic', 'tint', 'sashpic', 'apronpic', 'drapepic', 'sleeveRpic')
def cached(n, *a, **k):
    """Pictures are only painted again when their code or their input changes."""
    f = f'{OUT}/{n}_{hashlib.md5(((_cl if n in CLOTH else _pre) + inspect.getsource(getattr(PA, n)) + repr((a, k))).encode()).hexdigest()[:8]}.pkl'
    if not os.path.exists(f): p = getattr(PA, n)(*a, **k); pickle.dump(p.done() if isinstance(p, Paint) else p, open(f, 'wb'))
    return pickle.load(open(f, 'rb'))
C = Character(); R = C.rig; W = C.w; FLOOR = -31.
R.bone('root', (0, 0, FLOOR), (0, 1, FLOOR)); R.bone('hips', (0, .1, -9.8), (0, .05, -7.9), 'root'); R.bone('spine', (0, .05, -7.9), (0, .15, -6.0), 'hips'); R.bone('chest', (0, .15, -6.0), (0, .55, -2.4), 'spine'); R.bone('neck', (0, .55, -2.4), (0, .45, -1.25), 'chest'); R.bone('head', (0, .45, -1.2), (0, .35, 2.6), 'neck')
for n, c in dict(dark=(20, 26, 26), skin=(112, 70, 64), hair=(8, 22, 19)).items(): C.line(n, c)
fs = dict(thr=-.55, soft=.02, cast=0, proxy=True); C.mat('Face', shade=(252, 226, 220), tex=cached('face'), q=95, **fs); C.mat('Lid', shade=(252, 226, 220), tex=cached('face', True), **fs); C.mat('Ear', shade=(248, 224, 218), thr=-.7, cast=0, tex=cached('ear'))
for n, c in dict(Lash=(24, 17, 19), MouthIn=(158, 74, 76), Tongue=(242, 160, 150), MouthInk=(112, 60, 60), Lip=(242, 194, 186), Teeth=(255, 253, 250), JawLine=(112, 70, 64), JawUnder=(219, 176, 166)).items(): C.mat(n, c, c, cast=0)
C.mat('Brow', shade=(255, 255, 255), cast=0, tex=cached('brow')); C.mat('Neck', shade=(248, 232, 228), thr=-.60, soft=.04, cast=0, tex=cached('neck')); C.mat('HairIn', (12, 28, 24), (10, 24, 21), cast=0)
sh = dict(shade=(178, 190, 192), thr=-.30, soft=.10); C.mat('Skull', tex=cached('skullpic'), cast=0, **sh)
lp = lambda n, *a, base=(19, 45, 37), **k: C.mat(n, tex=cached('lockpic', *a, base=base, **k), cast=0, **sh)
for i in range(3): lp(f'Lock{i}', 20 + i, light=(.30, .27, .33)[i:i + 1], lines=6, edge=.45, w=256, m=(2, 5), dp=.055, th=.032)
C.mat('Rope', tex=cached('ropepic', 52), cast=0, **sh); C.mat('RopeB', tex=cached('ropepic', 61, .30), cast=0, **sh); lp('Broad', 53, light=(.40,), lines=5, m=(3, 7), dp=.10, th=.05, root=.1, edge=.42); lp('Comb', 54, light=(.36,), lines=34, w=1024, m=(7, 17), dp=.09, th=.05, root=.1, edge=0)
lp('Side', 31, light=(), lines=5); lp('Wisp', 33, light=(), lines=2); lp('Back', 43, light=(), lines=30, w=1024, edge=0, root=.4, m=(9, 23), dp=.05, th=.03); lp('BackL', 44, light=(.22, .66), lines=6, edge=.4, dp=.05, th=.022); lp('BackM', 48, light=(.34, .78), lines=6, edge=.4, dp=.06, th=.026); lp('BackN', 49, light=(.13, .55), lines=6, edge=.4, dp=.06, th=.030); lp('BackIn', 45, base=(12, 27, 23), light=(), lines=14, w=512, edge=0)
lp('Plait', 46, light=tuple((.5 + j) / 7.2 for j in range(7)), lines=16, edge=.2, dp=.02, th=.012, root=0); lp('Bun', 47, light=(.30, .62), lines=22, edge=.0, dp=.07, th=.035, root=0, w=512, m=(5, 11))
C.mat('SilverPic', shade=(118, 118, 128), thr=.02, soft=.4, cast=.1, tex=cached('bandpic')); C.mat('Jade', (150, 214, 150), (74, 146, 88), thr=.0, soft=.35, spec=((236, 255, 238), .93), cast=.1); C.mat('Cord', (60, 110, 72), (40, 80, 54), cast=0); C.line('jade', (34, 78, 46))
exec(open(PIPE + '/nam/head.py').read())
exec(open(HERE + '/hair.py').read())
exec(open(HERE + '/body.py').read())
exec(open(HERE + '/robe.py').read())
exec(open(HERE + '/props.py').read())
for s in (-1, 1): C.ball(f'Stud{s}', (s * 1.36, .36, -.38), .042, 'Silver', HEAD, 12, 8)      # ear studs
C.extras['warm'] = 0; C.extras['far'] = 0; C.extras['floor'] = 1.05; C.extras['room'] = .1; C.extras['torso'] = [[float(z_), *[float(v) for v in TT(np.array([z_]))[0]]] for z_ in np.arange(-8.4, -2.0, .4)]; C.extras['caps'] = [['thigh_L', 1.45, 1.85], ['thigh_R', 1.45, 1.85], ['shin_L', 1.7, 1.0], ['shin_R', 1.7, 1.0], ['hips', 1.8, 1.8]]
SW = dict(coat=dict(w=15.5, rel=1.0, air=.22, keep=.55, hang=0), charm=dict(w=10, rel=.8, air=.10, keep=.2, hang=.9), lock=dict(w=13, rel=.86, air=.26, keep=.40, hang=0), long=dict(w=12, rel=.90, air=.24, keep=.80, hang=.30, flow=[34, 52, 64, 70, 74, 76]), cape=dict(w=12, rel=1.0, air=.20, keep=.62, hang=.55))
for n_, c in R.chains.items(): c['sway'] = SW['long' if n_ == 'back' else 'cape' if n_ == 'sleeve' else c['kind']]
if __name__ == '__main__':
    if '--still' not in sys.argv: import moves; moves.make(C); import check; check.report(C)
    C.glb(OUT + '/dang.glb')
    if '--sizes' in sys.argv:      # which parts are heavy
        from collections import Counter; c = Counter()
        for q in C.parts: c[re.sub(r'[-\d]+.*', '', q['name'])] += len(q['T'])
        print(c.most_common(45))
