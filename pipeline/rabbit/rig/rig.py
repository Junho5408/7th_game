# armature + analytic skin weights for body_v4.blend -> rig/char_rig.blend
import bpy,math,re,json,numpy as np
from mathutils import Vector
R='/tmp/work/'
bpy.ops.wm.open_mainfile(filepath=R+'body/body_v6.blend')
V=lambda *a:np.array(a,float); nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def spline(P,n):
    P=np.array(P,float); T=np.linspace(0,len(P)-1,n); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for t in T:
        i=min(int(t),len(P)-2); u=t-i; a,b,c,d=Q[i:i+4]; o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o)
def sm(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
B={}   # name -> (head, tail, parent)
def bone(n,h,t,p=None): B[n]=(np.array(h,float),np.array(t,float),p); return n
SD={'L':1,'R':-1}
bone('root',(0,0,-25.5),(0,1.5,-25.5)); bone('hips',(0,.0,-8.6),(0,-.05,-6.7),'root'); bone('spine',(0,-.05,-6.7),(0,-.10,-5.0),'hips'); bone('chest',(0,-.10,-5.0),(0,.15,-2.2),'spine'); bone('neck',(0,.15,-2.2),(0,.12,-1.2),'chest'); bone('head',(0,.12,-1.2),(0,.12,2.6),'neck')
SH,EL,WR=V(1.50,.32,-2.85),V(4.25,.46,-5.42),V(6.92,.21,-7.97)
SA=spline([(2.02,.38,-3.42),(3.2,.44,-4.44),(4.7,.42,-5.90),(5.95,.32,-7.02),(7.0,.20,-7.92)],34); SB=spline([(1.95,.85,-4.35),(2.65,1.35,-5.55),(3.0,2.5,-7.6),(3.75,4.3,-10.2),(5.62,6.05,-12.25)],34)
TC=[(1.40,.88,2.12),(2.24,1.45,2.30),(2.44,1.75,1.0),(2.80,1.95,-.6),(3.40,2.45,-2.8),(4.30,3.40,-5.3),(5.55,4.95,-7.7),(6.75,6.7,-10.0),(7.1,7.7,-12.2),(6.6,8.1,-14.0)]
BC=[(1.52,1.16,1.95),(1.85,2.1,.2),(2.55,3.05,-1.3),(3.55,4.3,-3.0),(5.15,5.5,-4.7),(6.7,6.4,-6.5),(7.9,7.0,-8.5),(8.45,7.45,-10.1),(8.30,8.0,-12.4)]
CH={}  # secondary chains: list of bone names, root first
for S,s in SD.items():
    m=lambda p:V(p[0]*s,p[1],p[2])
    bone('clavicle.'+S,m((.30,.30,-2.55)),m(SH),'chest'); bone('upperarm.'+S,m(SH),m(EL),'clavicle.'+S); bone('forearm.'+S,m(EL),m(WR),'upperarm.'+S)
    d=nrm(V(.60,-.04,-.80)); y=V(0,-1,0); y=nrm(y-d*np.dot(y,d)); nn=np.cross(d,y); nn*=np.sign(-nn[0]); bone('hand.'+S,m(WR),m(WR+d*1.1),'forearm.'+S)
    for i,(o,ln) in enumerate(((.345,1.0),(.115,1.14),(-.115,1.08),(-.33,.86))):
        p=WR+d*(1.08-.05*abs(i-1))+y*o; k=p+d*ln*.42+nn*.03; bone(f'finger{i+1}a.{S}',m(p),m(k),'hand.'+S); bone(f'finger{i+1}b.{S}',m(k),m(p+d*ln+nn*.22),f'finger{i+1}a.{S}')
    p=WR+d*.28+y*.27; k=p+d*.36+y*.28; bone(f'thumba.{S}',m(p),m(k),'hand.'+S); bone(f'thumbb.{S}',m(k),m(p+d*.98+y*.46+nn*.2),f'thumba.{S}')
    bone('thigh.'+S,m((1.30,-.02,-10.2)),m((1.37,.05,-16.7)),'hips'); bone('shin.'+S,m((1.37,.05,-16.7)),m((1.42,.60,-24.2)),'thigh.'+S); bone('foot.'+S,m((1.42,.60,-24.2)),m((1.43,-.90,-25.1)),'shin.'+S); bone('toe.'+S,m((1.43,-.90,-25.1)),m((1.46,-2.1,-25.3)),'foot.'+S)
    for nm,C,par in (('tail',TC,'head'),('braid',BC,'head')):
        P=[m(p) for p in C]; L=[]
        for i in range(len(P)-1): L.append(bone(f'{nm}{i}.{S}',P[i],P[i+1],L[-1] if L else par))
        CH[f'{nm}.{S}']=L
    for c,(q,par) in enumerate(((.22,'upperarm'),(.62,'forearm'),(.985,'forearm'))):
        i=int(round(q*33)); L=[]; f=[.10,.40,.70,1.0]
        P=[m(SA[i]+(SB[i]-SA[i])*h) for h in f]
        for k in range(3): L.append(bone(f'sleeve{c}{k}.{S}',P[k],P[k+1],L[-1] if L else f'{par}.{S}'))
        CH[f'sleeve{c}.{S}']=L
SZ=[-7.0,-8.7,-10.4,-12.1]; EH=[1.80,2.45,3.10,3.80]; EF=[-1.60,-2.08,-2.50,-3.0]; EB=[1.32,1.98,2.65,3.12]; NS=10
def ell(t,k): return V(EH[k]*math.sin(t),(EF[k]+EB[k])/2-(EB[k]-EF[k])/2*math.cos(t),SZ[k])
for c in range(NS):
    t=2*math.pi*c/NS; P=[ell(t,k) for k in range(4)]; L=[]
    for k in range(3): L.append(bone(f'skirt{c}{k}',P[k],P[k+1],L[-1] if L else 'hips'))
    CH[f'skirt{c}']=L
for S,s in SD.items():   # weapon grips: Y axis runs along the handle, towards the thumb
    d=nrm(V(.60,-.04,-.80)); y=V(0,-1,0); y=nrm(y-d*np.dot(y,d)); nn=np.cross(d,y); nn*=np.sign(-nn[0]); p=WR+d*.92+nn*.24; bone('weapon.'+S,p*V(s,1,1),(p+y*1.6)*V(s,1,1),'hand.'+S)
bone('weapon_back',(-1.3,2.1,-6.2),(.6,2.1,-3.2),'chest'); bone('weapon_hip',(3.35,-.2,-6.9),(3.85,1.3,-7.7),'hips')
exec(open(R+'rig/face_rig.py').read())
N=list(B); ID={n:i for i,n in enumerate(N)}
# ---------------- armature object
ad=bpy.data.armatures.new('CharacterRig'); arm=bpy.data.objects.new('CharacterRig',ad); bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active=arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n,(h,t,p) in B.items():
    e=ad.edit_bones.new(n); e.head=h; e.tail=t; e.use_deform=n!='root' and not n.startswith('weapon')
    if p: e.parent=ad.edit_bones[p]; e.use_connect=bool(np.linalg.norm(np.array(B[p][1])-h)<1e-6 and p!='root')
bpy.ops.object.mode_set(mode='OBJECT'); arm.show_in_front=True; ad.display_type='OCTAHEDRAL'
cols={k:ad.collections.new(k) for k in('Weapon','Body','Fingers','Hair','Sleeves','Skirt')}
for b in ad.bones: cols['Weapon' if b.name.startswith('weapon') else 'Fingers' if re.match('finger|thumb',b.name) else 'Hair' if re.match('tail|braid',b.name) else 'Sleeves' if b.name.startswith('sleeve') else 'Skirt' if b.name.startswith('skirt') else 'Body'].assign(b)
# ---------------- weights: every function returns an (n, bones) matrix
def Z(n): return np.zeros((n,len(N)))
def put(W,n,w): W[:,ID[n]]+=w
def trunk(P):
    W=Z(len(P)); z=P[:,2]; a=sm(-7.1,-6.2,z); b=sm(-5.5,-4.5,z); put(W,'hips',1-a); put(W,'spine',a*(1-b)); put(W,'chest',a*b); return W
def necky(P):
    W=trunk(P); a=sm(-2.35,-1.9,P[:,2]); W*=(1-a)[:,None]; b=sm(-1.6,-1.0,P[:,2]); put(W,'neck',a*(1-b)); put(W,'head',a*b); return W
def one(n): 
    def f(P): W=Z(len(P)); put(W,n,1.); return W
    return f
def poly(P,C):   # arc parameter (in segments) of the nearest point on a polyline
    C=np.array(C); best=np.full(len(P),1e9); u=np.zeros(len(P))
    for i in range(len(C)-1):
        a,b=C[i],C[i+1]; t=(P-a)@(b-a)/((b-a)@(b-a)); lo=-9 if i==0 else 0; hi=9 if i==len(C)-2 else 1; t=np.clip(t,lo,hi); d=np.linalg.norm(P-a-np.clip(t,0,1)[:,None]*(b-a),axis=1); k=d<best; best[k]=d[k]; u[k]=i+t[k]
    return u
def chain(P,L,u,scale=1.):   # linear blend between bone centres
    W=Z(len(P)); x=np.clip(u-.5,0,len(L)-1); i=np.minimum(x.astype(int),len(L)-2); f=x-i; f=f*f*(3-2*f); r=np.arange(len(P)); idx=np.array([ID[q] for q in L]); np.add.at(W,(r,idx[i]),1-f); np.add.at(W,(r,idx[i+1]),f); return W*np.reshape(scale,(-1,1))
def side(P): return 'L' if P[:,0].mean()>0 else 'R'
def mir(P,S): return P*V(SD[S],1,1)
def armw(P,S,inner=True):
    Q=mir(P,S); d=nrm(WR-SH); a=(Q-SH)@d; le=(EL-SH)@d; lw=(WR-SH)@d; W=Z(len(P)); c=sm(-.35,.45,a); u=sm(0.,1.0,a); f=sm(le-.65,le+.65,a); h=sm(lw-.15,lw+.35,a)
    put(W,'chest',1-c); put(W,'clavicle.'+S,c*(1-u)); put(W,'upperarm.'+S,c*u*(1-f)); put(W,'forearm.'+S,c*u*f*(1-h)); put(W,'hand.'+S,c*u*f*h); return W
def sleevew(P,S,q,h,base):   # q along the arm 0..1, h drop 0..1 ; base = arm weights of the ring centre
    k=sm(.08,.42,h); W=base*(1-k)[:,None]; cq=[.22,.62,.985]; u=np.clip((h-.10)/.30,0,3)
    for c in range(3):
        w=np.interp(q,cq,[1. if j==c else 0. for j in range(3)]); W+=chain(P,CH[f'sleeve{c}.{S}'],u,k*w)
    return W
def ringbase(q,S):
    x=np.clip(q,0,1)*33; i=np.minimum(x.astype(int),32); f=(x-i)[:,None]; C=SA[i]*(1-f)+SA[i+1]*f; W=armw(C*V(SD[S],1,1),S); W[:,ID['forearm.'+S]]+=W[:,ID['hand.'+S]]; W[:,ID['hand.'+S]]=0; return W
SLV={}
def sleeve(P):
    S=side(P); n=len(P); r=np.arange(n); q=(r//61)/33.; j=np.abs(r%61-30); h=np.clip((j-5)/25.,0,1); W=sleevew(P,S,q,h,ringbase(q,S)); SLV[S]=(P,W); return W
def cufflace(P):
    S=side(P); n=len(P); j=np.abs((np.arange(n)%190)/189.*60-30); h=np.clip((j-5)/25.,0,1); q=np.ones(n); return sleevew(P,S,q,h,ringbase(q,S))
YK={}
def yoke(P):
    S=side(P); n=len(P); u=(np.arange(n)//12)/59.; sp,sw=SLV[S]; sp,sw=sp[6*61:7*61],sw[6*61:7*61]; last=P[59*12:]; k=np.linalg.norm(last[:,None]-sp[None],axis=2).argmin(1); E=np.tile(sw[k],(60,1)); T=Z(n); a=sm(0,.5,u)*.5; put(T,'chest',1-a); put(T,'clavicle.'+S,a)
    f=sm(.05,1.,u)[:,None]; W=T*(1-f)+E*f; YK.setdefault(S,[]).append((P,W)); return W
def near(D):
    def f(P):
        A=[x for x in D[side(P)]]; Q=np.vstack([a for a,_ in A]); W=np.vstack([b for _,b in A]); return W[np.array([np.linalg.norm(Q-p,axis=1).argmin() for p in P])]
    return f
def nearsleeve(P):
    S=side(P); Q,W=SLV[S]; Q,W=Q[6*61:],W[6*61:]; return W[np.array([np.linalg.norm(Q-p,axis=1).argmin() for p in P])]
def rigid(f): return lambda P:np.tile(f(P.mean(0,keepdims=True)),(len(P),1))
def skirtw(P,low=1.):
    z=P[:,2]; k=[np.interp(-z,[-q for q in SZ],E) for E in(EH,EF,EB)]; t=np.arctan2(P[:,0]/k[0],-(P[:,1]-(k[1]+k[2])/2)/((k[2]-k[1])/2)); x=(t/(2*math.pi)*NS)%NS; i=x.astype(int)%NS; f=x-x.astype(int); u=np.clip((-7.0-z)/1.7,0,3); a=sm(-6.75,-8.2,z)*low; W=trunk(P)*(1-a)[:,None]
    W[:,:]=W; 
    for c in range(NS): 
        w=np.where(i==c,1-f,0)+np.where((i+1)%NS==c,f,0)
        if w.any(): W+=chain(P,CH[f'skirt{c}'],u,a*w)
    return W
def legw(P):
    S=side(P); W=Z(len(P)); z=P[:,2]; t=sm(-9.6,-11.0,z); k=sm(-15.7,-17.7,z); put(W,'hips',1-t); put(W,'thigh.'+S,t*(1-k)); put(W,'shin.'+S,t*k); return W
def shorts(P):
    W=Z(len(P)); z=P[:,2]; t=sm(-9.2,-11.2,z)*1.0; l=sm(-.5,.5,P[:,0]); put(W,'hips',1-t); put(W,'thigh.L',t*l); put(W,'thigh.R',t*(1-l)); return W
def bootw(P):
    S=side(P); W=Z(len(P)); a=sm(-24.65,-23.6,P[:,2]); e=sm(-.65,-1.15,P[:,1])*(1-a); put(W,'shin.'+S,a); put(W,'toe.'+S,e); put(W,'foot.'+S,1-a-e); return W
def hairchain(nm,C,free=None):
    def f(P):
        S=side(P); u=poly(mir(P,S),C); a=sm(.05,.8,u); W=chain(P,CH[f'{nm}.{S}'],u,a); put(W,'head',1-a); return W
    return f
def fing(P,nm,S):
    a,b=B[f'{nm}a.{S}'][0],B[f'{nm}b.{S}']; d=nrm(b[1]-a); t=(P-a)@d; k=(b[0]-a)@d; h=sm(-.12,.14,t); g=sm(k-.13,k+.13,t); W=Z(len(P)); put(W,'hand.'+S,1-h); put(W,f'{nm}a.{S}',h*(1-g)); put(W,f'{nm}b.{S}',h*g); return W
def bellw(P): S=side(P); return one(f'sleeve22.{S}')(P)
def collar(P):
    W=trunk(P); k=.55*sm(.9,2.1,np.abs(P[:,0]))*sm(-4.2,-2.9,P[:,2]); W*=(1-k)[:,None]
    for S in 'LR': put(W,'clavicle.'+S,k*(P[:,0]*SD[S]>0))
    return W
fan=lambda P:.45*skirtw(P)+.55*rigid(trunk)(np.array(P)*V(1,1,0)+V(0,0,-6.4))
plush=lambda P:trunk(P*V(1,1,0)+V(0,0,-6.4))
back=lambda P:trunk(P)
RULES=[(r'Arm[-\d]',lambda P:armw(P,side(P))),('Palm',lambda P:armw(P,side(P))),('Glove',lambda P:armw(P,side(P))),
 (r'Sleeve[-\d]',sleeve),('Lining',sleeve),('CuffLace',cufflace),('Cuff(Bow|Button|Knot|Ring|Slot)',lambda P:rigid(nearsleeve)(P)),(r'Bell(Rim|Loop|Slit)?[-\d]|Tassel',bellw),('PipeSl',nearsleeve),
 ('Chevron',nearsleeve),(r'Yoke[-\d]',yoke),('Yoke(Edge|Ring)',near(YK)),('Card',lambda P:.55*one('upperarm.R')(P)+.45*one('clavicle.R')(P)),
 ('Leg|Knee',legw),('Thigh|Buckle',legw),('Sock|Ankle|Bead',legw),(r'Boot|Foot|Heel|Sole|Toe|Tongue|BackSeam|Eye(In)?-?1\d|Lace-?1',bootw),('Shorts',shorts),
 ('Skirt|Ruffle|Harlequin|Patch|Hem|Hip|BackTail|RedTail',skirtw),('Fan',fan),('Plush|BlueB|RedLoop|Eye(Black|Red|Rim)$',plush),('Eyelet|Belt|BackLoop|BackBell',trunk),
 ('Torso',trunk),('Collar',collar),('Emblem|Leaf',trunk),('Neck$|Choker|NeckBow|NeckTail|Clover',necky),('Tail(Loop|Split|Wisp|Thin)?-?1',hairchain('tail',TC)),('Braid',hairchain('braid',BC))]
obs=[o for o in bpy.data.objects if o.type=='MESH']; pr=lambda o:(0 if re.match('Sleeve',o.name) else 1 if re.match('Lining',o.name) else 2 if re.match(r'Yoke[-\d]',o.name) else 3); obs.sort(key=pr)
for o in obs:   # shoulder skin hidden under the collar is slimmed so it cannot poke through
    if re.match(r'Arm-?1$',o.name):
        d=nrm(WR-SH)
        for v in o.data.vertices:
            q=mir(np.array(v.co)[None],side(np.array([v.co])))[0]; a=(q-SH)@d; k=max(.30*(1-float(sm(-.05,.45,a))),.17*float(sm(.12,-.22,q[1])*(1-sm(1.1,1.7,a)))); c=SH+d*a; q=q+(c-q)*k; v.co=(q[0]*(1 if v.co.x>0 else -1),q[1],q[2])
tv=bpy.data.objects['Torso'].data.vertices
for v in tv:
    k=float(sm(1.0,1.35,abs(v.co.x))*sm(-4.9,-4.4,v.co.z))*.16; v.co.x*=1-k; v.co.y=.1+(v.co.y-.1)*(1-k)
rep={}; mx=0
for o in obs:
    P=np.array([o.matrix_world@v.co for v in o.data.vertices]); fn=None; key='head'
    m=re.match(r'Finger(-?1)(\d)$',o.name); t=re.match(r'Thumb(-?1)$',o.name); keep=dict(SLV) if o.name.startswith('Lining') else None
    if m: W=fing(P,f'finger{int(m[2])+1}','L' if m[1]=='1' else 'R'); key='finger'
    elif t: W=fing(P,'thumb','L' if t[1]=='1' else 'R'); key='thumb'
    else:
        for rx,f in RULES:
            if re.match(rx,o.name) and o.users_collection[0].name not in('Hat',): fn=f; key=rx; break
        W=(fn or one('head'))(P)
    if keep: SLV.update(keep)
    if key=='head': rep.setdefault('head',set()).add(re.sub(r'[-\d_]+','',o.name))
    if len(W)>0:   # at most four influences, normalised
        o4=np.argsort(-W,axis=1)[:,4:]; np.put_along_axis(W,o4,0,1); W/=W.sum(1,keepdims=True); mx=max(mx,(W>1e-4).sum(1).max())
    for j in np.nonzero(W.max(0)>1e-4)[0]:
        g=o.vertex_groups.new(name=N[j]); w=np.round(W[:,j],3)
        for val in np.unique(w[w>0]): g.add(np.nonzero(w==val)[0].tolist(),float(val),'REPLACE')
    a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',P.astype('f').ravel())
    md=o.modifiers.new('Rig','ARMATURE'); md.object=arm; o.modifiers.move(len(o.modifiers)-1,0); mw=o.matrix_world.copy(); o.parent=arm; o.matrix_world=mw
for n,k in FACEREST.items(): bpy.data.objects[n].data.attributes['rest'].data.foreach_set('vector',k.astype('f').ravel())
for p in('blink','joy','mouth_open'): 
    arm[p]=0.0; arm.id_properties_ui(p).update(min=0,max=1)
for n in FACEREST.keys()|{'Lash1','Lash-1'}:
    for kb in bpy.data.objects[n].data.shape_keys.key_blocks[1:]:
        d=kb.driver_add('value').driver; d.type='SUM'; v=d.variables.new(); v.type='SINGLE_PROP'; v.targets[0].id=arm; v.targets[0].data_path=f'["{kb.name}"]'
print('HEAD-RIGID',sorted(rep['head'])); print('MAX INFLUENCES',mx,'BONES',len(N))
# colours that depend on position must follow the rest pose, not the moving one
nn=0
for mt in bpy.data.materials:
    if not mt.node_tree: continue
    nt=mt.node_tree
    for l in list(nt.links):
        if l.from_node.type=='NEW_GEOMETRY' and l.from_socket.name=='Position' and not (l.to_node.type=='VECT_MATH' and l.to_node.operation=='ADD'):
            a=nt.nodes.get('RestPos') or nt.nodes.new('ShaderNodeAttribute'); a.name='RestPos'; a.attribute_name='rest'; s=l.to_socket; nt.links.new(a.outputs['Vector'],s); nn+=1
print('REST LINKS',nn); print('UNPACKED',[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file]); [i.pack() for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
HROLL=-90
exec(open(R+'rig/hammer.py').read())
# puffed sleeves: the two cloth sides move apart
for o in list(bpy.data.objects):
    m=re.match(r'(Sleeve|Lining|CuffLace)(-?1)$',o.name)
    if not m: continue
    S='L' if m[2]=='1' else 'R'; s=SD[S]; P=np.array([v.co for v in o.data.vertices]); n=len(P); T_=nrm(np.gradient(SA,axis=0)); r=np.arange(n)
    if m[1]=='CuffLace': c=(r%190)/189.*60-30; q=np.ones(n)
    else: c=(r%61)-30.; q=(r//61)/33.
    h=np.clip((np.abs(c)-5)/25.,0,1); i=np.clip(np.round(q*33).astype(int),0,33); D_=SB[i]-SA[i]; t=T_[i]; dn=nrm(D_-t*np.sum(D_*t,1,keepdims=True)); sd=np.cross(t,dn)*V(s,1,1)*1.
    side_=np.sign(np.sum((P-(SA[i]+(SB[i]-SA[i])*h[:,None])*V(s,1,1))*sd,1)); med=np.sign(np.median((side_*np.sign(c))[np.abs(c)>8])); amp=.95*np.sin(np.pi*h**.75)**1.1*sm(.25,.85,q)
    if not o.data.shape_keys: o.shape_key_add(name='Basis')
    k=o.shape_key_add(name='puff',from_mix=False); k.data.foreach_set('co',(P+sd*(amp*np.sign(c)*med)[:,None]).astype('f').ravel()); d=k.driver_add('value').driver; d.type='SUM'; va=d.variables.new(); va.targets[0].id=arm; va.targets[0].data_path='["puff"]'
json.dump({'chains':CH,'bones':{n:[h.tolist(),t.tolist(),p] for n,(h,t,p) in B.items()}},open(R+'rig/rig.json','w'))
bpy.ops.wm.save_as_mainfile(filepath=R+'rig/char_rig.blend',compress=True)
