# builds the red-hand hammer in weapon space (Y = along the shaft, grip at the origin, Z = palm side); exec'd inside rig.py
import bmesh
from mathutils import Matrix
_src=open(R+'body/build_body.py').read()
def hmat(name,base,shade,thr=.1,spec=None,like='BeltDark'):
    m=bpy.data.materials[like].copy(); m.name=name; return m
def lin_(c): return tuple(((v/255)/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in c)+(1,)
LDIR=None
def toon2(name,steps,spec=None,ramp=None):
    """flat bands from the light direction: steps=[(threshold,colour)...]; optional gradient along object Y"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N_=nt.nodes; L_=nt.links; N_.clear()
    o=N_.new('ShaderNodeOutputMaterial'); e=N_.new('ShaderNodeEmission'); L_.new(e.outputs[0],o.inputs[0]); g=N_.new('ShaderNodeNewGeometry')
    d=N_.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L_.new(g.outputs['Normal'],d.inputs[0]); d.inputs[1].default_value=tuple(LIGHTDIR)
    mr=N_.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1; L_.new(d.outputs['Value'],mr.inputs[0])
    r=N_.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='LINEAR'; el=r.color_ramp.elements; pts=[]
    for i,(t,c) in enumerate(steps):
        p=(t+1)/2
        if i: pts.append((p-.012,steps[i-1][1]))
        pts.append((p+.012 if i else 0,c))
    el[0].position=pts[0][0]; el[0].color=lin_(pts[0][1]); el[1].position=pts[1][0]; el[1].color=lin_(pts[1][1])
    for p,c in pts[2:]: q=el.new(p); q.color=lin_(c)
    L_.new(mr.outputs[0],r.inputs[0]); out=r.outputs[0]
    if ramp:   # tint towards the finger tips
        at=N_.new('ShaderNodeAttribute'); at.attribute_name='tip'; mx=N_.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MIX'; mu=N_.new('ShaderNodeMath'); mu.operation='MULTIPLY'; vn=N_.new('ShaderNodeValue'); vn.name='FistOpen'; L_.new(at.outputs['Fac'],mu.inputs[0]); L_.new(vn.outputs[0],mu.inputs[1]); L_.new(mu.outputs[0],mx.inputs[0]); dv=vn.outputs[0].driver_add('default_value').driver; dv.type='SCRIPTED'; va=dv.variables.new(); va.name='f'; va.targets[0].id=arm; va.targets[0].data_path='["fist"]'; dv.expression='1-f'; L_.new(out,mx.inputs[6]); r2=N_.new('ShaderNodeValToRGB'); e2=r2.color_ramp.elements; e2[0].position=.46; e2[0].color=lin_(ramp[0]); e2[1].position=.50; e2[1].color=lin_(ramp[1]); L_.new(mr.outputs[0],r2.inputs[0]); L_.new(r2.outputs[0],mx.inputs[7]); out=mx.outputs[2]
    L_.new(out,e.inputs[0]); m.diffuse_color=lin_(steps[-1][1]); return m
LIGHTDIR=None
for q_ in bpy.data.materials['BeltDark'].node_tree.nodes:
    if q_.type=='VECT_MATH' and q_.operation=='DOT_PRODUCT' and LIGHTDIR is None: LIGHTDIR=tuple(q_.inputs[1].default_value)
print('LIGHT',LIGHTDIR)
for p in('weapon','fist','short','puff','phone'): arm[p]=0.
HM_={'hred':toon2('HammerRed',[(-1,(120,10,16)),(-.35,(158,14,16)),(.20,(204,22,18)),(.86,(238,54,32))],ramp=((168,8,64),(226,22,96))),
 'hsil':toon2('HammerSteel',[(-1,(92,82,84)),(-.25,(136,124,122)),(.25,(180,168,162)),(.72,(228,220,212))]),
 'hdk':toon2('HammerDark',[(-1,(34,30,36)),(.15,(58,54,60)),(.8,(96,92,98))]),
 'hwh':toon2('HammerWhite',[(-1,(196,186,198)),(.0,(250,247,248))]),
 'hr2':toon2('HammerRedBand',[(-1,(140,14,18)),(.05,(208,28,26)),(.8,(236,70,52))]),
 'hbow':toon2('HammerBow',[(-1,(116,116,128)),(-.1,(168,168,180)),(.35,(232,232,238))]),
 'hcr':toon2('HammerPattern',[(-1,(96,20,44)),(.1,(142,30,62))])}
OLD=[m for m in bpy.data.materials if m.name.startswith('Outline')]; print('OUTLINE MATS',[m.name for m in OLD])
def hol():
    m=bpy.data.materials.new('HammerLine'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); mx=nt.nodes.new('ShaderNodeMixShader'); t=nt.nodes.new('ShaderNodeBsdfTransparent'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=lin_((58,16,24)); g=nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Backfacing'],mx.inputs[0]); nt.links.new(e.outputs[0],mx.inputs[1]); nt.links.new(t.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); return m
HOL=hol(); HPARTS=[]
Yp=lambda py:(1715-py)/67.7-2.3     # sheet pixels -> distance from the grip
def hobj(name,vs,fs,mat,ol=.02,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in vs],[],[tuple(int(i) for i in f) for f in fs]); me.update(); b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
    o=bpy.data.objects.new(name,me); C_=bpy.data.collections.get('Weapon') or bpy.data.collections.new('Weapon')
    if C_.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(C_)
    C_.objects.link(o); me.materials.append(HM_[mat]); me.materials.append(HOL)
    for p in me.polygons: p.use_smooth=smooth
    if ol: s=o.modifiers.new('Outline','SOLIDIFY'); s.thickness=ol; s.offset=1; s.use_flip_normals=True; s.material_offset=1; s.use_rim=False
    HPARTS.append(o); return o
def turn(name,prof_,mat,K=24,cx=0,cz=0,ol=.02,ax='y'):   # lathe around the shaft (or around Z for the medallion)
    vs=[]; m=len(prof_)
    for y,r_ in prof_:
        for k in range(K): g=2*math.pi*k/K; vs.append((cx+r_*math.cos(g),y,cz+r_*math.sin(g)) if ax=='y' else (cx+r_*math.cos(g),cz+r_*math.sin(g),y))
    fs=[(i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k) for i in range(m-1) for k in range(K)]+[tuple(range(K)),tuple(range(m*K-1,(m-1)*K-1,-1))]; o=hobj(name,vs,fs,mat,ol)
    for p in o.data.polygons[-2:]: p.use_smooth=False
    return o
def step(y0,y1,r_,b=.05): return [(y0,r_-b),(y0+b,r_),(y1-b,r_),(y1,r_-b)]
turn('HmPommel',step(-.30,.30,.76,.10),'hsil',32,0,Yp(1715),ax='z'); turn('HmPommelRed',step(-.34,.34,.55,.03),'hr2',32,0,Yp(1715),.012,ax='z')
def dia(name,w,h,z,cy,mat,ol=.006): return [hobj(name+str(i),[(a*w,cy+b*h,s*z+d) for d in(0,s*.02) for a,b in((-1,0),(0,-1),(1,0),(0,1))],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,ol,False) for i,s in enumerate((-1,1))]
dia('HmPommelDia',.17,.30,.35,Yp(1715),'hsil')
turn('HmCollar',[(Yp(1682),.30),(Yp(1672),.40),(Yp(1640),.36),(Yp(1628),.30)],'hsil'); turn('HmGrip',step(Yp(1632),Yp(1512),.255,.02),'hdk')
for i in range(4): 
    for q in range(3):
        g=2*math.pi*(q/3+.166*(i%2)); y=Yp(1610-26*i); n=V(math.cos(g),0,math.sin(g)); t=V(-math.sin(g),0,math.cos(g)); hobj(f'HmPat{i}{q}',[n*.262*(1 if a==0 else .97)+t*a*.16+V(0,y+b*.17,0) for a,b in((-1,0),(0,-1),(1,0),(0,1))],[(0,1,2,3)],'hcr',0,False)
turn('HmRing1',step(Yp(1512),Yp(1490),.33),'hsil'); turn('HmRed',step(Yp(1492),Yp(1428),.26,.02),'hr2'); turn('HmHub',step(Yp(1428),Yp(1372),.38,.07),'hsil'); turn('HmDark1',step(Yp(1374),Yp(1354),.27,.02),'hdk'); turn('HmRing2',step(Yp(1356),Yp(1330),.34),'hsil')
# trigger lever and stub on the hub
def box(name,P,w,d,mat):   # swept rectangle along a polyline in the XY plane
    P=np.array(P,float); T_=nrm(np.gradient(P,axis=0)); vs=[]
    for p,t in zip(P,T_): n=V(-t[1],t[0],0); vs+=[p+n*w+V(0,0,d),p-n*w+V(0,0,d),p-n*w-V(0,0,d),p+n*w-V(0,0,d)]
    m=len(P); return hobj(name,vs,[(i*4+k,i*4+(k+1)%4,i*4+4+(k+1)%4,i*4+4+k) for i in range(m-1) for k in range(4)]+[(0,1,2,3),(m*4-4,m*4-3,m*4-2,m*4-1)],mat,.016,False)
px=lambda x:(x-296)/67.7
box('HmLever',[(px(222),Yp(1360),0),(px(234),Yp(1400),0),(px(237),Yp(1450),0),(px(230),Yp(1500),0),(px(214),Yp(1540),0)],.10,.20,'hsil'); box('HmLeverArm',[(px(238),Yp(1402),0),(px(285),Yp(1396),0)],.10,.12,'hsil'); box('HmStub',[(px(300),Yp(1388),0),(px(342),Yp(1384),0)],.32,.17,'hsil')
SHORT0,SHORT1=Yp(1330),Yp(990); SH_=4.85      # the white tube telescopes
turn('HmTube',[(SHORT0-.02,.25),(SHORT0,.27),*[(SHORT0+(SHORT1-SHORT0)*k/8,.27) for k in range(1,8)],(SHORT1,.27)],'hwh'); turn('HmCard',step(SHORT1,Yp(908),.285,.01),'hwh'); turn('HmLine',step(SHORT1-.03,SHORT1+.05,.295,.01),'hdk',ol=0); dia('HmCardDia',.17,.42,.27,Yp(945),'hr2',0)
turn('HmRing3',step(Yp(910),Yp(872),.36,.06),'hsil'); turn('HmDark2',step(Yp(874),Yp(812),.23,.02),'hdk'); turn('HmRing4',step(Yp(846),Yp(836),.255,.02),'hsil',ol=.01)
turn('HmVase',[(Yp(y),r_/67.7) for y,r_ in((818,16),(812,29),(798,30),(775,20),(745,20),(715,30),(700,42),(686,45),(676,38),(664,30),(640,32))],'hsil',28)
BY=Yp(585); turn('HmBall',[(-.80,.50),(-.74,.92),(-.55,1.12),(-.2,1.20),(.2,1.20),(.55,1.12),(.74,.92),(.80,.50)],'hsil',40,0,BY,ax='z')
for s_ in(-1,1):
    turn(f'HmMed{s_}',[(s_*.70,.78),(s_*.86,.76),(s_*.88,.66)],'hdk',36,0,BY,.012,ax='z'); turn(f'HmMedIn{s_}',[(s_*.80,.68),(s_*.94,.66),(s_*.96,.58)],'hsil',36,0,BY,.012,ax='z'); turn(f'HmMedKnob{s_}',[(s_*.90,.50),(s_*1.08,.47),(s_*1.12,.36)],'hsil',30,0,BY,.014,ax='z'); hobj(f'HmSlot{s_}',[(a*.46,BY+b*.028,s_*1.13) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],'hdk',0,False)
    # pleated metal bow
    n=17; vs=[]
    for x_,h_ in((1.02,.52),(1.55,.74),(2.18,1.02)):
        for k in range(n): u=2*k/(n-1)-1; vs.append((s_*(x_+.10*(1-u*u)*(x_>2)),BY+u*h_,.20*math.cos(math.pi*k/2)*(.5+.5*(x_>1.2))))
    N1=len(vs); vs+=[(a,b,c-.07) for a,b,c in vs]; f_=[(i*n+k,i*n+k+1,(i+1)*n+k+1,(i+1)*n+k) for i in range(2) for k in range(n-1)]; f_+= [tuple(N1+j for j in q[::-1]) for q in f_]; ed=[k for k in range(n)]+[n+n-1]+[2*n+k for k in range(n-1,-1,-1)]+[n]; f_+=[(ed[i],ed[(i+1)%len(ed)],N1+ed[(i+1)%len(ed)],N1+ed[i]) for i in range(len(ed))]; hobj(f'HmBow{s_}',vs,f_,'hbow',.022,False)
# ---- the big red hand: blobs merged by a voxel remesh, then skinned analytically for the closed fist
FG=[((168,318),(72,205),.60),((238,300),(214,82),.62),((352,300),(396,102),.62)]; TH=((410,425),(540,346),.60)
def cap(P,rs,K=20):
    P=np.array(P,float); T_=nrm(np.gradient(P,axis=0)); vs=[]
    for p,t,(a,b) in zip(P,T_,rs): x=nrm(np.cross(t,V(0,0,1))); z=np.cross(x,t); vs+=[p+x*a*math.cos(g)+z*b*math.sin(g) for g in np.linspace(0,2*math.pi,K,endpoint=False)]
    m=len(P); return vs,[(i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k) for i in range(m-1) for k in range(K)]+[tuple(range(K)),tuple(range(m*K-1,(m-1)*K-1,-1))]
bv,bf=[],[]
def addp(vf): 
    global bv,bf
    o_=len(bv); bv+=vf[0]; bf+=[tuple(i+o_ for i in f) for f in vf[1]]
P2=lambda q:V(px(q[0]),Yp(q[1]),0)
def capsule(a,b,r0,r1,fl=.92):
    a,b=map(np.array,(a,b)); d=nrm(b-a); L=np.linalg.norm(b-a); t=[*(-r0*np.cos(np.linspace(.12,math.pi/2,6))),*np.linspace(0,L,8)[1:-1],*(L+r1*np.sin(np.linspace(0,math.pi/2-.12,7)))]; rs=[]
    for x in t: q=min(1,max(0,x/L)); w=r0+(r1-r0)*q; w*=math.sqrt(max(0,1-min(1,x/r0 if x<0 else 0)**2)) if x<0 else math.sqrt(max(0,1-((x-L)/r1)**2)) if x>L else 1; rs.append((w,w*fl))
    return cap([a+d*x for x in t],rs)
addp(cap([V(px(292)+.0*0,Yp(y),0) for y in(556,540,500,450,400,350,310,285,272)],[(1.05,.62),(1.30,.80),(1.62,1.02),(1.86,1.16),(1.96,1.20),(1.92,1.14),(1.78,1.02),(1.50,.80),(1.1,.5)],36))
for a,b,r_ in FG: addp(capsule(P2(a)+V(0,-.35,0),P2(b)*1.,r_*.98,r_*.94))
addp(capsule(P2(TH[0])+V(-.5,-.4,.15),P2(TH[1]),.74,.58))
me=bpy.data.meshes.new('tmp'); me.from_pydata([tuple(map(float,v)) for v in bv],[],bf); tmp=bpy.data.objects.new('tmp',me); bpy.context.scene.collection.objects.link(tmp); b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); md_=tmp.modifiers.new('r','REMESH'); md_.mode='VOXEL'; md_.voxel_size=.17
dg=bpy.context.evaluated_depsgraph_get(); ev=tmp.evaluated_get(dg).to_mesh(); vs=np.array([v.co for v in ev.vertices]); fs=[tuple(p.vertices) for p in ev.polygons]; bpy.data.objects.remove(tmp)
nb=[set() for _ in vs]
for f in fs:
    for i in range(len(f)): nb[f[i]].add(f[(i+1)%len(f)]); nb[f[(i+1)%len(f)]].add(f[i])
mxn=max(map(len,nb)); I_=np.array([list(s)+[i]*(mxn-len(s)) for i,s in enumerate(nb)])
for w in(.5,-.52,.5,-.52,.5,-.50,.5,.3): vs=vs+(vs[I_].mean(1)-vs)*w
hand=hobj('HmHand',vs,fs,'hred',.05)
FI=np.zeros(len(vs)); fist=vs.copy(); base=[P2(a)+V(0,-.05,0) for a,_,_ in FG]; WT=np.zeros((4,len(vs)))
for i,(a,b,r_) in enumerate(FG): 
    A,B_=base[i],P2(b); d=nrm(B_-A); t=(vs-A)@d; perp=np.linalg.norm(vs-A-np.outer(np.clip(t,0,9),d),axis=1); WT[i]=sm(-.35,.55,t)*(1-sm(r_+.10,r_+.45,perp)); FI=np.maximum(FI,sm(.62,.98,t/np.linalg.norm(B_-A)+.12)*(perp<r_+.3)*.95)
A,B_=P2(TH[0]),P2(TH[1]); d=nrm(B_-A); t=(vs-A)@d; perp=np.linalg.norm(vs-A-np.outer(np.clip(t,0,9),d),axis=1); FI=np.maximum(FI,sm(.60,.98,t/np.linalg.norm(B_-A)+.12)*(perp<.95)*.95); WT[3]=sm(-.2,.9,t)*(1-sm(.75,1.15,perp))
for i,(a,b,r_) in enumerate(FG):   # curl over the palm (+Z)
    A,B_=base[i],P2(b); d=nrm(B_-A); Lf=np.linalg.norm(B_-A)+r_; lt=V(d[1],-d[0],0); q=vs-A; t=q@d; u=q@lt; w=q[:,2]; tt=np.linspace(-1,Lf+1,240); ang=math.radians(285)*np.clip(tt/Lf*1.05,0,1)**.85; ang=np.where(tt<0,0,ang); dt=tt[1]-tt[0]; cy=np.cumsum(np.cos(ang))*dt; cz=np.cumsum(np.sin(ang))*dt; k0=np.searchsorted(tt,0); cy-=cy[k0]; cz-=cz[k0]
    sc_=1.0; cy*=.95; cz*=.86; yy=np.interp(t,tt,cy); zz=np.interp(t,tt,cz); an=np.interp(t,tt,ang); b0=V((i-1)*1.18-.10,A[1]*1.0-.25+(.12 if i==1 else 0),-.05); w2=w*1.05
    P_=np.stack([b0[0]+u*1.08,b0[1]+yy-np.sin(an)*w2,b0[2]+zz+np.cos(an)*w2],1); fist+= (P_-vs)*WT[i][:,None]*(WT[i]>=WT[:3].max(0)-1e-6)[:,None]
q=vs-P2(TH[0]); a_=math.radians(26); Rz=np.array([[math.cos(a_),-math.sin(a_),0],[math.sin(a_),math.cos(a_),0],[0,0,1]]); fist+=((q@Rz.T+P2(TH[0])+V(-.05,.10,.25))-vs)*WT[3][:,None]
for w in(.5,-.5,.5,-.5): fist=fist+(fist[I_].mean(1)-fist)*w
a=hand.data.attributes.new('tip','FLOAT','POINT'); a.data.foreach_set('value',FI.astype('f')); print('HAND',len(vs),'verts')
# ---- put everything on the hand socket, with shape keys for fist / short
def bone_m(n):
    b=arm.data.bones[n]; return b.matrix_local
MW=bone_m('weapon.L'); rollq=Matrix.Rotation(math.radians(HROLL),4,'Y')
for o in HPARTS:
    v0=np.array([v.co for v in o.data.vertices]); o.shape_key_add(name='Basis'); y=v0[:,1]; d=np.where(y>=SHORT1-.03,-SH_,np.where(y>SHORT0,-SH_*(y-SHORT0)/(SHORT1-SHORT0),0))
    if o.name.startswith('HmHand'): k=o.shape_key_add(name='fist',from_mix=False); k.data.foreach_set('co',fist.astype('f').ravel())
    if (d!=0).any(): k=o.shape_key_add(name='short',from_mix=False); q=v0.copy(); q[:,1]+=d; k.data.foreach_set('co',q.astype('f').ravel())
    o.parent=arm; o.parent_type='BONE'; o.parent_bone='weapon.L'; bl=arm.data.bones['weapon.L'].length; o.matrix_parent_inverse=Matrix(); o.matrix_basis=Matrix.Translation((0,-bl,0))@rollq
    for kb in o.data.shape_keys.key_blocks[1:]:
        dr=kb.driver_add('value').driver; dr.type='SUM'; va=dr.variables.new(); va.targets[0].id=arm; va.targets[0].data_path=f'["{kb.name}"]'
    dr=o.driver_add('hide_render').driver; dr.type='SCRIPTED'; va=dr.variables.new(); va.name='w'; va.targets[0].id=arm; va.targets[0].data_path='["weapon"]'; dr.expression='w < 0.5'
for p,v in(('weapon',0.),('fist',1.),('short',1.),('puff',0.),('phone',0.)):
    arm[p]=v; arm.id_properties_ui(p).update(min=0,max=1)
print('HAMMER tris',sum(len(p.vertices)-2 for o in HPARTS for p in o.data.polygons))

# phone for the idle pose, held in the gloved hand
def rbox(name,w,h,z0,z1,rr,mat,ol): 
    out=[(sx*(w-rr)+rr*math.cos(g),sy*(h-rr)+rr*math.sin(g)) for sx,sy,g0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for g in np.radians(np.linspace(g0,g0+90,6))]; n=len(out); return hobj(name,[(a,b,z) for z in(z0,z1) for a,b in out],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,ol,False)
n0=len(HPARTS); rbox('HmPhone',.52,1.05,-.09,.09,.14,'hr2',.018); rbox('HmPhoneScreen',.45,.96,.092,.10,.10,'hdk',0); rbox('HmPhoneCam',.14,.22,-.13,-.09,.08,'hdk',.008)
for s_ in(-1,1): rbox(f'HmPhoneEar{s_}',.13,.36,-.05,.05,.12,'hr2',.014); q=HPARTS[-1]; [setattr(v,'co',(v.co.x+s_*.24,v.co.y+1.32,v.co.z)) for v in q.data.vertices]
for o in HPARTS[n0:]:
    o.name=o.name.replace('Hm','Prop'); o.parent=arm; o.parent_type='BONE'; o.parent_bone='weapon.R'; o.matrix_basis=Matrix.Translation((0,-arm.data.bones['weapon.R'].length+.35,-.0))@Matrix.Rotation(math.radians(90),4,'Y')
    dr=o.driver_add('hide_render').driver; dr.type='SCRIPTED'; va=dr.variables.new(); va.name='w'; va.targets[0].id=arm; va.targets[0].data_path='["phone"]'; dr.expression='w < 0.5'
