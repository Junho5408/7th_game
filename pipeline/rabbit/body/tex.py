# painted cloth textures: sleeves are drawn in (along-arm, distance-from-top) units; torso/skirt in (angle, z)
from PIL import Image,ImageDraw,ImageFilter
import math,numpy as np
D='/tmp/work/web/raw/'
RED=(198,32,44);DRED=(136,22,34);BLK=(46,43,50);INK=(24,23,29);WHT=(246,245,248);STEEL=(92,108,126);LAV=(186,186,210);SKIN=(254,238,236);GOLD=(222,184,120)
def se_t(x,hw,n=2.4,back=False):
    q=min(1,abs(x)/hw)**(n/2); t=math.asin(q)*(1 if x>=0 else -1); return (math.pi-abs(t))*(1 if x>=0 else -1) if back else t
class Chart:
    def __init__(s,f,W,H,bg): s.f=f; s.im=Image.new('RGB',(W,H),bg); s.d=ImageDraw.Draw(s.im)
    def poly(s,P,c,sub=10):
        o=[]
        for a,b in zip(P,P[1:]+P[:1]):
            for i in range(sub): q=i/sub; o.append(s.f(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q))
        s.d.polygon(o,fill=c)
    def line(s,P,c,w,sub=10):
        o=[]
        for a,b in zip(P,P[1:]):
            for i in range(sub+1): q=i/sub; o.append(s.f(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q))
        s.d.line(o,fill=c,width=w,joint='curve')
    def dia(s,x,y,w,h,c,rot=0,line=None,lw=4):
        P=[(x+a*math.cos(rot)-b*math.sin(rot),y+a*math.sin(rot)+b*math.cos(rot)) for a,b in ((0,h),(w,0),(0,-h),(-w,0))]
        if c: s.poly(P,c)
        if line: s.line(P+P[:1],line,lw)
    def disc(s,x,y,r,c,ry=None,rot=0):
        ry=ry or r; s.poly([(x+r*math.cos(a)*math.cos(rot)-ry*math.sin(a)*math.sin(rot),y+r*math.cos(a)*math.sin(rot)+ry*math.sin(a)*math.cos(rot)) for a in np.linspace(0,2*math.pi,28,endpoint=False)],c,2)
    def club(s,x,y,r,c):
        for a,b in ((0,.75),(-.72,-.2),(.72,-.2)): s.disc(x+a*r,y+b*r,r*.62,c)
        s.poly([(x-.12*r,y+.2*r),(x+.12*r,y+.2*r),(x+.42*r,y-1.4*r),(x-.42*r,y-1.4*r)],c)
    def bunny(s,x,y,k,c,up=1,rot=0,eye=INK,mouth=RED):
        def T(a,b): b*=up; return x+k*(a*math.cos(rot)-b*math.sin(rot)),y+k*(a*math.sin(rot)+b*math.cos(rot))
        def E(a,b,ra,rb,r,c): s.poly([T(a+ra*math.cos(q)*math.cos(r)-rb*math.sin(q)*math.sin(r),b+ra*math.cos(q)*math.sin(r)+rb*math.sin(q)*math.cos(r)) for q in np.linspace(0,2*math.pi,26,endpoint=False)],c,2)
        E(-.45,1.35,.24,.85,.28,c);E(.42,1.35,.24,.85,-.22,c);E(0,0,.95,.72,0,c);E(-.45,-.45,.42,.35,0,c);E(.45,-.45,.42,.35,0,c);E(0,-1.45,.62,.85,0,c)
        for q in(-1,1): E(q*.85,-1.2,.2,.5,q*.8,c); E(q*.4,.1,.12,.17,0,eye); s.line([T(q*.75,-.12),T(q*1.45,.02)],c,5); s.line([T(q*.75,-.3),T(q*1.4,-.42)],c,5)
        E(0,-.35,.30,.17,0,mouth); s.line([T(-.7,-1.0),T(.7,-1.0)],mouth,9)
    def fold(s,P,w,c,ink=None,lw=5):
        # tapered crease along a curve: thick at the start, vanishing at the end
        P=np.array(P,float); t=np.linspace(0,len(P)-1,24); Q=np.c_[np.interp(t,range(len(P)),P[:,0]),np.interp(t,range(len(P)),P[:,1])]
        for _ in range(6): Q[1:-1]=(Q[:-2]+Q[1:-1]*2+Q[2:])/4
        d=np.gradient(Q,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; n=np.c_[-d[:,1],d[:,0]]; k=(np.sin(np.linspace(.25,1,24)*math.pi)**.8*w)[:,None]
        s.poly([tuple(q) for q in Q]+[tuple(q) for q in (Q+n*k)[::-1]],c,1)
        if ink: s.line([tuple(q) for q in Q[:20]],ink,lw,1)
    def bunny2(s,x,y,k,rot=0):
        C1,C2,C3=(178,182,206),(136,144,172),(104,112,138)
        def T(a,b): b=-b; return x+k*(a*math.cos(rot)-b*math.sin(rot)),y+k*(a*math.sin(rot)+b*math.cos(rot))
        def P(L,c): s.poly([T(*q) for q in L],c,2)
        def E(a,b,ra,rb,rr,c): P([(a+ra*math.cos(q)*math.cos(rr)-rb*math.sin(q)*math.sin(rr),b+ra*math.cos(q)*math.sin(rr)+rb*math.sin(q)*math.cos(rr)) for q in np.linspace(0,2*math.pi,30,endpoint=False)],c)
        def L(a,b,c,w): s.line([T(*a),T(*b)],c,w)
        # torn body, paws
        P([(-.55,-.6),(.55,-.6),(.75,-1.5),(.60,-2.5),(.35,-2.2),(.18,-2.7),(-.02,-2.3),(-.25,-2.65),(-.42,-2.2),(-.66,-2.4),(-.72,-1.5)],C2)
        for i in range(4): L((-.45,-1.25-.28*i),(.45,-1.18-.28*i),C3,7)
        for q in(-1,1): P([(q*.6,-.9),(q*1.35,-.55),(q*1.75,-.75),(q*1.62,-1.05),(q*1.25,-.98),(q*.68,-1.35)],C1); [L((q*(1.5+.08*i),-.72-.09*i),(q*(1.78+.03*i),-.70-.12*i),INK,5) for i in range(3)]
        # ears: one upright, one folded
        E(-.48,1.45,.27,.95,.22,C1); E(-.50,1.42,.13,.68,.22,C2)
        P([(.18,.6),(.42,1.55),(.72,1.95),(.95,1.75),(.78,1.3),(.72,.55)],C1); P([(.72,1.95),(1.35,1.78),(1.62,1.25),(1.30,1.32),(.95,1.55)],C2); L((.45,.8),(.66,1.6),C3,7)
        # head with a soft shade side, stitched seam
        P([(-1.0,.12),(-.82,.62),(-.35,.82),(.35,.82),(.84,.60),(1.02,.10),(.88,-.42),(.45,-.72),(-.45,-.72),(-.88,-.42)],C1)
        P([(.55,.76),(.84,.60),(1.02,.10),(.88,-.42),(.45,-.72),(.10,-.72),(.62,-.30),(.74,.18)],C2)
        for i in range(5): L((-.05-.02*i,.78-.14*i),(.10-.02*i,.74-.14*i),C3,6)
        L((.02,.82),(-.05,.12),C3,5)
        E(-.42,.12,.15,.20,0,INK); E(-.46,.18,.05,.06,0,WHT); L((.28,.26),(.56,-.04),INK,10); L((.56,.26),(.28,-.04),INK,10)
        P([(-.42,-.25),(.36,-.22),(.22,-.56),(-.04,-.66),(-.30,-.54)],(196,34,52)); P([(-.2,-.24),(.0,-.23),(-.1,-.37)],WHT); E(-.03,-.14,.10,.07,0,(210,120,140))
        for q in(-1,1): L((q*.78,-.10),(q*1.40,.02),C1,5); L((q*.78,-.24),(q*1.36,-.32),C1,5)
    def bunny3(s,x,y,k,rot=0):
        C0,C1,C2,C3=(240,236,240),(226,221,230),(178,177,196),(98,106,132); BR=(66,44,46)
        def T(a,b): b=-b; return x+k*(a*math.cos(rot)-b*math.sin(rot)),y+k*(a*math.sin(rot)+b*math.cos(rot))
        def B(L,c,it=3):   # rounded blob
            Q=np.array(L,float)
            for _ in range(it): N=np.roll(Q,-1,0); Q=np.stack([Q*.75+N*.25,Q*.25+N*.75],1).reshape(-1,2)
            s.poly([T(*q) for q in Q],c,1)
        def L(P,c,w): s.line([T(*q) for q in P],c,w,4)
        # straps and safety pins behind the head
        for P in ([(.7,.2),(1.7,.75)],[(.8,-.1),(1.8,.25)],[(-.7,-.55),(-1.9,-.45)],[(-.6,-.8),(-1.8,-.95)],[(.6,-.7),(1.6,-1.0)]): L(P,BR,30); L(P,(104,72,70),6)
        for a,b,q in ((1.45,.9,1),(-1.75,-.30,-1)): B([(a,b),(a+q*.12,b+.62),(a+q*.42,b+.72),(a+q*.46,b+.40),(a+q*.16,b-.06)],(168,170,184)); B([(a+.0,b+.02),(a+q*.18,b+.54),(a+q*.36,b+.60),(a+q*.38,b+.42),(a+q*.14,b+.04)],INK)
        # torn grey arm and body under the head
        B([(-.75,-.95),(.2,-.75),(1.35,-.35),(1.75,-.55),(1.55,-.95),(.75,-1.35),(.55,-2.35),(-.15,-2.75),(-.95,-2.55),(-1.15,-1.7)],STEEL,2)
        for i in range(4): s.poly([T(-1.12+.02*i,-1.35-.33*i),T(-1.42,-1.52-.33*i),T(-1.06+.02*i,-1.62-.33*i)],C0,1)
        L([(-.7,-1.35),(.3,-1.15),(1.2,-.75)],(66,80,98),9); L([(-.6,-1.9),(.1,-1.75),(.55,-1.6)],(66,80,98),9)
        # ears, side flaps
        B([(-.28,.62),(-.72,1.45),(-1.15,1.62),(-1.32,1.25),(-1.0,.72),(-.62,.30)],C1); B([(-.55,.75),(-.80,1.25),(-1.08,1.38),(-1.14,1.18),(-.90,.80)],C2)
        B([(.02,.62),(-.02,1.55),(.16,2.18),(.50,2.20),(.62,1.55),(.52,.60)],C1); B([(.18,.80),(.16,1.50),(.27,1.92),(.42,1.92),(.46,1.45),(.38,.80)],C2)
        B([(.55,.62),(1.15,.78),(1.42,.55),(1.05,.25),(.70,.10)],C1); B([(-.62,.30),(-1.05,-.15),(-1.18,-.62),(-.85,-.60),(-.55,-.20)],C2)
        # head, shade, knit stitches
        B([(-.80,.10),(-.62,.62),(.0,.78),(.62,.66),(.96,.12),(.92,-.42),(.52,-.86),(-.30,-.92),(-.78,-.50)],C1); B([(.70,.55),(.96,.12),(.92,-.42),(.52,-.86),(.15,-.90),(.62,-.45),(.76,.05)],C2)
        for i in range(5):
            for j in range(3): a=-.48+.24*i+.12*(j%2); b=.52-.19*j; L([(a-.06,b+.05),(a,b-.03),(a+.06,b+.05)],C2,5)
        # muzzle and open mouth
        B([(-.62,-.28),(-.20,-.12),(.32,-.18),(.48,-.55),(.18,-1.02),(-.38,-1.04),(-.70,-.72)],(236,226,228)); B([(-.42,-.42),(-.06,-.34),(.24,-.42),(.16,-.76),(-.12,-.88),(-.40,-.74)],(190,34,46)); B([(-.26,-.64),(-.04,-.58),(.10,-.66),(.0,-.82),(-.2,-.82)],(232,110,110))
        for a in(-.28,.08): s.poly([T(a-.08,-.40),T(a+.08,-.39),T(a,-.54)],WHT,1)
        B([(-.16,-.20),(.04,-.20),(-.06,-.32)],(96,56,66))
        B([(-.52,.02),(-.40,.16),(-.27,.02),(-.40,-.12)],INK); L([(.36,.14),(.60,-.10)],INK,11); L([(.60,.14),(.36,-.10)],INK,11)
    def spade(s,x,y,r_,c,up=1):
        for q in(-1,1): s.disc(x+q*.42*r_,y-.18*r_*up,.46*r_,c)
        s.poly([(x-.82*r_,y-.0*r_),(x,y+1.0*r_*up),(x+.82*r_,y-.0*r_)],c); s.poly([(x-.1*r_,y),(x+.1*r_,y),(x+.34*r_,y-1.0*r_*up),(x-.34*r_,y-1.0*r_*up)],c)
    def save(s,n): s.im=s.im.resize((s.im.width//2,s.im.height//2),Image.LANCZOS); s.im.save(D+n)
# ---- sleeves: x = along the arm 0..LEN, y = drop 0..9
LEN=6.6; PX=300
def sleeve(name,red):
    f=lambda x,y:(x*PX,y*PX); c=Chart(f,int(LEN*PX),9*PX,RED if red else BLK); L=LEN
    if red:
        for i in range(8):
            for j in range(7):
                pass
        for i in range(0,8,2):
            for j in range(0,9,2):
                if .3+i*.27+abs(j*.36-.9)*.25<1.95: c.dia(.85+i*.27,.05+j*.36,.26,.35,(140,20,32) if (i+j)%4==0 else (112,20,30))
        A0=lambda i,j:(L-.10-i*.78,.42+j*.62)
        for i in range(5):
            for j in range(6):
                if (i+j)%2 or i+max(0,1-j)*1.2>3.2: continue
                x,y=A0(i,j); c.dia(x,y,.78,.62,(246,240,244) if i%2==0 else (170,20,44),line=(196,40,62),lw=7)
        for i in range(5):
            for j in range(6):
                if (i+j)%2 or i+max(0,1-j)*1.2>3.2: continue
                x,y=A0(i,j); k=(206,176,190) if i%2==0 else (206,72,92); c.line([(x-.39,y-.31),(x+.39,y+.31)],k,4); c.line([(x-.39,y+.31),(x+.39,y-.31)],k,4)
        S1,S2=(160,18,34),(128,14,30)
        for P,w in (([(1.55,2.5),(2.1,1.75),(2.75,1.25)],.20),([(2.1,2.2),(2.7,1.7),(3.4,1.5)],.15),([(3.05,.15),(3.25,.7),(3.05,1.35)],.13),([(3.45,1.95),(3.65,1.2),(3.5,.55)],.17),([(.45,2.3),(.75,1.5),(1.25,1.0)],.14)): c.fold(P,w,S1,S2)
        Q=[(L-2.25,-.05),(L-1.75,.46),(L-1.15,.86),(L-.30,.98),(L-.30,-.05)]; c.poly(Q,(52,50,56)); c.line(Q[:-1],(206,206,216),14)
        c.bunny(L-1.55,0,.27,(148,150,162),rot=math.pi/2,eye=(52,50,56),mouth=(52,50,56)); [c.line([(L-1.20+.10*i,.0),(L-1.20+.10*i,.55)],(148,150,162),9) for i in range(2)]
    else:
        def sk(x,y,w,h,k): c.poly([(x-w,y-.15),(x+.12,y-h),(x+w,y+.15),(x-.12,y+h)],k)
        for x,y,w,h,k in ((1.05,1.05,.46,.62,RED),(1.75,1.95,.46,.60,RED),(2.45,1.15,.44,.56,RED),(4.05,.95,.36,.58,RED),(4.75,1.55,.40,.55,RED),(5.55,1.35,.34,.52,RED),(4.35,.05,.30,.42,(150,24,38))): sk(x,y,w,h,k)
        B1=(128,112,114); c.disc(5.45,.35,.42,B1,.34); c.disc(4.85,.10,.50,B1,.13,-.35); c.disc(4.95,.52,.46,B1,.12,.25); c.disc(5.55,.28,.05,INK); c.disc(5.62,.52,.05,INK)
        c.disc(4.70,.92,.20,WHT,.11,.25); [c.disc(4.61+.09*i,.90+.022*i,.028,INK) for i in range(3)]
        for P,w in (([(1.6,2.5),(2.2,1.7),(2.9,1.25)],.20),([(2.3,2.1),(2.9,1.65),(3.5,1.45)],.15),([(3.05,.1),(3.3,.7),(3.05,1.3)],.13),([(3.55,1.9),(3.75,1.2),(3.6,.6)],.15)): c.fold(P,w,(30,28,34),(18,16,22))
    # lower field: ink with steel stripes that follow the cuff
    edge=[(1.4,9),(1.7,2.7),(2.8,2.0),(4.0,2.05),(5.0,2.35),(L-.3,2.80),(L,2.85),(L,9)]
    c0=c; m_=c.im.copy(); c.poly(edge,INK)
    def stripe(d0,d1,k): c.poly([(L-d1,2.02 if d1<4 else 2.3),(L-d0,2.02),(L-d0,9),(L-d1,9)],k)
    stripe(.32,.80,STEEL); stripe(1.55,2.05,STEEL); stripe(2.75,3.2,STEEL); stripe(3.9,4.3,(76,90,106))
    for y0 in (3.15,6.35): c.poly([(L-.32,y0),(L-4.6,y0-.75),(L-4.6,y0-.40),(L-.32,y0+.42)],(78,92,110))
    c.poly([(L-2.75,2.05),(L-1.55,2.05),(L-1.55,3.05),(L-2.75,2.85)],INK)
    for P,w in (([(L-.9,8.6),(L-1.05,6.6),(L-.95,4.2)],.16),([(L-2.3,7.6),(L-2.55,5.8),(L-2.45,3.4)],.18),([(L-3.6,6.2),(L-3.75,4.6),(L-3.55,2.9)],.15)): c.fold(P,w,(14,14,20))
    msk=Image.new('L',c.im.size,0); q_=[]
    for a_,b_ in zip(edge,edge[1:]+edge[:1]): q_+=[f(a_[0]+(b_[0]-a_[0])*k/10,a_[1]+(b_[1]-a_[1])*k/10) for k in range(10)]
    ImageDraw.Draw(msk).polygon(q_,fill=255); m_.paste(c.im,(0,0),msk); c.im.paste(m_,(0,0))
    c.line(edge[1:-1],(120,18,34) if red else (150,24,38),14)
    pass
    c.bunny3(L-1.95,4.35,.90,-.50)
    c.d.rectangle([(L-.30)*PX,0,(L-.20)*PX,9*PX],fill=(150,150,166)); c.d.rectangle([(L-.20)*PX,0,(L-.06)*PX,9*PX],fill=INK); c.d.rectangle([(L-.06)*PX,0,L*PX,9*PX],fill=WHT)
    c.save(name)
# ---- torso (angle, z)
TZ=(-1.9,-7.0)
def torso(name,hwf):
    W,H=4096,2600
    def mk(back): return lambda x,z:((se_t(x,hwf(z)*1.0005,back=back)/(2*math.pi)+.5)*W,(TZ[0]-z)/(TZ[0]-TZ[1])*H)
    c=Chart(mk(False),W,H,RED); F,B=mk(False),mk(True)
    # skin above the garment line
    yy=lambda z:(TZ[0]-z)/(TZ[0]-TZ[1])*H
    c.d.rectangle([0,0,W,yy(-2.30)],fill=SKIN)
    # open V at the front, with a dark lace top inside
    c.poly([(-1.05,-1.95),(1.05,-1.95),(1.0,-2.9),(.0,-4.9),(-1.0,-2.9)],SKIN)
    c.poly([(-.72,-3.32),(-.3,-3.18),(.3,-3.18),(.72,-3.32),(.55,-4.0),(0,-4.9),(-.55,-4.0)],(52,46,52))
    [c.disc(-.72+.16*i,-3.14-.16*(abs(-.72+.16*i)/.72)**2,.115,WHT) for i in range(10)]; [c.disc(-.72+.16*i,-3.12-.16*(abs(-.72+.16*i)/.72)**2,.03,(206,190,206)) for i in range(10)]
    c.poly([(-.72,-3.34),(-.3,-3.20),(.3,-3.20),(.72,-3.34),(.55,-4.0),(0,-4.9),(-.55,-4.0)],(52,46,52)); c.line([(-.74,-3.36),(-.3,-3.22),(.3,-3.22),(.74,-3.36)],(24,22,28),14); c.disc(0,-3.42,.12,GOLD)
    for i in range(5): c.dia(0,-3.75-.2*i,.10,.09,None,line=(96,86,92),lw=5)
    for q in(-1,1):
        for P,w in (([(q*1.55,-4.8),(q*1.30,-4.35),(q*1.38,-3.7)],.11*q),([(q*1.02,-4.82),(q*.92,-4.55),(q*1.05,-4.15)],.08*q),([(q*1.70,-4.4),(q*1.55,-3.9),(q*1.62,-3.3)],.09*q)): c.fold(P,w,(152,18,36),(120,14,30))
    c.poly([(-1.64,-4.60),(1.64,-4.60),(1.64,-4.84),(-1.64,-4.84)],(178,26,42))
    # diamond band and belts
    c.d.rectangle([0,yy(-4.82),W,yy(-5.36)],fill=WHT)
    for i in range(24): 
        x=(i+.5)*W/24; m=yy(-5.09); c.d.polygon([(x,m-yy(-2.10)),(x+58,m),(x,m+yy(-2.10)),(x-58,m)],fill=INK)
    c.d.rectangle([0,yy(-4.82),W,yy(-4.86)],fill=INK); c.d.rectangle([0,yy(-5.33),W,yy(-7)],fill=BLK)
    # back: lighter centre panel
    c.f=B
    for g in (1,-1):
        e=g*1e-6; c.poly([(e,-1.9),(g*.40,-1.9),(g*.60,-2.12),(g*1.10,-2.36),(g*1.50,-2.62),(g*1.5,-3.4),(e,-3.4)],(140,24,36)); c.poly([(e,-3.3),(g*1.35,-3.3),(g*1.35,-4.82),(e,-4.82)],WHT); c.poly([(e,-3.98),(g*.20,-3.98),(g*.17,-4.12),(g*.13,-4.40),(g*.20,-4.52),(g*.50,-4.60),(g*.50,-4.80),(e,-4.80)],DRED); c.poly([(g*.62,-4.45),(g*.84,-4.62),(g*.60,-4.68)],DRED)
    c.save(name)
# ---- skirt
SZ=(-6.4,-11.1)
def skirt(name,hwf):
    W,H=4096,2048
    def mk(back): return lambda x,z:((se_t(x,hwf(z)*1.0005,back=back)/(2*math.pi)+.5)*W,(SZ[0]-z)/(SZ[0]-SZ[1])*H)
    c=Chart(mk(False),W,H,WHT)
    def folds():
        for i,(x,z0) in enumerate(((-2.2,-7.4),(-1.05,-8.8),(-.25,-7.9),(.75,-8.4),(2.35,-7.6),(2.75,-9.2))):
            z1=-10.98; w=.15+.07*(i%3); c.poly([(x*.72,z0),(x*1.12+w,z1),(x*1.12-w,z1)],(232,223,237)); c.line([(x*.72,z0),(x*1.0-w*.6,z0*.35+z1*.65)],(204,190,212),6)
    # nearly white: one wide soft drape across the front and a few thin creases
    c.fold([(-1.75,-7.3),(-.95,-8.9),(-.20,-9.45)],.42,(233,231,237)); c.fold([(1.05,-7.5),(.45,-8.85),(-.20,-9.45)],-.36,(233,231,237))
    for P,w in (([(-1.05,-7.2),(-1.02,-9.0),(-1.30,-10.6)],.05),([(-2.35,-8.2),(-2.65,-10.4)],.06),([(1.9,-8.4),(2.35,-10.5)],.05),([(.55,-9.2),(.70,-10.6)],.04)): c.fold(P,w,(214,210,220))
    c.club(-1.56,-7.93,.25,INK); c.dia(-1.76,-8.80,.20,.34,INK)
    c.f=mk(True)
    for P,w in (([(-2.0,-7.4),(-2.6,-10.6)],.06),([(1.5,-7.6),(2.2,-10.6)],.06),([(.55,-7.0),(.75,-10.4)],.05),([(2.3,-8.2),(2.8,-10.5)],.05)): c.fold(P,w,(214,210,220))
    PN=[(-.30,-6.5),(-1.12,-6.5),(-1.50,-8.0),(-1.98,-9.86),(-1.44,-9.80),(-1.42,-10.10),(-.98,-10.34),(-.10,-10.62),(-.16,-8.6)]; c.poly(PN,(44,38,42)); c.line(PN[1:]+PN[:1],(112,84,70),7)
    G1,G2=(206,170,112),(150,112,70); K=.40; X0,Z0=-1.36,-8.95
    T=lambda a,b:(X0+K*a,Z0+K*b)
    for q,t in((-1,.24),(1,-.20)):
        P=[T(q*.42+.36*math.cos(g)*math.cos(t)-1.05*math.sin(g)*math.sin(t),1.45+.36*math.cos(g)*math.sin(t)+1.05*math.sin(g)*math.cos(t)) for g in np.linspace(0,2*math.pi,30)]; c.line(P,G1,13,2)
    c.poly([T(.95*math.cos(g),.10+.75*math.sin(g)) for g in np.linspace(0,math.pi,24)],G1,2); c.line([T(-1.0,.08),T(1.0,.08)],G2,11)
    for q in np.linspace(-.7,.7,6): c.line([T(q,.16),T(q*.8,.62)],G2,5)
    c.line([T(.86*math.cos(g),-.05+.95*math.sin(g)) for g in np.linspace(0,-math.pi,24)],G1,11,2)
    for q in(-1,1): c.disc(*T(q*.40,-.30),.055,G1,.075); c.line([T(q*.7,-.45),T(q*1.35,-.35)],G1,5); c.line([T(q*.7,-.60),T(q*1.3,-.72)],G1,5)
    c.poly([T(-.12,-.52),T(.12,-.52),T(0,-.68)],G1,2); c.line([T(-.18,-.82),T(0,-.74),T(.18,-.82)],G1,5)
    K=.34; X0,Z0=-.62,-9.72; WR_=(238,226,222)
    B=lambda a,b,ra,rb,t: c.poly([T(a+ra*math.cos(g)*math.cos(t)-rb*math.sin(g)*math.sin(t),b+ra*math.cos(g)*math.sin(t)+rb*math.sin(g)*math.cos(t)) for g in np.linspace(0,2*math.pi,26,endpoint=False)],WR_,2)
    B(.55,.75,.42,.36,.3); B(.30,1.45,.17,.62,.42); B(.78,1.50,.17,.62,-.12); B(.05,-.05,.50,.78,.55); B(-.42,-.80,.46,.50,.2); B(-1.0,-1.02,.52,.17,-.15); B(.62,-.10,.42,.14,-.6); B(-.10,-1.18,.42,.15,.3); c.disc(*T(.66,.80),.028,(60,46,52))
    c.save(name)

def lace(name):
    W,H=1024,512; c=Chart(lambda u,v:(u*W,(1-v)*H),W,H,(252,249,252))
    c.d.rectangle([0,H*.93,W,H],fill=(40,36,42)); c.d.rectangle([0,H*.86,W,H*.93],fill=(252,249,252))
    c.poly([(.25,.70),(.35,.46),(.25,.18),(.15,.46)],(44,40,48))
    for x in(.62,.75,.88): c.disc(x,.34,.020,(150,142,156),.042)
    c.save(name)
