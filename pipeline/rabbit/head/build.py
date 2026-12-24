import bpy, sys, math, warnings, os
import numpy as np
warnings.filterwarnings('ignore')
D='/tmp/work/head/'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
rng=np.random.default_rng(3)
V=lambda *a:np.array(a,float)
def nrm(v): v=np.asarray(v,float); return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
LIGHT=nrm(V(-.42,-.80,.52))
# ---------- collections
cols={}
def coll(n):
    if n not in cols:
        cols[n]=bpy.data.collections.new(n); S.collection.children.link(cols[n])
    return cols[n]
# ---------- materials: light-direction toon, drawn as emission
def lin(c): return tuple([((x/255)/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c])+(1,)
def toon(name,base,shade,thr=.08,soft=.03,tex=None,proxy=None,cast=.35,spec=None,grad=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.diffuse_color=lin(base)
    nt=m.node_tree; N=nt.nodes; L=nt.links; N.clear()
    out=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); L.new(em.outputs[0],out.inputs[0])
    geo=N.new('ShaderNodeNewGeometry')
    def vm(op,a=None,b=None):
        n=N.new('ShaderNodeVectorMath'); n.operation=op
        for i,x in enumerate((a,b)):
            if x is None: continue
            if hasattr(x,'links'): L.new(x,n.inputs[i])
            else: n.inputs[i].default_value=x
        return n
    def mt(op,a,b=None,c=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,x in enumerate((a,b,c)):
            if x is None: continue
            if hasattr(x,'links'): L.new(x,n.inputs[i])
            else: n.inputs[i].default_value=x
        return n.outputs[0]
    nor=geo.outputs['Normal']
    if proxy:   # smooth face shading: normals borrowed from a sphere
        nor=vm('NORMALIZE',vm('SUBTRACT',geo.outputs['Position'],proxy).outputs[0]).outputs[0]
    nl=vm('DOT_PRODUCT',nor,tuple(LIGHT)).outputs['Value']
    if not proxy:
        nl=mt('MAXIMUM',nl,mt('SUBTRACT',vm('DOT_PRODUCT',nor,tuple(nrm(V(.45,.75,.55)))).outputs['Value'],.12))
    ss=N.new('ShaderNodeMapRange'); ss.interpolation_type='SMOOTHSTEP'
    L.new(nl,ss.inputs[0]); ss.inputs[1].default_value=thr-soft; ss.inputs[2].default_value=thr+soft
    lit=ss.outputs[0]
    if cast:
        rc=N.new('ShaderNodeRaycast')
        off=vm('SCALE',geo.outputs['True Normal']); off.inputs['Scale'].default_value=.06
        L.new(vm('ADD',geo.outputs['Position'],off.outputs[0]).outputs[0],rc.inputs['Position'])
        rc.inputs['Direction'].default_value=tuple(LIGHT); rc.inputs['Length'].default_value=cast
        hit=rc.outputs['Is Hit']
        if proxy:   # keep hair shadows on the forehead/eyes only, cheeks stay clean
            sz=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sz.inputs[0]); hit=mt('MULTIPLY',hit,mt('GREATER_THAN',sz.outputs[2],.02))
        lit=mt('MULTIPLY',lit,mt('SUBTRACT',1.0,hit))
    def mix(f,a,b,mode='MIX'):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode
        if hasattr(f,'links'): L.new(f,n.inputs[0])
        else: n.inputs[0].default_value=f
        for i,x in ((6,a),(7,b)):
            if hasattr(x,'links'): L.new(x,n.inputs[i])
            else: n.inputs[i].default_value=x
        return n.outputs[2]
    A,B=lin(base),lin(shade)
    if tex:
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(tex); t.image.pack(); t.extension='EXTEND'
        A=t.outputs[0]; B=mix(1.0,A,lin(shade),'MULTIPLY')
    if grad:  # (z0,z1,base2,shade2)
        sx=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sx.inputs[0])
        g=N.new('ShaderNodeMapRange'); g.interpolation_type='SMOOTHSTEP'; L.new(sx.outputs[2],g.inputs[0])
        g.inputs[1].default_value=grad[1]; g.inputs[2].default_value=grad[0]; g.inputs[3].default_value=1; g.inputs[4].default_value=0
        A=mix(g.outputs[0],A,lin(grad[2])); B=mix(g.outputs[0],B,lin(grad[3]))
    if name=='Hair':
        f=N.new('ShaderNodeMapRange'); f.interpolation_type='SMOOTHSTEP'; L.new(nl,f.inputs[0]); f.inputs[1].default_value=.0; f.inputs[2].default_value=.75; f.inputs[3].default_value=.26; f.inputs[4].default_value=0
        A=mix(f.outputs[0],A,B)
    c=mix(lit,B,A)
    if name=='Hair':
        uvn=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(uvn.outputs[0],sp.inputs[0]); U_,V_=sp.outputs[0],sp.outputs[1]
        pz=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],pz.inputs[0]); Z_=pz.outputs[2]
        def noise(f,det=0,vf=None):
            n=N.new('ShaderNodeTexNoise'); n.inputs['Detail'].default_value=det; n.inputs['Scale'].default_value=1
            if vf is None: n.noise_dimensions='1D'; L.new(mt('MULTIPLY',U_,f),n.inputs['W'])
            else:
                n.noise_dimensions='2D'; cb=N.new('ShaderNodeCombineXYZ'); L.new(mt('MULTIPLY',U_,f),cb.inputs[0]); L.new(mt('MULTIPLY',V_,vf),cb.inputs[1]); L.new(cb.outputs[0],n.inputs['Vector'])
            return n.outputs[0]
        def ramp(x,a,b):
            n=N.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; L.new(x,n.inputs[0])
            for i,q in ((1,a),(2,b)):
                if hasattr(q,'links'): L.new(q,n.inputs[i])
                else: n.inputs[i].default_value=q
            return n.outputs[0]
        # fine strand lines that fade in and out along the length
        ln=mt('SUBTRACT',1.0,ramp(mt('ABSOLUTE',mt('SUBTRACT',noise(9,1),.5)),.003,.016)); ln=mt('MULTIPLY',ln,ramp(noise(5,0,.55),.44,.60))
        c=mix(mt('MULTIPLY',ln,.42),c,lin((158,136,154)))
        # long soft sheen
        sh=mt('MULTIPLY',ramp(noise(4.2,0,.10),.54,.66),lit); c=mix(mt('MULTIPLY',sh,.45),c,lin((250,246,249)))
        # ragged highlight ring around the head
        lo=mt('ADD',.62,mt('MULTIPLY',noise(4.6,1),.95)); hi=mt('ADD',1.22,mt('MULTIPLY',noise(3.1,0),.50))
        ring_=mt('MULTIPLY',ramp(Z_,lo,mt('ADD',lo,.035)),mt('SUBTRACT',1.0,ramp(Z_,mt('SUBTRACT',hi,.16),hi)))
        ax_=mt('ABSOLUTE',pz.outputs[0]); inhead=mt('MULTIPLY',mt('SUBTRACT',1.0,ramp(ax_,1.62,1.80)),mt('SUBTRACT',1.0,ramp(pz.outputs[1],1.72,1.90)))
        ring_=mt('MULTIPLY',mt('MULTIPLY',ring_,inhead),ramp(noise(2.3,0),.40,.50))
        nape=mt('MULTIPLY',mt('MULTIPLY',mt('SUBTRACT',1.0,ramp(Z_,-.75,.45)),ramp(pz.outputs[1],.35,.95)),inhead); c=mix(mt('MULTIPLY',nape,.70),c,lin((206,184,202)))
        fc=ramp(vm('DOT_PRODUCT',nor,geo.outputs['Incoming']).outputs['Value'],.45,.72)
        c=mix(mt('MULTIPLY',mt('MULTIPLY',ring_,fc),mt('MULTIPLY',lit,.85)),c,lin((255,254,255)))
    if spec:
        h=tuple(nrm(LIGHT+V(0,-1,.1)))
        s=mt('GREATER_THAN',vm('DOT_PRODUCT',nor,h).outputs['Value'],spec[1])
        c=mix(mt('MULTIPLY',s,lit),c,lin(spec[0]))
    L.new(c,em.inputs[0]); return m
