# side views of the rabbit: sleeve halves with their own paint, round shoulder windows, longer hands, checks, bows
import numpy as np, math, re
from scipy.spatial import cKDTree
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
nrm=lambda v:np.asarray(v,float)/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def tree(os_):
    V=[];F=[];k=0
    for o in os_: V+=map(tuple,o['pos'].tolist()); F+=[tuple(t) for t in (np.asarray(o['tri'])+k).tolist()]; k+=len(o['pos'])
    return BVHTree.FromPolygons(V,F)
def halves(o):
    # the two skins of a sleeve only meet along the top fold: which vertices belong to the outer (back) one
    T=np.asarray(o['tri']); P=np.round(o['pos'],4); _,g=np.unique(np.c_[P,np.round(o['uv'],4)],axis=0,return_inverse=True); g=g.ravel(); top=o['uv'][:,1]>.9995; n=g.max()+1; par=list(range(n))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for t in T:
        q=[g[i] for i in t if not top[i]]
        for a,b in zip(q,q[1:]): par[f(a)]=f(b)
    r=np.array([f(a) for a in g]); y={}
    for k in np.unique(r[~top]): m=(r==k)&~top; y[k]=(m.sum(),o['pos'][m][:,1].mean())
    big=sorted(y,key=lambda k:-y[k][0])[:2]; back=max(big,key=lambda k:y[k][1]); low=o['uv'][:,1]<.9995
    A=o['pos'][r==back]; B=o['pos'][np.isin(r,[k for k in big if k!=back])]; da,db=cKDTree(A).query(o['pos'])[0],cKDTree(B).query(o['pos'])[0]
    return np.where(r==back,1,np.where(top,-1,(da<db).astype(int)))
