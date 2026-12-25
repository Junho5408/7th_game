import sys,re; sys.path.insert(0,'../body'); import tex as TX, numpy as np, math
Z=lambda t:[q[0] for q in t]
def ip(z,X,Y): return float(np.interp(-z,[-q for q in X],Y))
import inspect
src=open('../body/build_body.py').read(); L=src.split('\n'); ns=dict(np=np,math=math)
m=[i for i,l in enumerate(L) if l.startswith('def ip')]; exec('\n'.join(L[m[0]:m[0]+1+next(k for k,l in enumerate(L[m[0]+1:]) if l and not l[0].isspace())]) if m else 'pass',ns); ns.setdefault('ip',ip)
k=next(i for i,l in enumerate(L) if l.startswith('def prof')); exec('\n'.join(L[k:k+2]),ns)
for l in L:
    if l.startswith(('Thw,','Khw,')): exec(l,ns)
TX.torso('torso.png',ns['Thw']); TX.skirt('skirt.png',ns['Khw']); TX.lace('lace.png')
from PIL import Image
# faces: skin moved from cream to the sheet's cool pink
for n in('face','face_noeye','mouth'):
    a=np.asarray(Image.open('raw0/face2.png' if n=='face' else f'raw0/{n}.png').convert('RGB')).astype(float); a*=np.array([254/255,238/233,236/223]); Image.fromarray(np.clip(a,0,255).round().astype('uint8')).save(f'raw/{n}.png')