def outline(name,c):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.clear()
    o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=lin(c)
    t=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader'); g=N.new('ShaderNodeNewGeometry')
    nt.links.new(g.outputs['Backfacing'],x.inputs[0]); nt.links.new(e.outputs[0],x.inputs[1]); nt.links.new(t.outputs[0],x.inputs[2])
    nt.links.new(x.outputs[0],o.inputs[0]); m.use_backface_culling=True; m.diffuse_color=lin(c); return m
HAIR=dict(base=(238,231,234),shade=(202,184,199),thr=.02,soft=.035,cast=.30,grad=(-1.5,-6.0,(234,200,218),(190,146,174)))
M={ 'face':toon('Face',(255,233,223),(252,222,220),thr=-.22,soft=.02,tex=D+'face.png',proxy=(0,.35,-.1),cast=.0),
 'lash':toon('Lash',(58,22,36),(44,16,30)),
 'neck':toon('NeckSkin',(247,212,205),(232,184,184),cast=.9),
 'skin':toon('Skin',(255,233,223),(244,202,198),cast=.9),
 'hair':toon('Hair',**HAIR), 'under':toon('HairUnder',(228,206,222),(204,176,198),cast=0),
 'red':toon('Red',(196,30,44),(132,14,36)), 'redst':toon('RedStreak',(206,44,56),(164,30,50),cast=0),
 'black':toon('HatBlack',(66,62,74),(38,34,46),thr=.15,cast=.5,spec=((104,98,114),.93)),
 'white':toon('White',(252,248,250),(214,196,212)), 'pink':toon('EarPink',(246,176,180),(228,146,158),cast=0),
 'gold':toon('Gold',(226,184,112),(160,112,66),cast=0,spec=((255,240,200),.93)),
 'pearl':toon('Pearl',(206,228,240),(150,160,196),cast=0,spec=((255,255,255),.93)),
 'cloth':toon('BlackCloth',(48,44,54),(28,24,24),thr=.2)}
OL={'hair':outline('OL_Hair',(112,90,106)),'skin':outline('OL_Skin',(164,92,92)),'dark':outline('OL_Dark',(24,18,28))}
def mesh(name,vs,fs,mat,ol='hair',w=.014,sub=0,c='Hair',uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs],[],[tuple(int(i) for i in f) for f in fs]); me.update()
    o=bpy.data.objects.new(name,me); coll(c).objects.link(o); me.materials.append(M[mat])
    me.shade_smooth()
    if uv is not None:
        l=me.uv_layers.new(name='UV'); idx=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',idx)
        l.data.foreach_set('uv',uv[idx].astype('f').ravel())
    if sub:
        s=o.modifiers.new('Subdiv','SUBSURF'); s.levels=s.render_levels=sub
    if ol:
        me.materials.append(OL[ol]); s=o.modifiers.new('Outline','SOLIDIFY')
        s.thickness=w; s.offset=1; s.use_flip_normals=True; s.material_offset=1; s.use_rim=False
    return o
def grid(vs,nu,nv,closed_u=False,flip=False):
    f=[]
    for j in range(nv-1):
        for i in range(nu if closed_u else nu-1):
            a=j*nu+i; b=j*nu+(i+1)%nu; q=(a,b,b+nu,a+nu); f.append(q[::-1] if flip else q)
    return f
def fixn(o):
    import bmesh
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); return o
def spline(P,n):
    P=np.array(P,float); T=np.linspace(0,len(P)-1,n); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for t in T:
        i=min(int(t),len(P)-2); u=t-i; a,b,c,d=Q[i:i+4]
        o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o)
ip=lambda z,zs,vs:spl1(z,zs,vs)
def spl1(z,zs,vs):   # smooth monotone-ish interpolation
    zs=np.array(zs,float); vs=np.array(vs,float); i=np.argsort(zs); zs,vs=zs[i],vs[i]
    d=np.diff(vs)/np.diff(zs); m=np.r_[d[0],[0 if a*b<=0 else 2*a*b/(a+b) for a,b in zip(d[:-1],d[1:])],d[-1]]
    z=np.clip(z,zs[0],zs[-1]); k=np.clip(np.searchsorted(zs,z)-1,0,len(d)-1); h=zs[k+1]-zs[k]; t=(z-zs[k])/h
    return (2*t**3-3*t**2+1)*vs[k]+(t**3-2*t**2+t)*h*m[k]+(-2*t**3+3*t**2)*vs[k+1]+(t**3-t**2)*h*m[k+1]