def cuffs(O,old,verbose=True):
    # far rim of the cuff hides behind the near one from the front; from the side the opening narrows below the hand and the hanging edge bows out
    for s in(1,-1):
        L=old[f'CuffLace{s}']; m=abs(L['uv'][:,1])<.01; p=L['pos'][m]; u=L['uv'][m][:,0]; q=np.argsort(u); base=np.stack([np.interp(L['uv'][:,0],u[q],p[q][:,c]) for c in range(3)],1); L['pos']=base+(L['pos']-base)*1.28
        p=p[q]; k=p[:,2].argmax(); a,b=p[:k+1],p[k:]; a,b=(a,b) if a[len(a)//2,1]<b[len(b)//2,1] else (b,a)
        f=lambda e:(lambda z:[np.interp(z,e[np.argsort(e[:,2]),2],e[np.argsort(e[:,2]),c]) for c in(0,1)]); F,B=f(a),f(b); S=old[f'Sleeve{s}']['pos'].copy(); zs=np.arange(-12.4,-4,.2); ym=np.array([S[abs(S[:,2]-z)<.2,1].max() if (abs(S[:,2]-z)<.2).any() else np.nan for z in zs]); ok=~np.isnan(ym)
        for o in O:
            if o['name'] not in(f'Sleeve{s}',f'Lining{s}',f'CuffLace{s}'): continue
            P=o['pos'].copy(); z=P[:,2]; fx,fy=F(z); bx,by=B(z); t=np.clip((P[:,1]-fy)/np.maximum(by-fy,.25),0,1.1); near=np.clip((P[:,0]*s-(np.minimum(fx*s,bx*s)-1.6))/1.2,0,1); ramp=np.clip((-7.6-z)/.8,0,1)
            P[:,0]-=(bx-fx+s*.06)*t*near*ramp; P[:,0]-=(s*.20*t*near*ramp if 'Lace' in o['name'] else 0); P[:,1]+=(1-np.clip(t,0,1))*np.maximum(by-fy,0)*.50*near*np.clip((-8.3-z)/1.5,0,1)
            wt=np.clip((P[:,1]-by)/np.maximum(np.interp(z,zs[ok],ym[ok])-by,.4),0,1); P[:,1]+=wt*np.interp(z,[-12.2,-11.9,-11.07,-9.94,-8.0,-6.1,-5],[0,.25,.85,1.15,.75,.2,0]); o['pos']=P
        if f'PipeSl{s}' in old: o=old[f'PipeSl{s}']; P=o['pos'].reshape(-1,6,3); c=P.mean(1,keepdims=True); P=c+(P-c)*.5; P[...,1]+=np.interp(c[...,2],[-12.2,-11.9,-11.07,-9.94,-8.0,-6.1,-5],[0,.25,.85,1.15,.75,.2,0]); o['pos']=P.reshape(-1,3); o['slots']=['Silver','OL_Dark']; o['ol']=o['ol']*.5
def split(O,M):
    # back skin gets its own picture
    for s,m in((1,'SleeveRed'),(-1,'SleeveBlack')):
        o=next(o for o in O if o['name']==f'Sleeve{s}'); h=halves(o); T=np.asarray(o['tri']); c=np.where(h[T]==-1,np.nan,h[T]); back=np.nanmean(c,axis=1)>.5; b=dict(o); b['name']=f'SleeveBack{s}'; b['tri']=T[back]; o['tri']=T[~back]; b['slots']=[m+'B' if q==m else q for q in o['slots']]; O.append(b)
        M[m+'B']=dict(M[m],name=m+'B',tex=('sl_r2.png' if s>0 else 'sl_b2.png'))
def windows(O,old):
    # round opening over the shoulder with a small point at the ring (circle and ring measured in the side views)
    cy,cz=.50,-2.92
    for s in(1,-1):
        E=old[f'YokeEdge{s}']['pos'].reshape(-1,6,3).mean(1); th=np.arctan2(E[:,1]-cy,-(E[:,2]-cz)); r=np.hypot(E[:,1]-cy,E[:,2]-cz); q=np.argsort(th); th,r=th[q],r[q]; tt=np.r_[th-2*np.pi,th,th+2*np.pi]; rr=np.r_[r,r,r]; arm=tree([old[f'Arm{s}']])
        for o in O:
            if o['name'] not in(f'Yoke{s}0',f'Yoke{s}1',f'YokeEdge{s}',f'YokeRing{s}'): continue
            P=o['pos'].copy(); ring='Ring' in o['name']; edge='Edge' in o['name']; X=P.mean(0,keepdims=True) if ring else np.repeat(P.reshape(-1,6,3).mean(1),6,0) if edge else P; a=np.arctan2(X[:,1]-cy,-(X[:,2]-cz)); d=np.hypot(X[:,1]-cy,X[:,2]-cz); ro=np.interp(a,tt,rr); w=np.maximum(.575,.72*np.clip(1-abs(a)/1.5,0,1)**.55); w=np.where(abs(a)<.75,np.maximum(.575,.575+.13*(1-abs(a)/.75)),.575)
            dr=(w-d) if edge else (w-ro)*np.exp(-np.maximum(0,d-ro)/.40); n=np.c_[np.zeros(len(a)),np.sin(a),-np.cos(a)]; mv=n*dr[:,None]; Q=X+mv
            for i in range(len(Q)):
                if d[i]-ro[i]>.7: continue
                h=arm.ray_cast(Vector((s*9,Q[i,1],Q[i,2])),Vector((-s,0,0)),9)[0]
                if h is not None: x=max(Q[i,0]*s,h.x*s+.045+(0 if ring else 0)); Q[i,0]=s*x
            o['pos']=P+(Q-X)
def frill(O,old):
    # the collar's lace turns edge-on to the side: it stands out sideways, not forward
    for s in(1,-1):
        o=old[f'CollarFrill{s}']; P=o['pos'].copy(); n=len(P)//3; B=P[:n]; k=np.r_[np.zeros(n),np.ones(n)*.57,np.ones(n)]; b=np.tile(B,(3,1)); front=np.clip((.55-b[:,1])/.5,0,1); top=np.clip((b[:,2]+2.75)/.35,0,1)*np.clip(1-abs(b[:,1]-.3)/1.1,0,1)
        P[:,1]=b[:,1]+(P[:,1]-b[:,1])*(1-.92*front); P[:,1]-=front*.07*(1-top); P[:,2]=b[:,2]+(P[:,2]-b[:,2])*(1-.70*top); o['pos']=P
def hands(O,D,k2=.30):
    # a little more forearm: the hand slides out along it
    for s in'LR':
        a,b=[np.array([D['rest'][n+s][i][3] for i in range(3)]) for n in('forearm.','hand.')]; d=nrm(b-a)*k2; B=D['bones']; fam=[i for i,q in enumerate(B) if q=='hand.'+s or re.match(r'(finger|thumb)',q) and q.endswith('.'+s)]
        for o in O:
            if not o['name'].startswith(('Hm','Prop')): w=o['W'][:,fam].sum(1); o['pos']=o['pos']+d*w[:,None]
        t,q=D['rel']['hand.'+s]; t=list(t); t[1]+=k2; D['rel']['hand.'+s]=(t,q)
        for i in fam:
            for j in range(3): D['rest'][B[i]][j][3]+=d[j]
def decal(O,src,P,mat,bv,W,name,off=.014,az=0,n=5):
    # a polygon with four corners given in the front view (x,z), laid on whatever cloth is there
    P=np.array(P,float); V=[];N=[]
    for i in range(n):
        for j in range(n):
            u,v=i/(n-1),j/(n-1); x,z=(P[0]*(1-u)+P[1]*u)*(1-v)+(P[3]*(1-u)+P[2]*u)*v; h=bv.ray_cast(Vector((x,-9,z)),Vector((0,1,0)),12)
            if h[0] is None: return False
            m=np.array(h[1]); m=m if m[1]<0 else -m; V.append(np.array(h[0])+m*off); N.append(m)
    V=np.array(V);N=np.array(N); T=[]
    for i in range(n-1):
        for j in range(n-1): a,b,c,d=i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j; T+=[(a,b,c),(a,c,d)]
    T=np.array(T); a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]
    if (np.cross(b-a,c-a)*N[T[:,0]]).sum()<0: T=T[:,::-1]
    O.append(dict(src,name=name,rest=None,pos=V,nrm=N,uv=np.zeros((len(V),2)),W=W(V),mat=np.zeros(len(V),int),slots=[mat],ol=N*0,tri=T,morph={},line=False)); return True
