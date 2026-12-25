# last pass before packing: measured against the turnaround sheet (3x pixels: 46.8 to a unit, x 457 and z -10.26 at y 735)
import numpy as np, math, re, more
from PIL import Image,ImageDraw,ImageFilter
from scipy.spatial import cKDTree
lin=lambda c:[(v/255/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in c]
nrm=lambda v:np.asarray(v,float)/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def palette(M):
    def s(n,base=None,shade=None,**k):
        if base: M[n]['base']=lin(base)
        if shade: M[n]['shade']=lin(shade)
        M[n].update(k)
    s('Skin',(254,238,236),(250,226,223)); s('NeckSkin',(243,212,208),(232,190,188)); s('Sock',(240,240,244),(222,222,230)); s('BeltGrey',cast=0,lo=-.95,hi=-.9); s('KneeLine',(246,208,204),(240,196,194))
    for n in('Face','Lid','Mouth'): M[n]['shade']=[.985,.86,.85]
    s('EarPink',(212,190,192),(190,166,172)); s('CollarRed',(126,30,34),(96,20,27)); s('ClothRed',(198,32,44),(150,22,34)); s('Red',(178,38,42),(128,20,30)); s('Wine',(112,34,37),(80,20,26)); s('HatBlack',(66,63,68),(42,40,45)); s('HarlDark',(80,32,36),(56,22,27)); s('Pearl',(222,227,231)); s('RedStreak',(174,72,78),(132,40,50))
    s('Boot',(70,66,64),(66,62,61)); s('ToeCap',(60,56,55),(44,41,41),spec=None); s('SoleRed',(74,32,34),(50,22,25)); s('Lavender',(196,196,210),(150,148,168)); s('Bronze',(176,140,98)); s('Tassel',(150,26,34))
    for n in('Frill','White','Ruffle'): s(n,(246,245,248),(218,214,224))
    s('Ruffle',lo=-.35,hi=-.10); s('Glove',(70,68,73),(44,42,47)); s('BlackCloth',(48,45,52),(37,34,40)); s('BeltDark',(52,46,48),(43,38,41),cast=0,lo=-.95,hi=-.9); s('Torso',lo=-.95,hi=-.9); M['OL_Cloth']=dict(name='OL_Cloth',type='line',color=lin((132,122,130))); M['OL_Braid']=dict(name='OL_Braid',type='line',color=lin((188,112,120)))
    M['Skirt']['shade']=[.80,.77,.85]; M['SleeveBlack']['shade']=[.56,.54,.60]; M['SleeveRed']['shade']=[.62,.50,.54]; M['Lace']['shade']=[.90,.88,.93]; M['Torso']['shade']=[.72,.60,.62]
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
def folds(n,seed):
    r=np.random.RandomState(seed); k=np.arange(n)+r.uniform(-.13,.13,n)+(.20*(-1.)**np.arange(n) if n<30 else 0); return np.sort(k/n%1)
def phase(a,K):   # for an angle 0..1: how far into its fold, and which fold
    K=np.r_[K,K[0]+1]; q=np.where(a<K[0],a+1,a); i=np.clip(np.searchsorted(K,q,side='right')-1,0,len(K)-2); return (q-K[i])/(K[i+1]-K[i]),i
def frills(O,old,M):
    A=np.linspace(0,1,361); th=A*2*np.pi; X,Y=np.sin(th),-np.cos(th)   # 0 is the front, a quarter is her left
    wave=-.17*np.cos(6*th)-.05*np.cos(2*th)
    def ring(name,src,K,amp,prof,hem,top,tex,rag):
        t,i=phase(A,K); bump=np.sin(np.pi*t)**.55; w=np.random.RandomState(5).uniform(.7,1.25,len(K)+1)[i]; n=len(prof); P=np.zeros((n,361,3)); uv=np.zeros((n,361,2))
        for r,(u,hx,hy,z) in enumerate(prof):
            k=amp*u**.8*w*(bump-.55)+(.13*(1-u)*(1-abs(X)**5) if name=='RuffleMid' else 0); dz=(top*wave)*.33*-1; P[r,:,0]=(hx+k+dz)*X; P[r,:,1]=.07+(hy+k+dz*.8)*Y; P[r,:,2]=z+top*wave*(1 if name=='RuffleMid' else 0)+rag*u**2*(.55-bump); uv[r]=np.c_[A,np.full(361,1-u)]
        P[:,-1]=P[:,0]; s=old[name]; j=cKDTree(s['pos']*[1,1,1.5]).query(P.reshape(-1,3)*[1,1,1.5])[1]; O.append(grid(s,name,P,uv,s['W'][j].copy(),tex,'OL_Cloth',ol=.020)); return K
    sk=old['Skirt']; p=sk['pos'].copy(); c=np.array([0,.07]); th_=np.arctan2(p[:,0],-(p[:,1]-c[1])); w_=-.17*np.cos(6*th_)-.05*np.cos(2*th_); f=np.clip((-10.-p[:,2])/1.1,0,1); z=np.where(f>0,-10-f*(.72-w_),p[:,2]); R=lambda z:np.interp(z,[-11.1,-10],[3.42,2.97]); k=R(z)/R(p[:,2]); m=f>0; p[m,0]*=k[m]; p[m,1]=c[1]+(p[m,1]-c[1])*k[m]; p[:,2]=z; sk['pos']=p; sk['slots'][1]='OL_Cloth'
    U=np.linspace(0,1,9); hem=[(u,3.12+.66*u,2.52+.62*u,-10.42-1.94*u+.10*u*u) for u in U]; KA=folds(22,3); ring('Ruffle',old['Ruffle'],KA,.23,hem,0,0,'RuffleA',.20)
    U=np.linspace(0,1,7); mid=[(u,3.24+.30*u-.05*u*u,2.62+.28*u,-10.60-.52*u) for u in U]; KB=folds(34,8); ring('RuffleMid',old['RuffleMid'],KB,.11,mid,0,1.,'RuffleB',.13)
    P_=[];n_=9; s=old['Ruffle']; KD_=cKDTree(s['pos'])
    for j,a in enumerate(KA):      # deep pleats turn their corner under the hem
        if j%2: continue
        a=(KA[j]+KA[j+1])/2
        q=np.linspace(-1,1,n_); b=2*np.pi*(a+q*(.0165+.002*(j%3))); P=np.zeros((4,n_,3)); uv=np.zeros((4,n_,2))
        for r,u in enumerate((0,.4,.8,1.)): P[r]=np.c_[(3.55+.12*u)*np.sin(b),.07-(2.92+.12*u)*np.cos(b),-11.8-u*(.635-.10*np.abs(q)**6)-0*b]; uv[r]=np.c_[np.full(n_,a+.6/22),np.full(n_,[.6,.4,.1,.0][r])]
        O.append(grid(s,f'PleatFold{j}',P,uv,s['W'][KD_.query(P.reshape(-1,3))[1]].copy(),'RuffleA','OL_Cloth',ol=.018,close=False)); g_=O[-1]; N_=g_['nrm']; w_=np.sign((N_*(g_['pos']-[0,.07,0])*[1,1,0]).sum()); g_['nrm']=N_*w_; g_['ol']=g_['ol']*w_; T_=g_['tri']; a_,b_,c_=(g_['pos'][T_[:,q]] for q in range(3)); g_['tri']=T_ if (np.cross(b_-a_,c_-a_)*g_['nrm'][T_[:,0]]).sum()>0 else T_[:,::-1]
    for tex,K,long_,seed in(('ruffleA',KA,.92,1),('ruffleB',KB,.70,2)):
        Wd,H=8192,512; im=Image.new('RGB',(Wd,H),(247,246,249)); d=ImageDraw.Draw(im); r=np.random.RandomState(seed)
        for a in K:
            for q in(-1,0,1):
                x=(a+q)*Wd; L=H*long_*r.uniform(.62,1.05); w=Wd/len(K)
                d.polygon([(x,H),(x+w*.34,H),(x+w*.05,H-L*.95),(x,H-L)],fill=(240,238,243)); d.polygon([(x-w*.13,H),(x,H),(x,H-L*.7)],fill=(243,241,245))
                d.polygon([(x-7,H),(x+7,H),(x+2,H-L),(x-2,H-L)],fill=(150,142,154))
                y=x+w*r.uniform(.42,.62); d.polygon([(y-4,H*.0),(y+4,0),(y+1,H*r.uniform(.25,.45))],fill=(176,170,180))
        if tex=='ruffleB': d.rectangle([0,0,Wd,26],fill=(226,222,230)); d.line([(0,30),(Wd,30)],fill=(164,156,168),width=7)
        d.rectangle([0,H-(44 if tex=='ruffleB' else 12),Wd,H],fill=(158,150,162))      # the pen line along the hem
        im.resize((4096,256),Image.LANCZOS).save(f'raw/{tex}.png'); M['Ruffle'+tex[-1]]=dict(M['Ruffle'],name='Ruffle'+tex[-1],tex=tex+'.png',base=[1,1,1],shade=[.92,.90,.94],cast=.10)
def scale_hand(O,D):
    # the sheet's hands are a fifth longer: hand, fingers and their joints grow about the wrist
    B=D['bones']; k=1.22
    for s in'LR':
        h=B.index('hand.'+s); fam=[i for i,b in enumerate(B) if b=='hand.'+s or re.match(r'(finger|thumb)',b) and b.endswith('.'+s)]; c=None
        R=D['rest']['hand.'+s]; c=np.array([R[i][3] for i in range(3)]) if 1 else 0; print('hand',s,c.round(2))
        for o in O:
            if o['name'].startswith(('Hm','Prop')): continue
            w=o['W'][:,fam].sum(1)
            if w.max()<.02: continue
            o['pos']=o['pos']+(o['pos']-c)*((k-1)*w)[:,None]
            for q in o['morph']: a,b=o['morph'][q]; o['morph'][q]=(a*(1+(k-1)*w)[:,None],b)
        for i in fam[1:]:
            b=B[i]; t,q=D['rel'][b]; D['rel'][b]=([v*k for v in t],q)
            R=D['rest'][b]
            if isinstance(R,tuple): D['rest'][b]=((c+(np.array(R[0])-c)*k).tolist(),R[1])
            else:
                for j in range(3): R[j][3]=c[j]+(R[j][3]-c[j])*k
def apply(O,M,D):
    old={o['name']:o for o in O}; palette(M); drop=re.compile(r'^(Chevron|Ruffle$|RuffleMid$)'); O[:]=[o for o in O if not drop.match(o['name'])]
    frills(O,old,M); scale_hand(O,D)
    M['HarlRed']=dict(M['Red'],name='HarlRed',base=lin((134,38,42)),shade=lin((100,24,32)))
    def mv(rx,d,s=1.,c=None):
        for o in O:
            if re.match(rx,o['name']):
                m=o['pos'].mean(0) if c is None else np.array(c); o['pos']=(o['pos']-m)*s+m+np.array(d)
    mv(r'Harlequin(W|WE)?\d',(.10,-.13,-.42)); mv(r'Harlequin(W|WE)?2',(.05,-.16,-.06)); mv(r'PatchBunny',(.10,-.13,-.42))
    old['Harlequin2']['slots'][0]='HarlRed'
    q=np.array([(-1.92),(-.96),(-7.6)]); mv(r'HipTag',(-.02,.55,.05))
    g=old['Pearl']['pos'].mean(0); mv('Pearl$',(-.04,-.03,0),1.42); mv(r'YokeRing-1',(-.24,0,-.15)); mv(r'YokeRing1',(.24,0,-.15)); mv(r'Harlequin(W|WE)?2',(-.05,0,.12)); c_=np.vstack([o['pos'] for o in O if o['name'].startswith('BlueBow')]).mean(0); mv(r'BlueBow',(0,0,0),.86,c_)
    n_=[o for o in O if o['name'].startswith('Plush')]; b_=np.array([.55,-1.6,-6.60])
    for o in n_: o['pos']=(o['pos']-b_)*[.93,.78,.90]+b_-np.array([0,.16,0])
    for o in n_:
        if 'Ear' in o['name'] and 'Eye' not in o['name']: z0=b_[2]+1.35; o['pos'][:,2]=np.where(o['pos'][:,2]>z0,z0+(o['pos'][:,2]-z0)*.84,o['pos'][:,2])
    # the doll's hat is only a low brim with a shallow crown
    b=old['PlushHatBrim']['pos'].mean(0)
    for n in('PlushHatTop','PlushHatBand'): p=old[n]['pos']; p[:,2]=b[2]+(p[:,2]-b[2])*.36
    p=old['PlushHead']['pos']; c=p.mean(0); f=p[:,1]>c[1]; p[f,1]=c[1]+(p[f,1]-c[1])*.72
    for o in O:
        if o['slots'][0]=='Lace' and 'Cuff' in o['name']: o['uv']=o['uv']/[3,1]
        elif o['slots'][0]=='Lace': print('lace on',o['name']); o['uv']=o['uv']/[3,1]
    boots(O,old,M); more.cuffs(O,old); more.split(O,M); cape(O,old,M); braids(O,old); hair(O,old); hat(O,old)
    M['Check']=dict(M['Red'],name='Check',base=lin((112,24,30)),shade=lin((92,18,26)),cast=0); M['OL_Flat']=dict(M['BlackCloth'],name='OL_Flat',base=lin((150,146,156)),shade=lin((150,146,156)))
    for o in O:
        if re.match(r'Chain\d$',o['name']): o['pos']=o['pos']+[-.03,0,.10]
    more.windows(O,old); more.frill(O,old); more.hands(O,D); more.checks(O,old); more.bows(O,old); more.hipbow(O,old,M); more.plait(O,old); more.chin(O); more.tails(O); more.tidy(O,old); more.bangs(O,old); more.loops(O,old); more.cuffs2(O,old,M); more.slot(O,old); more.inner(O); M['HairGap']=dict(M['BlackCloth'],name='HairGap',base=lin((206,184,186)),shade=lin((206,184,186)),cast=0); O[:]=[o for o in O if o['name']!='HipLoop']
    for s in('-1','1'):   # smaller bells, one slim tassel
        c=old['Bell'+s]['pos'].mean(0)
        for o in O:
            if re.match(rf'(Bell|BellRim|BellSlit){s}([0-9a-z]*)$',o['name']): o['pos']=(o['pos']-c)*.80+c+np.array([0,-.03,.10])
        t=np.vstack([o['pos'] for o in O if o['name'].startswith('Tassel'+s) or o['name']=='TasselCap'+s]); top=t[t[:,2].argmax()]
        for o in O:
            if o['name'].startswith('Tassel'+s) or o['name']=='TasselCap'+s: o['pos']=(o['pos']-top)*[.72,.95,.95]+top+np.array([0,-.10,.16])
    for m in('CollarRed','Lace','White'): M[m]['cast']=0
    M['CollarRed']['shade']=M['CollarRed']['base']
    zz=np.array([-4.1,-3.75,-3.45,-3.21,-3.04,-2.86,-2.70,-2.56,-2.42,-2.2]); dy=np.array([0,0,-.09,-.22,-.31,-.33,-.24,-.10,0,0])      # the collar's edge runs straight over the shoulder, no step
    for o in O:
        if re.match(r'Yoke(-?1[01]$|Check)',o['name']): p=o['pos']; o['pos']=p+np.c_[0*p[:,0],np.interp(p[:,2],zz,dy)*np.clip((3.0-abs(p[:,0]))/.9,0,1)*np.clip((-.0-p[:,1])/.3,0,1),0*p[:,0]]
        if o['name'].startswith('Collar'): p=o['pos']; o['pos']=p+np.c_[0*p[:,0],np.interp(p[:,2],zz,dy)*np.clip((abs(p[:,0])-.9)/.4,0,1)*np.clip((.0-p[:,1])/.2,0,1),0*p[:,0]]
    M['ToeLite']=dict(M['BlackCloth'],name='ToeLite',base=lin((80,76,75)),shade=lin((80,76,75)),cast=0); M['Blush']=dict(M['Skin'],name='Blush',base=lin((253,226,224)),shade=lin((248,216,214)),cast=0); M['BlushA']=dict(M['Skin'],name='BlushA',base=lin((254,232,230)),shade=lin((249,220,218)),cast=0)
    M['ToeLiteA']=dict(M['ToeLite'],name='ToeLiteA',base=lin((72,68,67)),shade=lin((72,68,67)))
    M['LegSkin']=dict(M['Skin'],name='LegSkin',shade=lin((253,232,229))); M['Emblem']=dict(M['Bronze'],name='Emblem',base=lin((216,184,138)),shade=lin((196,160,116)),cast=0)
    ec=old['EmblemHead']['pos'].mean(0)
    for o in O:
        if re.match(r'Leg-?1$',o['name']): o['slots']=['LegSkin']+list(o['slots'][1:])
        if re.match(r'(Leaf|Emblem)',o['name']): o['slots']=['Emblem']+list(o['slots'][1:])
        if o['name'].startswith('Emblem'): o['pos']=ec+(o['pos']-ec)*[1.3,1.,1.25]
        m_=re.match(r'(Sleeve|SleeveBack|Lining|CuffLace|PipeSl|CuffPipe|CuffBand)(-?1)$',o['name'])      # the opening bends in a round curve, not at a corner
        if m_: p=o['pos'].copy(); q=int(m_[2]); lo=np.array([p[abs(p[:,2]-z)<.25,0].__mul__(q).max(initial=-9) if 0 else (p[abs(p[:,2]-z)<.25,0]*q).max() if (abs(p[:,2]-z)<.25).any() else 9 for z in np.arange(-12.5,-3,.25)]); e=np.interp(p[:,2],np.arange(-12.5,-3,.25),lo); p[:,0]+=q*.17*np.exp(-((p[:,2]+8.35)/.50)**2)*np.clip((p[:,0]*q-e+1.2)/.8,0,1); o['pos']=p
    for i,q in enumerate(((254,235,233),(254,232,230),(253,229,227),(253,226,224))): M[f'Blush{i}']=dict(M['Skin'],name=f'Blush{i}',base=lin(q),shade=lin((248,221-i,219-i)),cast=0)
    for s in(1,-1):      # a dull light on the toe, a breath of pink on the knee
        T_=old[f'ToeCap{s}']; more.spot(O,T_,(s*1.42,-24.88),(.20,.085),'ToeLiteA',f'ToeShineA{s}',.018); more.spot(O,T_,(s*1.42,-24.88),(.11,.045),'ToeLite',f'ToeShine{s}',.024)
        L_=old[f'Leg{s}']; [more.spot(O,L_,(s*1.38,-16.74),(.44*k,.36*k),f'Blush{i}',f'KneeBlush{s}_{i}',.008+.004*i) for i,k in enumerate((1,.8,.6,.4))]
    O[:]=[o for o in O if o['name']!='Card3']
    for n in('Tongue1','Tongue-1'): old[n]['slots']=['ToeCap']+old[n]['slots'][1:]
    for n in('Bead1','Bead2'): p=old[n]['pos']; c=p.mean(0); d=p-c; old[n]['pos']=c+d*np.c_[.62*(1-.45*np.sign(d[:,2])*abs(d[:,2])/.1),np.full(len(p),.6),np.full(len(p),1.75)]      # drops, not balls
    for o in O:      # the white edge lines of the collar lie on the cloth, not in it
        if o['name'].startswith('CollarLine'): p=o['pos']; b=np.clip((p[:,1]-.2)/.4,0,1)[:,None]; o['pos']=p+b*np.array([0,.045,.02])+(1-b)*np.c_[np.sign(p[:,0])*.034,0*p[:,0],0*p[:,0]]
    for s in(1,-1):      # seen from the side the lace in front is edge-on: only a thin white line under the collar
        o=old[f'CollarFrill{s}']; P=o['pos'].copy(); n=len(P)//3; b=P[:n]; m=b[:,1]<.35; q=np.argsort(b[m][:,2]); ey=np.interp(P[:,2],b[m][q,2],b[m][q,1]); k=.85*np.clip((.35-np.tile(b[:,1],3))/.4,0,1)*np.repeat([0,1,1],n); P[:,1]+=k*np.minimum(0,ey-.02-P[:,1])*np.clip((P[:,2]+5.9)/.7,0,1); o['pos']=P; o['ol']=o['ol']*(1-np.clip((.2-P[:,1])/.3,0,1)*np.clip((P[:,2]+4.6)/.4,0,1))[:,None]
        o=old[f'Yoke{s}0']; o['ol']=o['ol']*np.clip((o['pos'][:,1]+.35)/.3,0,1)[:,None]
    O[:]=[o for o in O if o['name']!='Chain0']
    for o in O:      # the laces run on past the middle and cross
        m=re.match(r'(Lace-?1[123])(-?1)$',o['name'])
        if m: print('lace',o['name'],o['pos'].shape,o['pos'].reshape(-1,8,3).mean(1).round(2)[[0,-1]].tolist())
        if not m or len(o['pos'])!=64: continue
        s=np.sign(o['pos'][:,0].mean()); c=np.mean([q['pos'][:,0].mean() for q in O if q['name'] in(m[1]+'1',m[1]+'-1') and q['pos'][:,0].mean()*s>0]); p=o['pos'].reshape(8,8,3); a=p.mean(1); a=a if abs(a[0,0]-c)>abs(a[-1,0]-c) else a[::-1]; f=p.mean(1); E,M_=a[0],a[-1]; t=(f[:,0]-E[0])/(M_[0]-E[0]); g=E+(M_-E)*(t*1.62)[:,None]; g[:,1]=np.interp(abs(g[:,0]-c)/abs(E[0]-c),[0,1],[M_[1],E[1]])-(.02 if m[2]=='1' else 0); o['pos']=(p-f[:,None]+g[:,None]).reshape(-1,3)
    HL=next(o for o in O if o['name']=='Fringe')['slots'][1]
    for o in O:      # firmer pen lines on the long hair
        if o['slots'][0] not in('Hair',) and len(o['slots'])==2 and o['slots'][1]==HL: o['slots']=[o['slots'][0],'OL_Cloth']
        if re.match(r'(Tail|Lock|Fringe|Slot|SideLoop|TopBraid)',o['name']) and o.get('ol') is not None: o['ol']=o['ol']*1.6
def curve(P,n):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; from_=np.linspace(0,d[-1],n)
    from scipy.interpolate import PchipInterpolator as I
    return np.stack([I(d,P[:,k])(from_) for k in range(P.shape[1])],1)
def cape(O,old,M):
    # the short cape at the waist: two folded lobes, a white hem along the outer arc and another along the inner edge, open below the bow
    from build_prof import front
    s0=old['FanL']; ref=np.vstack([old[n]['pos'] for n in('FanL','FanR')]); W=np.vstack([old[n]['W'] for n in('FanL','FanR')]); T=cKDTree(ref); O[:]=[o for o in O if not o['name'].startswith('Fan')]
    for nm,A,m,B,C,E in(('CapeR',(-.20,-6.00),(-1.14,-6.18),(-1.74,-6.80),(-.77,-8.22),(.10,-7.06)),('CapeL',(1.41,-6.30),(2.12,-6.76),(2.60,-7.55),(1.60,-8.36),(1.06,-7.12))):
        n,h=61,15; A,m,B,C,E=map(np.array,(A,m,B,C,E)); up=curve([A,m,B],n); lo=curve([E,(E+C)/2+(.05 if nm=='CapeL' else -.05)*np.array([1,.6]),C],n); P=np.zeros((h,n,3)); uv=np.zeros((h,n,2))
        for j,v in enumerate(np.linspace(0,1,h)):
            q=up*(1-v)+lo*v; e=abs(np.sin(np.linspace(0,1,n)*np.pi*13)); d=(up-lo)/np.linalg.norm(up-lo,axis=1,keepdims=True); q=q+d*(.055*e*((v==0)*1.-(v==1)*1.))[:,None]; sag=np.linspace(0,1,n)
            y=np.array([front(x,z) for x,z in q]); puff=np.sin(np.pi*v)*(.52-.22*sag)+.30*(1-sag)+.05*np.sin(sag*22)*sag*(.4+.6*abs(2*v-1)); P[j]=np.c_[q[:,0],y-.13-puff,q[:,1]]; uv[j]=np.c_[sag,np.full(n,v)]
        w=W[T.query(P.reshape(-1,3))[1]].copy(); O.append(grid(s0,nm,P,uv,w,'Cape','OL_Cloth',ol=.014,close=False))
        o=O[-1]; N=o['nrm']; f=1 if N[:,1].mean()<0 else -1; o['nrm']=N*f; o['ol']=o['ol']*f; t=o['tri']; a,b,c=o['pos'][t[:,0]],o['pos'][t[:,1]],o['pos'][t[:,2]]; 
        if (np.cross(b-a,c-a)*o['nrm'][t[:,0]]).sum()<0: o['tri']=t[:,::-1]
    Wd,H=1536,1024; im=Image.new('RGB',(Wd,H),(188,186,197)); d=ImageDraw.Draw(im)
    for k,(u,w) in enumerate(((.18,.05),(.30,.035),(.46,.06),(.60,.04),(.74,.05),(.88,.045))): d.polygon([(u*Wd*.86,H*.06),(u*Wd*.86+w*Wd,H*.06),(u*Wd*1.02+w*Wd*.7,H*.95),(u*Wd*1.02,H*.95)],fill=(170,168,183) if k%2==0 else (198,196,207))
    d.rectangle([0,0,int(.10*Wd),H],fill=(158,156,173)); im=im.filter(ImageFilter.GaussianBlur(14)); d=ImageDraw.Draw(im)
    for a,b in((0,1),(1,-1)):
        y=lambda v:(a+b*v)*H
        for v0,v1,c in((0,.085,(247,246,250)),(.085,.10,(142,140,160)),(.10,.17,(190,189,203)),(.17,.205,(244,243,248)),(.205,.215,(146,144,164))): d.rectangle([0,min(y(v0),y(v1)),Wd,max(y(v0),y(v1))],fill=c)
    im.resize((768,512),Image.LANCZOS).save('raw/cape.png'); M['Cape']=dict(M['Lavender'],name='Cape',tex='cape.png',base=[1,1,1],shade=[.74,.72,.80],lo=-.20,hi=.02,cast=.15)
def lump(o,name,c,t,b,n_,L,w,th,uv0,W,mat='Hair',ol=.013):
    # one plump link of a plait
    n,K=11,14; P=np.zeros((n,K+1,3)); uv=np.zeros((n,K+1,2)); a=np.linspace(0,2*np.pi,K+1)
    for i,q in enumerate(np.linspace(-1,1,n)): r=(1-abs(q)**2.3)**.62; P[i]=c+t*q*L/2+b*.22*w*q*abs(q)+np.outer(np.cos(a),b)*w/2*r+np.outer(np.sin(a),n_)*th/2*r; uv[i]=np.c_[np.cos(a)*.22+uv0,np.full(K+1,q)]
    g=grid(o,name,P,uv,np.tile(W,(n*(K+1),1)),mat,'OL_Hair',ol=ol); return g
def ribbon(o,name,Q,w,th,uv0,W,ol=.012):
    n,K=len(Q),12; T=nrm(np.gradient(Q,axis=0)); a=np.linspace(0,2*np.pi,K+1); P=np.zeros((n,K+1,3)); uv=np.zeros((n,K+1,2)); q=np.linspace(0,1,n); pr=np.interp(q,[0,.08,.45,.8,1],[.55,.9,1,.55,.02])
    for i in range(n): o_=nrm(Q[i]*[1,1,0]+[0,.3,0]); o_=nrm(o_-T[i]*o_.dot(T[i])); b=np.cross(T[i],o_); P[i]=Q[i]+np.outer(np.cos(a),b)*w/2*pr[i]+np.outer(np.sin(a),o_)*th/2*pr[i]; uv[i]=np.c_[np.cos(a)*w/2+uv0,np.full(K+1,q[i]*4)]
    return grid(o,name,P,uv,np.repeat(W,K+1,axis=0),'Hair','OL_Hair',ol=ol)
def braids(O,old):
    O[:]=[o for o in O if not re.match(r'(Braid-?1_|BraidTuft)',o['name'])]
    for s in(1,-1):
        src=[old[f'Braid{s}_{i}'] for i in range(60)]; c=np.array([o['pos'].mean(0) for o in src]); w=np.array([o['W'].mean(0) for o in src]); c=np.array([c[max(0,i-1):i+2].mean(0) for i in range(60)]); tuft=old[f'BraidTuft{s}']
        p=tuft['pos']; z=np.linspace(p[:,2].max()-.3,p[:,2].min()+.05,6); tail=np.array([p[abs(p[:,2]-v)<.45].mean(0) for v in z]); tw=np.array([tuft['W'][abs(p[:,2]-v)<.45].mean(0) for v in z])
        A=np.vstack([c,tail]); AW=np.vstack([w,tw]); n=400; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]; g=np.linspace(0,d[-1],n); Q=np.stack([np.interp(g,d,A[:,k]) for k in range(3)],1)
        for _ in range(30): Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
        QW=np.stack([np.interp(g,d,AW[:,k]) for k in range(A.shape[0] and AW.shape[1])],1)
        a_=int(np.argmax(Q[:,2]<-1.75)); z_=np.linspace(.35,Q[a_,2],70); top=np.c_[s*np.interp(z_,[Q[a_,2],-.9,.35],[abs(Q[a_,0]),2.12,2.02]),np.interp(z_,[Q[a_,2],.35],[Q[a_,1]-1.0,1.65]),z_]      # it comes out from under the tie and hangs along the tail first
        for _ in range(60): top[1:-1]=(top[:-2]+2*top[1:-1]+top[2:])/4
        Q[a_:,1]-=.40*np.clip((Q[a_:,2]+4.3)/2.55,0,1)+.60*np.clip((Q[a_:,2]+8.)/3.5,0,1); Q=np.vstack([top[:-1],Q[a_:]]); QW=np.vstack([np.tile(QW[a_],(69,1)),QW[a_:]]); n=len(Q); g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; T=nrm(np.gradient(Q,axis=0)); stop=int(np.argmax(Q[:,2]<-7.7)); L=.60; m=int(g[stop]/(L*.70)); r=np.random.RandomState(4); print('plait',s,'links',m,'length',round(float(g[stop]),1))
        for k in range(m):
            i=min(n-1,int(np.searchsorted(g,(k+.5)*g[stop]/m))); t=T[i]; o_=nrm(Q[i]*[1,1,0]+[0,.6,0]); o_=nrm(o_-t*o_.dot(t)); b=np.cross(t,o_); q=1 if k%2 else -1; f=np.interp(k/m,[0,.12,.75,1],[.72,1,1,.80]); tt=nrm(t+b*q*.34); bb=nrm(b-tt*b.dot(tt)); O.append(lump(src[0],f'Braid{s}_{k}',Q[i]+b*q*.065*f,tt,bb*q,o_,L*1.28,.37*f,.31*f,-90+k*.9,QW[i]/QW[i].sum()))
        e=Q[max(0,stop-6):]; ew=QW[max(0,stop-6):]; j=np.linspace(0,len(e)-1,26).astype(int); side=np.cross(nrm(e[-1]-e[0]),[0,1,0])
        for k,(wd,off,cut) in enumerate(((.42,.0,1.),(.24,.20,.78),(.20,-.18,.66))):
            jj=(j*cut).astype(int); q=np.linspace(0,1,26)[:,None]; O.append(ribbon(src[0],f'BraidTuft{s}_{k}',e[jj]+side*off*np.sin(q*np.pi*.75),wd,.12,-60+k*3.3,ew[jj]))
