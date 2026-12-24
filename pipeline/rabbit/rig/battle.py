# hammer motions. Everything is written in the body's own facing frame (she looks along -Y) and turned as a whole by `yaw`.
import moves as mv
from motion import *
sm=mv.sm; V3=Vector
HD=dict(clav=V3((.30,.30,-2.55)),hips=V3((0,.0,-8.6)),spine=V3((0,-.05,-6.7)),chest=V3((0,-.10,-5.0)))
ROLL=None; LOG=[]; DT=1/30; LM=lambda w:w*DT
def hand0(S):   # rest finger direction, palm normal, grip offset from the wrist, handle direction
    g=1 if S=='L' else -1; d=V3((.60,-.04,-.80)).normalized(); y=V3((0,-1,0)); y=(y-d*y.dot(d)).normalized(); n=d.cross(y); n*=-1 if n.x>0 else 1; m=lambda v:V3((v.x*g,v.y,v.z)); return m(d),m(n),m(d*.92+n*.24),m(y)
def carrier(P,r,S):   # rest space -> root space for things attached to the clavicle
    M=Matrix.Translation(mv.r3(r)); sg=1 if S=='L' else -1
    for b,h in(('hips',HD['hips']),('spine',HD['spine']),('chest',HD['chest']),('clavicle.'+S,V3((HD['clav'].x*sg,HD['clav'].y,HD['clav'].z)))): M=M@Matrix.Translation(h)@mv.ql(P.get(b,())).to_matrix().to_4x4()@Matrix.Translation(-h)
    return M
