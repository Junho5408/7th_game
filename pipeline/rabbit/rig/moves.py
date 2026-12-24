# game motions: foot-planted walk/run/jump/idle, spring simulation, baked actions
from motion import *
pi=math.pi; s_=math.sin; c_=math.cos
def rx(v,d): a=math.radians(d); return (v[0]*c_(a)-v[1]*s_(a), v[0]*s_(a)+v[1]*c_(a))   # (y,z) about X
HIP=(-.02,-10.2); KN=(.05,-16.7); AN=(.60,-24.2); BALL=(-.95,-25.5); HEEL=(1.0,-25.5)
L1=math.dist(HIP,KN); L2=math.dist(KN,AN); A1=math.atan2(KN[0]-HIP[0],-(KN[1]-HIP[1])); A2=math.atan2(AN[0]-KN[0],-(AN[1]-KN[1]))
def smv(xs,ys,t):   # smooth interpolation through keys
    t=min(max(t,xs[0]),xs[-1])
    for i in range(len(xs)-1):
        if t<=xs[i+1]:
            h=xs[i+1]-xs[i]; u=(t-xs[i])/h; m=lambda j:0 if j in(0,len(xs)-1) else (ys[j+1]-ys[j-1])/(xs[j+1]-xs[j-1])
            return ys[i]*(2*u**3-3*u*u+1)+m(i)*h*(u**3-2*u*u+u)+ys[i+1]*(3*u*u-2*u**3)+m(i+1)*h*(u**3-u*u)
def cyc(xs,ys,t):   # periodic version, xs in [0,1)
    X=[x-1 for x in xs]+list(xs)+[x+1 for x in xs]; return smv(X,ys*3,t%1)
def ankle(y,z,pitch):   # foot placed so its ball/heel pivot sits at (y,z) offset from rest
    pv=BALL if pitch>0 else HEEL; q=rx((AN[0]-pv[0],AN[1]-pv[1]),pitch); return (pv[0]+q[0]+y,pv[1]+q[1]+z)
WARN=[]
def ql(L):
    q=Quaternion()
    for ax,d in L: q=Quaternion(ax,math.radians(d))@q
    return q
def aa(q): ax,an=q.to_axis_angle(); return [(tuple(ax),math.degrees(an))]
PIV=Vector((0,0,-8.6))
def r3(root): return Vector(root) if len(root)==3 else Vector((0,*root))
def solve(P,S,foot,root):   # ankle target (y,z,pitch[,outward x]) in the world -> plane angle, thigh/shin angles (radians, + = backwards)
    y,z,fw=foot[:3]; fx=foot[3] if len(foot)>3 else 0; sg=1 if S=='L' else -1; a=ankle(y,z,fw); hq=ql(P['hips']); H=PIV+hq@(Vector((sg*1.30,HIP[0],HIP[1]))-PIV)+r3(root)
    d=Vector((sg*(1.30+fx),*a))-H; h=math.hypot(d.x,d.z); th=math.asin(-d.x/h); D=math.hypot(d.y,h); lim=(L1+L2)*.9993
    if D>lim: WARN.append(D-lim)
    D=min(D,lim); ph=math.atan2(d.y,h); t1=ph-math.acos(max(-1,min(1,(L1*L1+D*D-L2*L2)/(2*L1*D)))); ky,kz=L1*s_(t1),-L1*c_(t1); return th,t1,math.atan2(D*s_(ph)-ky,D*c_(ph)+kz)
def setleg(P,S,th,t1,t2,fw,toe=0,out=0,kin=0):   # kin: the knee swings inwards about the hip-ankle line, the foot stays
    sg=1 if S=='L' else -1; hq=ql(P['hips']); r1=math.degrees(t1-A1); r2=math.degrees(t2-A2); Yq=Quaternion(Y,th)@Quaternion(Zz,math.radians(sg*out*.6)); T=Yq@Quaternion(X,math.radians(r1)); s0=T@Quaternion(X,math.radians(r2-r1)); ax=T@Vector((0,KN[0]-HIP[0],KN[1]-HIP[1]))+s0@Vector((0,AN[0]-KN[0],AN[1]-KN[1])); T=Quaternion(ax,math.radians(sg*kin))@T if kin else T; P['thigh.'+S]=aa(hq.inverted()@T); P['shin.'+S]=[(X,r2-r1)]
    sh=T@Quaternion(X,math.radians(r2-r1)); P['foot.'+S]=aa(sh.inverted()@ql([(X,fw),(Zz,sg*out)])); P['toe.'+S]=[(X,toe)]