# ================= FACE
nu,nv=73,104
ZT=2.1; ZB=-1.46
zz=np.linspace(0,1,nv); zz=ZB+(ZT-ZB)*np.interp(zz,[0,.36,.74,1],[0,(-.42-ZB)/(ZT-ZB),(.42-ZB)/(ZT-ZB),1])
W =lambda z:ip(z,[2.1,1.3,.6,0,-.25,-.5,-.7,-.85,-1.0,-1.12,-1.24,-1.34,-1.42,-1.46],[1.05,1.32,1.40,1.36,1.30,1.235,1.145,1.045,.905,.765,.575,.385,.215,.09])
YF=lambda z:ip(z,[2.1,1.5,.9,.45,.05,-.25,-.55,-.75,-.85,-.95,-1.05,-1.15,-1.25,-1.35,-1.42,-1.46],[-.80,-1.18,-1.35,-1.375,-1.325,-1.365,-1.40,-1.425,-1.44,-1.38,-1.32,-1.26,-1.22,-1.19,-1.14,-1.05])
YE=lambda z:ip(z,[2.1,-.6,-.8,-1.0,-1.2,-1.34,-1.42,-1.46],[.15,.15,.02,-.25,-.58,-.82,-.94,-1.02])
u=np.linspace(-1,1,nu); vs=[]
for z in zz:
    t=u*np.pi/2; n=2/ip(z,[2.1,.9,.3,-.2,-.6,-.9,-1.2,-1.5],[2.2,2.9,4.0,3.9,3.4,3.1,2.8,2.4])
    s=np.sign(np.sin(t))*np.abs(np.sin(t))**n; c=np.abs(np.cos(t))**n
    x=W(z)*s; y=YE(z)+(YF(z)-YE(z))*c
    y-= np.exp(-(np.abs(x)/np.interp(z,[-.6,-.45,-.1],[.105,.095,.15]))**1.7)*spl1(np.array([z]),[-.74,-.65,-.56,-.50,-.45,-.35,-.25,-.15,.0,.2],[.03,.155,.255,.272,.245,.150,.078,.03,.005,0])[0]   # nose
    y-= .030*np.exp(-(x/.2)**2)*(np.exp(-((z+.79)/.05)**2)+.9*np.exp(-((z+.93)/.05)**2))         # lips
    ax=np.abs(x)
    y+= .085*np.exp(-(np.abs(ax-.78)/.43)**4)*np.interp(z,[-.36,-.24,-.13,.02,.12,.20],[0,.55,1,.75,.25,0])   # eyeball sits back, leaning in at the bottom
    y-= .050*np.exp(-(np.abs(ax-.80)/.42)**4)*np.exp(-((z-.27)/.095)**2)                                      # upper lid
    y-= .022*np.exp(-(np.abs(ax-.76)/.40)**2)*np.exp(-((z-.50)/.11)**2)                                       # brow
    q=np.exp(-((ax-.90)/.34)**2-((z+.66)/.25)**2); y-= .055*q; x=x+np.sign(x)*.045*q   # plump cheeks
    vs+=[(a,b,z) for a,b in zip(x,y)]
vs=np.array(vs); uv=np.c_[(vs[:,0]+1.6)/3.2,(vs[:,2]+1.6)/3.2]
fs=grid(vs,nu,nv)
o=mesh('Face',vs,fs,'face','skin',.012,c='Face',uv=uv)
# upper lashes: a real ledge standing off the lid
from mathutils.bvhtree import BVHTree
from mathutils import Vector
_b=BVHTree.FromPolygons([tuple(v) for v in vs],[tuple(f) for f in fs])
def surf(x,z):
    h=_b.ray_cast(Vector((x,-5,z)),Vector((0,1,0)))[0]; return h.y if h else -1.
for sd in (-1,1):
    lp=np.array([(-.375,-.045),(-.275,.077),(-.11,.164),(.08,.190),(.25,.154),(.365,.065),(.46,.055)])
    tt=np.linspace(0,1,24); kk_=np.linspace(0,1,len(lp))
    lx=spl1(tt,kk_,lp[:,0]); lz=spl1(tt,kk_,lp[:,1]); L=[]
    for q,(a_,b_) in enumerate(zip(lx,lz)):
        X_=sd*(.77+a_*1.03); Z_=b_*(1.16 if b_>0 else 1.06); y0=surf(X_,Z_); w=np.interp(tt[q],[0,.25,.6,.88,1],[.03,.45,1,.95,.15])
        L+=[(X_,y0+.02,Z_+.024*w),(X_+sd*.018*w,y0-.075*w,Z_+.030*w),(X_+sd*.012*w,y0-.060*w,Z_-.004*w),(X_,y0+.02,Z_-.020*w)]
    fixn(mesh(f'Lash{sd}',L,grid(L,4,24),'lash',None,c='Face'))
# underside of the jaw: jaw edge -> throat
kk=[j for j in range(nv) if zz[j]<-.45][::-1]
edge=[j*nu for j in kk]+list(range(1,nu-1))+[j*nu+nu-1 for j in kk[::-1]]
E0=vs[edge]; R=[]
for t in np.linspace(0,1,8):
    T=np.c_[E0[:,0]*.35,np.full(len(E0),-.05)+.25*0,np.full(len(E0),-1.25)]
    p=E0*(1-t)+T*t; p[:,2]+= .10*np.sin(t*np.pi); R.append(p)
R=np.vstack(R); mesh('Jaw',R,grid(R,len(E0),8,flip=True),'skin',None,c='Face')
# neck
a=np.linspace(0,2*np.pi,40,endpoint=False); vs=[]
for z,r in ((-.6,.50),(-1.2,.46),(-1.7,.45),(-2.1,.48),(-2.45,.62),(-2.62,.90)):
    vs+=[(r*math.cos(t),.30-.13*(z+2.6)/2+r*.95*math.sin(t),z) for t in a]
