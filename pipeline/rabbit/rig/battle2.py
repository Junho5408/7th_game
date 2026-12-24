# second pass on the hammer attacks: three hits that carry one momentum, and a skill that whirls before the salute
import battle as b
from battle import *
B0_=dict(B0); END=360
def fin(T,y=298): return [(T,dict(B0,yaw=y))]
g=dict
# 1 -- wide sweep, right to left. Deep coil, the hips go first, the hammer comes round late and pulls her after it
SW=1.30
SK_=[(0,{}),
 (.17,g(wr=-60,yaw=-74,r=(-1.0,.9,-1.75),hp=10,hy=-16,lean=12,tw=-34,roll=5,G=(-.9,-4.0,-5.4),A=(-.70,.68,-.10),LP=(6,-3,-7),RW=(-4.0,.2,-6.6),head=(-4,0,34),neck=(0,0,8),joy=0,LF=(-.6,.4,16,.6,14),puff=.7,short=.8)),
 (.25,g(wr=-90,yaw=-44,r=(-.5,-.1,-2.1),hy=4,lean=18,tw=-26,roll=2,G=(.1,-5.2,-5.7),A=(-.95,-.10,-.14),LF=(-3.6,.9,-14,.6,4),short=.9,head=(-6,0,22))),
 (.31,g(wr=-108,yaw=-16,r=(.1,-1.6,-2.5),hp=14,hy=10,tw=4,G=(1.6,-6.2,-5.7),A=(-.62,-.78,-.10),LF=(-4.6,0,0,.6,2))),
 (.36,g(wr=-119,yaw=2,r=(.3,-2.3,-2.55),hp=15,hy=12,lean=24,tw=22,roll=-3,G=(2.8,-6.5,-5.4),A=(.04,-1.,-.04),RF=(2.4,0,42,-.2,10),RW=(-4.8,2.6,-4.4),RP=(-7,4,-7),rf=(-.7,.4,-.5),fr=10,short=.6,head=(-12,0,-8),neck=(-4,0,0),mouth=.6,puff=1.)),
 (.44,g(yaw=20,r=(.5,-2.5,-2.4),hy=16,tw=38,roll=-6,G=(5.6,-4.4,-5.0),A=(.90,-.42,.06),LP=(8,0,-7),RW=(-4.4,3.2,-3.2),RF=(2.8,0,50,-.2,10),head=(-10,0,-22))),
 (.56,g(yaw=28,r=(.6,-2.3,-2.1),tw=46,G=(6.0,-3.0,-4.4),A=(.86,.40,.26),mouth=.3)),
 (.74,g(yaw=20,r=(.3,-1.8,-1.8),tw=38,G=(5.9,-3.6,-4.3),A=(.84,.22,.46),mouth=.2)),
 (.98,g(wr=-70,yaw=-32,r=(-.1,-.4,-.8),hp=3,hy=-2,lean=5,tw=12,roll=1,G=(4.6,-2.9,-2.0),A=(.12,.12,.98),LF=(-1.6,.5,14,1.0,16),RF=(.6,.3,14,-.2,8),RW=(-3.6,.4,-6.6),RP=(-9,-1.2,-6.2),rf=(.80,-.45,-.40),fr=34,short=1,head=(0,3,4),neck=(0,2,4),mouth=0,puff=.6)),
 (1.14,g(wr=-49,yaw=-56,r=(-.4,.1,-.5),lean=-4,G=(4.5,-.4,-3.0),A=(-.55,.30,.80),LP=(4,1,-9),LF=(-1.25,0,0,2.2,32),RF=(.05,0,0,-.15,8),short=.9,joy=1)),
 (SW,dict(B0))]