def leg(P,S,foot,hipw,toe=0,out=0): dy,dz=hipw[:2]; th,t1,t2=solve(P,S,foot,(dy,dz)); setleg(P,S,th,t1,t2,foot[2],toe,out)
def legr(P,S,foot,root,toe=0,out=0,kin=0): th,t1,t2=solve(P,S,foot,root); setleg(P,S,th,t1,t2,foot[2],toe,out,kin)
def herm(xs,ys,m0,m1,t):
    t=min(max(t,xs[0]),xs[-1]); n=len(xs)
    def m(j):
        if j==0: return m0
        if j==n-1: return m1
        a,b=(ys[j]-ys[j-1])/(xs[j]-xs[j-1]),(ys[j+1]-ys[j])/(xs[j+1]-xs[j]); return 0 if a*b<=0 else 2*a*b/(a+b)*.6+.4*(ys[j+1]-ys[j-1])/(xs[j+1]-xs[j-1])
    for i in range(n-1):
        if t<=xs[i+1]:
            h=xs[i+1]-xs[i]; u=(t-xs[i])/h; return ys[i]*(2*u**3-3*u*u+1)+m(i)*h*(u**3-2*u*u+u)+ys[i+1]*(3*u*u-2*u**3)+m(i+1)*h*(u**3-u*u)
def body(P,hp,yaw,roll,lean,twist,sway=0):
    P['hips']=[(X,hp),(Y,roll),(Zz,yaw)]; P['spine']=[(X,lean*.5-hp*.5),(Y,-roll*.6),(Zz,-yaw*.5+twist*.4)]; P['chest']=[(X,lean*.5-hp*.5),(Y,-roll*.4+sway),(Zz,-yaw*.5+twist*.6)]
def arms(P,S,down,swing,elbow,out=0,twist=0,fing=10,hand=0,clav=0):
    g=1 if S=='L' else -1; P['clavicle.'+S]=[(Y,-g*clav),(X,swing*.10)]; P['upperarm.'+S]=[(Y,g*down),(X,swing),(Zz,g*twist)]; P['forearm.'+S]=[(Y,g*out),(X,-elbow)]; P['hand.'+S]=[(Y,g*hand)]
    for i in range(1,5):
        for k in 'ab': P[f'finger{i}{k}.{S}']=[(Y,g*(fing+2.5*i))]
    P['thumba.'+S]=[(Y,g*fing*.3)]
# ---- arm targets for gestures: wrist position given in chest rest space
V3=Vector; ARM=dict(L=(V3((1.50,.32,-2.85)),V3((4.25,.46,-5.42)),V3((6.92,.21,-7.97)))); ARM['R']=tuple(V3((-p.x,p.y,p.z)) for p in ARM['L'])
def armik(S,W,pole):
    a,e,w=ARM[S]; l1=(e-a).length; l2=(w-e).length; W=V3(W); d=W-a; D=min(d.length,(l1+l2)*.998); d.normalize(); x=(l1*l1+D*D-l2*l2)/(2*D); p=V3(pole)-a; p=(p-d*p.dot(d)).normalized(); E_=a+d*x+p*math.sqrt(max(0,l1*l1-x*x)); W=a+d*D
    q1=(e-a).rotation_difference(E_-a); q2=(q1@(w-e)).rotation_difference(W-E_)@q1; return q1,q1.inverted()@q2