fixn(mesh('Neck',vs,grid(vs,40,6,True),'neck','skin',.012,1,'Face'))
def ring(name,z0,z1,r,mat,th=.05,yc=.23):
    vs=[]
    for q,z in ((0,z0),(th,z0+.02),(th,z1-.02),(0,z1)): vs+=[((r+q)*math.cos(t),yc+(r+q)*.95*math.sin(t),z) for t in a]
    return fixn(mesh(name,vs,grid(vs,40,4,True),mat,'dark',.012,0,'Accessories'))
ring('Choker',-1.98,-1.70,.455,'cloth')
# ================= HAIR
from mathutils import Matrix, Vector
HM=Matrix.Translation((-.74,-.06,2.72))@Matrix.Rotation(math.radians(-29),4,'Y')@Matrix.Rotation(math.radians(5),4,'X')
HMn=np.array(HM); HIn=np.linalg.inv(HMn)
def under_brim(vs):
    v=np.c_[np.array(vs),np.ones(len(vs))]@HIn.T; q=np.hypot(v[:,0],v[:,1])
    lim=.02-.13*(q/1.55)**2*(1+.55*(v[:,0]/1.55)**2*np.sign(-v[:,0]))-.05; lim-=2.2*np.maximum(0,.0-q)
    m=(q<1.72)&(v[:,2]>lim); v[m,2]=lim[m]-.02*np.clip(1-(v[m,2]-lim[m]),0,1); return (v@HMn.T)[:,:3]
C=V(0,-.10,1.08); RR=V(1.60,1.76,1.76)
def push(p,off=0.):
    q=(p-C)/(RR+off); l=np.linalg.norm(q); return C+q/l*(RR+off) if l<1 else p
def outw(p):
    q=(p-C)/RR**2
    if p[2]<C[2]: q[2]*=max(0,1-(C[2]-p[2])/1.2)
    return nrm(q)
SID=[0]
def clump(name,pts,w,th=.10,taper='tip',off=.03,n=20,hug=True,nf=None,mat='hair',ol=.010,c='Hair',root=.35,flat=.35,sub=0):
    P=spline(pts,n); SID[0]+=1; uid=SID[0]*3.37; slen=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; UV_=[]
    if hug: P=np.array([push(p,off) for p in P])
    for _ in range(3 if hug else 0): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    T=nrm(np.gradient(P,axis=0)); K=8; vs=[]
    for i,(p,t) in enumerate(zip(P,T)):
        s=i/(n-1); o=nf(p,s) if nf else outw(p); o=nrm(o-t*np.dot(o,t)); b=np.cross(t,o)
        if taper=='tip': k=min(1,root+(1-root)*(s/.3)**.8 if s<.3 else 1)*max(.012,(1-max(0,(s-.42)/.58)**1.7))
        elif taper=='blunt': k=(root+(1-root)*min(1,s/.6))*(1 if s<.97 else .93)
        else: k=np.interp(s,np.linspace(0,1,len(taper)),taper)
        for q in range(K):
            g=2*np.pi*q/K; h=np.sin(g); UV_.append((uid+np.cos(g)*w,slen[i]+uid)); vs.append(p+b*np.cos(g)*w*k+o*(h if h>0 else h*flat)*th*(k**.6))
    if hug and c=='Hair': vs=list(under_brim(vs))
    f=grid(vs,K,n,True); f.append(range(K)); f.append(range(K*(n-1)+K-1,K*(n-1)-1,-1))
    return fixn(mesh(name,vs,f,mat,'hair',ol,sub,c,np.array(UV_)))
def sheet(name,guides,fingers,v0=.6,th=.10,off=.05,nv=22,nu=6,groove=.35,mat='hair',brim=True,hug=True):
    '''guides: curves from front edge to back edge. fingers: (u0,u1,length,tip u shift,blunt)'''
    G=np.array([spline(g,60) for g in guides]); m=len(G); fs=[];allv=[];nb=0;UV_=[]
    def S(u,v):
        c=np.array([np.array([np.interp(v*59,np.arange(60),g[:,k]) for k in range(3)]) for g in G])
        x=np.clip(u,0,1)*(m-1); i=min(int(x),m-2); t=x-i; Q=np.vstack([2*c[0]-c[1],c,2*c[-1]-c[-2]]); a,b,cc,d=Q[i:i+4]
        return .5*(2*b+(cc-a)*t+(2*a-5*b+4*cc-d)*t*t+(3*b-a-3*cc+d)*t**3)
    for u0,u1,ln,sh,bl in fingers:
        uc=(u0+u1)/2; hw=(u1-u0)/2; F=[];B=[]; SID[0]+=1; uid=SID[0]*3.37; ww=hw*np.linalg.norm(S(1,.5)-S(0,.5))*1.15; fu=[]
        for j in range(nv):
            q=j/(nv-1); v=q*ln; k=max(0,(q-v0)/(1-v0))
            w=(1-k**1.9*(1-bl)); w=max(w,.03)
            for i in range(nu):
                e=-1+2*i/(nu-1); u=uc+sh*k*k+e*hw*w
                P=S(u,v)
                if hug: P=push(P,off)
                du=S(min(u+.02,1),v)-S(max(u-.02,0),v); dv=S(u,min(v+.02,1))-S(u,max(v-.02,0))
                o=nrm(np.cross(du,dv)); o=o if np.dot(o,P-V(0,-.05,P[2]-.25))>0 else -o
                bump=th*(groove*min(1,.25+q)+(1-groove)*k)*(1-e*e)**.6*(1 if bl>.4 else (1-k**3*.8))
                fu.append((uid+e*ww,q*3+uid)); F.append(P+o*bump); B.append(P-o*.045*(1-.5*k))
        F=np.array(F);B=np.array(B)
        if brim: F=under_brim(F); B=under_brim(B-0)
        n=len(F); allv+=list(F)+list(B); UV_+=fu+fu
        for a,b,c_,d in grid(F,nu,nv): fs+=[(nb+a,nb+b,nb+c_,nb+d),(nb+n+d,nb+n+c_,nb+n+b,nb+n+a)]
        for j in range(nv-1):
            for i in (0,nu-1): fs.append((nb+j*nu+i,nb+(j+1)*nu+i,nb+n+(j+1)*nu+i,nb+n+j*nu+i))
        for j in (0,nv-1):
            for i in range(nu-1): a=nb+j*nu+i; fs.append((a,a+1,a+1+n,a+n))
        nb+=2*n
    return fixn(mesh(name,allv,fs,mat,'hair',.010,0,'Hair',np.array(UV_)))