def sweep(t): return poseof(plant(SK_,dict(L=[(0,.06,0),(.30,.92,.50),(1.10,SW,SW)],R=[(0,.27,0),(.42,.74,.56),(.92,SW,SW)]),min(max(t,0),SW),SW))
# 2 -- the hammer is still flying: she lets it take her round once and hits again
SP=1.30
SPK=[(0,g(wr=-119,yaw=28,r=(.6,-2.3,-2.1),hp=15,hy=16,lean=24,tw=46,roll=-6,G=(6.0,-3.0,-4.4),A=(.86,.40,.26),LP=(8,0,-7),RW=(-4.4,3.2,-3.2),RP=(-7,4,-7),rf=(-.7,.4,-.5),fr=10,short=.6,LF=(-4.6,0,0,.6,2),RF=(2.8,0,50,-.2,10),head=(-10,0,-22),neck=(-4,0,0),mouth=.2,puff=.9,joy=0)),
 (.13,g(yaw=104,r=(.2,-1.0,-1.9),hp=6,hy=0,lean=12,tw=14,roll=2,G=(5.4,-5.0,-5.2),A=(.70,-.70,-.02),LF=(-.6,0,0,.4,6),RF=(-1.4,1.0,10,.2,6),head=(-4,0,24),RW=(-5.4,1.0,-3.6),puff=.7)),
 (.24,g(yaw=206,r=(0,-.2,-1.1),hp=0,hy=0,lean=4,tw=-8,roll=5,G=(3.0,-6.6,-4.4),A=(.05,-1.,.04),LF=(.3,1.2,24,.2,6),RF=(0,0,0,.2,6),head=(0,0,34),RW=(-6.0,1.6,-2.8),joy=1)),
 (.35,g(yaw=310,r=(.1,-1.2,-1.9),hp=10,hy=4,lean=16,tw=-10,roll=2,G=(1.8,-6.4,-5.2),A=(-.48,-.87,-.08),LF=(-4.2,.4,-10,.7,2),RF=(1.4,0,24,0,8),head=(-6,0,24),joy=0)),
 (.42,g(yaw=356,r=(.3,-2.5,-2.7),hp=16,hy=12,lean=26,tw=20,roll=-3,G=(2.8,-6.5,-5.4),A=(.06,-1.,-.02),LF=(-4.8,0,0,.8,2),RF=(3.0,0,48,-.2,10),head=(-12,0,-4),RW=(-5.0,2.6,-4.0),mouth=.7,puff=1.)),
 (.50,g(yaw=378,r=(.5,-2.8,-2.6),hy=16,tw=40,roll=-7,G=(5.6,-4.4,-4.6),A=(.90,-.40,.18),RW=(-4.4,3.2,-3.0),head=(-10,0,-22))),
 (.64,g(yaw=386,tw=46,r=(.5,-2.5,-2.2),G=(6.0,-3.0,-3.8),A=(.82,.36,.45),mouth=.3)),
 (.78,g(yaw=376,tw=36,r=(.3,-1.8,-1.8),G=(5.8,-3.4,-3.6),A=(.74,.26,.62))),
 (.99,g(wr=-70,yaw=326,r=(-.1,-.4,-.8),hp=3,hy=-2,lean=5,tw=12,roll=1,G=(4.6,-2.9,-2.0),A=(.12,.12,.98),LF=(-1.6,.5,14,1.0,16),RF=(.6,.3,14,-.2,8),RW=(-3.6,.4,-6.6),RP=(-9,-1.2,-6.2),rf=(.80,-.45,-.40),fr=34,short=1,head=(0,3,4),neck=(0,2,4),mouth=0,puff=.6)),
 (1.15,g(wr=-49,yaw=304,r=(-.4,.1,-.5),lean=-4,G=(4.5,-.4,-3.0),A=(-.55,.30,.80),LP=(4,1,-9),LF=(-1.25,0,0,2.2,32),RF=(.05,0,0,-.15,8),short=.9,joy=1))]+fin(SP)
def spin(t): return poseof(plant(SPK,dict(L=[(0,.10,0),(.37,.92,.48),(1.12,SP,SP)],R=[(0,.05,0),(.20,.28,.24),(.40,.76,.5),(.94,SP,SP)]),min(max(t,0),SP),SP))
# 3 -- overhead smash. The fist now reaches the floor, bites, bounces and settles
def fix(K,t,**d):
    for i,(k,v) in enumerate(K):
        if abs(k-t)<1e-6: K[i]=(k,dict(v,**d)); return
    raise KeyError(t)