def toward(P,n,q,w): P[n]=aa(ql(P.get(n,())).slerp(q,w))
# every motion: t (s) -> pose dict, root (x,y,z), face dict
def idle(t,T=4.0):   # weight on the right leg, left leg set out to the side, arms held away from the body
    u=2*pi*t/T; P={}; b=s_(2*u-.6); w=s_(u); r=(-.42+.10*w,.05,-.30-.05*b); body(P,1,4+1.0*w,3.0+.5*w,-1.0-1.0*b,-5-1.5*w)
    legr(P,'R',(-.15,0,0,.15),r,0,8); legr(P,'L',(.20,0,0,.85),r,0,15)
    P['neck']=[(X,.6*b),(Zz,1.5*s_(u-.8))]; P['head']=[(X,2.0+.8*s_(2*u-1.2)),(Zz,1.5+2.5*s_(u-1.)),(Y,-3.2-1.0*w)]
    arms(P,'R',10+1.2*b,-2+1.2*s_(2*u-1),15+1.5*s_(2*u-1.3),out=-6,fing=10+2*s_(u),hand=-6,clav=.8*b); arms(P,'L',12+1.2*b,1+1.2*s_(2*u-1.2),17+1.5*s_(2*u-1.5),out=-6,fing=10+2*s_(u-.5),hand=-6,clav=.8*b)
    bl=max(math.exp(-((t%T-1.55)/.055)**2),math.exp(-((t%T-3.35)/.055)**2)); return P,r,dict(blink=min(1,bl*1.05))
GT=3.7
def gesture(t):   # touches the brow with the left hand, right forearm across the waist
    P,r,f=idle(t%4.0); w=sm(.20,1.0,t)*(1-sm(2.2,3.1,t)); v=sm(.05,.75,t)*(1-sm(2.4,3.2,t)); o=s_(2*pi*t/2.4)
    import battle as bt
    hold(P,r,'L',(1.62,-2.75+.05*o,.02+.06*o),(6.8,-1.4,-3.6),w,f=(-.93,-.20,.26),n=(-.16,.97,.10),ease=(sm(.10,.85,t)*(1-sm(2.3,3.2,t))))
    hold(P,r,'R',(-1.25,-2.75,-5.95+.04*o),(-4.8,-.4,-6.4),v,f=(.93,-.34,.12),n=(.05,.55,.83))
    for i in range(1,5):
        for k in 'ab': toward(P,f'finger{i}{k}.R',ql([(Y,-34)]),v)
    f['phone']=1. if .28<t<3.0 else 0.
    P['neck']=P['neck']+[(X,3*w),(Y,3*w)]; P['head']=P['head']+[(X,4*w),(Y,5*w),(Zz,6*w)]; P['chest']=P['chest']+[(Zz,-4*v)]; f['blink']=max(f['blink'],sm(.75,1.0,t)*(1-sm(2.35,2.6,t))); return P,r,f
HL=[(X,0),(Y,-25)]; HR=[(Zz,0)]
WALK=dict(T=1.20,s=.60,A=5.9,c=.95); RUN=dict(T=2/3,s=.40,A=6.5,c=1.0); SPRINT=dict(T=16/30,s=.36,A=7.2,c=1.35)
def speed(c): return 2*c['A']/(c['s']*c['T'])
def gait(c,p,S,bodyf,K):   # stance: planted foot by IK; swing: joint-angle keys joined to the stance with matching speed
    s=c['s']; q=(p+(0 if S=='L' else .5))%1; o=q-p
    def st(x): 
        B,r=bodyf(x-o); y=c['c']-c['A']+2*c['A']*x/s; fw=herm([0,*[a*s for a in K['fx']],s],K['fw'],0,K['fs'],x); return (B,r,(y,0,fw,K['line']))
    B,r=bodyf(p)
    if q<=s: _,_,ft=st(q); th,t1,t2=solve(B,S,ft,r); return B,r,(th,t1,t2,ft[2],-min(max(ft[2],0),52))
    e=.004; out=[]
    for x,d in((s,-e),(0,e)):
        a=[solve(*(lambda B_,r_,f_:(B_,S,f_,r_))(*st(z)))+(st(z)[2][2],) for z in(x,x+d)]; out.append((a[0],[(v-u_)/d for u_,v in zip(*a)]))
    (b0,m0),(b1,m1)=out; R_=math.radians; xs=[s,*[s+(1-s)*k for k in K['x']],1]; fwv=lambda v:v
    t1=herm(xs,[b0[1],*map(R_,K['th']),b1[1]],m0[1],m1[1],q); t2=herm(xs,[b0[2],*map(R_,K['sh']),b1[2]],m0[2],m1[2],q); fw=herm(xs,[b0[3],*K['ft'],b1[3]],m0[3]*.5,m1[3],q); u=(q-s)/(1-s); th=b0[0]+(b1[0]-b0[0])*sm(0,1,u)
    return B,r,(th,t1,t2,fw,-min(max(b0[3],0),52)*(1-sm(0,.35,u)))