# scalp base (only where hair grows)
vs=[];nA,nB=40,22
for j in range(nB):
    e=-1.0+ (np.pi/2+1.0-.001)*j/(nB-1)
    for i in range(nA):
        t=2*np.pi*i/nA; vs.append(C+RR*1.03*V(math.cos(e)*math.sin(t),-math.cos(e)*math.cos(t),math.sin(e)))
vs=np.array(vs); f=[q for q in grid(vs,nA,nB,True) if all(vs[i][2]>1.35 or vs[i][1]>-.10 for i in q)]
uvS=np.array([(200+2*abs(i-nA/2)/nA*np.pi*1.5,j*.12) for j in range(nB) for i in range(nA)]); fixn(mesh('Scalp',vs,f,'hair',None,uv=uvS))
# nape: hair narrows toward the neck
vs=[]; A2=np.linspace(-2.0,2.0,41)
for z in np.linspace(.9,-1.36,24):
    r=ip(z,[.9,.2,-.4,-.9,-1.2,-1.36],[1.0,.97,.85,.68,.47,.30]); 
    for t in A2: vs.append((1.56*r**1.15*math.sin(t),(-.10+.35*(1-r))+(1.72*r)*math.cos(t),z))
mesh('Nape',vs,grid(vs,41,24),'hair','hair',.012,uv=np.array([(300+t*1.5,z) for z in np.linspace(.9,-1.36,24) for t in A2]))
fixn(bpy.data.objects['Nape'])
top=V(0,-.35,3.0)
# --- blunt fringe
i=0
fg=[]
for x0,ze in ((-1.22,-.02),(-.62,.25),(0,.17),(.56,.25),(1.22,-.02)):
    ax=abs(x0); fg.append([(x0*.22-.03,-.85,2.78),(x0*.62-.02,-1.52,2.32),(x0*.92,-1.84+.17*ax**2,1.40),(x0,-1.72+.17*ax**2,ze)])
sheet('Fringe',fg,[(.0,.09,.90,-.01,.04),(.065,.195,.965,-.014,.24),(.18,.335,1.005,.012,.62),(.32,.375,.97,.012,.08),(.36,.605,1.05,.004,.88),(.60,.655,.975,-.010,.08),(.64,.815,1.0,-.012,.58),(.80,.925,.95,.014,.24),(.90,1,.90,.01,.04)],v0=.82,th=.10,off=.06,nv=24,nu=8,groove=.5)
# --- side panels: sweep from the parting over the temple, past the jaw
for s in(-1,1):
    L=.0 if s<0 else .25
    sg=[[(s*.42,-1.45,2.50),(s*.86,-1.72,1.75),(s*1.10,-1.60,.85),(s*1.27,-1.24,-.10),(s*1.20,-1.02,-1.05),(s*.86,-.98,-2.05-L)],
        [(s*.60,-1.05,2.62),(s*1.34,-1.24,1.75),(s*1.54,-1.10,.75),(s*1.55,-.84,-.15),(s*1.42,-.68,-1.10),(s*1.12,-.66,-1.95)],
        [(s*.68,-.60,2.70),(s*1.50,-.72,1.75),(s*1.70,-.62,.70),(s*1.67,-.46,-.20),(s*1.50,-.30,-1.00),(s*1.26,-.22,-1.65)],
        [(s*.72,-.15,2.72),(s*1.57,-.22,1.75),(s*1.72,-.08,.70),(s*1.63,.14,-.15),(s*1.45,.36,-.85),(s*1.22,.50,-1.42)],
        [(s*.74,.25,2.70),(s*1.56,.28,1.75),(s*1.66,.42,.75),(s*1.55,.60,.05),(s*1.38,.78,-.55),(s*1.18,.92,-1.05)]]
    sheet(f'SidePanel{s}',sg,[(0,.27,.98,.05,.03),(.21,.49,.88,.07,.03),(.43,.73,1.0,.06,.03),(.67,1.0,.92,.03,.03)],v0=.36,th=.15,off=.07,nv=26,groove=.5)
    # broad layered locks: one hooks in along the cheek, one wraps past the jaw, one kicks out behind
    PF=[.35,.75,.95,1,1,.95,.80,.52,.03]
    clump(f'LockC{s}',[(s*.70,-.95,2.56),(s*1.40,-1.05,1.65),(s*1.66,-.84,.65),(s*1.68,-.66,-.25),(s*1.60,-.56,-.95),(s*1.66,-.50,-1.42),(s*1.92,-.42,-1.80)],.25,.08,PF,.12,30)
    clump(f'LockB{s}',[(s*.60,-1.32,2.48),(s*1.14,-1.46,1.65),(s*1.50,-1.16,.70),(s*1.60,-.92,-.20),(s*1.54,-.84,-1.00),(s*1.28,-.90,-1.72),(s*.90,-1.04,-2.22)],.25,.08,PF,.13,32)
    clump(f'LockA{s}',[(s*.48,-1.48,2.44),(s*.98,-1.64,1.65),(s*1.34,-1.36,.75),(s*1.47,-1.10,.0),(s*1.43,-1.00,-.55),(s*1.22,-1.04,-1.00),(s*.95,-1.12,-1.22)],.21,.075,PF,.15,30)
    # one broad flick per side, plus a small one under it
    zt=-.12 if s>0 else -.45
    clump(f'Flick{s}a',[(s*1.30,-1.12,1.30),(s*1.56,-1.05,.75),(s*1.74,-.96,.36),(s*2.02,-.82,.08+zt*.4),(s*2.46,-.62,zt)],.25,.055,[.10,.55,.95,1,.62,.02],.10,20)
    clump(f'Flick{s}b',[(s*1.50,-.80,.75),(s*1.70,-.70,.20),(s*1.76,-.60,-.20),(s*1.92,-.48,-.52),(s*2.14,-.36,-.66+zt*.4)],.17,.05,[.10,.7,1,.7,.02],.10,18)
    # little arches at the parting
    clump(f'Puff{s}',[(-.05+s*.01,-1.52,2.20),(-.05+s*.16,-1.50,2.56),(-.05+s*.42,-1.52,2.44),(s*.80,-1.62,1.90),(s*1.10,-1.72,1.30),(s*1.22,-1.62,.72)],.14,.10,'tip',.13,28,root=.5)