AK=[(k,dict(v)) for k,v in b.AK]; AT=b.AT
fix(AK,.60,r=(.45,-.7,-.45),lean=-12,G=(3.0,-1.6,3.2),A=(-.72,.52,.46),head=(-10,-4,6))
fix(AK,.74,r=(.75,-1.3,-.25),lean=-10,tw=4,G=(2.4,-2.2,4.2),A=(-.20,.80,.56),RF=(8.0,3.0,50,-.5,6),head=(-14,0,0),mouth=.5)
fix(AK,.83,r=(.75,-1.9,-.8),hp=20,lean=26,G=(1.7,-5.8,1.2),A=(0,-.50,.86))
fix(AK,.93,r=(.7,-2.1,-3.3),lean=86,G=(1.3,-7.2,-10.4),A=(.05,-.82,-.57),mouth=.8)
fix(AK,1.02,r=(.7,-2.2,-1.9),lean=80,G=(1.3,-7.5,-8.9),A=(.05,-.90,-.42))
fix(AK,1.66,r=(.7,-2.0,-2.7),lean=80,G=(1.3,-7.4,-9.9),A=(.05,-.85,-.52))
AK.insert([k for k,_ in AK].index(1.66),(1.16,g(r=(.7,-2.05,-2.9),lean=82,G=(1.3,-7.4,-10.2),A=(.05,-.83,-.55),RF=(5.5,10.8,113,.15,0))))
def attack(t): return poseof(plant(AK,dict(L=[(0,.32,0),(.48,2.04,.90,(0,0,-24)),(2.24,AT,AT)],R=[(0,.50,0),(2.0,AT,AT)]),min(max(t,0),AT),AT))
# skill -- coil, one low whirl that clears everything around her, and up into the salute
KT=2.42; UP=dict(b.UP,yaw=340)
# the salute: arms flung open, then the hammer laid across behind the hat, a small fist at the cheek, closed-eye smile
FLING=dict(UP,wr=20,r=(.1,-.1,-1.15),lean=-12,roll=-3,tw=-6,G=(5.0,-1.6,2.6),A=(.22,-.05,.97),LP=(9,.5,-2),RW=(-6.4,-.8,-1.7),RP=(-7,3,-8),rf=(-.92,-.2,.30),rn=(.2,-.9,.3),fr=8,head=(-8,-4,4),neck=(-3,-2,0),mouth=.9,joy=0,fist=.2,short=.7,LF=(1.1,0,0,1.5,12),RF=(-2.9,0,0,1.35,16),kL=22,kR=16)
POSE=dict(FLING,wr=38,kL=30,kR=24,r=(.85,.05,-1.75),hp=-2,hy=5,roll=3,lean=-5,tw=2,sway=3,G=(5.8,-.5,-2.0),A=(-.62,.36,.70),LP=(6.5,1.5,-9),RW=(-3.25,-2.0,-2.55),RP=(-6.5,.5,-9),rf=(.12,-.25,.96),rn=(.75,-.55,.10),fr=66,neck=(0,3,0),head=(-2,9,5),mouth=.85,joy=1,fist=0,short=.72)
KK=[(0,{}),
 (.18,g(wr=-60,yaw=-84,r=(-.8,.8,-2.2),hp=12,hy=-14,lean=14,tw=-34,roll=5,G=(-.9,-4.0,-5.6),A=(-.70,.68,-.20),LP=(6,-3,-7),RW=(-4.2,.2,-6.4),head=(-4,0,30),neck=(0,0,6),joy=0,LF=(-1.0,0,0,1.0,14),RF=(.8,0,0,.6,12),puff=.7,short=.8)),
 (.28,g(wr=-100,yaw=-14,r=(-.2,-.2,-2.7),hy=0,lean=20,tw=-22,roll=0,G=(.6,-5.6,-6.4),A=(-.86,-.46,-.22),RW=(-5.6,1.4,-4.0),RP=(-7,4,-7),rf=(-.7,.4,-.5),fr=10,LF=(-1.0,0,0,.8,8),RF=(-1.0,1.2,14,.6,8),short=.6,head=(-6,0,26))),
 (.40,g(wr=-119,yaw=132,r=(0,-.4,-2.7),tw=-14,roll=-2,G=(1.9,-6.3,-6.6),A=(-.45,-.86,-.24),LF=(.4,1.2,20,.8,8),RF=(0,0,0,.6,8),mouth=.4,puff=1.)),
 (.52,g(yaw=268,r=(0,-.3,-2.2),hp=8,lean=12,tw=-4,G=(2.7,-6.4,-5.6),A=(-.12,-.99,-.10),LF=(-1.0,0,0,1.4,14),RF=(1.0,1.0,16,1.2,14),head=(-4,0,18),RW=(-6.0,1.0,-3.0))),
 (.62,g(FLING,wr=0,yaw=330,r=(0,-.2,-1.4),lean=4,roll=0,tw=8,G=(4.6,-4.4,-1.2),A=(.45,-.62,.64),RW=(-6.2,.2,-2.6),fist=.7,mouth=.5)),
 (.74,FLING),(.84,dict(FLING,r=(.1,-.1,-1.05),lean=-13)),
 (1.02,dict(POSE,r=(.8,.05,-2.05),lean=-3,A=(-.68,.36,.63),head=(1,11,5))),(1.12,POSE),
 (1.30,dict(POSE,r=(.80,.05,-1.88),head=(0,11,5),G=(5.8,-.5,-2.15),RW=(-3.25,-2.0,-2.67))),(1.52,dict(POSE,r=(.85,.05,-1.76))),(1.64,dict(POSE,r=(.6,-.1,-2.15),lean=4,joy=.6,mouth=.5,head=(-5,8,3))),
 (1.88,g(wr=0,yaw=316,kL=12,kR=14,r=(-.1,0,-1.0),hp=0,lean=0,G=(4.4,-2.9,-1.4),A=(.02,.12,.99),LF=(-.9,.35,12,1.4,24),RF=(.5,0,0,.5,14),RW=(-3.8,.3,-6.2),RP=(-9,-1.2,-6.2),rf=(.80,-.45,-.40),rn=(.52,.85,.10),fr=34,neck=(0,0,3),head=(0,3,6),mouth=.1,fist=.9,short=1)),
 (2.18,g(wr=-49,yaw=302,kL=0,kR=0,r=(-.4,.1,-.6),lean=-4,G=(4.5,-.4,-3.0),A=(-.55,.30,.80),LP=(4,1,-9),LF=(-1.25,0,0,2.3,33),RF=(.05,0,0,-.15,8),short=.9,mouth=0,fist=1))]+fin(KT)
