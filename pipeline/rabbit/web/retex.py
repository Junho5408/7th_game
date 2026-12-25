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
def lace3():      # three scallops to a tile: a spade, a plain one, a small cut-out
    from PIL import Image,ImageDraw
    a=Image.open(TX.D+'lace.png').convert('RGB'); w,h=a.size; T=Image.new('RGB',(w*3//2,h//1)); d=ImageDraw.Draw(T); d.rectangle([0,0,w*2,h],fill=(252,249,252)); d.rectangle([0,h*.93,w*2,h],fill=(40,36,42)); K=(44,40,48); u=w//2
    X,Y=u*.5,h*.50; r=u*.15; d.polygon([(X,Y+r*1.7),(X-r*1.5,Y-r*.1),(X+r*1.5,Y-r*.1)],fill=K); [d.ellipse([X+q*r*.75-r*.8,Y-r*.85,X+q*r*.75+r*.8,Y+r*.7],fill=K) for q in(-1,1)]; d.polygon([(X,Y-r*.2),(X-r*.5,Y-r*1.5),(X+r*.5,Y-r*1.5)],fill=K)
    X=u*2.5; d.polygon([(X-r,Y-r*.6),(X+r,Y-r*.6),(X,Y+r*.9)],fill=K); T.save(TX.D+'lace.png')
lace3()
from PIL import Image
# faces: skin moved from cream to the sheet's cool pink
for n in('face','face_noeye','mouth'):
    a=np.asarray(Image.open('raw0/face2.png' if n=='face' else f'raw0/{n}.png').convert('RGB')).astype(float); a*=np.array([254/255,238/233,236/223]); Image.fromarray(np.clip(a,0,255).round().astype('uint8')).save(f'raw/{n}.png')