def hair(O,old):
    for o in O:
        if re.match(r'(Tail|HairTie)',o['name']): p=o['pos']; z=p[:,2]; o['pos']=np.c_[p[:,:2],np.where(z>2.2,2.2+(z-2.2)*.58,z)]
        if re.match(r'(Cross|Gather|Nape)-?1_',o['name']): o['line']=False
def hat(O,old):
    b=old['Brim']; p=b['pos']; c=p.mean(0); ax=nrm(old['Crown']['pos'].mean(0)-c); ex=nrm(np.array([1,0,0])-ax*ax[0]); ey=np.cross(ax,ex); ey=ey if ey[1]<0 else -ey   # ey: towards the viewer
    d=p-c; X,Y=d@ex,d@ey; R=np.hypot(X,Y).max(); r=np.hypot(X,Y)/R; u=X/R; v=Y/R; mix=1/(1+np.exp(-u*5)); k=r**2*(.05*np.maximum(0,u)**2+np.maximum(0,v)*(.34*mix-.20*(1-mix))+.02*np.maximum(0,-u)**2-(.24+.14*(1-mix))*np.maximum(0,-v)); k=k-.24*v*np.clip((-u-.35)/.5,0,1)+.11*np.clip((-u-.35)/.5,0,1); X=X-R*.10*np.clip((-u-.6)/.4,0,1); b['pos']=c+np.outer(X,ex)+np.outer(Y,ey)+np.outer(d@ax+k,ax)