def frame(a,b): a=a.normalized(); b=(b-a*b.dot(a)).normalized(); return Matrix((a,b,a.cross(b))).transposed()
def hold(P,r,S,G,pole,w=1.,A=None,f=None,n=None,ease=None,grip=False,local=False):
    """arm IK. G = wrist (or grip) target, A = handle direction towards the hammer head, or f/n = finger / palm directions"""
    if w<=0: return
    C=Matrix() if local else carrier(P,r,S); Ci=C.inverted(); Rr=Ci.to_3x3(); d0,n0,go,w0=hand0(S); G=Ci@V3(G); pl=Ci@V3(pole); H=None; tgt=G.copy()
    for _ in range(5 if grip else 1):
        pq=pl
        if ROLL is not None and not local:   # elbow swivel: follow the pole, never jump to it
            sh=mv.ARM[S][0]; ax=(tgt-sh).normalized(); e0=pl-sh; e0=(e0-ax*e0.dot(ax)).normalized()
            if S+'p' in ROLL:
                e1=ROLL[S+'p'][0].rotation_difference(ax)@ROLL[S+'p'][1]; e1=(e1-ax*e1.dot(ax)).normalized(); an=math.atan2(ax.dot(e1.cross(e0)),e1.dot(e0)); e0=Quaternion(ax,max(-LM(9),min(LM(9),an)))@e1
            PP=(ax,e0); pq=sh+e0*10
        q1,q2=mv.armik(S,tgt,pq)
        if ROLL is not None and not local and S+'u' in ROLL:   # overhead the shortest swing from the rest pose is ambiguous: carry last frame's upper-arm twist instead of flipping
            qw=q1@q2; ae,ew=mv.ARM[S][1]-mv.ARM[S][0],mv.ARM[S][2]-mv.ARM[S][1]; u1=(q1@ae).normalized(); qt=ROLL[S+'u']; qt=(qt@ae).rotation_difference(u1)@qt; d=q1@qt.inverted(); an=2*math.atan2(Vector((d.x,d.y,d.z)).dot(u1),d.w); an=(an+math.pi)%(2*math.pi)-math.pi
            q1=Quaternion(u1,max(-LM(6),min(LM(6),an)))@qt; q2=q1.inverted()@((q1@ew).rotation_difference(qw@ew)@q1)
        Qf=q1@q2
        if A is not None:
            a=(Rr@V3(A)).normalized(); fa=(Qf@d0).normalized(); wa=Qf@w0; u=(a-fa*a.dot(fa)); 
            roll=math.atan2(fa.dot(wa.cross(u)),wa.dot(u)) if u.length>1e-3 else 0; Q=Quaternion(fa,roll)@Qf; Q=(Q@w0).rotation_difference(a)@Q
            if ROLL is not None and S+'q' in ROLL:   # carry last frame's grip along with the handle, then ease towards the canonical one: no spin when handle and forearm line up
                Rc=C.to_3x3().to_quaternion(); ar=V3(A).normalized(); Qt=ROLL[S+'q']; Qt=(Qt@w0).rotation_difference(ar)@Qt; d=(Rc@Q)@Qt.inverted(); an=2*math.atan2(Vector((d.x,d.y,d.z)).dot(ar),d.w); an=(an+math.pi)%(2*math.pi)-math.pi
                Q=Rc.inverted()@(Quaternion(ar,max(-LM(6),min(LM(6),an)))@Qt); d=Q@Qf.inverted(); roll=2*math.atan2(Vector((d.x,d.y,d.z)).dot(fa),d.w); roll=(roll+math.pi)%(2*math.pi)-math.pi
        else: Q=(frame(Rr@V3(f),Rr@V3(n))@frame(d0,n0).transposed()).to_quaternion(); fa=(Qf@d0).normalized(); wn=(Qf@n0); u=Q@n0; u=u-fa*u.dot(fa); roll=math.atan2(fa.dot(wn.cross(u)),wn.dot(u)) if u.length>1e-3 else 0
        if grip: tgt=G-Q@go
    if ROLL is not None and A is None and not local:   # the free hand turns no faster than a hand can
        if S+'h' in ROLL:
            d=Q@ROLL[S+'h'].inverted(); d=-d if d.w<0 else d; g_=d.angle; Q=(Quaternion(d.axis,min(g_,LM(15)))@ROLL[S+'h']) if g_>1e-4 else Q
        ROLL[S+'h']=Q.copy(); u=Q@n0; u=u-fa*u.dot(fa); wn=Qf@n0; roll=math.atan2(fa.dot(wn.cross(u)),wn.dot(u)) if u.length>1e-3 else 0
    if ROLL is not None and A is not None: ROLL[S+'q']=C.to_3x3().to_quaternion()@Q
    if ROLL is not None and not local:
        ROLL[S+'p']=PP; ROLL[S+'u']=q1.copy(); lr=ROLL.get(S+'r',roll); roll+=2*math.pi*round((lr-roll)/(2*math.pi)); roll=roll-2*math.pi if roll>4.4 else roll+2*math.pi if roll<-4.4 else roll; ROLL[S+'r']=roll
    ro=max(-75,min(75,math.degrees(roll)*.45));
    if ROLL is not None and not local: last=ROLL.get(S,ro); ro=last+max(-DT*420,min(DT*420,ro-last)); ROLL[S]=ro   # the forearm rolls over, it never snaps
    q2=q2@Quaternion((Qf.inverted()@fa),math.radians(ro)); Qf=q1@q2; q3=Qf.inverted()@Q
    mv.toward(P,'upperarm.'+S,q1,w); mv.toward(P,'forearm.'+S,q2,w if ease is None else ease); mv.toward(P,'hand.'+S,q3,w)
def fingers(P,S,a,b,th=0,spread=0):
    g=1 if S=='L' else -1
    for i in range(1,5): P[f'finger{i}a.{S}']=[(Y,g*a),(X,spread*(2.5-i))]; P[f'finger{i}b.{S}']=[(Y,g*b)]
    P['thumba.'+S]=[(Y,g*th),(Zz,-g*th*.35)]; P['thumbb.'+S]=[(Y,g*th*1.4)]
# channel order used by every key
CH_=dict(yaw=1,r=3,hp=1,hy=1,roll=1,lean=1,tw=1,sway=1,neck=3,head=3,LF=5,RF=5,G=3,A=3,LP=3,RW=3,RP=3,rf=3,rn=3,fr=1,puff=1,blink=1,joy=1,mouth=1,fist=1,short=1,kL=1,kR=1)
B0=dict(yaw=-62,r=(-.75,-.10,-.62),hp=-4,hy=-4,roll=6.5,lean=-9,tw=8,sway=3,neck=(2,4,6),head=(5,10,14),LF=(-1.25,0,0,2.35,34),RF=(.05,0,0,-.15,8),
 G=(4.15,.35,-4.15),A=(-.80,.36,.48),LP=(2.6,.6,-10),RW=(-2.55,-1.05,-7.0),RP=(-9,-1.2,-6.2),rf=(.80,-.45,-.40),rn=(.52,.85,.10),fr=34,puff=1.,blink=0,joy=1,mouth=0,fist=1,short=.66,wr=-49,kL=0,kR=0)