def skill(t): return poseof(plant(KK,dict(L=[(0,.24,0),(.50,1.72,1.12),(2.02,KT,KT)],R=[(0,.16,0),(.36,.43,.40),(.60,1.66,1.12),(1.84,KT,KT)]),min(max(t,0),KT),KT))
# ultimate, three shots of its own. 1: portrait with a doll at the cheek, then it is thrown at the viewer
# the left hand can let go of the hammer (LO), and the right forefinger can point (ix)
for k_,v_ in dict(LO=0,lf=(0,-1,0),ln=(0,0,1),lr=20,ix=-1).items(): b.B0.setdefault(k_,v_)
def pose2(c):
    P,q,pr=poseof(c); r=V3(c['r'])
    if c['LO']>.5: 
        for k in [k for k in P if k.endswith('.L') and ('arm' in k or 'hand' in k)]: del P[k]
        if b.ROLL is not None:
            for k in list(b.ROLL):
                if k[0]=='L': del b.ROLL[k]
        hold(P,r,'L',c['G'],c['LP'],f=V3(c['lf']).normalized(),n=V3(c['ln']).normalized()); fingers(P,'L',c['lr'],c['lr']*.9,6,3); P['weapon.L']=[(Zz,0)]
    if c['ix']>=0: P['finger1a.R']=[(Y,-c['ix'])]; P['finger1b.R']=[(Y,-c['ix']*.8)]
    return P,q,pr