def checks(O,old):
    y=[old['Yoke10']]; bv=tree(y); t=cKDTree(y[0]['pos']); W=lambda V:y[0]['W'][t.query(V)[1]]; e1,e2=np.array([18.,10.5]),np.array([-9.5,17.5]); k=0
    for i in range(-7,3):
        for j in range(-5,6):
            c=np.array([596.,440.])+e1*i+e2*j
            if (i+j)%2 or c[0]<548 or c[1]>520: continue
            Q=[c+(-e1-e2)*.5,c+(e1-e2)*.5,c+(e1+e2)*.5,c+(-e1+e2)*.5]; k+=decal(O,y[0],[((q[0]-465)/46.8,(735-q[1])/46.8-10.26) for q in Q],'Check',bv,W,f'YokeCheck{i}_{j}')
    print('checks on the yoke',k)
def bows(O,old):
    c=old['HemKnot']['pos'].mean(0); out=np.array([.12,.17,-.26])
    for o in O:
        n=o['name']
        if n.startswith(('HemBow','HemKnot')): o['pos']=(o['pos']-c)*(1.22 if 'Bow' in n else 1.1)+c+out; o['slots']=['White','OL_Cloth']; o['ol']=nrm(o['nrm'])*.014; o['line']=True
        if n.startswith('HemTail'): o['pos']=(o['pos']-c)*[1.35,1.35,1]+c+out*[1,1,0]; o['slots']=['White','OL_Cloth']
    c=old['CuffKnot']['pos'].mean(0); src=[o for o in O if o['name'].startswith('CuffBow') and 'Tail' not in o['name']]; bv=None
    for o in O:
        if o['name'].startswith(('CuffBow','CuffKnot')):
            t='Tail' in o['name']; o['pos']=(o['pos']-c)*([1.0,1.0,.9] if t else [1.0,1.22,1.2])+c+np.array([.05,.22,.06]); o['slots']=['White','OL_Cloth'] if len(o['slots'])>1 else ['White']
    # dark folds on the two loops
    for o in src:
        P=o['pos']; k=c+np.array([.05,.22,.06]); e=P[abs(P[:,1]-k[1]).argmax()]; v=e-k; r=len(P)//8
        for j,a in enumerate((.42,.60,.78)):
            m=np.array([k+v*a+np.array([.02,0,0])]); T=cKDTree(P); q=P[abs((P-k)@nrm(v)-a*np.linalg.norm(v))<.06]
            if len(q)<4: continue
            lo,hi=q[q[:,2].argmin()],q[q[:,2].argmax()]; out=np.array([.030,0,0]); L=[lo*(1-t_)+hi*t_ for t_ in np.linspace(.08,.92,5)]; L=[P[(np.linalg.norm((P-p)[:,1:],axis=1)-(P[:,0])*.2).argmin()]*[1,0,0]+p*[0,1,1]+out for p in L]; w=nrm(v)*.022; V=np.array([x for p in L for x in(p-w,p+w)]); F=np.array([(2*i,2*i+1,2*i+3) for i in range(4)]+[(2*i,2*i+3,2*i+2) for i in range(4)]); N=np.tile([.95,0,.3],(len(V),1)); a_,b_,c_=V[F[:,0]],V[F[:,1]],V[F[:,2]]
            if (np.cross(b_-a_,c_-a_)*N[F[:,0]]).sum()<0: F=F[:,::-1]
            O.append(dict(o,name=o['name']+f'Fold{j}',rest=None,pos=V,nrm=nrm(N),uv=np.zeros((len(V),2)),W=np.tile(o['W'][0],(len(V),1)),mat=np.zeros(len(V),int),slots=['OL_Flat'],ol=N*0,tri=F,morph={},line=False))