# --- back: smooth combed bands that cross at the centre and run up into the ties
TIE={1:V(1.40,.88,2.12),-1:V(-1.38,1.02,2.00)}
def HS(t,z,off=0.):
    q=math.sqrt(max(1e-4,1-((z-1.08)/(1.76+off))**2)); a=V((1.60+off)*q*math.sin(t),-.10+(1.76+off)*q*math.cos(t),z)
    if z>1.05: return a
    r=float(ip(z,[.9,.2,-.4,-.9,-1.2,-1.36],[1.0,.97,.85,.68,.47,.30])); b=V((1.56*r**1.15+off)*math.sin(t),-.10+.35*(1-r)+(1.72*r+off)*math.cos(t),z)
    k=min(1,max(0,(1.05-z)/.4)); return a*(1-k)+b*k
def onhead(p,off): return HS(math.atan2(p[0]/1.6,(p[1]+.10)/1.76),float(np.clip(p[2],-1.36,2.80)),off)
def band(name,path,w,prof,lift,s=0,th=.05,n=26,nu=9,cone=.26,sink=None):
    P=spline([tuple(HS(t,z,lift)) for t,z in path]+([tuple(TIE[s])] if s else []),n); P=np.array([onhead(p,lift) if i<n*(1-cone) or not s else p for i,p in enumerate(P)])
    for _ in range(3): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    T=nrm(np.gradient(P,axis=0)); vs=[];uv=[]; SID[0]+=1; uid=SID[0]*3.37; F=[];B=[]
    for i,(p,t) in enumerate(zip(P,T)):
        q=i/(n-1); o=outw(p); o=nrm(o-t*np.dot(o,t)); b=np.cross(t,o); k=np.interp(q,np.linspace(0,1,len(prof)),prof)
        near=0 if not s else np.clip((q-(1-cone*1.3))/(cone*1.3),0,1)**1.2
        for a in range(nu):
            e=-1+2*a/(nu-1); x=p+b*e*w*k; lf=lift if sink is None else sink+(lift-sink)*np.clip(q/.17,0,1)**.8; flat=onhead(x,lf+th*(1-e*e)**.55*min(1,k*1.5)); rnd=x+o*(.17*math.sqrt(max(0,1-e*e))-.02)*k**.3
            v=flat*(1-near)+rnd*near; F.append(v); B.append(v-o*.05); uv.append((uid+e*w,q*3+uid))
    if s<0: F=list(under_brim(np.array(F))); B=list(under_brim(np.array(B)))
    fs=[];m=len(F)
    for a,b_,c_,d in grid(F,nu,n): fs+=[(a,b_,c_,d),(m+d,m+c_,m+b_,m+a)]
    for j in range(n-1):
        for i in(0,nu-1): fs.append((j*nu+i,(j+1)*nu+i,m+(j+1)*nu+i,m+j*nu+i))
    for j in(0,n-1):
        for i in range(nu-1): a=j*nu+i; fs.append((a,a+1,a+1+m,a+m))
    return fixn(mesh(name,F+B,fs,'hair','hair',.009,0,'Hair',np.array(uv+uv)))
for s in(-1,1):
    # swept up from the nape
    for k,(t0,z0,w) in enumerate(((.10,-1.22,.24),(.42,-1.18,.26),(.78,-1.04,.27),(1.12,-.80,.26),(1.44,-.50,.24))):
        band(f'Nape{s}_{k}',[(s*t0,z0),(s*(t0*.94+.06),z0*.45+.12),(s*(t0*.62+.36),1.05+.10*k)],w,[.25,.9,1.1,1.1,.95,.62,.42],.015+.010*(k%2),s)
    # crossing bands, lowest first
    for k,(zc,w) in enumerate(((.02,.36),(.78,.40),(1.62,.40)) if s<0 else ((.40,.38),(1.20,.40),(1.98,.34))):
        l=.05+.052*k+(.026 if s>0 else 0)
        band(f'Cross{s}_{k}',[(-s*(.34-.03*k),zc-.34),(-s*.02,zc-.04),(s*.42,zc+.36-.04*k),(s*.80,(zc+.62)*.55+2.0*.45)],w,[.42,.80,1,1.05,1,.72,.42],l,s,th=.085,sink=-.07)
    # gathers around the front and top of the tie
    for k,(t0,z0,w) in enumerate(((1.75,.95,.22),(1.80,1.55,.22),(1.75,2.05,.22),(1.30,2.55,.22),(.60,2.66,.24))):
        if s<0 and k>=2: continue   # hidden by the hat brim
        band(f'Gather{s}_{k}',[(s*t0,z0),(s*(t0*.55+.50),z0*.5+1.06)],w,[.10,.8,1,.9,.62,.42],.05+.012*(k%2),s,n=18,cone=.5)
    # tie
    t=TIE[s]; bpy.ops.mesh.primitive_torus_add(location=t+V(s*.02,.02,.05),major_radius=.165,minor_radius=.045,major_segments=28,minor_segments=10)
    o=bpy.context.object; o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((s*.50,.34,.80)).to_track_quat('Z','Y')
    o.name=f'HairTie{s}'; [q.objects.unlink(o) for q in o.users_collection]; coll('Accessories').objects.link(o); o.data.materials.append(M['cloth']); o.data.shade_smooth()
    # pigtail: ribbons fan out of the tie, arch over at different heights, then hang together
    e=.28 if s<0 else 0
    g0=.10*s; core=[t,(s*1.52+g0*.4,.98,2.44),(s*1.84+g0,1.16,2.66),(s*2.14+g0,1.40+e*.5,2.30),(s*2.34+g0,1.66+e*.8,1.2),(s*2.64+g0,2.02+e,-.3),(s*3.08+g0,2.35+e,-1.9),(s*3.65,2.8+e,-4.1),(s*3.85,3.0+e,-5.8)]
    cc=spline(core,60); k=0
    for ang,rad,w,ln,dz in ((0,.27,.25,1,.0),(45,.27,.24,.93,.10),(92,.27,.25,.97,.02),(140,.26,.24,.90,.12),(188,.27,.25,.99,.0),(232,.27,.24,.92,.09),(276,.27,.25,.96,-.03),(320,.27,.24,.98,.06),(20,.08,.27,1.0,.02)):
        g=math.radians(ang); P=[]
        for q,p in enumerate(core):
            f=[.22,.55,.95,1.15,1.2,1.25,1.35,1.45,1.1][q]
            P.append(V(*p)+rad*1.12*f*V(math.cos(g),math.sin(g),(-.75*math.cos(g)*s if q in(1,2) else 0))+V(0,0,dz*[0,.6,1.1,.4,0,0,0,0,0][q]))
        P=spline(P,46)[:max(8,int(46*ln))]
        nf=lambda p,sv: p-cc[np.argmin(((cc-p)**2).sum(1))]+V(0,0,1e-4)
        clump(f'Tail{s}_{k}',P,w*.90,.10,[.34,.62,.90,1.05,1.12,1.1,1.0,.8,.42,.02],hug=False,nf=nf,n=38,flat=.5); k+=1
    # two slim ribbons that arch higher and leave a gap
    for k,(h,x,w) in enumerate(((.36,.20,.11),(.24,-.12,.085))):
        clump(f'TailLoop{s}_{k}',[t+V(0,0,.06),(s*1.50+g0*.4,.90-x,2.62+h*.6),(s*1.90+g0,1.02-x,2.80+h),(s*2.36+g0,1.26-x,2.36+h*.4),(s*2.62+g0,1.52+e*.6-x,1.1),(s*2.92+g0,1.85+e-x,-.6)],w,.045,[.5,.9,1,1,.8,.03],hug=False,nf=nf,n=30,flat=.5)
    clump(f'TailThin{s}',[t,(s*1.86,1.0,2.86),(s*2.46,1.4,2.3),(s*2.82,1.75,.9),(s*3.25,2.2,-1.0),(s*4.0,2.7,-2.9)],.06,.05,'tip',hug=False,nf=lambda p,sv:V(s,-.4,0),n=40)