def poseof(c):
    P={}; r=V3(c['r']); mv.body(P,c['hp'],c['hy'],c['roll'],c['lean'],c['tw'],c['sway']); w=mv.WARN; 
    for S,F in(('L',c['LF']),('R',c['RF'])): mv.legr(P,S,tuple(F[:4]),r,-max(0,min(F[2],45))*(F[1]<.8),F[4],c['k'+S])
    P['neck']=[(X,c['neck'][0]),(Y,c['neck'][1]),(Zz,c['neck'][2])]; P['head']=[(X,c['head'][0]),(Y,c['head'][1]),(Zz,c['head'][2])]
    P['clavicle.L']=[(Y,-c.get('cl',4))]; P['clavicle.R']=[(Y,c.get('cr',2))]
    hold(P,r,'L',c['G'],c['LP'],A=c['A'],grip=True); fingers(P,'L',66,92,38); P['weapon.L']=[(hand0('L')[3],c['wr'])]; hold(P,r,'R',c['RW'],c['RP'],f=c['rf'],n=c['rn']); fingers(P,'R',c['fr'],c['fr']*.9,10,3 if c['fr']<15 else 0)
    q=Quaternion(Zz,math.radians(c['yaw'])); P['root']=[(Zz,c['yaw'])]
    return P,q@r,dict(blink=c['blink'],joy=c['joy'],mouth_open=c['mouth'],weapon=1.,fist=c['fist'],short=c['short'],puff=c['puff'],phone=0.)
def rz(x,y,d): g=math.radians(d); return x*math.cos(g)-y*math.sin(g),x*math.sin(g)+y*math.cos(g)
AY=mv.ankle(0,0,0)[0]
def ftw(c,S):   # planted-foot pose in the world: ankle x, y and heading
    F=c[S+'F']; g=1 if S=='L' else -1; x,y=rz(g*(1.30+F[3]),F[0]+AY,c['yaw']); return V3((x,y,c['yaw']+g*F[4]))
def plant(K,CT,t,T):
    """pins the feet: CT[S] = [(from, to, reference time)...]; between contacts the foot follows its keys, blended to land exactly"""
    c=tween(K,t)
    for S in 'LR':
        ct=CT[S]; g=1 if S=='L' else -1; W=ftw(c,S); F=list(c[S+'F']); lk=[ftw(tween(K,q[2]),S) for q in ct]; 
        for q,off in ((q,q[3:]) for q in ct): 
            if off: lk[ct.index(q)]=lk[ct.index(q)]+V3(off[0])
        for i,q in enumerate(ct):
            if q[0]<=t<=q[1]: W=lk[i]; F[1]=0; F[2]=0; break
            if i+1<len(ct) and q[1]<t<ct[i+1][0]:
                t0,t1=q[1],ct[i+1][0]; u=(t-t0)/(t1-t0); s=sm(0,1,u); d0=lk[i]-ftw(tween(K,t0),S); d1=lk[i+1]-ftw(tween(K,t1),S)
                if t1-t0<.4: W=lk[i].lerp(lk[i+1],s); F[1]=.75*math.sin(math.pi*u)**1.2; F[2]=16*math.sin(2*math.pi*u) if u<.5 else 0
                else: W=W+d0*(1-sm(0,.10,u))+d1*sm(.65,1,u); e=sm(0,.05,u)*(1-sm(.95,1,u)); F[1]=max(F[1],.8)*e; F[2]*=e
        x,y=rz(W.x,W.y,-c['yaw']); c[S+'F']=(y-AY,F[1],F[2],g*x-1.30,g*(W.z-c['yaw']))
    return c