PA=1.75
OPEN=dict(LO=1,ix=-1)
# 1 the card: turned to her doll, looking back over the shoulder; closer, head on one side; then she swings round and holds it out
PT=dict(B0,**OPEN) if False else dict(LO=1,ix=-1,wr=0,yaw=-46,r=(.2,0,-.5),hp=0,hy=0,roll=0,lean=6,tw=-8,sway=0,G=(-1.6,-6.2,-2.6),lf=(-.35,-.75,.55),ln=(-.3,-.8,-.4),lr=12,A=(.3,-.8,-.5),LP=(6,-3,-9),RW=(-4.6,-4.6,-3.0),RP=(-9,0,-8),rf=(-.1,-.6,.8),rn=(.3,-.9,-.2),fr=14,neck=(0,2,14),head=(0,6,26),LF=(-1,0,0,.8,16),RF=(.6,0,0,.6,14),joy=0,blink=.18,mouth=.12,fist=1,short=.7,puff=.6)
PKK=[(0,PT),(.42,dict(PT,head=(-2,10,24),mouth=.2)),(.86,dict(PT,head=(-3,20,20),neck=(0,8,12),roll=2,mouth=.45,blink=.22)),(1.12,dict(PT,yaw=-34,tw=-16,head=(-3,20,18),neck=(0,8,8),mouth=.45,blink=.25)),
 (1.34,dict(PT,yaw=6,tw=14,lean=10,r=(0,-.8,-.7),G=(6.0,-2.2,-2.4),lf=(.9,-.2,.2),ln=(-.1,-.2,.95),LP=(8,3,-8),RW=(-4.2,-6.6,-1.6),rf=(-.1,-.95,.2),rn=(0,-.3,-.95),head=(-2,2,0),neck=(0,0,-2),mouth=.1,blink=0)),
 (PA,dict(PT,yaw=12,tw=22,lean=13,r=(0,-1.1,-.8),G=(6.2,-1.8,-2.6),lf=(.9,-.2,.2),ln=(-.1,-.2,.95),LP=(8,3,-8),RW=(-3.6,-7.6,-1.4),rf=(-.05,-.95,.2),rn=(0,-.3,-.95),head=(-2,0,-8),neck=(0,0,-6),mouth=.1,blink=0))]
def ulta(t): return pose2(tween(PKK,min(max(t,0),PA)))
# 2 the wheel: the hammer is the crank. She hauls it round and round, laughing
PB=2.3
CC=(-4.3,-1.3,2.0); CR=4.3; W0,W1=150,960
GA=dict(LO=0,ix=-1,wr=10,yaw=-38,r=(.4,0,-.5),hp=0,hy=0,roll=0,lean=4,tw=-6,sway=0,G=(4,-4,0),A=(1,0,0),LP=(6,-1,-9),RW=(-3,-5,0),RP=(-7,1,-8),rf=(0,-.8,.5),rn=(-.8,0,-.3),fr=62,neck=(0,-3,8),head=(-6,-4,24),LF=(0,0,0,.2,4),RF=(1.8,1.7,40,.3,8),joy=1,mouth=1.,blink=0,fist=1,short=.55,puff=.7)
def ultb(t):
    t=min(max(t,0),PB); a=math.radians(W0+W1*t); c=dict(b.B0); c.update(GA); x,z=math.cos(a),math.sin(a); yw=GA['yaw']-6*x; c['yaw']=yw
    c['r']=(.2+.95*x,-.1,-.75+.62*z); c['roll']=9*x-5; c['lean']=10-13*z; c['sway']=-4*x; g=(CC[0]+CR*x,CC[1],CC[2]+CR*z); gx,gy=rz(g[0],g[1],-yw); c['G']=(gx,gy,g[2]); ax,ay=rz(x,0,-yw); c['A']=V3((ax,ay,z)).normalized()
    h=(CC[0]+(CR-1.3)*x,CC[1]-.3,CC[2]+(CR-1.3)*z); hx,hy=rz(h[0],h[1],-yw); c['RW']=(hx-.3,hy+1.1,h[2]-.5); c['head']=(-8+4*z,-6-5*x,24+3*x); c['RF']=(1.9+.5*z,1.6+.4*x,40,.3,8); c['short']=.55
    return pose2(c)