def braid(name,pts,r,n,streak=()):
    P=spline(pts,n*6+1); T=nrm(np.gradient(P,axis=0)); k=0
    for j in range(n):
        for side in(-1,1):
            c=min(int((j+(.5 if side>0 else 0))*6)+3,len(P)-1); t=T[c]; o=outw(P[c]); o=nrm(o-t*np.dot(o,t)); b=np.cross(t,o)
            f=r*(.8+.45*j/n if n>12 else 1-.25*j/n); p=P[c]
            q=[p+b*side*f*1.05-t*f*1.5,p+b*side*f*1.15-t*f*.2+o*f*.25,p+b*side*f*.45+t*f*1.0+o*f*.35,p-b*side*f*.35+t*f*1.7]
            clump(f'{name}_{k}',q,f*.62,f*.55,[.25,1,.95,.1],hug=False,nf=lambda a,s,o=o:o,n=9,ol=.009,flat=.7)
            if k in streak: clump(f'{name}_{k}r',[z+o*f*.30+(b*side+t)*f*.27 for z in q],f*.27,f*.38,[.04,1,.62,.02],hug=False,nf=lambda a,s,o=o:o,n=9,mat='redst',ol=.004,flat=.7)
            k+=1
for s in(-1,1):
    e=.28 if s<0 else 0
    braid(f'Braid{s}',[(s*1.52,1.16,1.95),(s*1.70,1.80,.9),(s*2.02,2.50+e,-.6),(s*2.62,2.85+e,-2.2),(s*3.35,3.3+e,-4.0)],.19,17)
braid('TopBraid',[push(V(*p),.26) for p in ((.98,-1.22,2.28),(1.34,-.92,1.80),(1.60,-.42,1.42),(1.66,.18,1.34),(1.52,.78,1.78))],.205,8,range(0,11))
clump('RedLeaf',[(1.12,-.78,2.42),(1.38,-.62,2.08),(1.62,-.44,1.62)],.07,.04,[.02,.7,1,.75,.02],.32,14,mat='redst',ol=.006)
# ================= HAT
from mathutils import Matrix, Vector
def put(o): o.matrix_world=HM; return o
def lathe(name,prof,mat,K=40,ol='dark',w=.018,warp=None,c='Hat'):
    vs=[]
    for r,z in prof:
        for i in range(K):
            t=2*np.pi*i/K; p=V(r*math.cos(t),r*math.sin(t),z); vs.append(warp(p) if warp else p)
    f=grid(vs,K,len(prof),True); return put(fixn(mesh(name,vs,f,mat,ol,w,0,c)))
def droop(p):
    r=math.hypot(p[0],p[1]); q=p.copy(); q[2]-= .13*(r/1.55)**2*(1+.55*(p[0]/1.55)**2*np.sign(-p[0])); return q
br=np.linspace(.3,1.66,12)
o=lathe('Brim',[(r,.05) for r in br]+[(1.69,.02),(1.66,-.01)]+[(r,-.01) for r in br[::-1]],'black',warp=droop)
o.data.materials.append(M['red'])
for p in o.data.polygons:
    ring_i=p.index//40
    if ring_i>=13: p.material_index=2
lathe('Crown',[(.60,.0),(.53,.12),(.50,.35),(.535,.65),(.66,.95),(.82,1.12),(.82,1.16),(.74,1.15),(.3,1.12),(.001,1.11)],'black')
lathe('Band',[(.56,.05),(.60,.07),(.565,.30),(.52,.32)],'red')
# rabbit ears + bow + pearl, in hat space (front = -Y)
def hatclump(n,pts,w,th,prof,mat,nf=(0,-1,0),ol=.016,k=20):
    o=clump(n,pts,w,th,prof,hug=False,nf=lambda p,s:V(*nf),n=k,mat=mat,ol=ol,c='Hat',flat=.8); return put(o)