KW=dict(line=-1.02,fx=[.14,.78],fw=[-14,0,3,48],fs=170,x=[.22,.45,.70,.88],th=[7,-14,-27,-29],sh=[60,46,3,-20],ft=[50,30,-2,-13])
def walkb(p):
    p%=1; u=2*pi*p; B={}; r=(.48*s_(u-.15),0,-.78-.30*c_(2*2*pi*(p-.06))); yaw=-7.5*c_(u-.15); roll=-3.6*s_(u+.05); body(B,3,yaw,roll,-1.5+.8*c_(2*u),1.75*-yaw); return B,r
def walk(t):
    c=WALK; p=(t/c['T'])%1; u=2*pi*p; L={}
    for S in 'LR': P,r,L[S]=gait(c,p,S,walkb,KW)
    for S in 'LR': setleg(P,S,*L[S])
    yaw=-7.5*c_(u-.15); P['neck']=[(X,.5),(Zz,.2*yaw)]; P['head']=[(X,2.5+.8*c_(2*u)),(Zz,.12*yaw),(Y,1.4*s_(u))]
    for S,o in(('L',0),('R',pi)): a=c_(u+o-.35); b=c_(u+o-.75); arms(P,S,17,-1+19*a,11-5*b,out=-5,fing=11+2*b,hand=-7,clav=.6*c_(2*u))
    return P,r,dict(blink=0)
KS=dict(line=-1.05,fx=[.18,.50],fw=[-6,0,12,62],fs=260,x=[.20,.42,.64,.80],th=[50,28,-28,-56],sh=[80,97,66,14],ft=[88,104,66,16])
KR=dict(line=-1.0,fx=[.16,.50],fw=[-12,0,8,56],fs=230,x=[.18,.42,.64,.82],th=[38,14,-30,-50],sh=[72,96,54,2],ft=[78,100,50,2])
RP={'run':dict(puff=.75,lean=26,hp=12,dz=-1.62,b=.72,yaw=-11,neck=-9,head=-10,sw=-7,sa=30,el=86,ea=22),'sprint':dict(puff=1.,lean=47,hp=20,dz=-2.15,b=1.0,yaw=-13,neck=-19,head=-14,sw=-14,sa=42,el=76,ea=36)}
def runb(p,q):
    p%=1; u=2*pi*p; B={}; r=(.18*s_(u-.3),-.2,q['dz']-q['b']*c_(2*2*pi*(p-.19))); yaw=q['yaw']*c_(u-.1); body(B,q['hp'],yaw,-3.0*s_(u),q['lean']+2.5*c_(2*u-.8),1.75*-yaw); return B,r
def runs(t,c,K,q):
    p=(t/c['T'])%1; u=2*pi*p; L={}
    for S in 'LR': P,r,L[S]=gait(c,p,S,lambda x:runb(x,q),K)
    for S in 'LR': setleg(P,S,*L[S])
    yaw=q['yaw']*c_(u-.1); P['neck']=[(X,q['neck']),(Zz,.2*yaw)]; P['head']=[(X,q['head']+1.5*c_(2*u+.4)),(Zz,.12*yaw),(Y,1.5*s_(u))]
    for S,o in(('L',0),('R',pi)): a=c_(u+o-.1); arms(P,S,16+4*a,q['sw']+q['sa']*a,q['el']-q['ea']*a,out=0,twist=-8+6*a,fing=30,clav=1.5*c_(2*u))
    return P,r,dict(blink=0,puff=q['puff'])