def boots(O,old,M):
    # narrow ankle, a sole that flares out, five rows of thick laces; toe and shaft nearly one dark brown
    Z=[-25.5,-25.1,-24.6,-24.1,-23.4,-22.6,-21.6]; K=[1.17,1.12,.98,.88,.86,.93,.99]
    for s in(1,-1):
        names=[o for o in O if re.match(rf'(Boot|BootBuckle|BootStrap|Foot|Heel|HeelTip|SoleF|SoleRed|ToeCap|ToeSeam|Tongue|BackSeam|ToeShine){s}$',o['name'])]
        rows=[o for o in O if re.match(r'(Eye|EyeIn|Lace)-?1\d-?1$',o['name']) and np.sign(o['pos'][:,0].mean())==s]
        c=old[f'Boot{s}']['pos'][:,0]; c=(c.min()+c.max())/2
        for o in names+rows: p=o['pos'].copy(); p[:,0]=c+(p[:,0]-c)*np.interp(p[:,2],Z,K); o['pos']=p
        for o in rows:
            if o['name'].startswith('Lace'):
                p=o['pos']; m=p.mean(0); n=len(p)//8; q=p.reshape(n,8,3) if len(p)%8==0 else None
                if q is not None: a=q.mean(1,keepdims=True); o['pos']=(a+(q-a)*1.45).reshape(-1,3)
