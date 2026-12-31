"""The face of the Namgung swordswoman as it stands, saved to namface.npz: the daughter of the Tang clan keeps its shape and its nose.
python pipeline/dang/base.py   (only needed again when that face changes)"""
import sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'nam')); import shape
P = shape.face(); np.savez_compressed(HERE + '/namface.npz', P=P.astype('f4')); print(P.shape)