def bidle(t,T=4.0):
    c={k:v for k,v in B0.items()}; u=2*math.pi*t/T; b=math.sin(2*u-.6); s=math.sin(u); add=lambda k,*d:c.__setitem__(k,tuple(x+y for x,y in zip(c[k],d)))
    add('r',.06*s,0,-.04*b); c['lean']+=-1.0*b; c['roll']+=.6*s; c['tw']+=1.2*s; add('head',.8*math.sin(2*u-1.2),1.2*s,1.5*math.sin(u-.8)); add('G',0,0,.09*b); add('A',0,.01*s,.02*b); add('RW',-.05*b,0,.07*b); return c
def battle(t): return poseof(bidle(t))
def tween(K,t):   # K = [(time, {channel changes})...]; unspecified channels keep their previous value
    T=[k for k,_ in K]; full=[]; cur=dict(B0)
    for _,d in K: cur=dict(cur); cur.update(d); full.append(cur)
    o={}
    for ch in B0:
        a=[f[ch] for f in full]
        if isinstance(a[0],tuple): v=[mono(T,[x[i] for x in a],t) for i in range(len(a[0]))]; o[ch]=V3(v).normalized() if ch in('A','rf','rn') else tuple(v)
        else: o[ch]=mono(T,a,t)
    return o
def mono(xs,ys,t):   # shape-preserving interpolation: no overshoot around held poses
    return mv.herm(xs,ys,0,0,t)
KICK=(5.6,10.8,112,.15,0); PL=(-1.2,0,0,.25,6)
AT=2.40
AK=[(0,{}),
 (.12,dict(yaw=-60,r=(-.1,-.1,-.75),lean=6,tw=14,roll=1,G=(4.7,-2.6,-2.7),A=(-.25,.10,1.),LP=(8,2,-5),head=(2,2,6),joy=0,RW=(-3.6,.4,-6.6),puff=.7)),
 (.20,dict(yaw=-60,r=(.35,-.2,-1.05),lean=12,tw=18,roll=-2,G=(5.4,-3.2,-5.8),A=(.90,-.42,.05),RW=(-4.4,.8,-6.2),RP=(-8,3,-4),short=.85)),
 (.27,dict(r=(.35,-.2,-1.1),lean=12,tw=10,G=(3.8,-3.6,-7.4),A=(.30,-.45,-.85),short=.7)),
 (.35,dict(wr=-30,yaw=-62,r=(-.1,-.1,-.7),lean=5,tw=-8,G=(1.5,-4.0,-6.0),A=(-.90,-.42,-.18),RW=(-4.2,-.4,-6.4),head=(4,0,-4))),
 (.44,dict(wr=8,yaw=-60,r=(-.1,0,-.35),hp=-2,lean=-4,tw=-10,G=(2.3,-3.0,.6),A=(-.98,.08,.16),LP=(8,-1,-3),RW=(-3.4,-1.7,-1.6),RP=(-7,1,-5),fr=8,fist=0,rf=(-.4,-.5,.75),rn=(.5,-.6,.2),head=(-3,0,2),mouth=.2)),
 (.60,dict(wr=-12,yaw=-52,r=(.45,-1.0,-.6),roll=-10,lean=-6,tw=2,G=(3.1,-2.2,3.0),A=(-.86,.22,.46),RW=(-5.8,1.2,-3.6),RP=(-7,3,-6),rf=(-.8,.35,-.3),LF=(-.6,0,0,.7,18),RF=(7.2,2.2,46,-.7,10),head=(-6,-4,6),mouth=.35)),
 (.74,dict(wr=0,yaw=-28,r=(.75,-1.5,-.6),roll=-6,hp=4,lean=0,tw=10,G=(2.4,-3.0,3.6),A=(-.22,.42,.90),RW=(-6.2,2.2,-4.2),LF=(-1.0,0,0,.4,10),RF=(8.8,3.4,56,-.5,6),head=(-8,0,0),fist=.2)),
 (.83,dict(wr=35,yaw=-8,r=(.7,-1.6,-.8),roll=-2,hp=16,lean=22,tw=10,G=(1.7,-5.4,.8),A=(0,-.62,.78),LF=PL,RF=(6.0,4.4,76,0,0),RW=(-5.0,3.4,-1.8),RP=(-7,3,-8),fist=1,short=.8,head=(-14,0,0),neck=(-10,0,0))),
 (.93,dict(wr=58,yaw=0,r=(.7,-1.7,-1.75),roll=0,hp=50,hy=-4,short=1,lean=80,tw=8,G=(1.3,-7.2,-8.8),A=(.05,-.93,-.36),LP=(7,-1,-4),RF=KICK,RW=(-3.4,-1.0,1.6),RP=(-7,4,-3),rf=(-.3,.55,.8),rn=(.4,-.8,.4),neck=(-30,0,0),head=(-28,0,0),mouth=.7,puff=.9)),
 (1.02,dict(r=(.7,-1.9,-1.30),lean=77,G=(1.3,-7.4,-8.2),A=(.05,-.99,-.12),RF=(5.5,11.3,116,.15,0),RW=(-3.5,-1.0,1.5))),
 (1.66,dict(r=(.7,-1.85,-1.15),lean=74,G=(1.3,-7.4,-8.0),A=(.05,-.99,-.10),RF=(5.5,11.0,114,.15,0),mouth=.55)),
 (1.86,dict(wr=10,yaw=-14,r=(.35,-.9,-1.0),hp=12,lean=24,G=(2.2,-5.6,-5.6),A=(.25,-.90,.15),RF=(2.6,2.4,46,0,0),RW=(-4.2,1.2,-4.2),RP=(-7,3,-7),neck=(-8,0,0),head=(-8,0,0),mouth=.1,puff=.6)),
 (2.06,dict(wr=-40,yaw=-42,r=(-.1,-.1,-.75),hp=2,hy=-4,lean=5,tw=10,G=(4.4,-3.0,-1.9),A=(.05,.10,1.),LP=(8,1,-6),LF=(-.9,.35,12,.9,18),RF=(.2,0,0,-.1,6),RW=(-3.6,.4,-6.6),rf=(.80,-.45,-.40),rn=(.52,.85,.10),fr=34,neck=(0,0,3),head=(0,3,6),short=1,mouth=0)),
 (2.22,dict(wr=-49,yaw=-58,r=(-.4,.1,-.5),lean=-4,G=(4.5,-.4,-3.0),A=(-.55,.30,.80),LP=(4,1,-9),roll=3,LF=(-1.25,0,0,2.2,32),short=1,joy=.6)),
 (AT,dict(B0))]
