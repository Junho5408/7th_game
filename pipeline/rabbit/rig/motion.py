# body motion functions + spring-bone simulation, baked to an action
from lib import *
import json
J=json.load(open(R+'rig/rig.json')); CH=J['chains']; BN=J['bones']
def sm(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def pose_at(t,seg):   # -> dict bone: [(axis,deg)...] ; blend of idle, walk, wave
    P={}; s=math.sin; pi=math.pi
    def add(n,ax,d): P.setdefault(n,[]).append((ax,d))
    wI,wK,wV=seg(t); br=s(2*pi*t/3.2)
    ph=2*pi*t/1.10; st=s(ph)
    add('spine',X,.8*br*(1-wK)+3*wK); add('chest',X,-1.2*br*(1-wK)); add('neck',X,.6*br-1.5*wK)
    add('hips',Zz,-7*st*wK); add('chest',Zz,12*st*wK); add('hips',Y,-3.0*math.cos(ph)*wK+1.2*s(2*pi*t/4)*(1-wK)); add('spine',Y,3.0*math.cos(ph)*wK-1.2*s(2*pi*t/4)*(1-wK)); add('head',Zz,-5*st*wK)
    look=wI[1]; add('neck',Zz,14*look); add('head',Zz,20*look); add('head',X,3*abs(look)); add('head',Y,-5*wV)
    for S,sg in(('L',1),('R',-1)):
        p=ph+(0 if sg>0 else pi); th=-23*s(p)-3; kn=5+44*max(0,math.cos(p-.15))**1.5+11*max(0,-math.cos(p)); fw=-10*max(0,s(p))**1.5+26*max(0,-s(p))**1.6; add('thigh.'+S,X,th*wK); add('shin.'+S,X,kn*wK); add('foot.'+S,X,(fw-th-kn)*wK); add('toe.'+S,X,-.8*max(0,fw)*wK)
        v=wV if sg<0 else 0
        add('upperarm.'+S,Y,sg*((20+1.0*br-9*wK)*(1-v)-62*v)); add('upperarm.'+S,X,(18*s(p)+5)*wK-8*v); add('forearm.'+S,X,(-13+11*s(p))*wK-6*(1-wK)*(1-v)); add('clavicle.'+S,Y,sg*(-8*v-.8*br))
        if v: add('forearm.'+S,Y,-sg*(38+16*s(2*pi*t*1.7))*v); add('hand.'+S,Y,-sg*10*s(2*pi*t*1.7-.5)*v)
        for i in range(1,5):
            for k in'ab': add(f'finger{i}{k}.{S}',Y,sg*(9+2.5*i)*(1-v))
    return P
N=list(BN); 
class Rig:
    def __init__(s,a):
        s.rest={n:a.data.bones[n].matrix_local.copy() for n in N}; s.par={n:BN[n][2] for n in N}; s.rq={n:s.rest[n].to_quaternion() for n in N}
        s.rel={n:(s.rest[s.par[n]].inverted()@s.rest[n] if s.par[n] else s.rest[n]) for n in N}
        s.sec={b for L in CH.values() for b in L}; s.main=[n for n in N if n not in s.sec]
    def fk(s,P,root):
        M={}; Q={}
        for n in s.main:
            q=Quaternion()
            for ax,d in P.get(n,()): q=Quaternion(ax,math.radians(d))@q
            q=s.rq[n].inverted()@q@s.rq[n]; Q[n]=q; b=q.to_matrix().to_4x4()
            if n=='root': b=Matrix.Translation(s.rq[n].inverted()@root)@b
            M[n]=(M[s.par[n]]@s.rel[n] if s.par[n] else s.rel[n])@b
        return M,Q
CAP=[('thigh.L',1.28),('thigh.R',1.28),('shin.L',.85),('shin.R',.85),('spine',1.45),('hips',1.7),('chest',1.5)]
HANG=dict(tail=(.05,.15,.30,.42,.50,.55),braid=(.05,.15,.30,.42,.50,.55),sleeve=(.45,.65,.75))   # how much each link prefers to hang straight down
DRAG=dict(tail=1.7,braid=1.6,sleeve=3.6,skirt=.8)
KIND=dict(tail=(.045,.22,.35),braid=(.055,.24,.35),sleeve=(.09,.26,.60),skirt=(.22,.42,.0))  # stiffness, drag, how much rest direction is kept in the world
SZ=[7.0,8.7,10.4,12.1]; EH=[1.80,2.45,3.10,3.80]; ED=[1.46,2.03,2.58,3.06]
def cone(l):   # (inside height range, elliptical radius relative to the skirt surface)
    z=-l.z
    if z<6.2 or z>13.2: return False,9.
    a=float(np.interp(z,SZ,EH)); b=float(np.interp(z,SZ,ED)); return True,math.hypot(l.x/a,(l.y-.12)/b)
class Spring:
    def __init__(s,rg): s.r=rg; s.c={}; s.lim={}
    def step(s,M,Q,carry,first=False):
        r=s.r; seg=[]
        for n,rad in CAP:
            h=M[n].translation; t=M[n]@Vector((0,(Vector(BN[n][1])-Vector(BN[n][0])).length,0)); seg.append((n,rad,h,t))
        HR=(M['hips']@r.rest['hips'].inverted()).to_3x3(); TH={}
        for S in 'LR':
            q=HR.inverted()@(M['thigh.'+S].to_3x3()@Vector((0,1,0))); TH[S]=math.degrees(math.atan2(-q.y,-q.z))
        lf=lambda x,a,k:k*math.log1p(math.exp((x-a)/6))*6
        FR={S:lf(TH[S],20,.85) for S in 'LR'}; BK={S:lf(-TH[S],30,.6) for S in 'LR'}; top=max(FR.values()); bt=max(BK.values())
        LIFT={0:.92*top,1:max(FR['L'],.45*top),9:max(FR['R'],.45*top),2:.6*FR['L'],8:.6*FR['R'],5:-.9*bt,4:-BK['L'],6:-BK['R'],3:-.5*BK['L'],7:-.5*BK['R']}
        for cn,L in CH.items():
            k,dr,wd=KIND[''.join(c for c in cn.split('.')[0] if c.isalpha())]
            if cn in('skirt0','skirt1','skirt2','skirt8','skirt9'): k,dr=.55,.55
            for i,b in enumerate(L):
                pm=M[r.par[b]]; rm=pm@r.rel[b]; h=rm.translation; ln=(Vector(BN[b][1])-Vector(BN[b][0])).length
                d=(rm.to_3x3()@Vector((0,1,0))).normalized(); dw=(r.rest[b].to_3x3()@Vector((0,1,0))).normalized(); sk=int(cn[5:]) if cn.startswith('skirt') else None
                if sk is not None: dw=Matrix.Rotation(math.radians(-LIFT[sk]),3,'X')@dw
                
                hg=HANG.get(cn.rstrip('.LR0123456789'))
                if hg: g=hg[min(i,len(hg)-1)]; dw=(dw*(1-g)+Vector((0,.12,-1))*g).normalized()
                if cn.startswith('sleeve'):   # a raised arm lets the cloth hang straight down
                    up=(M['forearm.'+cn[-1]].to_3x3()@Vector((0,1,0))).z; up=sm(-.35,.55,up); wd=KIND['sleeve'][2]*(1-up)+up; dw=(dw*(1-.85*up)+Vector((.10 if cn[-1]=='L' else -.10,.12,-1))*.85*up).normalized()
                an=J['bones'][L[0]][2]; dm=((M[an]@r.rest[an].inverted()).to_3x3()@dw).normalized(); tg=(dm*(1-wd)+dw*wd).normalized()
                if first: p=h+tg*ln; v=p.copy()
                else:
                    p0,v0=s.c[b]; cm=carry*DRAG.get(cn.rstrip('.LR0123456789'),1); p0=p0+cm; v0=v0+cm; soft=1/(1+.10*i); p=p0+(p0-v0)*(1-dr)+ (h+tg*ln-p0)*k*soft; v=p0
                    p=h+(p-h).normalized()*ln
                for n,rad,a0,a1 in seg:
                    if b.startswith('sleeve') and (n in('chest',) or i==0): continue
                    ax=a1-a0; u=max(0,min(1,(p-a0).dot(ax)/ax.dot(ax))); c=a0+ax*u; q=p-c
                    if sk in(0,1,2,8,9) and n[0]=='t':
                        nf=ax.cross(HR@Vector((1,0,0))).normalized()
                        if q.dot(nf)<.35*q.length: q=(q+nf*(.35*q.length-q.dot(nf)+.3)).normalized()*q.length
                    key=(b,n)
                    if key not in s.lim:
                        A,Bb=Vector(BN[n][0]),Vector(BN[n][1]); pr=Vector(BN[b][1]); x=Bb-A; w=max(0,min(1,(pr-A).dot(x)/x.dot(x))); s.lim[key]=min(rad+(.12 if b[:2]=='sk' else .05),(pr-A-x*w).length*.99)
                    if q.length<s.lim[key]: p=c+q.normalized()*s.lim[key]; p=h+(p-h).normalized()*ln
                if b[0]=='s' and b[1]=='l' or b[:2] in('ta','br'):   # keep sleeves and hair outside the skirt cone
                    H=M['hips']@r.rest['hips'].inverted(); iH=H.inverted()
                    for _ in range(3):
                        z,e=cone(iH@p); key=(b,'cone')
                        if key not in s.lim: s.lim[key]=min(1.50,cone(Vector(BN[b][1]))[1]*.99)
                        if z and e<s.lim[key]:
                            l=iH@p; y0=.12; f=s.lim[key]/max(e,.2); p=H@Vector((l.x*f,y0+(l.y-y0)*f,l.z)); p=h+(p-h).normalized()*ln
                s.c[b]=(p,v); nd=(p-h).normalized(); qw=d.rotation_difference(nd); R3=qw@rm.to_quaternion(); Q[b]=rm.to_quaternion().inverted()@R3; M[b]=Matrix.Translation(h)@R3.to_matrix().to_4x4()
SOLE=[('foot',Vector((1.42,1.0,-25.5))),('foot',Vector((1.43,-.8,-25.5))),('toe',Vector((1.46,-2.0,-25.45)))]
def ground(rg,P):
    M,_=rg.fk(P,Vector()); lo=9
    for S,sg in(('L',1),('R',-1)):
        for b,p in SOLE: lo=min(lo,(M[f'{b}.{S}']@rg.rest[f'{b}.{S}'].inverted()@Vector((p.x*sg,p.y,p.z))).z)
    return -25.5-lo
def bake(a,seg,frames,fps,speed,name,warm=60,sub=2):
    rg=Rig(a); sp=Spring(rg); act=bpy.data.actions.new(name); a.animation_data_create(); a.animation_data.action=act; act.use_fake_user=True; last={}; out=[]
    n8=frames*sub+16; raw=np.array([ground(rg,pose_at(max(0,(i-8)/sub/fps),seg)) for i in range(n8)]); kk=np.exp(-.5*(np.arange(-8,9)/(1.5*sub))**2); kk/=kk.sum(); gs=np.convolve(np.pad(raw,8,mode='edge'),kk,'valid'); print('FOOT ERR',np.abs(gs-raw).max(),'ACC',np.abs(np.diff(gs[::sub],2)).max())
    for f in range(-warm,frames):
        for j in range(sub):
            t=(max(f,0) if f<0 else f+(j+1-sub)/sub)/fps; t=max(0,t); P=pose_at(t,seg); g=float(gs[int(round(t*fps*sub))+8]); M,Q=rg.fk(P,Vector((0,0,g))); first=not sp.c
            w=seg(t)[1]; sp.step(M,Q,Vector((0,speed*w/fps/sub,0)),first)
        if f<0: continue
        for n in N:
            b=a.pose.bones[n]; q=Q[n].copy()
            if n in last and last[n].dot(q)<0: q.negate()
            last[n]=q; b.rotation_quaternion=q; b.keyframe_insert('rotation_quaternion',frame=f+1)
        b=a.pose.bones['root']; b.location=rg.rq['root'].inverted()@Vector((0,0,g)); b.keyframe_insert('location',frame=f+1); out.append(g)
    return act,out