# 3 the blow: thrown in sideways, one arm flung up behind her, legs trailing
PC=3.0
AIR=dict(GA,LO=0,wr=-100,yaw=14,r=(0,-.4,3.4),hp=0,hy=0,roll=-60,lean=8,tw=6,sway=0,G=(6.6,-2.6,-2.2),A=(.86,-.30,-.42),LP=(6,2,-9),RW=(-3.6,.6,5.4),RP=(-8,2,1),rf=(-.3,.2,.93),rn=(-.4,-.8,.1),fr=10,neck=(0,6,2),head=(-2,16,2),joy=1,mouth=1.,short=.8,LF=(-.6,5.0,24,-6.0,4),RF=(1.8,7.4,60,3.0,10),kL=0,kR=0,puff=.9)
PCK=[(0,dict(AIR,roll=10,r=(0,.2,4.4),G=(4.4,.8,4.2),A=(.35,.35,.85),LP=(8,4,-2),joy=0,mouth=.7,head=(0,4,-6))),(.10,dict(AIR,roll=-14,G=(5.4,-3.0,2.0),A=(.8,-.3,.5),joy=0)),(.20,dict(AIR,roll=-64,G=(6.6,-2.6,-3.0))),(.34,AIR),(PC,dict(AIR,r=(0,-.4,3.7),roll=-56,LF=(-.5,5.3,22,-5.8,4),RF=(1.9,7.7,58,2.8,10),RW=(-3.9,.6,5.2)))]
def ultc(t): return pose2(tween(PCK,min(max(t,0),PC)))
# 4 the show: a finger at her lips, then she throws herself on a doll, hugs it and puffs one cheek out
PD=2.6
SMUG=dict(PT,yaw=-10,r=(0,0,-.5),roll=1,lean=4,tw=0,G=(6.0,-2.2,-5.6),lf=(.5,-.7,.3),ln=(-.2,.3,-.9),lr=70,LP=(9,2,-9),RW=(-1.25,-4.3,-2.55),RP=(-8,-2,-9),rf=(.88,-.05,.45),rn=(.30,.9,-.25),fr=58,ix=8,neck=(0,-4,2),head=(3,-8,4),blink=.12,mouth=.4,joy=0,puff=.6)
HUG=dict(PT,yaw=-56,r=(-.3,-.2,-.9),hp=4,roll=-2,lean=15,tw=-6,G=(-.2,-4.6,-8.3),lf=(-.8,-.6,.1),ln=(0,-.3,-.95),lr=30,LP=(3.2,1.5,-11),RW=(-1.7,-3.9,-5.6),RP=(-7,-2,-9),rf=(.35,-.2,.9),rn=(0,.9,-.3),fr=70,ix=-1,neck=(8,-4,14),head=(-15,-9,20),blink=.26,mouth=0,joy=0,puff=.35)
SIT=dict(HUG,yaw=-50,lean=10,roll=0,r=(-.1,0,-.7),G=(-.2,-4.6,-8.0),RW=(-1.7,-4.6,-6.4),fr=20,neck=(0,0,14),head=(6,10,20),blink=.55,mouth=.2)
GAZE=dict(SIT,yaw=-52,head=(0,8,24),blink=.34,mouth=.8)
WIDE=dict(SIT,yaw=-64,lean=8,neck=(-2,0,16),head=(-6,-6,24),blink=0,mouth=1.)
PDK=[(0,dict(SMUG,mouth=.75)),(.30,dict(SMUG,mouth=.85,head=(2,-10,4))),(.58,dict(SMUG,mouth=.75,head=(3,-9,4))),(.67,dict(SMUG,mouth=.6,blink=1,head=(6,-6,2),lean=6)),(.82,dict(SMUG,lean=13,head=(20,6,-6),blink=1,mouth=.1,r=(0,0,-1.0),RW=(-4.4,-3.6,-1.4),fr=20)),(.92,dict(SIT,yaw=-26,lean=16,head=(20,8,8),blink=1,mouth=.05,r=(0,0,-1.1))),(1.05,SIT),(1.18,GAZE),(1.48,dict(GAZE,head=(0,10,23),neck=(0,1,14),yaw=-54,mouth=.28)),(1.58,WIDE),(1.67,dict(WIDE,lean=13,head=(-4,-8,22),mouth=.3)),(1.76,dict(HUG,lean=19,head=(-11,-10,20))),(1.92,HUG),(PD,HUG)]
def ultp(t): return pose2(tween(PDK,min(max(t,0),PD)))
# 5 on air: the phone held out at arm's length, the other hand presenting the foe
PE=2.4
SELF=dict(PT,yaw=8,r=(0,-.2,-.5),roll=-3,lean=6,tw=10,G=(6.6,-3.4,-3.6),lf=(.93,-.35,.12),ln=(.05,-.25,.95),lr=12,LP=(7,2,-9),RW=(-5.6,-6.6,-1.2),RP=(-9,0,-6),rf=(-.3,-.9,.2),rn=(.2,-.4,-.9),fr=30,neck=(0,-4,0),head=(-4,-9,-2),blink=0,mouth=.85,joy=0,puff=.8)
PEK=[(0,dict(SELF,head=(8,-2,4),blink=1,mouth=.2,G=(4.6,-4.2,-1.0),lf=(.1,-.2,.95),ln=(-.2,-.9,.1),lr=70,tw=2)),(.22,dict(SELF,head=(4,-4,2),blink=.6,mouth=.4,G=(5.4,-4.0,-2.2),lr=40)),(.44,dict(SELF,G=(6.8,-3.5,-3.3))),(.60,SELF),(1.4,dict(SELF,head=(-4,-11,-1),G=(6.7,-3.3,-3.7),mouth=1.)),(PE,dict(SELF,head=(-3,-8,-3),mouth=.8))]
def ults(t): return pose2(tween(PEK,min(max(t,0),PE)))

