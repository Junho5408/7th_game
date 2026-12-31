"""Measures of the daughter of the Tang clan (an original character). Skull, neck and helpers are the Namgung swordswoman's; what differs stands here."""
import os, sys, importlib.util; HERE = os.path.dirname(os.path.abspath(__file__)); PIPE = os.path.dirname(HERE); sys.path.insert(0, PIPE)
def borrow(name):
    """A file of the Namgung swordswoman under a name of its own, since both characters have a shape.py and a paint.py."""
    k = 'nam_' + name
    if k not in sys.modules: q = importlib.util.spec_from_file_location(k, f'{PIPE}/nam/{name}.py'); m = importlib.util.module_from_spec(q); sys.modules[k] = m; q.loader.exec_module(m)
    return sys.modules[k]
globals().update({k: v for k, v in vars(borrow('shape')).items() if k[:2] != '__' and k != 'HERE'})
# head turntable: front view frame 224, 145 px a unit in height, 133 in width (the drawing is narrower than the face she keeps)
tx = lambda px: (np.asarray(px, float) - 362) / 133; tz = lambda py: .182 - (np.asarray(py, float) - 627) / 145
def face(): return np.load(HERE + '/namface.npz')['P'].astype(float)
# all of this is read off the mean of both eyes, the roll of the head taken out
EYE = dict(top=[(.29, .16), (.33, .30), (.42, .43), (.52, .480), (.70, .500), (.85, .510), (1.0, .510), (1.12, .495), (1.24, .445), (1.34, .40)], low=[(.29, .12), (.36, .13), (.45, .115), (.55, .075), (.64, .040), (.74, .022), (.84, .018), (.94, .022), (1.04, .060), (1.13, .135), (1.22, .25), (1.34, .33)],      # wide enough to take the painted lashes and the crease in when the lids close
    brow=[(.26, .535), (.33, .572), (.42, .594), (.55, .625), (.70, .654), (.85, .676), (.97, .687), (1.07, .693), (1.17, .683)], span=(.26, 1.17), thick=.039, mouth=-.855)
# closed eyes: a heavier line that hangs lower than hers
LOOK = dict(LOOK, blink=([(.36, .182), (.43, .192), (.58, .204), (.80, .212), (.995, .232), (1.12, .272), (1.24, .325)], [(.36, .176), (.43, .160), (.58, .132), (.80, .108), (.967, .126), (1.10, .200), (1.24, .318)]))
BROW = dict(BROW, angry=[(.27, .385), (.40, .435), (.556, .492), (.75, .562), (.912, .618), (1.06, .660), (1.17, .684)])
GREEN, BLACK = (27, 70, 60), (29, 29, 31)
# the overskirt by height: half width, front, back
SK = borrow('shape').SK = table([(-8.5, 1.98, -2.10, 1.56), (-9.1, 2.12, -2.16, 1.70), (-10, 2.42, -2.05, 1.92), (-11, 2.72, -1.86, 2.14), (-13, 3.26, -1.62, 2.55), (-16, 4.05, -1.45, 3.20), (-20, 4.95, -1.40, 3.95), (-24, 5.72, -1.46, 4.80), (-28.4, 6.55, -1.55, 5.55)])