def attack(t): return poseof(plant(AK,dict(L=[(0,.32,0),(.48,2.04,.90,(0,0,-24)),(2.24,AT,AT)],R=[(0,.50,0),(2.0,AT,AT)]),min(max(t,0),AT),AT))
SW=1.30
SK_=[(0,{}),
 (.18,dict(yaw=-50,r=(-.6,.5,-1.0),hp=6,hy=-10,lean=8,tw=-26,roll=2,G=(-.4,-4.0,-5.2),A=(-.86,.42,.12),LP=(6,-3,-7),RW=(-3.8,.6,-6.5),head=(-2,0,16),joy=0,LF=(-.2,0,14,.5,10),puff=.7)),
 (.27,dict(wr=-90,yaw=-26,r=(-.1,-.4,-1.25),lean=16,tw=-6,G=(.6,-5.6,-5.4),A=(-.80,-.62,-.03),LF=(-2.6,.7,-8,.5,4),short=.9,head=(-6,0,8))),
 (.36,dict(wr=-119,yaw=-4,r=(.2,-1.6,-1.7),hp=12,hy=4,lean=20,tw=18,G=(2.6,-6.5,-5.4),A=(.02,-1.,-.03),LF=(-4.0,0,0,.5,4),RF=(1.6,0,30,-.2,8),RW=(-4.6,2.2,-4.8),RP=(-7,4,-7),rf=(-.7,.4,-.5),fr=10,short=.6,head=(-10,0,-4),mouth=.5,puff=1.)),
 (.46,dict(yaw=12,r=(.35,-1.8,-1.75),hy=10,tw=34,G=(5.6,-4.4,-5.2),A=(.88,-.45,.08),LP=(8,0,-7),RW=(-4.4,2.9,-3.6),RF=(1.9,0,36,-.2,8),head=(-10,0,-16))),
 (.58,dict(yaw=16,tw=40,G=(6.0,-3.6,-4.6),A=(.92,.10,.30))),
 (.74,dict(yaw=10,r=(.3,-1.6,-1.6),tw=36,G=(5.9,-3.7,-4.4),A=(.86,.10,.44),mouth=.2)),
 (.98,dict(wr=-70,yaw=-32,r=(-.1,-.4,-.8),hp=3,hy=-2,lean=5,tw=12,G=(4.6,-2.9,-2.0),A=(.12,.12,.98),LF=(-1.6,.5,14,1.0,16),RF=(.6,.3,14,-.2,8),RW=(-3.6,.4,-6.6),RP=(-9,-1.2,-6.2),rf=(.80,-.45,-.40),fr=34,short=1,head=(0,3,4),mouth=0,puff=.6)),
 (1.14,dict(wr=-49,yaw=-56,r=(-.4,.1,-.5),lean=-4,G=(4.5,-.4,-3.0),A=(-.55,.30,.80),LP=(4,1,-9),LF=(-1.25,0,0,2.2,32),RF=(.05,0,0,-.15,8),short=.9,joy=.6)),
 (SW,dict(B0))]
