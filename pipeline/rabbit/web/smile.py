# smiling eyes, measured on the close-up at 113 s: a shallow heavy arc, thickest two thirds out, lashes flicking up at the outer end, a thin crease above
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ex=lambda a:.77+a*1.03
ARC=[(-.40,-.120),(-.30,-.050),(-.15,.015),(.02,.055),(.20,.072),(.36,.052),(.50,-.005)]   # centre line
TH=[(-.40,.022),(-.25,.062),(-.05,.092),(.15,.116),(.32,.122),(.44,.092),(.50,.040)]        # thickness
CRE=[(-.20,.125),(-.05,.172),(.12,.200),(.30,.194),(.44,.150)]
FLICK=[((.34,.075),(.455,.040),(.560,.150)),((.42,.050),(.500,.005),(.640,.075)),((.24,.095),(.33,.085),(.425,.165))]   # root, root, tip
def sm(p,t):
    p=np.array(p); x,y=p[:,0],p[:,1]; c=np.polyfit(x,y,min(4,len(x)-1)); return np.polyval(c,t)
def apply(O):
    F=[o for o in O if o['name']=='Face'][0]; bv=BVHTree.FromPolygons([tuple(v) for v in F['pos'].tolist()],[tuple(t) for t in F['tri'].tolist()])
    def on(sd,a,z,off):
        x=sd*ex(a); h=bv.ray_cast(Vector((sd*min(abs(x),1.25),-5,z)),Vector((0,1,0)))[0]; return (x,h.y-off,z)
    for o in O:
        if not o['name'].startswith('Lash'): continue
        sd=-1 if o['name'].endswith('-1') else 1; P=o['pos']; T=np.linspace(-.40,.50,24); z=sm(ARC,T); w=np.maximum(sm(TH,T),.012)/2; w=np.interp(T,*np.array(TH).T)/2*.5+w*.5; w=np.convolve(np.pad(w,2,mode='edge'),np.ones(5)/5,'valid')
        joy=np.array([on(sd,t,zz+s*ww,off) for t,zz,ww in zip(T,z,w) for s,off in((1,-.006),(1,.050),(-1,.050),(-1,-.006))])
        new=[];tri=[];b=len(P)
        for a,c,tip in FLICK:
            i=b+len(new); new+=[on(sd,*a,.047),on(sd,*c,.047),on(sd,*tip,.050)]; tri.append((i,i+1,i+2))
        C=np.linspace(-.20,.44,14); cz=sm(CRE,C); cw=.013*np.sin(np.linspace(.25,np.pi-.25,14)); i=b+len(new)
        for t,zz,ww in zip(C,cz,cw): new+=[on(sd,t,zz+ww,.030),on(sd,t,zz-ww,.030)]
        for k in range(13): q=i+2*k; tri+=[(q,q+1,q+2),(q+1,q+3,q+2)]
        new=np.array(new); m=len(new); park=P.mean(0)+np.array([0,.25,0])   # folded away inside the head until she smiles
        ext=lambda v,r=None:np.concatenate([v,np.repeat(v[:1] if r is None else np.asarray(r)[None],m,0)])
        dj=np.concatenate([joy-P,new-park]); bl=o['morph']['blink']; o['pos']=ext(P,park)
        for k in('uv','W','mat','ol'): o[k]=ext(o[k])
        nj=np.array([[sd*.25*max(0,t)*2,-1,.1] for t in T for _ in range(4)]); nj/=np.linalg.norm(nj,axis=1,keepdims=True); n0=o['nrm']; o['nrm']=ext(n0,(0,-.995,.1))   # flat, so the glowing edge leaves the lines dark
        if o['rest'] is not None: o['rest']=ext(o['rest'],park)
        z0=np.zeros((m,3)); o['morph']={'blink':(np.concatenate([bl[0],z0]),np.concatenate([bl[1],z0])),'joy':(dj,np.concatenate([nj-n0,z0]))}
        o['tri']=np.concatenate([o['tri'],np.array(tri,int)])
