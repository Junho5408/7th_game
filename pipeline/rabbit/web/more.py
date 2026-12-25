# side views of the rabbit: sleeve halves with their own paint, round shoulder windows, longer hands, checks, bows
import numpy as np, math, re
from scipy.spatial import cKDTree
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
lin=lambda c:[((v/255+.055)/1.055)**2.4 if v>10 else v/255/12.92 for v in c]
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
            m=np.array(h[1]); m=m if m[1]<0 else -m; V.append(np.array(h[0])+(m if az==0 else np.array([0,-1.,0]))*off); N.append(m)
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
            Q=[c+(-e1-e2)*.5,c+(e1-e2)*.5,c+(e1+e2)*.5,c+(-e1+e2)*.5]; k+=decal(O,y[0],[((q[0]-465)/46.8,(735-q[1])/46.8-10.26) for q in Q],'Check',bv,W,f'YokeCheck{i}_{j}',.035)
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
            if o['name'].endswith('r'): q=P.reshape(-1,12,3); a=q.mean(1,keepdims=True); P=(a+(q-a)*(.45+.60*np.sin(np.pi*np.linspace(0,1,len(q)))**.7)[:,None,None]).reshape(-1,3)
            o['pos']=P-np.array([0,0,.11])
    for o in [o for o in O if re.match(r'TopBraid_\d+r$',o['name'])]:      # and a second, thinner stroke in the gap above each
        q=o['pos'].reshape(-1,12,3); a=q.mean(1,keepdims=True); m=len(q)//2; g=dict(o,name=o['name'][:-1]+'u',pos=((a+(q-a)*.55-a.mean(0))*[.62,.62,.62]+a.mean(0)+np.array([0,0,.235])).reshape(-1,3)); P=g['pos']
        for i in range(len(P)):
            c0=P[i]*[0,1,0]*0+np.array([0,P[i,1]*.3,1.0]); d=nrm(P[i]-c0); P[i]+=d*.035
        O.append(g)
    r=next(o for o in O if re.match(r'TopBraid_\d+r$',o['name'])); L=[]
    for t in np.linspace(0,1,12):
        y,z=-.56-.04*t,2.45-1.24*t; h=hair.ray_cast(Vector((9,y,z)),Vector((-1,0,0)),12)[0]; L.append(np.array([h.x+.05,y,z]))
    L=np.array(L); w=np.interp(np.linspace(0,1,12),[0,.3,.7,1],[.004,.045,.06,.006]); a=np.linspace(0,2*np.pi,9)[:-1]; V=[];N=[]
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
    for j,(a,b,t) in enumerate(((.92,.21,.10),)):   # two open ribbon loops standing out from the clip
        q=np.linspace(-2.7,2.7,26); R=np.c_[a*.5+a*.5*np.cos(q),b*np.sin(q)]; ct,st=math.cos(t),math.sin(t); tube(O,k,f'CuffLoop{j}',[c+np.array([.05+.58*(x*ct-z*st),.04*j+.52*(x*ct-z*st),.8*(x*st+z*ct)+.02]) for x,z in R],.075,['White','OL_Cloth'],W,flat=.22)
    o=old['HipStrap']; T=np.asarray(o['tri']); o['tri']=T[o['pos'][T].mean(1)[:,1]>-.25]
    for n in('PlushHatBrim','PlushHatTop','PlushHatBand'): old[n]['pos'][:,2]-=.17
    for s in(1,-1):    # the lace runs on under the two points at the back
        o=old[f'CollarFrill{s}']; P=o['pos'].copy(); n=len(P)//3; b=np.tile(P[:n],(3,1)); r=np.repeat([0,.57,1],n); f=np.clip((-4.55-b[:,2])/.35,0,1)*(b[:,1]>.35); P[:,2]-=f*r*.42; P[:,1]+=f*r*.05; o['pos']=P
