# the braid over her ear, re-plaited after the film: five long plump lobes a side, a red crescent along the lower edge of each lower one,
# and two red ribbons that come down from the parting and run into it
import numpy as np, re
from mathutils import Vector
from mathutils.bvhtree import BVHTree
nrm=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-9)
def spline(P,n):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.5)]; Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); k=np.r_[2*d[0]-d[1],d,2*d[-1]-d[-2]]; out=[]
    for t in np.linspace(0,d[-1],n):
        i=min(max(np.searchsorted(d,t,side='right')-1,0),len(P)-2); h=d[i+1]-d[i]; u=(t-d[i])/h; a,b=Q[i+1],Q[i+2]; ma=(Q[i+2]-Q[i])/(k[i+2]-k[i])*h; mb=(Q[i+3]-Q[i+1])/(k[i+3]-k[i+1])*h
        out.append((2*u**3-3*u**2+1)*a+(u**3-2*u**2+u)*ma+(3*u**2-2*u**3)*b+(u**3-u**2)*mb)
    return np.array(out)
def apply(O):
    old={o['name']:o for o in O if o['name'].startswith('TopBraid') or o['name']=='RedLeaf'}; tw,tr=old['TopBraid_4'],old['TopBraid_4r']
    mid=[(old[f'TopBraid_{2*i}']['pos'].mean(0)+old[f'TopBraid_{2*i+1}']['pos'].mean(0))/2 for i in range(8)]; O[:]=[o for o in O if o['name'] not in old]
    hw=tw['W'][0]; vs=[];fs=[];k=0
    for o in O:
        if o['slots'][0]=='Hair' and not o['morph'] and np.ptp(o['W'][:,hw.argmax()])<1e-3 and o['W'][0,hw.argmax()]>.99: vs+=map(tuple,o['pos'].tolist()); fs+=[tuple(t) for t in (np.asarray(o['tri'])+k).tolist()]; k+=len(o['pos'])
    bv=BVHTree.FromPolygons(vs,fs); C=np.array([0,.25,1.2])
    def lay(p,h): d=nrm(np.array(p,float)-C); q=bv.ray_cast(Vector(C+d*9),Vector(-d),12)[0]; return np.array(q)+d*h
    def tube(name,Q,w,th,prof,o,red=False,n=16,K=12,ol=.010):
        P=spline(Q,n); T=np.gradient(P,axis=0); W=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(prof)),prof); V=[];N=[];U=[];oo=np.broadcast_to(o,(n,3)) if np.ndim(o)==1 else np.array([np.array([np.interp(i/(n-1),np.linspace(0,1,len(o)),np.array(o)[:,c]) for c in range(3)]) for i in range(n)])
        for i in range(n):
            t=nrm(T[i]); a=nrm(oo[i]-t*np.dot(oo[i],t)); b=np.cross(t,a)
            for j in range(K): g=2*np.pi*j/K; c,s=np.cos(g),np.sin(g); V.append(P[i]+b*c*w*W[i]+a*s*th*W[i]); N.append(nrm(b*c/w+a*s/th)); U.append((c*w*W[i],i/n))
        F=[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K) for i in range(n-1) for j in range(K)]+[(i*K+j,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(n-1) for j in range(K)]; V=np.array(V);N=np.array(N);F=np.array(F)
        a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]
        if (np.cross(b-a,c-a)*N[F[:,0]]).sum()<0: F=F[:,::-1]
        s=tr if red else tw; m=len(V); uv=np.array(U)+s['uv'].mean(0)+np.array([.37*len(O)%7,0])
        O.append(dict(s,name=name,rest=V.copy(),pos=V,nrm=N,uv=uv,W=np.tile(s['W'][0],(m,1)),mat=np.zeros(m,int),ol=N*ol*np.minimum(1,np.repeat(W,K)*4)[:,None],tri=F,morph={},line=True))
    c=np.array(mid); c=np.vstack([c[0]*1.55-c[1]*.55,c]); R=spline(c,101); T=np.gradient(R,axis=0); n=5; L=np.linalg.norm(np.diff(R,axis=0),axis=1).sum()/n
    for j in range(n):
        for low in(0,1):
            i=int(round(min(1,(j+.25+.5*low)/n)*100)); p=R[i]; t=nrm(T[i]); o=nrm(p-C); o=nrm(o-t*np.dot(o,t)); b=np.cross(t,o); b=b*(-1 if b[2]>0 else 1); b=b*(1 if low else -1); f=.200*(1-.07*j)
            q=[p+b*f*.70-t*L*.72,p+b*f*.98-t*L*.12+o*f*.22,p+b*f*.60+t*L*.44+o*f*.38,p-b*f*.30+t*L*.86+o*f*.10]; tube(f'TopBraid_{2*j+low}',q,f*.70,f*.58,[.03,.62,.98,1,.74,.36,.03],o)
            if low: tube(f'TopBraid_{2*j+low}r',[z+b*f*g+o*f*h for z,g,h in zip(q,(.05,.30,.34,.05),(.25,.42,.42,.30))],f*.40,f*.30,[.02,.40,.90,1,.70,.30,.02],o,True,ol=.004)
    a=R[2]; t=nrm(T[2]); d=nrm(a-C)
    for nm,Q,w,h in(('RibbonLow',[(.62,-1.45,2.92),(.88,-1.42,2.66),(1.10,-1.36,2.40)],.070,.17),('RibbonTop',[(.72,-.62,3.10),(1.08,-.72,2.84),(1.34,-.84,2.50)],.075,.13)):
        end=R[9] if nm=='RibbonLow' else R[20]; e=[lay(q,h) for q in Q]+([end+nrm(end-C)*.24] if nm=='RibbonLow' else [end+nrm(end-C)*.26,R[34]+nrm(R[34]-C)*.20]); print(nm,np.round(e,2).tolist()); tube(nm,e,w,.05,[.02,.30,.75,1,.85,.04],[nrm(q-C) for q in e],True,n=22,ol=.006)
    print('braid: replaced',len(old),'pieces; lobe length',round(float(L),3))