def sweep(t): return poseof(plant(SK_,dict(L=[(0,.07,0),(.235,.92,.50),(1.10,SW,SW)],R=[(0,.25,0),(.42,.70,.60),(.90,SW,SW)]),min(max(t,0),SW),SW))
KT=2.60; UP=dict(wr=70,yaw=-20,r=(0,-.1,-.75),hp=-2,hy=4,roll=0,lean=-8,tw=0,sway=0,G=(2.7,-1.7,3.3),A=(-.10,.10,1.),LP=(7.5,.2,-1),RW=(-5.6,-.6,-4.0),RP=(-7,3,-8),rf=(-.8,-.1,-.45),rn=(.3,-.6,-.7),fr=6,LF=(-1.0,0,0,2.1,22),RF=(1.1,0,0,1.6,20),neck=(-4,0,0),head=(-6,-6,0),joy=1,mouth=.8,fist=0,short=.6,puff=.7)
KK=[(0,{}),
 (.18,dict(yaw=-48,r=(-.1,-.1,-1.0),lean=10,tw=10,roll=1,G=(4.6,-3.2,-3.2),A=(.1,-.10,1.),LP=(8,1,-6),RW=(-3.6,.4,-6.6),head=(2,2,6),joy=0)),
 (.36,dict(yaw=-34,r=(.1,-.2,-2.1),hp=8,lean=20,tw=6,G=(3.2,-4.6,-7.2),A=(.25,-.72,.62),LF=(-1.0,0,0,1.6,20),RF=(.8,0,0,1.0,16),head=(-4,0,4),RW=(-3.6,-2.0,-6.6),fist=1)),
 (.50,dict(UP,wr=40,G=(2.8,-3.6,.6),r=(0,-.1,-1.1),lean=0,A=(0,-.25,.97),fist=.7,short=.8,mouth=.4)),
 (.64,dict(UP,r=(0,-.1,-.55),lean=-10)),(.76,UP),
 (1.10,dict(UP,A=(-.32,.08,.95),roll=2,head=(-6,-10,3))),(1.44,dict(UP,A=(.16,.08,.98),roll=-2,head=(-6,2,-3))),(1.78,dict(UP,A=(-.12,.10,.98))),
 (2.08,dict(wr=0,yaw=-44,r=(-.1,0,-.75),hp=0,lean=0,G=(4.4,-2.9,-1.4),A=(.02,.12,.99),LF=(-.9,.35,12,1.4,24),RF=(.5,0,0,.5,14),RW=(-3.8,.3,-6.2),RP=(-9,-1.2,-6.2),rf=(.80,-.45,-.40),rn=(.52,.85,.10),fr=34,neck=(0,0,3),head=(0,3,6),mouth=.1,fist=.9,short=1)),
 (2.36,dict(wr=-49,yaw=-58,r=(-.4,.1,-.5),lean=-4,G=(4.5,-.4,-3.0),A=(-.55,.30,.80),LP=(4,1,-9),LF=(-1.25,0,0,2.3,33),RF=(.05,0,0,-.15,8),short=.9,mouth=0,fist=1)),
 (KT,dict(B0))]
def skill(t): return poseof(plant(KK,dict(L=[(0,.18,0),(.34,2.02,.9),(2.18,KT,KT)],R=[(0,.36,0),(.50,1.84,.9),(2.0,KT,KT)]),min(max(t,0),KT),KT))