HI=HM.inverted(); loc=lambda P:[np.array(HI@Vector(q)) for q in P]
E1=loc([(-.92,-.86,3.0),(-1.04,-1.0,3.6),(-1.16,-1.12,4.2),(-1.25,-1.20,4.66)]); E2=loc([(-.74,-.86,3.02),(-.62,-.86,3.5),(-.42,-.78,4.0),(-.28,-.66,4.42)])
pr=[.35,.45,.55,.68,.80,.92,1,1,.88,.45]
for n,e in(('EarL',E1),('EarR',E2)):
    hatclump(n,e,.175,.115,pr,'white'); m=[(np.array(p)+V(0,-.10,0)) for p in e]; m=spline(m,20)[4:17]
    o=hatclump(n+'In',m,.085,.035,[.05,.8,1,1,.8,.05],'pink'); 
    o.modifiers.remove(o.modifiers['Outline'])
for s in(-1,1): hatclump(f'Bow{s}',loc([(-.84,-.80,2.92),(-.84+s*.20,-.88,2.96+s*.13),(-.84+s*.36,-.84,2.92+s*.24)]),.15,.09,[.3,1,.75],'white',k=12)
def ball(n,p,r,mat,c='Hat',par=True,sc=(1,1,1),ol='dark'):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=14,ring_count=9); o=bpy.context.object; o.name=n
    for q in list(o.users_collection): q.objects.unlink(o)
    coll(c).objects.link(o); o.data.shade_smooth(); o.data.materials.append(M[mat])
    L=Matrix.Translation(p)@Matrix.Diagonal((*sc,1)); o.matrix_world=HM@L if par else L
    return o
ball('Pearl',loc([(-1.40,-.66,2.60)])[0],.14,'pearl'); ball('BowKnot',loc([(-.84,-.92,2.92)])[0],.08,'white')
# charm hanging from the brim
e=HM@Vector((-1.58,-.35,-.27)); e=np.array(e)
for i in range(5): ball(f'Chain{i}',e+V(0,-.02,-.10-.13*i),.036,'gold','Accessories',False)
def flat(name,pts,p,d,mat,c='Accessories'):
    n=len(pts); vs=[(p[0]+a,p[1]-d,p[2]+b) for a,b in pts]+[(p[0]+a,p[1]+d,p[2]+b) for a,b in pts]
    f=[range(n),range(2*n-1,n-1,-1)]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=fixn(mesh(name,vs,f,mat,'dark',.01,0,c)); o.data.shade_flat(); return o
t=np.linspace(0,2*np.pi,40,endpoint=False)
sp=[(16*np.sin(a)**3*.0095,-(13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a))*.0100) for a in t]
flat('Spade',sp,e+V(0,-.02,-.88),.03,'cloth'); flat('SpadeStem',[(-.02,.02),(.02,.02),(.075,-.12),(-.075,-.12)],e+V(0,-.02,-.98),.025,'cloth')
ball('Earring',(1.27,-.30,-.78),.09,'red','Accessories',False,(1,1,1.3))
# choker bow
for s in(-1,1):
    clump(f'NeckBow{s}',[(0,-.30,-1.82),(s*.20,-.40,-1.74),(s*.40,-.34,-1.78)],.13,.06,[.3,1,.85],hug=False,nf=lambda p,q:V(0,-1,0),n=12,mat='cloth',c='Accessories')
    clump(f'NeckTail{s}',[(0,-.32,-1.86),(s*.10,-.40,-2.05),(s*.20,-.40,-2.28)],.09,.04,[.4,1,1],hug=False,nf=lambda p,q:V(0,-1,0),n=10,mat='cloth',c='Accessories')
for i in range(4):
    g=math.radians(45+90*i); ball(f'Clover{i}',V(.075*math.cos(g),-.43,-1.84+.075*math.sin(g)),.062,'gold','Accessories',False,(1,.6,1))
# ================= CAMERAS
def cam(n,loc,tgt,lens=85):
    c=bpy.data.cameras.new(n); c.lens=lens; o=bpy.data.objects.new(n,c); coll('Cameras').objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
T0=(0,.3,.85); R0=18.5
def orb(n,az,el=0,t=T0,r=R0,lens=70):
    a,b=math.radians(az),math.radians(el); return cam(n,(t[0]+r*math.sin(a)*math.cos(b),t[1]-r*math.cos(a)*math.cos(b),t[2]+r*math.sin(b)),t,lens)
orb('Front',0); orb('ThreeQuarter',32,3); orb('ThreeQuarterL',-35,3); orb('SideR',90); orb('DiagR',33,0); orb('DiagL',-66,0); orb('SideL',-90); orb('Back',180)
orb('CloseUp',0,0,(0,-1,.1),9,85); orb('CloseUp34',28,2,(0,-.8,.1),9,85)
def ortho(n,loc,rot):
    c=bpy.data.cameras.new(n); c.type='ORTHO'; c.ortho_scale=9; o=bpy.data.objects.new(n,c); coll('Cameras').objects.link(o); o.location=loc; o.rotation_euler=rot
h=math.pi/2
ortho('oF',(.22,-20,.75),(h,0,0)); ortho('oL',(-20,-.40,.75),(h,0,-h)); ortho('oR',(20,.79,.75),(h,0,h)); ortho('oB',(-.50,20,.75),(h,0,2*h))
S.render.engine='CYCLES'; S.cycles.samples=16; S.cycles.use_denoising=False; S.cycles.max_bounces=2; S.cycles.transparent_max_bounces=24
S.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('W'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=lin((74,72,88)); w.color=lin((74,72,88))[:3]
S.camera=bpy.data.objects['ThreeQuarter']
args=sys.argv[1:]; res=int(args[0]) if args else 700
S.render.resolution_x=S.render.resolution_y=res
for c in (args[1].split(',') if len(args)>1 else []):
    S.camera=bpy.data.objects[c]; S.render.filepath=f'{D}r_{c}.png'; bpy.ops.render.render(write_still=True)
S.camera=bpy.data.objects['ThreeQuarter']
dg=bpy.context.evaluated_depsgraph_get()
tri=0
for o in S.objects:
    if o.type=='MESH':
        md=o.modifiers.get('Outline'); 
        if md: md.show_viewport=False
dg.update()
for o in S.objects:
    if o.type=='MESH':
        m=o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); tri+=len(m.loop_triangles)
        md=o.modifiers.get('Outline')
print('TRIS (no outline)',tri,'OBJS',len(S.objects))
for o in S.objects:
    if o.type=='MESH' and o.modifiers.get('Outline'): o.modifiers['Outline'].show_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=D+'head_draft.blend')