def run(t): return runs(t,RUN,KR,RP['run'])
def sprint(t): return runs(t,SPRINT,KS,RP['sprint'])
ST=1.70; SK=[0,.14,.45,.75,1.0,1.28,ST]
def stop(t):   # digs the right foot in, folds down with the left hand almost on the floor, then stands up
    t=max(0,t); k=lambda *ys:smv(SK,ys,t); P={}; r=(k(-.2,0,.1,.1,.0,-.3,-.42),k(-.2,.8,1.6,1.7,1.1,.2,.05),k(-2.2,-3.4,-5.6,-6.2,-4.4,-1.0,-.30))
    body(P,k(16,22,35,38,26,6,1),k(-4,-9,-13,-14,-10,0,4),k(0,2,4,5,4,3,3),k(34,47,68,73,52,12,-1),k(6,10,16,17,11,0,-5),k(0,4,12,13,9,2,0))
    legr(P,'R',(k(-5.4,-6.4,-6.6,-6.6,-6.2,-2.6,-.15),0,k(-12,-2,0,0,0,0,0),k(-.9,.3,.6,.6,.5,.2,.15)),r,0,k(0,6,8,8,8,6,5))
    legr(P,'L',(k(5.0,5.2,5.0,5.0,4.8,2.2,.20),k(.7,.2,0,0,.7,.8,0),k(52,50,50,50,58,26,0),k(-.4,.6,1.0,1.0,1.0,1.0,.85)),r,-k(30,44,48,48,44,14,0),k(0,8,10,10,12,16,17))
    P['neck']=[(X,k(-14,-22,-32,-34,-22,-4,0))]; P['head']=[(X,k(-14,-18,-27,-29,-18,-1,2)),(Zz,k(0,2,3,3,3,1,0)),(Y,k(0,-4,-7,-7,-5,-3,-3.2))]
    arms(P,'L',k(14,20,36,38,30,15,12),k(-10,-36,-70,-76,-52,-8,1),k(55,22,8,6,10,15,16),out=k(0,2,4,4,2,-4,-6),fing=k(28,14,9,9,10,10,10),hand=-3); arms(P,'R',k(14,-2,-16,-18,-8,6,10),k(-10,2,-6,-8,-4,-2,-2),k(55,40,44,46,34,18,15),out=-6,fing=k(28,14,12,12,11,10,10),hand=-6)
    return P,r,dict(blink=0,puff=k(.9,.8,.5,.3,.1,0,0))
def travel(t): return -6.6-smv(SK,(-5.4,-6.4,-6.6,-6.6,-6.2,-2.6,-.15),t)   # floor offset once the braced foot has stopped
# jump: crouch 0-.22, air .22-.90 (ballistic), land .90-1.45
J0,J1,J2,JH=.22,.90,1.50,7.2
def jump(t):
    t=min(max(t,0),J2); P={}; a=(t-J0)/(J1-J0)
    if t<J0: dz=smv([0,.13,J0],[-.2,-2.5,-.25],t); up=0; 
    elif t<J1: up=4*JH*a*(1-a); dz=smv([0,.2,.8,1],[-.25,-.15,-.2,-.35],a)
    else: up=0; dz=smv([J1,J1+.13,J1+.36,J2],[-.35,-2.9,-.7,-.2],t)
    air=sm(0,.18,a)*(1-sm(.80,1,a)) if 0<a<1 else 0; cr=max(0,-dz-.25)/2.5
    hp=6*cr+3*air; body(P,hp,0,0,2+15*cr+ (6*air*(1-a) -3*air*a if 0<a<1 else 0),0); dy=.55*cr
    push=smv([.12,J0,J0+.10],[0,34,30],t) if t<J0+.10 else 30*(1-sm(.15,.35,a)) if a<1 else 0
    for S,g in(('L',1),('R',-1)):
        tuck=air*smv([0,.35,.75,1],[.35,1,.7,.1],min(1,max(0,a))); f0=max(push, 28*air*(1-.8*sm(.6,.95,a)))
        y=(-2.6*tuck if g>0 else 1.6*tuck)-.12*g; z=up+(3.6 if g>0 else 2.1)*tuck; leg(P,S,(y,z,f0+(26*tuck if g<0 else 0)),(dy,dz+up,hp,0,0),-min(f0,30)*.8*(0<=t<J0+.03))
        ar=smv([0,.13,J0+.06,.5,J1,J1+.15,J2],[0,-1,1,.85,.45,-.35,0],t); el=16+22*max(0,ar)+14*cr
        arms(P,S,19-40*max(0,ar)+6*max(0,-ar),-3-16*max(0,ar)+40*max(0,-ar),el,out=0,fing=9+4*max(0,ar),clav=5*max(0,ar))
    P['neck']=[(X,-5*cr)]; P['head']=[(X,1.5-7*cr-4*air+7*air*max(0,a))]
    return P,(dy,dz+up),dict(blink=0,mouth_open=.0+.9*air,joy=0)
