"""The Namgung swordswoman (an original character). Her face starts from the white-hat lady's; the changes were read off her own turntable, see shape.py."""
import re, sys, os, hashlib, inspect, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
from shape import *; import paint as A, wear as B, hand; PA, PB = A, B
OUT = os.environ.get('OUT', HERE + '/out'); os.makedirs(OUT, exist_ok=True); _pre = open(A.__file__).read(); _pre = _pre[:_pre.index('def face(')]; _prw = open(B.__file__).read(); _prw = _prw[:_prw.index('def panel(')]
def cached(n, *a, **k):
    """Pictures are only painted again when their code or their input changes."""
    A_, pre = (PA, _pre) if hasattr(PA, n) else (PB, _prw); f = f'{OUT}/{n}_{hashlib.md5((pre + inspect.getsource(getattr(A_, n)) + repr((a, k))).encode()).hexdigest()[:8]}.pkl'
    if not os.path.exists(f): p = getattr(A_, n)(*a, **k); pickle.dump(p.done() if isinstance(p, Paint) else p, open(f, 'wb'))
    return pickle.load(open(f, 'rb'))
C = Character(); R = C.rig; W = C.w; FLOOR = -31.
R.bone('root', (0, 0, FLOOR), (0, 1, FLOOR)); R.bone('hips', (0, .1, -9.8), (0, .05, -7.9), 'root'); R.bone('spine', (0, .05, -7.9), (0, .15, -6.0), 'hips'); R.bone('chest', (0, .15, -6.0), (0, .55, -2.4), 'spine'); R.bone('neck', (0, .55, -2.4), (0, .45, -1.25), 'chest'); R.bone('head', (0, .45, -1.2), (0, .35, 2.6), 'neck')
for n, c in dict(dark=(30, 30, 40), skin=(112, 70, 64), hair=(17, 18, 34)).items(): C.line(n, c)
fs = dict(thr=-.55, soft=.02, cast=0, proxy=True); C.mat('Face', shade=(252, 226, 220), tex=cached('face'), q=95, **fs); C.mat('Lid', shade=(252, 226, 220), tex=cached('face', True), **fs); C.mat('Ear', shade=(248, 224, 218), thr=-.7, cast=0, tex=cached('ear'))
C.mat('Lash', (22, 17, 22), (22, 17, 22), cast=0); C.mat('Brow', shade=(255, 255, 255), cast=0, tex=cached('brow')); C.mat('MouthIn', (158, 74, 76), (158, 74, 76), cast=0); C.mat('Tongue', (242, 160, 150), (242, 160, 150), cast=0); C.mat('MouthInk', (112, 60, 60), (112, 60, 60), cast=0); C.mat('Lip', (246, 206, 199), (246, 206, 199), cast=0); C.mat('Teeth', (255, 253, 250), (255, 253, 250), cast=0)
C.mat('Neck', shade=(248, 232, 228), thr=-.60, soft=.04, cast=0, tex=cached('neck')); C.mat('JawLine', (112, 70, 64), (112, 70, 64), cast=0); C.mat('JawUnder', (219, 176, 166), (219, 176, 166), cast=0); C.mat('Hair', (46, 48, 76), (30, 31, 54), thr=.05, soft=.05, cast=.1); C.mat('HairIn', (26, 27, 46), (24, 25, 42), cast=0)
sh = dict(shade=(178, 178, 200), thr=-.30, soft=.10); C.mat('Skull', tex=cached('skullpic'), cast=0, **sh)
for i in range(3): C.mat(f'Lock{i}', tex=cached('lockpic', 20 + i, under=(0, .26, 0)[i], light=(.27,), lines=9, w=512, m=(3, 9), dp=.055, th=.032), cast=0, **sh)
C.mat('Side', tex=cached('lockpic', 31, light=(), blue=(.36, .62), lines=6), cast=0, **sh); C.mat('Wisp', tex=cached('lockpic', 33, light=(), lines=3), cast=0, **sh); C.mat('WispB', tex=cached('lockpic', 34, light=(), blue=(.45, .85), lines=3), cast=0, **sh); C.mat('Tail', tex=cached('tailpic'), cast=0, **sh); C.mat('Comb', tex=cached('lockpic', 52, base=(37, 37, 60), light=(.50,), lines=3, m=(2, 5), dp=.07, th=.034, root=.1), cast=0, **sh); C.mat('Back', tex=cached('lockpic', 43, light=(), blue=(.22, .75), lines=26, w=1024, edge=0, root=.4), cast=0, **sh); C.mat('BackL', tex=cached('lockpic', 44, light=(), blue=(.22, .75), lines=5), cast=0, **sh); C.mat('BackIn', tex=cached('lockpic', 45, base=(19, 27, 52), light=(), blue=(.16, .70), lines=14, w=512, edge=0), cast=0, **sh); C.mat('Plait', tex=cached('lockpic', 46, light=(), lines=8, edge=.4), cast=0, **sh)
exec(open(HERE + '/head.py').read())
sv = dict(thr=.36, soft=.50, cast=.1); C.mat('Silver', (206, 204, 206), (86, 84, 93), spec=((228, 228, 232), .965), **sv); C.mat('SilverD', (92, 90, 100), (66, 64, 74), cast=0); C.mat('SilverK', (44, 42, 52), (34, 32, 42), cast=0); C.mat('Scale', shade=(104, 102, 112), tex=cached('scalepic'), wrap=True, spec=((226, 226, 230), .975), **sv)
gm = dict(shade=(214, 220, 236), thr=-.2, cast=0); C.mat('Gem', tex=cached('gempic'), **gm); C.mat('GemD', tex=cached('gempic', True), spec=((220, 235, 255), .95), **gm); C.mat('GemS', (84, 170, 236), (60, 136, 214), cast=0); C.mat('Enamel', (44, 70, 150), (32, 48, 112), spec=((200, 220, 255), .95), cast=0); C.mat('Cord', (40, 90, 200), (28, 60, 150), cast=0); C.mat('Silk', shade=(196, 200, 224), tex=cached('silkpic'), cast=0); C.mat('Cloth', shade=(170, 176, 208), tex=cached('clothpic'), cast=.1)
exec(open(HERE + '/hair.py').read())
exec(open(HERE + '/crown.py').read())
exec(open(HERE + '/body.py').read())
exec(open(HERE + '/robe.py').read())
if '--nosword' not in sys.argv: exec(open(HERE + '/sword.py').read())
SW = dict(coat=dict(w=15.5, rel=1.0, air=.22, keep=.55, hang=0), charm=dict(w=10, rel=.8, air=.10, keep=.2, hang=.9), lock=dict(w=13, rel=.86, air=.26, keep=.40, hang=0), long=dict(w=12, rel=.90, air=.24, keep=.80, hang=.30, flow=[34, 52, 64, 70, 74, 76]), cape=dict(w=10, rel=.86, air=.34, keep=.45, hang=0))
for n_, c in R.chains.items(): c['sway'] = SW['long' if n_ in ('tail', 'back') else 'cape' if n_[:4] == 'cape' else c['kind']]
C.extras['warm'] = 0; C.extras['far'] = 0; C.extras['floor'] = 1.05; C.extras['room'] = .1; C.extras['torso'] = [[float(z_), *[float(v) for v in TT(np.array([z_]))[0]]] for z_ in np.arange(-8.4, -2.0, .4)]; C.extras['caps'] = [['thigh_L', 1.45, 1.85], ['thigh_R', 1.45, 1.85], ['shin_L', 1.7, 1.0], ['shin_R', 1.7, 1.0], ['hips', 1.8, 1.8]]
if __name__ == '__main__':
    if '--still' not in sys.argv: import moves; moves.make(C)
    C.glb(OUT + '/nam.glb')
    if '--sizes' in sys.argv:      # which parts are heavy
        import re; from collections import Counter; c = Counter()
        for q in C.parts: c[re.sub(r'[-\d]+.*', '', q['name'])] += len(q['T'])
        print(c.most_common(45))