def plait(O,old):
    # the red plait sits a finger lower, with thin strokes and one straight spike into it
    C=np.array([0,.25,1.2]); th=.15; c,s=math.cos(th),math.sin(th); R=np.array([[c,0,s],[0,1,0],[-s,0,c]]); O[:]=[o for o in O if o['name'] not in('RibbonLow','RibbonTop')]; hair=tree([o for o in O if o['slots'][0]=='Hair' and not o['name'].startswith(('Tail','Braid','Top'))])
    for o in O:
        if re.match(r'TopBraid_\d+r?$',o['name']):
            P=(o['pos']-C)@R.T+C; o['nrm']=o['nrm']@R.T; o['ol']=o['ol']@R.T
            if o['name'].endswith('r'): q=P.reshape(-1,12,3); a=q.mean(1,keepdims=True); P=(a+(q-a)*1.05).reshape(-1,3)
            o['pos']=P
    r=next(o for o in O if re.match(r'TopBraid_\d+r$',o['name'])); L=[]
    for t in np.linspace(0,1,12):
        y,z=-.56-.04*t,2.52-1.22*t; h=hair.ray_cast(Vector((9,y,z)),Vector((-1,0,0)),12)[0]; L.append(np.array([h.x+.05,y,z]))
    L=np.array(L); w=np.interp(np.linspace(0,1,12),[0,.3,.7,1],[.004,.045,.075,.05]); a=np.linspace(0,2*np.pi,9)[:-1]; V=[];N=[]
    for p,q in zip(L,w):
        for g in a: V.append(p+np.array([.03*math.sin(g),q*math.cos(g),0])); N.append([math.sin(g)+.4,math.cos(g)*.4,.1])
    F=[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8) for i in range(11) for j in range(8)]+[(i*8+j,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(11) for j in range(8)]; V=np.array(V);N=nrm(np.array(N));F=np.array(F); a_,b_,c_=V[F[:,0]],V[F[:,1]],V[F[:,2]]
    if (np.cross(b_-a_,c_-a_)*N[F[:,0]]).sum()<0: F=F[:,::-1]
    O.append(dict(r,name='RedSpike',rest=V.copy(),pos=V,nrm=N,uv=np.zeros((len(V),2)),W=np.tile(r['W'][0],(len(V),1)),mat=np.zeros(len(V),int),ol=N*.004,tri=F,morph={},line=True))
def chin(O):
    for o in O:
        if o['name']!='Face': continue
        P=o['pos']; b=P[:,2].min(); w=np.exp(-(abs(P[:,0])/.46)**1.5)*np.clip((b+.55-P[:,2])/.55,0,1)**1.1*np.clip((-.3-P[:,1])/.5,0,1); P=P.copy(); P[:,2]-=.095*w; o['pos']=P; print('chin',b.round(2))

from scipy.spatial import cKDTree as tree_
def curve(P,n):
    from scipy.interpolate import PchipInterpolator as I
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return np.stack([I(d,P[:,k])(np.linspace(0,d[-1],n)) for k in range(3)],1)
def tails(O):
    # side view: the tails keep clear of the sleeves and end in a narrower sweep further back
    for s in(1,-1):
        T=[o for o in O if re.match(rf'Tail(Split|Thin)?{s}[_0-9]',o['name'])]; P=np.vstack([o['pos'] for o in T]); zs=np.arange(-15,3,.25); lo=[];hi=[]
        for z in zs: y=P[abs(P[:,2]-z)<.25,1]; lo.append(np.percentile(y,2) if len(y)>8 else np.nan); hi.append(np.percentile(y,98) if len(y)>8 else np.nan)
        lo,hi=np.array(lo),np.array(hi); ok=~np.isnan(lo); from_=lambda a:np.interp(np.arange(len(a)),np.where(ok)[0],a[ok]); lo,hi=from_(lo),from_(hi); k=np.ones(5)/5; sm=lambda a:np.convolve(np.pad(a,2,mode='edge'),k,'valid'); lo,hi=sm(lo),sm(hi)
        for o in T:
            p=o['pos'].copy(); z=p[:,2]; a,b=np.interp(z,zs,lo),np.interp(z,zs,hi); want=np.interp(z,[-14,-12,-9.6,-7.6,-5.6,-3.5],[7.2,6.8,6.2,5.0,3.3,1.9]); a2=np.maximum(a,want); b2=np.maximum(b+.35*np.clip((-5-z)/3,0,1),a2+.9); f=np.clip((-3.5-z)/2,0,1); y=a2+(p[:,1]-a)*(b2-a2)/np.maximum(b-a,.3); p[:,1]=p[:,1]*(1-f)+y*f; o['pos']=p
        print('tails',s,np.c_[zs,lo,hi][8:60:8].round(1).tolist())
def tube(O,src,name,Q,w,mat,W,close=False,ol=.010,K=8,flat=1.):
    Q=np.asarray(Q,float); n=len(Q); T=nrm(np.gradient(Q,axis=0)); w=np.broadcast_to(w,n); V=[];N=[]
    for i in range(n):
        a=np.array([0,0,1.]) if abs(T[i][2])<.9 else np.array([0,1.,0]); a=nrm(a-T[i]*a.dot(T[i])); b=np.cross(T[i],a)
        for g in np.linspace(0,2*np.pi,K,endpoint=False): d=a*math.cos(g)+b*math.sin(g)*flat; V.append(Q[i]+d*w[i]); N.append(nrm(d))
    V=np.array(V);N=np.array(N); F=np.array([(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K) for i in range(n-1) for j in range(K)]+[(i*K+j,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(n-1) for j in range(K)]); a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]
    if (np.cross(b-a,c-a)*N[F[:,0]]).sum()<0: F=F[:,::-1]
    O.append(dict(src,name=name,rest=V.copy() if src['rest'] is not None else None,pos=V,nrm=N,uv=np.zeros((len(V),2)),W=np.tile(W,(len(V),1)),mat=np.zeros(len(V),int),slots=mat,ol=N*ol,tri=F,morph={},line=len(mat)>1)); return O[-1]
def tidy(O,old):
    k=old['CuffKnot']; c=k['pos'].mean(0); W=old['CuffBow1']['W'].mean(0)
    for j,(a,b,t) in enumerate(((1.02,.20,.20),(.86,.15,-.12))):   # two open ribbon loops standing out from the clip
        q=np.linspace(-2.7,2.7,26); R=np.c_[a*.5+a*.5*np.cos(q),b*np.sin(q)]; ct,st=math.cos(t),math.sin(t); tube(O,k,f'CuffLoop{j}',[c+np.array([.05+.62*(x*ct-z*st),.04*j+.78*(x*ct-z*st),x*st+z*ct+.02]) for x,z in R],.036,['Silver','OL_Dark'],W)
    o=old['HipStrap']; T=np.asarray(o['tri']); o['tri']=T[o['pos'][T].mean(1)[:,1]>-.25]
    for n in('PlushHatBrim','PlushHatTop','PlushHatBand'): old[n]['pos'][:,2]-=.17
    for s in(1,-1):    # the lace runs on under the two points at the back
        o=old[f'CollarFrill{s}']; P=o['pos'].copy(); n=len(P)//3; b=np.tile(P[:n],(3,1)); r=np.repeat([0,.57,1],n); f=np.clip((-4.55-b[:,2])/.35,0,1)*(b[:,1]>.35); P[:,2]-=f*r*.42; P[:,1]+=f*r*.05; o['pos']=P
def bangs(O,old):
    # short tips that fill the two gaps over the brows
    F=old['Fringe']; W=F['W'].mean(0)
    for j,(x0,x1,zt,w) in enumerate(((-.93,-1.00,.24,.17),(-.74,-.76,.34,.12),(.90,.95,.24,.17),(.70,.72,.33,.12))):
        P=F['pos']; Q=[]
        for t in np.linspace(0,1,12):
            x=x0+(x1-x0)*t; z=1.30+(zt-1.30)*t; m=(abs(P[:,0]-x)<.14)&(abs(P[:,2]-max(z,.55))<.22); Q.append((x,(np.percentile(P[m,1],30) if m.any() else -1.6)+.02,z))
        Q=np.array(Q); Q[:,1]=np.polyval(np.polyfit(Q[:,2],Q[:,1],2),Q[:,2]); o=tube(O,F,f'FringeFill{j}',Q,w*np.interp(np.linspace(0,1,12),[0,.5,.85,1],[.8,1,.8,.25]),F['slots'],W,ol=.010,K=10,flat=.35); o['uv']=np.c_[np.tile(np.cos(np.linspace(0,2*np.pi,10,endpoint=False))*w,12)+11.3*j+5,np.repeat(np.linspace(0,1,12),10)]
def loops(O,old):
    # beside the ear the locks cross and leave a small dark opening
    F=old['LockC-1']; W=F['W'].mean(0); H=tree([o for o in O if o['slots'][0]=='Hair' and not o['name'].startswith(('Tail','Braid','Top'))])
    X=lambda px:(460-px)/46.8; Z=lambda py:(735-py)/46.8-10.26
    def lay(P,h):
        P=np.array(P,float); t=np.linspace(0,len(P)-1,26); from scipy.interpolate import CubicSpline; C=CubicSpline(range(len(P)),P)(t); out=[]
        for a,b in C: q=H.ray_cast(Vector((-9,X(a),Z(b))),Vector((1,0,0)),12)[0]; out.append((min(q.x if q else -1.5,-1.35)-h,X(a),Z(b)))
        out=np.array(out); out[:,0]=np.convolve(np.pad(out[:,0],3,mode='edge'),np.ones(7)/7,'valid'); return out
    for j,(P,w,h) in enumerate((([(476,196),(460,216),(446,240),(438,262),(441,282),(452,296)],.10,.02),([(468,186),(482,214),(480,244),(464,272),(444,296),(430,318)],.105,.05))):
        Q=lay(P,h); o=tube(O,F,f'SideLoop{j}',Q,w*np.interp(np.linspace(0,1,26),[0,.35,.8,1],[.05,1,.8,.1]),F['slots'],W,ol=.012,K=10); o['uv']=np.c_[np.tile(np.cos(np.linspace(0,2*np.pi,10,endpoint=False))*w,26)+3.7*j+21,np.repeat(np.linspace(0,1,26),10)]
    Q=lay([(474,210),(467,228),(459,248),(453,264),(449,277)],.0); o=tube(O,F,'SideGap',Q,np.interp(np.linspace(0,1,26),[0,.35,.7,.9,1],[.02,.10,.19,.15,.03]),['HairGap'],W,ol=0,K=10,flat=.2)

def slot(O,old):
    # loose strands fill the gap between the hat's chain and the side hair
    F=old['LockC-1']; W=F['W'].mean(0)
    for j,(P,w) in enumerate((([(-1.55,-.42,1.62),(-1.70,-.45,1.35),(-1.78,-.47,1.0),(-1.72,-.50,.45),(-1.62,-.52,.05)],.13),([(-1.50,-.30,1.62),(-1.60,-.30,1.35),(-1.66,-.32,.9),(-1.60,-.36,.3)],.12))):
        Q=curve(P,26); o=tube(O,F,f'SlotLock{j}',Q,w*np.interp(np.linspace(0,1,26),[0,.3,.8,1],[.6,1,.8,.05]),F['slots'],W,ol=.010,K=10); o['uv']=np.c_[np.tile(np.cos(np.linspace(0,2*np.pi,10,endpoint=False))*w,26)+4.1*j+31,np.repeat(np.linspace(0,1,26),10)]
def inner(O):
    # one lock of each tail swings out on its own towards the sleeve, daylight between it and the rest
    for s in(1,-1):
        T=[o for o in O if re.match(rf'Tail(Split|Thin)?{s}[_0-9]',o['name'])]; P=np.vstack([o['pos'] for o in T]); WW=np.vstack([o['W'] for o in T]); KD=tree_(P); Q=[]
        for z,dy in((-4.6,.45),(-5.8,.10),(-7.0,-.38),(-8.2,-.62),(-9.4,-.55),(-10.6,-.15),(-11.8,.25)):
            m=abs(P[:,2]-z)<.3; y=np.percentile(P[m,1],3); x=np.median(P[m][P[m][:,1]<y+.5][:,0]); Q.append((x,y+dy,z))
        Q=curve(Q,44); w=.20*np.interp(np.linspace(0,1,44),[0,.2,.6,.9,1],[.5,.9,1,.55,.03]); o=tube(O,T[0],f'TailInner{s}',Q,w,T[0]['slots'],WW[0],ol=.012,K=10,flat=.6); o['W']=WW[KD.query(o['pos'])[1]].copy(); o['uv']=np.c_[np.tile(np.cos(np.linspace(0,2*np.pi,10,endpoint=False))*.2,44)+17*s+9,np.repeat(np.linspace(0,1,44),10)]

def spot(O,src,c,r,mat,name,off):
    # a small oval of colour lying on whatever cloth is there, seen from the front
    bv=tree([src]); K=tree_(src['pos']); V=[];N=[]; R=[(0,0)]+[(k,g) for k in(.35,.7,1.) for g in np.linspace(0,2*np.pi,24,endpoint=False)]
    for k,g in R:
        h=bv.ray_cast(Vector((c[0]+r[0]*k*math.cos(g),-9,c[1]+r[1]*k*math.sin(g))),Vector((0,1,0)),12); assert h[0] is not None,name; m=np.array(h[1]); m=m if m[1]<0 else -m; V.append(np.array(h[0])+m*off); N.append(m)
    V=np.array(V);N=np.array(N); T=[(0,1+i,1+(i+1)%24) for i in range(24)]
    for a in(0,1):
        for i in range(24): p,q,u,v=1+a*24+i,1+a*24+(i+1)%24,1+(a+1)*24+(i+1)%24,1+(a+1)*24+i; T+=[(p,v,u),(p,u,q)]
    T=np.array(T); a,b,d=V[T[:,0]],V[T[:,1]],V[T[:,2]]; f=(np.cross(b-a,d-a)*N[T[:,0]]).sum(1)<0; T[f]=T[f][:,::-1]
    O.append(dict(src,name=name,rest=None,pos=V,nrm=N,uv=np.zeros((len(V),2)),W=src['W'][K.query(V)[1]].copy(),mat=np.zeros(len(V),int),slots=[mat],ol=N*0,tri=T,morph={},line=False))