import battle as _b; from battle import *
STATE=dict(battle=battle,attack=attack,sweep=sweep,skill=skill,idle=idle,walk=walk,run=run,sprint=sprint,jump=jump,stop=stop,gesture=gesture)
class Mover:
    def __init__(s,a): s.a=a; s.rg=Rig(a); s.sp=Spring(s.rg); s.L=None
    def quats(s,P): 
        o={}
        for n in s.rg.main:
            q=Quaternion()
            for ax,d in P.get(n,()): q=Quaternion(ax,math.radians(d))@q
            o[n]=q
        return o
    def mix(s,items):   # [(weight, quats, root, face)]
        Q=dict(items[0][1]); W=items[0][0]; r=r3(items[0][2])*W; f={k:v*W for k,v in items[0][3].items()}
        for w,q,rt,fc in items[1:]:
            if w<=0: continue
            W+=w; Q={n:Q[n].slerp(q[n],w/W) for n in Q}; r=r+r3(rt)*w; 
            for k,v in fc.items(): f[k]=f.get(k,0)+v*w
        return Q,r,f
    def step(s,Q,root,drift,dt,vy=.72):
        rg=s.rg; M={}; B={}
        for n in rg.main:
            q=rg.rq[n].inverted()@Q[n]@rg.rq[n]; B[n]=q; b=q.to_matrix().to_4x4()
            if n=='root': b=Matrix.Translation(rg.rq[n].inverted()@root)@b
            M[n]=(M[rg.par[n]]@rg.rel[n] if rg.par[n] else rg.rel[n])@b
        dz=0 if s.L is None else root.z-s.L; first=s.L is None; s.L=root.z
        s.sp.step(M,B,Vector((0,drift*dt,dz*vy)),first); return B,M
def key(a,f,B,root,face,last,rg):
    for n in N:
        b=a.pose.bones[n]; q=B[n].copy()
        if n in last and last[n].dot(q)<0: q.negate()
        last[n]=q; b.rotation_quaternion=q; b.keyframe_insert('rotation_quaternion',frame=f)
    b=a.pose.bones['root']; b.location=rg.rq['root'].inverted()@root; b.keyframe_insert('location',frame=f)
    for k in('blink','joy','mouth_open','weapon','fist','short','puff','phone'):
        if k in a: a[k]=float(face.get(k,1 if k in('fist','short') else 0)); a.keyframe_insert(f'["{k}"]',frame=f)
def newact(a,name): 
    act=bpy.data.actions.new(name); act.use_fake_user=True; a.animation_data_create(); a.animation_data.action=act; return act
DR=dict(idle=0,walk=2.7,run=34.,sprint=52.,jump=0,stop=0,gesture=0,battle=0,attack=0,sweep=0,skill=0)   # how strongly hair/cloth trail
