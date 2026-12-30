"""The face of the white-hat lady as it stands in her finished model, saved to ladyface.npz: the Namgung swordswoman starts from it.
python pipeline/nam/base.py   (only needed again when the lady's face changes)"""
import sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(os.path.dirname(HERE), 'lady'); sys.path[:0] = [L, os.path.dirname(HERE)]; sys.argv = ['build.py', '--still']
src = open(L + '/build.py').read(); g = {'__name__': 'face', '__file__': L + '/build.py'}; exec(compile(src[:src.index("exec(open(HERE + '/body.py').read())")], L + '/build.py', 'exec'), g)
P = next(q for q in g['C'].parts if q['name'] == 'Face')['P'].reshape(g['nv'], g['nu'], 3); np.savez_compressed(HERE + '/ladyface.npz', P=P.astype('f4')); print(P.shape)