# 6 the bow: on one leg, the other kicked up behind, a doll in her arms
PF=2.2
WIN=dict(PT,yaw=10,r=(0,0,.1),roll=-5,lean=-3,tw=8,G=(4.4,-4.2,-1.4),lf=(-.5,-.3,.8),ln=(-.6,.7,-.1),lr=30,LP=(8,-1,-8),RW=(.6,-5.2,-2.4),RP=(-6,-3,-9),rf=(.6,-.2,.75),rn=(.2,.9,-.2),fr=26,ix=-1,neck=(0,-4,2),head=(-4,-12,2),LF=(-1.0,0,0,.2,4),RF=(1.1,4.6,66,4.6,14),blink=0,mouth=.8,joy=.0,puff=.8)
PFK=[(0,dict(WIN,yaw=60,lean=8,r=(0,0,-.6),head=(6,0,0),RF=(1.2,1.6,30,1.2,8),mouth=.3)),(.16,dict(WIN,yaw=40,r=(0,0,-.2),RF=(1.2,2.4,44,2.2,10))),(.40,dict(WIN,r=(0,0,.4),G=(4.2,-4.2,.2),RW=(.8,-5.0,-1.0))),(.60,WIN),(1.4,dict(WIN,roll=-6,head=(-5,-14,1))),(PF,WIN)]
def ultw(t): return pose2(tween(PFK,min(max(t,0),PF)))
# the storm of beams. 0-.7: seen from behind, she drops into a crouch with both sleeves flung out like wings.
# 1.4-2.3: up on the toes of one foot, the other leg folded behind, and the doll goes from her cheek to high over her head
PN=2.3
DROP=dict(PT,yaw=0,r=(0,1.2,-3.6),hp=30,lean=48,roll=0,tw=0,G=(4.8,-.4,-10.4),lf=(.9,-.2,-.1),ln=(.1,-.3,-.95),lr=10,LP=(6,4,-3),RW=(-4.8,-.4,-10.4),RP=(-6,4,-3),rf=(-.9,-.2,-.1),rn=(-.1,-.3,-.95),fr=10,neck=(14,0,0),head=(20,0,0),LF=(-2.2,0,0,1.9,26),RF=(1.6,.6,22,1.7,22),blink=0,mouth=.3,joy=0,puff=1.,short=.8)
KICKUP=dict(PT,yaw=54,r=(0,0,.9),hp=0,lean=3,roll=-10,tw=-10,G=(4.6,-3.6,-1.4),lf=(-.2,-.4,.9),ln=(-.8,-.3,-.2),lr=26,LP=(8,1,-6),RW=(3.0,-4.6,-.2),RP=(-6,-6,-1),rf=(.75,-.2,.5),rn=(.2,.9,-.2),fr=26,neck=(0,-4,-6),head=(0,-8,-20),LF=(-.4,.9,44,.0,4),RF=(4.0,7.2,104,.2,6),kR=0,blink=0,mouth=.5,joy=0,puff=.8)
HIGH=dict(KICKUP,r=(0,0,1.15),roll=-13,tw=-4,G=(3.4,-2.6,2.3),LP=(9,2,-1),lf=(.05,-.15,1.),ln=(-.9,-.3,.1),RW=(3.0,-4.6,.2),RF=(4.2,7.8,112,.2,6),mouth=.8)
PNK=[(0,dict(DROP,r=(0,1.0,-2.2),lean=34,hp=22,G=(7.0,-2.4,-5.0),RW=(-7.0,-2.4,-5.0))),(.14,DROP),(.32,dict(DROP,r=(0,1.2,-4.0),lean=52)),(.70,dict(DROP,r=(0,1.2,-3.8),lean=50)),(1.3,KICKUP),(1.52,KICKUP),(1.68,HIGH),(PN,dict(HIGH,roll=-14,r=(0,0,1.2)))]
def ultn(t): return pose2(tween(PNK,min(max(t,0),PN)))