def hipbow(O,old,M):
    # the white bow at the back hem, drawn over the sheet: knot on top, loops falling from it, two folded tails with notched ends
    from mathutils.geometry import tessellate_polygon
    src=[o for o in O if o['name'].startswith('Hem')]; P0=np.vstack([o['pos'] for o in src]); W0=np.vstack([o['W'] for o in src]); K=tree_(P0); o0=next(o for o in src if o['name'].startswith('HemKnot')); O[:]=[o for o in O if not o['name'].startswith('Hem')]
    kx,ky=2.26,2.86; n=nrm(np.array([.55,.83,0])); hx=lambda zx:(419-(269+zx/7.37))/46.8; hz=lambda zy:(735-(790+zy/7.37))/46.8-10.26
    at=lambda q,h:np.array([hx(q[0]),ky-(hx(q[0])-kx)*n[0]/n[1],hz(q[1])])+n*h
    def slab(name,L,h,th,mats,ol,shade=None):
        L=np.array(L,float); c=L.mean(0); m=len(L); F=np.array([at(q,h+th) for q in L]); B=np.array([at(q,h) for q in L]); T=[tuple(t) for t in tessellate_polygon([[Vector((q[0],q[1],0)) for q in L]])]
        V=np.vstack([F,B]); T=T+[(a+m,d+m,b+m) for a,b,d in T]+[t for i in range(m) for t in((i,(i+1)%m,(i+1)%m+m),(i,(i+1)%m+m,i+m))]; T=np.array(T); N=np.vstack([np.tile(n,(m,1)),np.tile(-n,(m,1))]); rim=[]
        for i in range(m): d=nrm(L[(i+1)%m]-L[i-1]); s_=np.sign(sum((L[j][0]*L[(j+1)%m][1]-L[(j+1)%m][0]*L[j][1]) for j in range(m))); r=np.array([d[1],-d[0]])*s_; rim.append(at(L[i]+r*7.37,h)-at(L[i],h))
        rim=nrm(np.array(rim)); a,b,d=V[T[:,0]],V[T[:,1]],V[T[:,2]]; k=len(T)-2*m; f=np.cross(b-a,d-a); want=np.vstack([np.tile(n,(k//2,1)),np.tile(-n,(k-k//2,1)),np.repeat(rim,2,axis=0)]); fl=(f*want).sum(1)<0; T[fl]=T[fl][:,::-1]
        O.append(dict(o0,name=name,rest=None,pos=V,nrm=N,uv=np.zeros((len(V),2)),W=W0[K.query(V)[1]].copy(),mat=np.zeros(len(V),int),slots=mats,ol=np.vstack([rim+n*.2,rim-n*.2])*ol,tri=T,morph={},line=ol>0))
    M['BowFold']=dict(M['BlackCloth'],name='BowFold',base=lin((168,160,174)),shade=lin((168,160,174)),cast=0); M['BowDim']=dict(M['BlackCloth'],name='BowDim',base=lin((226,222,232)),shade=lin((226,222,232)),cast=0); A=['White','OL_Cloth']
    slab('HemTailB',[(322,190),(300,450),(280,760),(338,735),(415,782),(402,500),(375,190)],-.10,.02,A,.012); slab('HemTailA',[(285,190),(225,400),(160,760),(90,1110),(168,1055),(238,1132),(262,800),(312,400),(332,190)],-.05,.02,A,.012)
    slab('HemBowL',[(288,125),(215,150),(130,195),(62,300),(100,385),(145,470),(180,440),(216,398),(262,300),(298,215)],.0,.03,A,.012); slab('HemBowR',[(342,125),(400,135),(470,162),(540,215),(602,290),(530,375),(452,470),(415,410),(385,330),(350,270),(322,212)],.0,.03,A,.012); slab('HemKnot',[(304,108),(340,102),(368,125),(372,170),(346,204),(304,200),(284,165),(286,128)],.05,.04,A,.004)
    def crease(j,p,q,w,h,mat='BowFold'): p,q=np.array(p,float),np.array(q,float); d=nrm(q-p); r=np.array([-d[1],d[0]])*w; slab(f'HemFold{j}',[p-r,p+r,q],h,.004,[mat],0)
    for j,(p,q,w,h) in enumerate((((258,168),(140,320),7,.034),((272,196),(180,395),8,.034),((240,170),(105,270),5,.034),((372,150),(540,270),6,.034),((375,178),(500,345),7,.034),((350,215),(448,400),8,.034),((318,215),(276,770),6,-.024),((345,240),(345,690),5,-.076),((372,240),(385,700),4,-.076),((290,230),(178,1000),8,-.026))): crease(j,p,q,w,h)
def bangs(O,old):
    # short tips that fill the two gaps over the brows
    F=old['Fringe']; W=F['W'].mean(0)
    for j,(x0,x1,zt,w) in enumerate(((-.93,-1.00,.24,.17),(-.74,-.76,.34,.12),(.90,.95,.24,.17),(.70,.72,.33,.12),(-1.08,-1.10,.24,.19),(1.03,1.05,.24,.19),(-1.19,-1.22,.10,.13),(1.19,1.22,.10,.13))):
        P=F['pos']; Q=[]
        for t in np.linspace(0,1,12):
            x=x0+(x1-x0)*t; z=1.30+(zt-1.30)*t; m=(abs(P[:,0]-x)<.14)&(abs(P[:,2]-max(z,.55))<.22); Q.append((x,(np.percentile(P[m,1],30) if m.any() else -1.6)+.02,z))
        Q=np.array(Q); Q[:,1]=np.polyval(np.polyfit(Q[:,2],Q[:,1],2),Q[:,2]); o=tube(O,F,f'FringeFill{j}',Q,w*np.interp(np.linspace(0,1,12),[0,.35,.85,1],[.05,1,.8 if j not in(4,5) else 1,.25 if j<4 else .7 if j<6 else .5]),F['slots'],W,ol=.010 if j<4 else .005,K=10,flat=.35); o['uv']=np.c_[np.tile(np.cos(np.linspace(0,2*np.pi,10,endpoint=False))*w,12)+11.3*j+5,np.repeat(np.linspace(0,1,12),10)]
        if j>5: o['nrm'][-20:]=np.tile(o['nrm'][-30:-20],(2,1))
        if j>3: o['ol']=o['ol']*(np.clip(1.15-1.5*abs(o['nrm'][:,0]),0,1)*np.clip(np.repeat(np.linspace(0,1,12),10)*8-6.6,0,1))[:,None]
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
    for j,(P,w,h) in enumerate((([(471,208),(462,232),(454,254),(450,276)],.045,.05),([(475,214),(470,236),(465,256),(456,276)],.055,.06),([(486,250),(474,266),(458,279),(440,285)],.11,.09))):
        Q=lay(P,h); o=tube(O,F,f'GapLock{j}',Q,w*np.interp(np.linspace(0,1,26),[0,.35,.8,1],[.2,1,.8,.1]),F['slots'],W,ol=.010,K=10); o['uv']=np.c_[np.tile(np.cos(np.linspace(0,2*np.pi,10,endpoint=False))*w,26)+5.3*j+41,np.repeat(np.linspace(0,1,26),10)]

def slot(O,old):
    # loose strands fill the gap between the hat's chain and the side hair
    F=old['LockC-1']; W=F['W'].mean(0)
    for j,(P,w) in enumerate((([(-1.55,-.42,1.62),(-1.70,-.45,1.35),(-1.78,-.47,1.0),(-1.72,-.50,.45),(-1.62,-.52,.05)],.13),([(-1.50,-.30,1.62),(-1.60,-.30,1.35),(-1.66,-.32,.9),(-1.60,-.36,.3)],.12))):
        Q=curve(P,26); o=tube(O,F,f'SlotLock{j}',Q,w*np.interp(np.linspace(0,1,26),[0,.3,.8,1],[.6,1,.8,.05]),F['slots'],W,ol=.010,K=10); o['uv']=np.c_[np.tile(np.cos(np.linspace(0,2*np.pi,10,endpoint=False))*w,26)+4.1*j+31,np.repeat(np.linspace(0,1,26),10)]
def inner(O):
    # one lock of each tail swings out on its own towards the sleeve, daylight between it and the rest
    for s in(1,-1):
        T=[o for o in O if re.match(rf'Tail(Split|Thin)?{s}[_0-9]',o['name'])]; P=np.vstack([o['pos'] for o in T]); WW=np.vstack([o['W'] for o in T]); KD=tree_(P); Q=[]
        for z,dy in((-4.6,.45),(-5.8,.10),(-7.0,-.42),(-8.2,-.62),(-9.2,-.32),(-10.1,.12),(-11.0,.42),(-11.8,.55)):
            m=abs(P[:,2]-z)<.3; y=np.percentile(P[m,1],3); x=np.median(P[m][P[m][:,1]<y+.5][:,0]); Q.append((x,y+dy,z))
        Q=curve(Q,44); w=.27*np.interp(np.linspace(0,1,44),[0,.2,.6,.9,1],[.5,.9,1,.55,.03]); o=tube(O,T[0],f'TailInner{s}',Q,w,T[0]['slots'],WW[0],ol=.012,K=10,flat=.6); o['W']=WW[KD.query(o['pos'])[1]].copy(); o['uv']=np.c_[np.tile(np.cos(np.linspace(0,2*np.pi,10,endpoint=False))*.2,44)+17*s+9,np.repeat(np.linspace(0,1,44),10)]

def grid(o,name,P,uv,W,mat,line,ol=.012,close=True,flip=False):
    n,m=P.shape[:2]; T=[]
    for i in range(n-1):
        for j in range(m-1): a,b,c,d=i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j; T+=[(a,b,c),(a,c,d)]
    T=np.array(T); V=P.reshape(-1,3); du=np.gradient(P,axis=1); 
    if close: du[:,0]=du[:,-1]=P[:,1]-P[:,-2]
    dv=np.gradient(P,axis=0); N=nrm(np.cross(du,dv)).reshape(-1,3)
    if (N*(V-V.mean(0))*[1,1,0]).sum()<0: N=-N
    a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]
    if (np.cross(b-a,c-a)*N[T[:,0]]).sum()<0: T=T[:,::-1]
    return dict(o,name=name,rest=None,pos=V.copy(),nrm=N,uv=uv.reshape(-1,2),W=W,mat=np.zeros(len(V),int),slots=[mat,line],ol=N*ol,tri=T,morph={},line=True)
def cuffs2(O,old,M):
    # the small white scalloped edge under the bow, along the inside of both wings of the short cape, with lilac behind it
    M['CapeTip']=dict(M['BlackCloth'],name='CapeTip',base=lin((240,238,247)),shade=lin((240,238,247)),cast=0)
    M['CapeIn']=dict(M['BlackCloth'],name='CapeIn',base=lin((150,143,164)),shade=lin((150,143,164)),cast=0)
    src=[o for o in O if o['name'] in('CapeR','CapeL','Skirt')]; bv=tree(src); t=cKDTree(np.vstack([o['pos'] for o in src])); WW=np.vstack([o['W'] for o in src]); W=lambda V:WW[t.query(V)[1]]
    # the frill goes on from the cape's own lower edge, so that it stays whole from every side
    for s in('R','L'):
        c=next(o for o in O if o['name']=='Cape'+s); P=c['pos'].reshape(15,61,3); m=np.arange(10,61); n=(len(m)-1)*4+1; at=np.linspace(m[0],m[-1],n); f=lambda R:np.stack([np.interp(at,np.arange(61),R[:,k]) for k in range(3)],1); lo=P[-1].copy(); k_=np.ones(9)/9
        for k in range(3): lo[:,k]=np.convolve(np.pad(lo[:,k],4,mode='edge'),k_,'valid')
        lo=f(lo); d=f(P[-1]-P[-4]); d[:,1]=0; d=nrm(d); d=np.repeat(nrm(d.mean(0,keepdims=True)),n,0); u=np.linspace(0,1,n); fade=np.clip(u/.12,0,1)
        base=lo[:,1].copy()
        for w in(.02,.08,.14,.20):
            for i in range(n):
                q=lo[i]+d[i]*w*fade[i]; h=bv.ray_cast(Vector((q[0],-9,q[2])),Vector((0,1,0)),12)[0]
                if h is not None: base[i]=min(base[i],h.y-.03-.25*w)
        base=np.minimum.reduce([np.pad(base,12,mode='edge')[12+r:len(base)+12+r] for r in range(-12,13)]); base=np.convolve(np.pad(base,20,mode='edge'),np.ones(41)/41,'valid')
        def strip(rows,off,name,mat):
            Q=np.zeros((len(rows),n,3))
            for a,w in enumerate(rows):
                q=lo+d*(w*fade)[:,None]; q[:,1]=base+.25*w-off; Q[a]=q
            O.append(grid(c,name,Q,np.zeros((len(rows),n,2)),W(Q.reshape(-1,3)),mat,None,ol=0,close=False)); O[-1]['slots']=[mat]; O[-1]['line']=False
        lobe=np.abs(np.sin(u*np.pi*6))**.6
        strip([.012+0*u,.09+0*u,.19+.0*u],.0,'BowInner'+s,'CapeIn'); strip([.0*u+.012,.05+0*u,.07+.065*lobe],.035,'BowScallop'+s,'CapeTip')
        # the wing is a loop of cloth: from its lower edge it runs back to the skirt, white along the fold
        sk=tree([o for o in O if o['name']=='Skirt']); bk=np.array([(lambda h: h.y+.06 if h is not None else np.nan)(sk.ray_cast(Vector((q[0],-9,q[2]+.05)),Vector((0,1,0)),12)[0]) for q in lo]); ok=~np.isnan(bk); bk=np.interp(np.arange(n),np.where(ok)[0],bk[ok]); bk=np.maximum.reduce([np.pad(bk,8,mode='edge')[8+r:n+8+r] for r in range(-8,9)]); dy=np.maximum(bk-lo[:,1],.02)*np.sqrt(np.clip(1-(np.clip((u-.72)/.28,0,1)*.98)**2,0,1))+.004; sx=1 if s=='L' else -1
        for nm_,mt,r0,r1 in(('BowRim','White',0,.16),('BowGusset','Cape',.16,1.)):
            Q=np.stack([lo+np.c_[0*dy,np.minimum(dy*r,dy) if r1==1. else np.minimum(.11*(r/.16),dy),.10*np.sin(np.pi*min(1,r))*(-1)*np.ones(n)] if r1!=1. else lo+np.c_[0*dy,np.minimum(.11,dy)+(dy-np.minimum(.11,dy))*(r-.16)/.84,-.10*np.sin(np.pi*r)*np.ones(n)] for r in np.linspace(r0,r1,5)]); 
            if nm_=='BowRim':      # a round white hem along the edge, whole from the side
                q=lo+np.c_[0*dy,np.minimum(.10,dy*.6),np.full(n,.03)]
                for k in range(3): q[:,k]=np.convolve(np.pad(q[:,k],8,mode='edge'),np.ones(17)/17,'valid')
                tube(O,c,'BowHem'+s,q[::3],.055*np.interp(u[::3],[0,.15,.9,1],[.1,1,1,.05]),['White'],WW[0],ol=0); O[-1]['line']=False; O[-1]['W']=np.repeat(W(q[::3]),8,0); continue
            O.append(grid(c,nm_+s,Q,np.stack([np.stack([at/60,np.full(n,.5+.2*(r-r0))],1) for r in np.linspace(r0,r1,5)]),W(Q.reshape(-1,3)),mt,None,ol=0,close=False)); O[-1]['slots']=[mt]; O[-1]['line']=False
    # seen exactly from the side the wing is a full rounded pouch with a white hem: drawn as its own thin shell, which the shader shows only there
    for nm_,c_ in(('PouchFill',(178,174,192)),('PouchRim',(244,241,250)),('PouchFold',(158,150,174))): M[nm_]=dict(M['BlackCloth'],name=nm_,base=lin(c_),shade=lin(c_),cast=0)
    bx=tree([o for o in O if re.match(r'(Cape[RL]|Bow|Skirt)',o['name'])]); c=next(o for o in O if o['name']=='CapeR')
    for sg,x0,out,folds in((-1,460.,[(536,564),(551,561),(562,572),(569,592),(578,612),(581,626),(574,634),(562,634),(549,622),(540,602)],[[(553,574),(560,592),(567,614),(568,624)],[(546,582),(553,602),(562,618)]]),
            (1,125.,[(26,588),(39,592),(51,602),(52,614),(47,629),(37,640),(26,639),(17,631),(15,617),(20,600)],[[(30,597),(26,612),(26,628)],[(40,600),(36,614),(35,628)]])):
        Y=lambda p: (460-p)/46.8 if sg<0 else (p-125)/46.8
        q=np.array(out,float); m=len(q); t_=np.linspace(0,m,97); from scipy.interpolate import CubicSpline; C=CubicSpline(range(m+1),np.r_[q,q[:1]],bc_type='periodic')(t_); mid=q.mean(0)
        def lift(E,o_):      # E: rows x cols x 2 in sheet pixels, laid just outside the bow
            Q=np.zeros(E.shape[:2]+(3,)); Q[...,1]=Y(E[...,0]); Q[...,2]=(735-E[...,1])/46.8-10.26; return Q
        G=lift(np.stack([mid+(C-mid)*r for r in(.02,.3,.6,.90)]),0); R=lift(np.stack([mid+(C-mid)*r for r in(.885,.94,1.)]),0); hx=[]
        for y,z in np.vstack([G.reshape(-1,3),R.reshape(-1,3)])[:,1:]:
            h=bx.ray_cast(Vector((sg*4.2,y,z)),Vector((-sg,0,0)),6)[0]; hx.append(abs(h.x) if h is not None else 0)
        X=max(hx)+.05; print('pouch',sg,round(X,2)); G[...,0]=sg*X; R[...,0]=sg*(X+.012)
        def put(name,Q,mt): O.append(grid(c,name,Q,np.zeros(Q.shape[:2]+(2,)),W(Q.reshape(-1,3)),mt,None,ol=0,close=False)); O[-1]['slots']=[mt]; O[-1]['line']=False
        put(f'PouchFill{sg}',G,'PouchFill'); put(f'PouchRim{sg}',R,'PouchRim')
        for k,f in enumerate(folds):
            f=CubicSpline(np.linspace(0,1,len(f)),np.array(f,float))(np.linspace(0,1,24)); T=np.gradient(f,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=np.c_[-T[:,1],T[:,0]]*(2.6*np.sin(np.pi*np.linspace(.04,.97,24))**.7)[:,None]; Q=lift(np.stack([f-N,f+N]),0); Q[...,0]=sg*(X+.008); put(f'PouchFold{sg}{k}',Q,'PouchFold')
    # and the piping of the collar, seen from the side: one line from the nape to the breast
    M['Piping']=dict(M['BlackCloth'],name='Piping',base=lin((244,176,174)),shade=lin((214,132,134)),cast=0); M['PipingS']=dict(M['Piping'],name='PipingS',base=lin((238,150,150)),shade=lin((238,150,150)))
    pts=np.array([(440,358),(450,362),(461,367),(472,372.5),(483,380),(494,390),(504,402.5),(512,416),(518.5,431),(522.5,447),(524,462),(523.5,479)],float); tt=np.linspace(0,1,45); L_=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; L_/=L_[-1]; C=np.stack([np.interp(tt,L_,pts[:,k]) for k in(0,1)],1)
    for _ in range(3): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
    T_=np.gradient(C,axis=0); T_=T_/np.linalg.norm(T_,axis=1,keepdims=True); N_=np.c_[-T_[:,1],T_[:,0]]
    for s in(1,-1):
        src=[o for o in O if o['name'] in(f'Collar{s}',f'Yoke{s}0',f'Yoke{s}1','Torso') or o['name'].startswith('CollarLine') or o['name']==f'CollarFrill{s}']; b2=tree(src); t2=cKDTree(np.vstack([o['pos'] for o in src])); W2=np.vstack([o['W'] for o in src]); Q=np.zeros((2,45,3))
        for a,w in enumerate((-1.3,1.3)):
            q=C+N_*w*np.clip(np.minimum(tt/.1,1),.15,1)[:,None]; y,z=(460-q[:,0])/46.8,(735-q[:,1])/46.8-10.26
            for i in range(45): h=b2.ray_cast(Vector((s*9,y[i],z[i])),Vector((-s,0,0)),9)[0]; Q[a,i]=(np.nan if h is None else h.x,y[i],z[i])
        x=np.nanmean(Q[:,:,0]*s,0); ok=~np.isnan(x); x=np.interp(np.arange(45),np.where(ok)[0],x[ok]); x=np.maximum(x,np.convolve(np.pad(x,3,mode='edge'),np.ones(7)/7,'valid')); x=np.maximum(x,np.interp(tt,[0,.30,.34,.62,.70,1],[0,0,1.42,1.42,0,0])); x=np.maximum.reduce([np.pad(x,2,mode='edge')[2+r:47+r] for r in range(-2,3)]); Q[:,:,0]=s*(x+.13); print('pipe',s,ok.sum(),x[[0,10,22,34,44]].round(2))
        o=grid(c,f'Piping{s}',Q,np.zeros((2,45,2)),W2[t2.query(Q.reshape(-1,3))[1]].copy(),'PipingS',None,ol=0,close=False); o['slots']=['PipingS']; o['line']=False; g=o['nrm']; k=np.sign((g[:,0]*s).mean()); o['nrm']=g*k
        if k<0: o['tri']=o['tri'][:,::-1]
        O.append(o)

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
