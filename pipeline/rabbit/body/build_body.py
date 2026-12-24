import sys
sys.path.insert(0,'/tmp/work/body')
src=open('/tmp/work/head/build.py').read()
def r(a,b):
    global src
    assert src.count(a)==1,(src.count(a),a); src=src.replace(a,b)
# --- long pigtails and braids; neck runs into the body
r("(s*2.64+g0,2.02+e,-.3),(s*3.08+g0,2.35+e,-1.9),(s*3.65,2.8+e,-4.1),(s*3.85,3.0+e,-5.8)]","(s*2.70+g0,1.86+e,-.3),(s*3.14+g0,2.22+e,-2.0),(s*3.80,2.85+e*.6,-4.2),(s*4.80,3.95,-6.4),(s*6.05,5.55,-8.5),(s*7.05,7.10,-10.5),(s*7.10,7.80,-12.3),(s*6.55,8.05,-14.0)]")
r("[.22,.55,.95,1.15,1.2,1.25,1.35,1.45,1.1][q]","[.22,.55,.95,1.15,1.2,1.25,1.4,1.7,2.0,2.4,2.8,2.8,2.1][q]")
r("[0,.6,1.1,.4,0,0,0,0,0][q]","[0,.6,1.1,.4]+[0]*9)[q]"); src=src.replace("dz*[0,.6,1.1,.4]+[0]*9)[q]","dz*([0,.6,1.1,.4]+[0]*9)[q]")
r("cc=spline(core,60)","cc=spline(core,110)"); r("P=spline(P,46)[:max(8,int(46*ln))]","P=spline(P,92)[:max(8,int(92*(ln-.10*(k%3))))]")
r("[.34,.62,.90,1.05,1.12,1.1,1.0,.8,.42,.02],hug=False,nf=nf,n=38,flat=.5)","[.34,.90,1.12,1.25,1.45,1.70,2.0,2.3,2.5,2.45,1.75,.02],hug=False,nf=nf,n=66,flat=.5)")
r("(s*2.62,2.85+e,-2.2),(s*3.35,3.3+e,-4.0)],.19,17)","(s*3.05,3.75+e,-2.4),(s*4.45,5.05+e*.5,-4.0),(s*6.15,6.05,-5.8),(s*7.45,6.75,-7.6),(s*8.15,7.20,-9.2)],.235,30)\n    clump(f'BraidTuft{s}',[(s*8.08,7.16,-9.05),(s*8.45,7.45,-10.1),(s*8.55,7.75,-11.3),(s*8.30,8.0,-12.4)],.27,.12,[.35,.9,1.05,.75,.02],hug=False,nf=lambda p,q:V(s,.4,0),n=24,flat=.6)")
r("grad=(-1.5,-6.0,","grad=(-2.5,-11.5,")
r("(-1.7,.45),(-2.1,.48),(-2.45,.62),(-2.62,.90))","(-1.7,.45),(-1.8,.45),(-1.9,.45),(-1.95,.44))")
r('    if not proxy:\n        nl=mt','    if not proxy and name not in("Skin","NeckSkin","Boot","Sock"):\n        nl=mt')
r("(255,233,223),(244,202,198),cast=.9)","(255,233,223),(250,215,209),cast=.9,thr=-.12)")
r("    clump(f'TailThin{s}'","    for k_,(a_,b_) in enumerate(((0,0),(.55,-1.3))): clump(f'TailWisp{s}{k_}',[(s*(3.7+a_*.4),2.8,-3.4),(s*(5.4+a_*.5),4.5,-6.0),(s*(7.35+a_*.6),6.4,-8.9+b_*.2),(s*(8.75+a_*.3),7.3,-11.0+b_*.3),(s*(8.95-a_*1.6),7.9,-12.9+b_*.2)],.30,.08,[.1,.7,1,1.1,.75,.02],hug=False,nf=lambda p,sv:V(s,.6,0),n=40,flat=.5)\n    clump(f'TailThin{s}'")
r("(234,200,218),(190,146,174)","(224,186,206),(180,136,164)")
r("segments=14,ring_count=9","segments=28 if n=='PlushHead' else 14,ring_count=17 if n=='PlushHead' else 9")
r("    clump(f'TailThin{s}'",'''    for k_,(w_,Q_) in enumerate(((.36,[(3.7,2.6,-3.2),(4.9,3.8,-6.0),(5.8,4.9,-8.4),(6.15,5.4,-10.0),(6.1,6.0,-11.3),(5.8,6.8,-12.0)]),(.34,[(4.0,3.5,-3.8),(5.3,5.7,-6.4),(6.4,8.0,-8.8),(7.1,9.1,-11.0),(7.2,9.3,-12.9),(6.8,8.7,-14.4)]),(.26,[(3.9,3.4,-4.2),(5.3,5.3,-7.0),(6.6,7.5,-9.7),(7.4,8.8,-12.0),(7.6,9.6,-13.6)]),(.20,[(3.5,2.5,-3.2),(3.85,3.1,-5.6),(4.35,4.1,-7.6),(5.2,4.7,-9.4),(5.9,5.0,-10.4)]),(.22,[(3.4,2.4,-2.6),(4.4,3.2,-5.2),(5.3,4.1,-7.6),(5.7,4.4,-9.6),(5.6,5.0,-11.2)]))): clump(f'TailSplit{s}{k_}',[(s*a,b+e*.4,c) for a,b,c in Q_],w_,.10,[.05,.55,.9,1.1,1.15,.85,.02],hug=False,nf=lambda p,sv:V(s,-.35,.2),n=46,flat=.5)
    clump(f'TailThin{s}\'''')
head,cams=src.split("# ================= CAMERAS"); exec(head)
import tex as TX
BD=TX.D; B='Body'; G='Outfit'
# ================= BODY SHAPES
def prof(tab): 
    Z=[q[0] for q in tab]; return [(lambda z,k=k: float(ip(z,Z,[q[k] for q in tab]))) for k in range(1,len(tab[0]))]
def sgp(a,p): return math.copysign(abs(a)**p,a)
def sring(hw,yf,yb,z,K,n=2.4,off=0):
    y0=(yf+yb)/2; d=(yb-yf)/2; return [((hw+off)*sgp(math.sin(t),2/n),y0-(d+off)*sgp(math.cos(t),2/n),z) for t in np.linspace(-math.pi,math.pi,K+1)]
Thw,Tyf,Tyb=prof([(-1.9,.45,-.17,.62),(-2.12,.66,-.22,.80),(-2.36,1.22,-.34,.98),(-2.62,1.66,-.55,1.08),(-3.2,1.72,-1.0,1.10),(-3.9,1.72,-1.42,1.06),(-4.5,1.64,-1.42,1.0),(-5.2,1.50,-1.24,.93),(-6.0,1.46,-1.22,.95),(-6.7,1.62,-1.36,1.12),(-8,1.95,-1.42,1.45),(-9.5,2.05,-1.4,1.5),(-11.4,2.2,-1.4,1.3)])
Khw,Kyf,Kyb=prof([(-6.4,1.56,-1.34,1.06),(-7.2,1.86,-1.66,1.38),(-8.5,2.36,-2.02,1.92),(-10,2.95,-2.40,2.50),(-11.1,3.38,-2.66,2.84)])
def surfpt(P,x,z,back,off=0.,n=2.4):
    hw,yf,yb=[f(z) for f in P]; y0=(yf+yb)/2; d=(yb-yf)/2; q=max(0,1-min(1,abs(x)/hw)**n)**(1/n); return V(x,y0+(1 if back else -1)*(d*q+off),z)
TP=(Thw,Tyf,Tyb); KP=(Khw,Kyf,Kyb)
print('TEX'); TX.sleeve('sl_r.png',True); TX.sleeve('sl_b.png',False); TX.torso('torso.png',Thw); TX.skirt('skirt.png',Khw); TX.lace('lace.png')
SH=(222,190,204); BELL=(236,216,186)
M.update(torso=toon('Torso',(255,255,255),(226,176,180),tex=BD+'torso.png',cast=.5,thr=.0),sl_r=toon('SleeveRed',(255,255,255),(190,150,176),tex=BD+'sl_r.png',cast=.6,thr=-.05),sl_b=toon('SleeveBlack',(255,255,255),(176,150,184),tex=BD+'sl_b.png',cast=.6,thr=-.05),
 skirt=toon('Skirt',(255,255,255),(214,200,222),tex=BD+'skirt.png',cast=.22,thr=.0),frill=toon('Frill',(251,248,251),(210,198,218),thr=.02,cast=.5),dred=toon('CollarRed',(140,24,36),(98,14,32),cast=.4,thr=.0),piping=toon('Piping',(250,238,236),(222,190,196),cast=0),
 clr=toon('ClothRed',(200,30,44),(149,18,30),cast=.6,thr=-.05),blk=toon('ClothBlack',(46,43,50),(32,25,36),cast=.6,thr=-.05),dsole=toon('SoleRed',(120,30,42),(84,18,34)),
 lav=toon('Lavender',(196,197,214),(144,144,170),cast=.4,thr=.34,soft=.10),blue=toon('BowBlue',(86,184,214),(44,112,156),cast=.4,thr=.15),boot=toon('Boot',(82,77,78),(50,46,50),thr=.12,cast=.6,spec=((126,120,122),.95)),toe=toon('ToeCap',(78,74,76),(46,43,48),thr=.05,cast=.6,spec=((188,184,190),.80)),knee=toon('KneeLine',(238,186,182),(230,176,174),cast=0),sole=toon('Sole',(44,38,42),(28,24,28)),sock=toon('Sock',(246,246,252),(208,208,226),cast=.6),
 lace=toon('Lace',(255,255,255),(218,204,224),tex=BD+'lace.png',thr=.05,cast=.35),ruf=toon('Ruffle',(251,248,251),(216,204,224),thr=.50,soft=.06,cast=.35),lining=toon('Lining',(158,152,172),(118,110,134),cast=.5),
 edge=toon('PatchEdge',(150,128,132),(120,100,108),cast=0),wine=toon('Wine',(120,20,32),(86,14,28),cast=.2),
 belt=toon('BeltDark',(52,46,48),(38,33,37),cast=0,thr=.1),belt2=toon('BeltGrey',(84,77,77),(62,56,59),cast=0,thr=.1),bell=toon('BellPearl',(232,206,168),(158,120,84),cast=.35,thr=.18,soft=.22,spec=((255,250,238),.80)),bellrim=toon('BellRim',(176,134,96),(120,84,58),cast=.2,spec=((250,226,190),.9)),tass=toon('Tassel',(172,22,36),(104,12,26),thr=.05,cast=.5),bronze=toon('Bronze',(176,138,96),(120,86,58),cast=0,spec=((248,224,184),.86)),harl=toon('HarlDark',(66,36,40),(46,24,30),cast=.2),photo=toon('Photo',(122,88,88),(92,62,66),cast=0),lavd=toon('LavenderLine',(150,148,182),(128,126,164),cast=.3),cream=toon('Cream',(222,216,204),(190,180,176),cast=0),silver=toon('Silver',(196,196,206),(130,130,150),cast=0,spec=((255,255,255),.92)),glove=toon('Glove',(66,62,68),(40,37,44),thr=.05,cast=.5))
for q in M['lace'].node_tree.nodes:
    if q.type=='TEX_IMAGE': q.extension='REPEAT'
def lathe2(name,rings,mat,ol='dark',w=.02,uv=None,c=G,sub=0,lining=False):
    K=len(rings[0]); vs=[p for q in rings for p in q]; o=mesh(name,vs,grid(vs,K,len(rings)),mat,ol,w,sub,c,uv); fixn(o); return o
def tz_uv(K,zs,Z): return np.array([(i/K,1-(Z[0]-z)/(Z[0]-Z[1])) for z in zs for i in range(K+1)])
K=96; zs=np.linspace(-1.9,-7.0,70)
lathe2('Torso',[sring(Thw(z),Tyf(z),Tyb(z),z,K) for z in zs],'torso','skin',.016,tz_uv(K,zs,TX.TZ),B)
zs=np.linspace(-6.9,-11.4,16); lathe2('Shorts',[sring(Thw(z),Tyf(z),Tyb(z),z,40) for z in zs],'cloth',None,c=G)
def loft(name,C_,rx,ry,xd,mat,ol='skin',w=.016,K=24,c=B,n=2.0,cap=True,sub=0,smooth=None):
    C_=np.array(C_,float); m=len(C_); rx=np.interp(np.linspace(0,1,m),np.linspace(0,1,len(rx)),rx); ry=np.interp(np.linspace(0,1,m),np.linspace(0,1,len(ry)),ry)
    T=nrm(np.gradient(C_,axis=0)); vs=[]
    for p,t,a,b in zip(C_,T,rx,ry):
        x=nrm(V(*xd)-t*np.dot(xd,t)); y=np.cross(t,x)
        for g in np.linspace(0,2*np.pi,K,endpoint=False): vs.append(p+x*a*sgp(math.cos(g),2/n)+y*b*sgp(math.sin(g),2/n))
    f=grid(vs,K,m,True)
    if cap: f+= [range(K),range(K*m-1,K*m-K-1,-1)]
    return fixn(mesh(name,vs,f,mat,ol,w,sub,c))
# legs
lz=[-10.4,-11.6,-13,-14,-15,-16,-16.7,-17.5,-18.6,-19.6,-20.6,-21.5,-22.6]
Lcx,Lhw,Lyc,Lhd=prof(list(zip(lz,[1.24,1.32,1.36,1.36,1.36,1.37,1.39,1.44,1.50,1.48,1.44,1.42,1.42],[1.10,1.13,1.04,.92,.79,.68,.66,.71,.77,.70,.56,.48,.46],[-.02,-.08,-.12,-.12,-.06,.03,.12,.38,.55,.59,.60,.60,.60],[1.22,1.22,1.12,1.02,.93,.83,.80,.86,.91,.83,.69,.58,.56])))
for s in(-1,1):
    z=np.linspace(-10.4,-22.6,64); P=[(s*Lcx(q),Lyc(q),q) for q in z]
    loft(f'Leg{s}',P,[Lhw(q) for q in z],[Lhd(q) for q in z],(1,0,0),'skin',K=32)
    def cuff(name,z0,z1,mat,off=.035,n=6,c=G):
        zz=np.linspace(z0,z1,n); return loft(name,[(s*Lcx(q),Lyc(q),q) for q in zz],[Lhw(q)+off for q in zz],[Lhd(q)+off for q in zz],(1,0,0),mat,'dark',.014,32,c)
    if s<0:
        cuff('ThighStrap',-12.45,-12.90,'belt'); cuff('Sock',-20.5,-22.6,'sock',.03); cuff('SockBand',-20.75,-21.1,'cream',.045)
        for x in(-.42,.02): flat(f'Buckle{x}',[(.18*math.cos(g),.18*math.sin(g)) for g in np.linspace(0,2*np.pi,20,endpoint=False)]+[],(s*1.36+x,Lyc(-12.68)-Lhd(-12.68)*math.sqrt(1-(x/1.04)**2)-.06,-12.68),.03,'gold',G); flat(f'BuckleIn{x}',[(.09*math.cos(g),.09*math.sin(g)) for g in np.linspace(0,2*np.pi,16,endpoint=False)],(s*1.36+x,Lyc(-12.68)-Lhd(-12.68)*math.sqrt(1-(x/1.04)**2)-.08,-12.68),.03,'cloth',G)
    else:
        cuff('AnkleStrap',-20.70,-21.0,'belt')
        for i,zq in enumerate((-20.85,-21.18,-21.52)): ball(f'Bead{i}',(s*1.42+.33,Lyc(zq)-Lhd(zq)*.86-.02,zq),.10 if i else .085,'red' if i else 'gold',G,False)
    # boots
    bz=np.linspace(-21.72,-24.75,24); bcy=lambda q:np.interp(-q,[21.7,23.2,24.0,24.75],[.60,.60,.52,.46]); brx=lambda q:np.interp(-q,[21.7,22.4,23.4,24.75],[.62,.59,.53,.54]); bry=lambda q:np.interp(-q,[21.7,22.4,23.2,24.0,24.75],[.70,.67,.62,.70,.78])
    bo=loft(f'Boot{s}',[(s*1.42,bcy(q),q) for q in bz],[brx(q) for q in bz],[bry(q) for q in bz],(1,0,0),'boot','dark',.022,40,G,cap=False)
    for v in bo.data.vertices:      # scalloped top edge, small ankle wrinkles
        if v.co.z>-21.80: g=math.atan2(v.co.y-.6,v.co.x-s*1.42); v.co.z+=.07*abs(math.sin(4*g))
    fy=[1.14,1.0,.6,0,-.4,-.8,-1.2,-1.6,-1.95,-2.10]; ft=[-24.55,-24.2,-23.75,-23.95,-24.28,-24.60,-24.80,-24.96,-25.10,-25.24]; fb=[-24.98,-25.02,-25.0,-25.04,-25.20,-25.36,-25.42,-25.40,-25.36,-25.32]; fw=[.34,.50,.55,.55,.56,.57,.54,.45,.28,.10]
    Y=np.linspace(1.14,-2.10,40); I=lambda a,y=None:np.interp(-(Y if y is None else y),[-q for q in fy],a)
    t_,b_,w_=I(ft),I(fb),I(fw); loft(f'Foot{s}',np.c_[s*(1.42+.02*np.maximum(0,-Y)),Y,(t_+b_)/2],w_,(t_-b_)/2,(1,0,0),'boot','dark',.022,32,G,n=2.3)
    y=np.linspace(-.80,-2.12,20); t_,b_,w_=I(ft,y),I(fb,y),I(fw,y); loft(f'ToeCap{s}',np.c_[s*(1.42-.02*y),y,(t_+b_)/2+.012],w_+.03,(t_-b_)/2+.03,(1,0,0),'toe','dark',.012,32,G,n=2.3)
    y=np.array([-.72,-.77,-.82]); t_,b_,w_=I(ft,y),I(fb,y),I(fw,y); loft(f'ToeSeam{s}',np.c_[s*(1.42-.02*y),y,(t_+b_)/2],w_+.045,(t_-b_)/2+.045,(1,0,0),'cloth',None,0,32,G,n=2.3)
    # one sole line: heel block, arch, forefoot; the underside is dark red
    loft(f'Heel{s}',[(s*1.42,.68,-24.78),(s*1.42,.73,-25.15),(s*1.42,.78,-25.44)],[.545,.51,.47],[.565,.48,.42],(1,0,0),'sole','dark',.02,28,G,n=3); loft(f'HeelTip{s}',[(s*1.42,.78,-25.43),(s*1.42,.78,-25.52)],[.475],[.425],(1,0,0),'dsole','dark',.012,28,G,n=3)
    sy=np.linspace(.30,-2.12,26); sb=np.interp(-sy,[-.3,.2,.6,1.0,1.6,2.12],[-25.02,-25.18,-25.34,-25.43,-25.42,-25.33]); sw=I(fw,sy)*.99+.02; loft(f'SoleF{s}',np.c_[s*(1.42-.02*np.minimum(0,sy)),sy,sb],sw,[.05],(1,0,0),'sole','dark',.012,16,G,n=4); loft(f'SoleRed{s}',np.c_[s*(1.42-.02*np.minimum(0,sy)),sy,sb-.055],sw*.96,[.03],(1,0,0),'dsole',None,0,16,G,n=4)
    zz=np.linspace(-22.02,-22.50,4); loft(f'BootStrap{s}',[(s*1.42,.60,q) for q in zz],[.64],[.725],(1,0,0),'belt','dark',.014,32,G); loft(f'BootBuckle{s}',[(s*1.42,-.11,-22.26),(s*1.42,-.18,-22.26)],[.10],[.15],(1,0,0),'silver','dark',.008,8,G,n=5)
    def bs(x,q,off):    # front surface of the boot at a height
        a=bcy(q)-bry(q)*math.sqrt(max(0,1-(x/brx(q))**2)); 
        yy=np.linspace(.3,-.8,40); f=[y_ for y_ in yy if I(ft,y_)>=q+.02]; return V(s*1.42+x,min([a]+f[-1:])-off,q)
    ez=(-22.66,-23.08,-23.50,-23.90)
    clump(f'Tongue{s}',[bs(0,q,.0) for q in np.linspace(-22.45,-24.45,9)],.15,.05,[1,1,1,1,.8],hug=False,nf=lambda p,q:V(0,-1,.3),n=20,mat='cloth',ol=.006,c=G,flat=1)
    for i,q in enumerate(ez):
        for d in(-1,1):
            c=bs(d*.35,q,.0); nv_=nrm(V(d*.5,-.85,.1)); loft(f'Eye{s}{i}{d}',[c,c+nv_*.05],[.062],[.062],(0,0,1),'silver','dark',.006,12,G); loft(f'EyeIn{s}{i}{d}',[c+nv_*.02,c+nv_*.06],[.034],[.034],(0,0,1),'cloth',None,0,10,G)
            q2=q+.34 if i else q+.10; clump(f'Lace{s}{i}{d}',[c+nv_*.06,bs(d*.17,q+(q2-q)*.5,.075),bs(-d*.02,q2-.02,.10)],.042,.032,[.8,1,.8],hug=False,nf=lambda p,q:V(0,-1,0),n=8,mat='cloth',ol=.006,c=G,flat=1)
    # back seam
    clump(f'BackSeam{s}',[(s*1.42,bcy(q)+bry(q)+.005,q) for q in np.linspace(-22.5,-24.2,8)],.022,.015,[1,1],hug=False,nf=lambda p,q:V(0,1,0),n=12,mat='cloth',ol=0.001,c=G,flat=1)
    # knees: two soft creases
    for d in(-1,1):
        P_=[(s*1.38+d*a,b) for a,b in ((.30,-16.55),(.25,-16.78),(.27,-16.98))]; clump(f'Knee{s}{d}',[V(x,Lyc(z)-Lhd(z)*math.sqrt(1-((x-s*Lcx(z))/Lhw(z))**2)-.002,z) for x,z in P_],.020,.010,[.05,1,.05],hug=False,nf=lambda p,q:V(0,-1,0),n=10,mat='knee',ol=.0005,c=B,flat=1)
# arms + hands
for s in(-1,1):
    A=[(s*1.18,.28,-2.62),(s*1.62,.32,-2.80),(s*2.02,.36,-3.14),(s*2.6,.42,-3.78),(s*4.6,.42,-5.75),(s*5.9,.32,-6.98),(s*7.0,.20,-8.05)]
    loft(f'Arm{s}',spline(A,40),[.42,.58,.60,.52,.46,.42,.40,.34,.27],[.42,.56,.58,.50,.45,.42,.38,.32,.24],(0,1,0),'skin',K=22)
    hm='skin' if s>0 else 'glove'; ho='skin' if s>0 else 'dark'
    W=V(s*6.92,.21,-7.97); d=nrm(V(s*.60,-.04,-.80)); y=V(0,-1,0); y=nrm(y-d*np.dot(y,d)); nn=np.cross(d,y); nn*=np.sign(-nn[0]*s) # toward the body
    loft(f'Palm{s}',[W+d*q for q in np.linspace(-.25,1.22,12)],[.26,.27,.33,.42,.47,.48,.46,.42],[.23,.22,.21,.21,.20,.19,.17,.14],y,hm,ho,.014,18,B,n=2.3)
    for i,(o_,ln,sp) in enumerate(((.345,1.0,.10),(.115,1.14,.03),(-.115,1.08,-.04),(-.33,.86,-.12))):
        p=W+d*(1.08-.05*abs(i-1))+y*o_; F=[p,p+d*ln*.38+y*sp*.4+nn*.02,p+d*ln*.72+y*sp*.8+nn*.10,p+d*ln*.98+y*sp+nn*.24]
        loft(f'Finger{s}{i}',spline(F,12),[.125,.128,.115,.112,.10,.085,.045],[.125,.125,.115,.11,.10,.08,.04],y,hm,ho,.012,10,B)
    p=W+d*.28+y*.27; F=[p,p+d*.30+y*.24+nn*.05,p+d*.66+y*.40+nn*.13,p+d*.98+y*.46+nn*.20]
    loft(f'Thumb{s}',spline(F,12),[.15,.17,.15,.125,.115,.095,.05],[.14,.15,.14,.12,.11,.085,.045],y,hm,ho,.012,10,B)
    if s<0:
        SA_=[W+d*q for q in np.linspace(-.42,.36,10)]; loft('GloveSkin',SA_,[.275,.268,.27,.30,.345,.375],[.245,.235,.232,.232,.235,.236],y,'skin','skin',.014,24,B,n=2.2); loft('GloveBand',[W+d*q for q in(-.30,-.18)],[.30],[.265],y,'cloth','dark',.010,24,G)
        bk_=-nn; o0=W+d*.30+bk_*.245
        for k_,(a_,b_,w_) in enumerate(((-.17,-.16,.075),(0,-.26,.085),(.17,-.12,.07))): clump(f'GloveMark{k_}',[o0+y*a_*.6+d*.10,o0+y*a_+d*(b_*.4)-bk_*.01,o0+y*a_*1.05+d*b_-bk_*.03],w_,.02,[1,.9,.75],hug=False,nf=lambda p,q:bk_,n=10,mat='red',ol=.004,c=G,flat=1)
    if s<-9: loft('GloveCuff',[W+d*q for q in(-.36,-.30,-.16,-.10)],[.33,.36,.36,.33],[.30,.33,.33,.30],y,'glove','dark',.014,24,G); loft('GloveBand',[W+d*q for q in(-.02,.10)],[.335],[.29],y,'gold','dark',.008,24,G)
    # ---- hanging sleeve
    ns=34; SA=spline([(s*2.02,.38,-3.42),(s*3.2,.44,-4.44),(s*4.7,.42,-5.90),(s*5.95,.32,-7.02),(s*7.0,.20,-7.92)],ns); SB=spline([(s*1.95,.85,-4.35),(s*2.65,1.35,-5.55),(s*3.0,2.5,-7.6),(s*3.75,4.3,-10.2),(s*5.62,6.05,-12.25)],ns)
    T=nrm(np.gradient(SA,axis=0)); nh=26; vs=[];uv=[];lin_=[]; nc=5; tip=[]; cuffL=[]
    for i in range(ns):
        q=i/(ns-1); a,b,t=SA[i],SB[i],T[i]; D_=b-a; dl=np.linalg.norm(D_); dn=nrm(D_-t*np.dot(D_,t)); sd=np.cross(t,dn); r_=.66+.14*q-.06*math.sin(q*math.pi); ps=[]
        r_*= .90+.10*min(1,q*8)
        for j in range(nc): g=math.pi/2*j/nc; ps.append((a-dn*r_*math.cos(g),r_*math.sin(g),r_*g,0.))
        for j in range(nh): 
            h=j/(nh-1); ps.append((a+D_*h+V(0,.0,-.35*q*math.sin(h*math.pi)),(r_)*(1-h)**1.15+.06,r_*1.57+dl*h,.20*math.sin(h*math.pi)*q*math.sin(4.2*h+q*9)))
        L_=[p+sd*(wv+o_) for p,o_,_,wv in ps]; R_=[p+sd*(wv-o_) for p,o_,_,wv in ps]; row=R_[::-1]+L_[1:]; Li=[p+dn*(.05 if k_<nc else 0)+sd*(wv+max(0,o_*.93-.022)) for k_,(p,o_,_,wv) in enumerate(ps)]; Ri=[p+dn*(.05 if k_<nc else 0)+sd*(wv-max(0,o_*.93-.022)) for k_,(p,o_,_,wv) in enumerate(ps)]; lin_+=Ri[::-1]+Li[1:]; uvr=[w for *_,w,_ in ps]; uvr=uvr[::-1]+uvr[1:]
        vs+=row; uv+=[(q*.998+.001,1-min(8.99,w)/9) for w in uvr]; 
        if i==ns-1: cuffL=row
    m=len(cuffL); fs=[f_ for f_ in grid(vs,m,ns) if min(f_)>=6*m]; sm=fixn(mesh(f'Sleeve{s}',vs,fs,'sl_r' if s>0 else 'sl_b','dark',.024,0,G,np.array(uv)))
    # dark lining so the cuff does not read as a hole
    c0=SA.mean(0); mesh(f'Lining{s}',lin_,fs,'lining',None,c=G)
    # scalloped lace along the cuff
    cl=spline(cuffL,190); d_=nrm(V(s*.70,-.05,-.71)); cen=(SA[-1]+SB[-1])/2; seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cl,axis=0),axis=1))]; rows=[]
    for k in(0,.5,1): rows.append([p+(d_*.8+nrm(p-cen)*.25)*k*(.36+.20*abs(math.sin(l*4.2)))+nrm(np.cross(d_,p-cen))*.05*k*math.sin(l*8.4) for p,l in zip(cl,seg)])
    vv=[p for q in rows for p in q]; mesh(f'CuffLace{s}',vv,grid(vv,190,3),'lace','hair',.014,0,G,np.array([(l*4.2/math.pi,k) for k in(0,.5,1) for l in seg]))
    # bell and tassel
    loft(f'PipeSl{s}',spline([p+V(0,0,-.35*(i/33)*0) for i,p in enumerate(SB[5:])],70),[.030],[.030],(1,0,0),'piping','dark',.006,6,G,cap=False)
    e_=SB[-1]; dv=nrm(V(-s*.10,.62,-.55)); bp=e_+dv*.86; o_b=ball(f'Bell{s}',bp,.42,'bell',G,False); sx=nrm(np.cross(dv,V(1,0,0))); sy_=np.cross(sx,dv)
    loft(f'BellRim{s}a',[bp-dv*.035,bp+dv*.035],[.445],[.445],(1,0,0),'bellrim','dark',.008,24,G)
    for k in(-1,1): loft(f'BellLoop{s}{k}',[e_+dv*(.20+k*.13)+.15*(math.cos(g)*dv+math.sin(g)*(sx if k>0 else sy_)) for g in np.linspace(0,2*np.pi,19)],[.032],[.032],(.3,.2,.9),'silver','dark',.006,6,G,cap=False)
    for k in range(4): g=k*math.pi/2+.4; v_=sx*math.cos(g)+sy_*math.sin(g); clump(f'BellSlit{s}{k}',[bp+(dv*math.cos(a)+v_*math.sin(a))*.43 for a in(.25,.7,1.15)],.030,.02,[1,.9,.5],hug=False,nf=lambda p,q:nrm(p-bp),n=8,mat='cloth',ol=0.001,c=G,flat=1)
    loft(f'TasselCap{s}',[bp+dv*.40,bp+dv*.50,bp+dv*.70],[.09,.13,.12],[.09,.13,.12],(1,0,0),'bronze','dark',.010,14,G)
    for k in range(6): g=k*math.pi/3; v_=sx*math.cos(g)+sy_*math.sin(g); clump(f'Tassel{s}{k}',[bp+dv*.62+v_*.05,bp+dv*1.05+v_*.12,bp+dv*1.6+v_*.18,bp+dv*(2.25+.05*(k%2))+v_*.24],.12,.09,[.7,1,1.15,1.05],hug=False,nf=lambda p,q:v_,n=12,mat='tass',c=G,flat=1)
    # yoke : bodice to sleeve, open in a drop-shaped window over the shoulder
    S0=np.array(vs[6*m:7*m]); 
    if S0[m//4][1]>S0[3*m//4][1]: S0=S0[::-1]      # front first
    f_=lambda x,z,b:surfpt(TP,s*x,z,b,.035)
    T0=np.array([V(s*1.74,.05,-4.25),f_(1.62,-3.75,False),f_(1.46,-3.1,False),f_(1.32,-2.6,False),V(s*1.42,.28,-2.12),f_(1.32,-2.6,True),f_(1.46,-3.1,True),f_(1.62,-3.75,True),V(s*1.74,.18,-4.25)])
    def rs(P,t): 
        P=spline(P,160); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; l/=l[-1]; return np.array([[np.interp(q,l,P[:,k]) for k in range(3)] for q in t])
    AX=spline(A,60); AR=np.interp(np.linspace(0,1,60),np.linspace(0,1,9),[.42,.58,.60,.52,.46,.42,.40,.34,.27])+.045
    nr=60; nk=12; HB=[[],[]]; HF=[]; tops=[]
    tt_=np.linspace(.2,.8,121); Sx=rs(S0,tt_); tcS=tt_[int((Sx@V(s*.74,0,.67)).argmax())]
    for i in range(nr):
        u=i/(nr-1); tc=.5+(tcS-.5)*min(1,u/.6)
        def pushed(t):
            a_,b_=rs(T0,t),rs(S0,t); row=a_*(1-u)+b_*u
            for q in range(len(t)):
                w=np.linalg.norm(AX-row[q],axis=1); c=int(w.argmin())
                if w[c]<AR[c] and u<.985: row[q]=AX[c]+(row[q]-AX[c])/w[c]*AR[c]
            return row
        # the window is a circle with a small point below, measured in the side view
        def lim(sgn):
            t=tc+sgn*np.linspace(0,.26,70); p=pushed(t); dy=np.abs(p[:,1]-.43); dz=p[:,2]+2.80
            f=np.where(dz>-.28,np.hypot(dy,dz)-.55,dy-.473*np.clip((.74+dz)/.46,0,1)**.9)
            if f[0]>=0: return 0.
            q=int(np.argmax(f>0)); return .26 if q==0 else (q-1+f[q-1]/(f[q-1]-f[q]))*.26/69
        h0,h1=lim(-1),lim(1); op=h0>0 and h1>0; h0,h1=(h0,h1) if op else (0.,0.)
        for k_,(t0,t1) in enumerate(((0,tc-h0),(tc+h1,1))):
            row=pushed(np.linspace(t0,t1,nk))
            HB[k_]+=list(row)
            if k_==0 and op: HF.append(row[-1])
            if k_==1 and op: tops.append(row[0])
    for k_ in(0,1): mesh(f'Yoke{s}{k_}',HB[k_],grid(HB[k_],nk,nr),'clr' if s>0 or k_==0 else 'blk','dark',.018,0,G); fixn(bpy.data.objects[f'Yoke{s}{k_}'])
    hole=np.array([(HF[0]+tops[0])/2+nrm(V(-s*.4,0,.9))*.02]+HF+[(HF[-1]+tops[-1])/2]+tops[::-1]); hole=np.vstack([hole,hole[:1]]); loft(f'YokeEdge{s}',spline(hole,110),[.030],[.030],(.3,.5,1),'piping','dark',.006,6,G,cap=False)
    if s<0:     # white chevrons under the ring, plus a loose diamond behind them
        SG=np.array(vs).reshape(ns,m,3)
        if SG[4][m//4][1]>SG[4][3*m//4][1]: SG=SG[:,::-1]
        def sg(i,t,off=.035):
            i=min(ns-1.001,max(0,i)); a=int(i); P=rs(SG[a],[t])[0]*(1-i+a)+rs(SG[a+1],[t])[0]*(i-a); ax=SA[a]*(1-i+a)+SA[a+1]*(i-a); return P+nrm(P-ax)*off
        for n_,(i0,w_) in enumerate(((7.0,.45),(8.3,1.75))):
            for sd_ in(-1,1):
                P=[sg(i0+3.0*q+e*w_,tcS+sd_*(.004+.150*q)) for q in np.linspace(0,1,9) for e in np.linspace(0,1,4)]; o=mesh(f'Chevron{n_}{sd_}',P,grid(P,4,9),'white','dark',.012,0,G)
                if np.dot(np.array(o.data.polygons[12].normal),nrm(P[17]-SA[8]))<0: o.data.flip_normals()
    nout=nrm(V(s*.80,0,.60)); e0=(HF[-1]+tops[-1])/2+nout*.05; yy_=V(0,1,0); xx_=np.cross(yy_,nout)
    ringp=[e0+.12*(math.cos(g)*yy_+math.sin(g)*xx_) for g in np.linspace(0,2*np.pi,25)]; loft(f'YokeRing{s}',ringp,[.032],[.032],tuple(nout),'silver','dark',.008,6,G,cap=False); 
# ================= OUTFIT
def sm_(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def tpt(x,z,back,off): return surfpt(TP,x,z,back,off)
def strip(name,L_,R_,mat,n=60,nu=6,ol='dark',w=.014,th=.03,smooth=True,lens=None):
    a=spline(L_,n) if smooth else np.array([[np.interp(t,range(len(L_)),[p[k] for p in L_]) for k in range(3)] for t in np.linspace(0,len(L_)-1,n)])
    b=spline(R_,n) if smooth else np.array([[np.interp(t,range(len(R_)),[p[k] for p in R_]) for k in range(3)] for t in np.linspace(0,len(R_)-1,n)])
    vs=[]
    for p,q in zip(a,b):
        for i in range(nu): u=i/(nu-1); vs.append(p*(1-u)+q*u)
    o=mesh(name,vs,grid(vs,nu,n),mat,ol,w,0,G); return o
def onto(p,off,back):   # push a point out to the torso surface
    q=tpt(p[0],p[2],back,off); return V(p[0],q[1],p[2])
def flip(o): o.data.flip_normals(); return o
for s in(-1,1):
    z_='collar'
    # rows from the back hem, over the shoulder, down to the front tip : inner edge / outer edge  (x,z,side)
    I=[(1.18,-5.18,1),(.62,-4.35,1),(.0,-3.45,1),(.0,-2.75,1),(.0,-2.08,1),(.62,-1.98,0),(1.0,-2.22,-1),(.98,-2.75,-1),(.72,-3.45,-1),(.36,-4.15,-1),(.02,-4.80,-1)]
    O=[(1.22,-5.22,1),(1.54,-4.60,1),(1.70,-3.90,1,1.16),(1.84,-3.15,1,1.14),(1.93,-2.55,1,.95),(1.94,-2.15,0),(1.82,-2.46,-1,-.42),(1.52,-3.02,-1),(1.15,-3.70,-1),(.68,-4.38,-1),(.14,-4.90,-1)]
    def P3(q,off):
        x,z,b=q[:3]
        if len(q)>3: return V(s*x,q[3]+(off if b>0 else -off),z)
        if b==0: return V(s*x,.30,z+off+.04)
        p=tpt(s*x,z,b>0,off); return p
    def rows(Q,off): return spline([P3(q,off) for q in Q],72)
    a,b=rows(I,.10),rows(O,.12)
    def side(name,a,b,mat,nu=7,ol='dark',w=.014,lift=0):
        vs=[]
        for p,q in zip(a,b):
            for i in range(nu):
                u=i/(nu-1); r0=p*(1-u)+q*u; 
                if abs(r0[0])<1.7 and r0[2]<-2.35: # drape on the torso instead of cutting through it
                    bk=r0[1]>.3; y=tpt(r0[0],r0[2],bk,.10+lift)[1]; r0=V(r0[0],max(r0[1],y) if bk else min(r0[1],y),r0[2])
                elif lift: r0=r0+V(0,lift if r0[1]>.3 else -lift,lift)
                vs.append(r0)
        o=mesh(name,vs,grid(vs,nu,len(a),flip=s<0),mat,ol,w,0,G)
        return o
    side(f'Collar{s}',a,b,'dred')
    # white line just inside the edge, and the frill outside it
    d=nrm(b-a); ln1=b-d*.13; ln2=b-d*.07; side(f'CollarLine{s}',ln1,ln2,'piping',2,None,lift=.03)
    nb=26; ii=[q for q in range(40) if a[q][1]>.3 and a[q][2]<-3.50 and a[q][2]>-5.05]; ia,idd=a[ii],d[ii]; side(f'CollarLineIn{s}',ia+idd*.07,ia+idd*.13,'piping',2,None,lift=.03)
    fr=spline([P3(q,.06) for q in O],72*3); dd=np.repeat(d,3,0)
    dd=np.array([np.mean(dd[max(0,i-4):i+5],0) for i in range(len(dd))]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(fr,axis=0),axis=1))]; vv=[]
    for k in(-.15,.5,1):
        for p,q,l in zip(fr,dd,L):
            f=min(1,max(.15,min(l,L[-1]-l)/.5)); vv.append(p+nrm(q)*k*f*(.30+.13*abs(math.sin(l*4.8)))+V(0,(.04 if p[1]>.3 else -.04)*math.sin(l*9.6)*k,-.03*k))
    mesh(f'CollarFrill{s}',vv,grid(vv,len(fr),3,flip=s>0),'lace','hair',.014,0,G,np.array([(l*4.8/math.pi,max(0,k)) for k in(-.15,.5,1) for l in L]))
# back emblem
yb=Tyb(-2.9)+.17
for i in range(16):
    a_=math.radians(-242+i*304/15.); c_=V(.62*math.cos(a_),yb,-2.74+.58*math.sin(a_)); side_=1 if c_[0]>0 else -1
    up=V(-math.sin(a_)*side_,0,math.cos(a_)*side_); ot=V(math.cos(a_),0,math.sin(a_))
    for q_ in(-1,1): clump(f'Leaf{i}{q_}',[c_,c_+up*.10+ot*q_*.07,c_+up*.21+ot*q_*.10],.050,.03,[.3,1,.05],hug=False,nf=lambda p,q:V(0,1,0),n=5,mat='bronze',ol=.005,c=G)
flat('EmblemHead',[(.20*math.cos(t),.17*math.sin(t)) for t in np.linspace(0,2*np.pi,20,endpoint=False)],V(0,yb,-2.82),.02,'bronze',G)
for q in(-1,1): flat(f'EmblemEar{q}',[(q*.05,.08),(q*.15,.08),(q*.17,.42),(q*.08,.38)][::q],V(0,yb,-2.82),.02,'bronze',G)
# diamond band edge + belts sit proud of the bodice
def belt(name,z0,z1,off,mat,ol='dark',w=.016,uvm=None):
    zz=np.linspace(z0,z1,5); rg=[sring(Thw(z),Tyf(z),Tyb(z),z,72,off=o_) for z,o_ in zip(zz,(off*.6,off,off,off,off*.6))]; return lathe2(name,rg,mat,ol,w)
belt('Belt1',-5.40,-5.90,.10,'belt'); belt('Belt2',-5.94,-6.62,.13,'belt2')
belt('BeltStitch1',-5.45,-5.475,.112,'belt2',None); belt('BeltStitch2',-5.825,-5.85,.112,'belt2',None)
def ring(name,p,nrm_,rad,th,mat,sq=1.):
    nrm_=nrm(np.array(nrm_,float)); a=nrm(np.cross(V(0,0,1),nrm_)); b=np.cross(nrm_,a); pts=[p+rad*(math.cos(g)*a+sq*math.sin(g)*b) for g in np.linspace(0,2*np.pi,25)]; return loft(name,pts,[th],[th],tuple(nrm_),mat,'dark',.006,6,G,cap=False)
for i in range(3): x=-1.10+.30*i; ring(f'Eyelet{i}',tpt(x,-5.64,False,.16),(x*.3,-1,0),.17,.035,'silver')
for i in range(5):
    for q in(-1,1): p=tpt(q*(1.52-.05*i) if i<2 else q*(1.3-.22*(i-2)),-5.64,i>=2,.13); ball(f'BeltHole{i}{q}',p,.045,'silver',G,False,(1,1,1))
# skirt
zs=np.linspace(-6.4,-11.1,34); K=120; rg=[]
for z in zs:
    k=(-6.4-z)/4.7; r0=sring(Khw(z),Kyf(z),Kyb(z),z,K); rg.append([(x*(1+.030*k*math.cos(9*t+.6)),(y-.0)*(1+.030*k*math.cos(9*t+.6)),zz) for (x,y,zz),t in zip(r0,np.linspace(-math.pi,math.pi,K+1))])
lathe2('Skirt',rg,'skirt','hair',.020,tz_uv(K,zs,TX.SZ))
def hip(name,t0,t1,zf,w,off,mat,n=40,th=0):
    vs=[]
    for i in range(n):
        q=i/(n-1); t=math.radians(t0+(t1-t0)*q); zc=zf(q)
        for u in(-1,0,1):
            z=zc+u*w; r0=sring(Khw(min(z,-6.41)),Kyf(min(z,-6.41)),Kyb(min(z,-6.41)),z,2,off=0); hw,yf,yb=Khw(min(z,-6.41)),Kyf(min(z,-6.41)),Kyb(min(z,-6.41)); y0=(yf+yb)/2; d=(yb-yf)/2; o_=off+(.02 if u==0 else 0)
            vs.append(V((hw+o_)*sgp(math.sin(t),2/2.4),y0-(d+o_)*sgp(math.cos(t),2/2.4),z))
    o=mesh(name,vs,grid(vs,3,n),mat,'dark',.016,0,G); 
    if np.dot(np.array(o.data.polygons[n].normal),V(1,0,0))<0: o.data.flip_normals()
    return vs
zf=lambda q:-6.72-1.62*math.sin(math.pi*q**.9)**.9
hv=hip('HipStrap',38,158,zf,.27,.13,'belt'); hip('HipLoop',98,102,zf,.29,.17,'belt2',6)
k=int(40*.70)*3; bp_=hv[k+1]; tx=nrm(hv[k+4]-hv[k-2]); tz=nrm(hv[k+2]-hv[k]); bn_=nrm(np.cross(tx,tz)); bn_=bn_*np.sign(bn_[0]); fr_=[bp_+bn_*.06+tx*a+tz*b for a,b in((-.20,-.30),(.20,-.30),(.20,.30),(-.20,.30),(-.20,-.30))]
fr_=[fr_[i]*(1-u)+fr_[i+1]*u for i in range(4) for u in(0,.25,.5,.75)]+[fr_[0]]; loft('HipBuckle',fr_,[.045],[.045],tuple(bn_),'gold','dark',.008,6,G,cap=False); clump('HipPin',[bp_+bn_*.08-tx*.20,bp_+bn_*.10,bp_+bn_*.08+tx*.24],.035,.03,[1,1,.8],hug=False,nf=lambda p,q:bn_,n=6,mat='gold',c=G,flat=1)
def ruffle(name,z0,z1,h0,h1,yf0,yf1,yb0,yb1,amp,nw,ph=0,mat='ruf',nz=9,scal=.07):
    K=nw*10; rg=[]
    for j in range(nz):
        q=j/(nz-1); z=z0+(z1-z0)*q; r0=sring(h0+(h1-h0)*q,yf0+(yf1-yf0)*q,yb0+(yb1-yb0)*q,z,K); e=[]
        for (x,y,zz),t in zip(r0,np.linspace(-math.pi,math.pi,K+1)):
            w=math.sin(nw*t+ph)+.35*math.sin(nw*.5*2*t+1.3+ph); f=1+amp*q**.8*w*.42; e.append((x*f,y*f,zz-scal*q*q*(1+math.cos(2*nw*t))/2))
        rg.append(e)
    return lathe2(name,rg,mat,'hair',.018)
ruffle('Ruffle',-10.72,-12.12,3.22,3.80,-2.56,-2.98,2.72,3.12,.17,20)
ruffle('RuffleMid',-10.74,-11.05,3.31,3.50,-2.62,-2.76,2.78,2.92,.09,32,.4)

def outer(x,z,off):
    k=min(1,max(0,(-10.35-z)/.45)); a=surfpt(KP,x,max(z,-11.1),False,off)
    hw,yf,yb=3.22+.42*(-10.72-z),-2.56+.30*(z+10.72),2.95; q=max(0,1-min(1,abs(x)/hw)**2.4)**(1/2.4); b=V(x,(yf+yb)/2-(yb-yf)/2*q-off-.24,z); return a*(1-k)+b*k
def patch(name,Q,mat,off=.09,m=9,gr=0):
    Q=[((a/6-131.6)/15.556,-1.179-b*.010714) for a,b in Q]; vs=[]; cx_=sum(a for a,_ in Q)/4; cz_=sum(b for _,b in Q)/4; Q=[(cx_+(a-cx_)*(1+gr*1.3),cz_+(b-cz_)*(1+gr*.8)) for a,b in Q]
    for j in range(m):
        for i in range(m):
            u,v=i/(m-1),j/(m-1); x=(Q[0][0]*(1-u)+Q[1][0]*u)*(1-v)+(Q[3][0]*(1-u)+Q[2][0]*u)*v; z=(Q[0][1]*(1-u)+Q[1][1]*u)*(1-v)+(Q[3][1]*(1-u)+Q[2][1]*u)*v; vs.append(outer(x,z,off))
    o=mesh(name,vs,grid(vs,m,m),mat,None if gr else 'dark',.014,0,G)
    if o.data.polygons[0].normal[1]>0: o.data.flip_normals()
HD=[(1.02,-7.78),(1.38,-8.96),(1.72,-10.20),(2.02,-11.42)]      # corners where the coloured diamonds touch
def hq(name,a,b,wl,wr,mat,off,gr=0):
    a=np.array(a);b=np.array(b); c=(a+b)/2; L_,R_=c+np.array(wl),c+np.array(wr); Q=[a,R_,b,L_]; Q=[((q-c)*(1+gr)+c) for q in Q]; Q=[((x*15.556+131.6)*6,(-1.179-z)/.010714) for x,z in Q]; patch(name,Q,mat,off,9,0) if not gr else patch(name,Q,mat,off,9,1e-6)
for i in range(3):
    hq(f'Harlequin{i}',HD[i],HD[i+1],(-.36,-.18),(.36,.18),('harl','wine','red')[i],.125)
for i,(x,z) in enumerate(((2.10,-9.08),(1.10,-10.38),(2.42,-10.34))):
    hq(f'HarlequinW{i}',(x-.20,z+.62),(x+.18,z-.62),(-.36,-.18),(.36,.18),'white',.108); hq(f'HarlequinWE{i}',(x-.20,z+.62),(x+.18,z-.62),(-.36,-.18),(.36,.18),'edge',.075,.09)
q=outer(2.10,-9.12,.13); flat('PatchBunny',[(.11*math.cos(t),.09*math.sin(t)) for t in np.linspace(0,2*np.pi,18,endpoint=False)],q,.008,'bronze',G)
for k in(-1,1): flat(f'PatchBunnyEar{k}',[(k*.02,.05),(k*.09,.05),(k*.11,.26),(k*.05,.24)],q,.008,'bronze',G)
# red tag at the right hip
tg=surfpt(KP,-1.90,-7.62,False,.10); tn=nrm(V(-.86,-.50,.10)); tx_=nrm(np.cross(V(0,0,1),tn)); tz_=np.cross(tn,tx_); tz_=nrm(tz_*.96+tx_*.28); tx_=nrm(np.cross(tz_,tn))
def tag(name,w,h,o1,o2,mat,ol): vs=[tg+tn*o_+tx_*a*w+tz_*b*h for o_ in(o1,o2) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; fixn(mesh(name,vs,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],mat,ol,.012,0,G)).data.shade_flat()
tag('HipTag',.24,.40,0,.05,'red','dark'); tag('HipTagIn',.185,.335,.05,.062,'white',None); tag('HipTagRed',.15,.30,.062,.074,'red',None)
# front bow apron : pleated half-fans under the plush
kp=lambda x,z,off:surfpt(KP,x,min(z,-6.41),False,off)
def fan(name,c,a0,a1,r0,r1,mat,off=.18,pl=5):
    n=pl*14+1; vv=[]
    for k in np.linspace(0,1,7):
        for i in range(n):
            u=i/(n-1); g=math.radians(a0+(a1-a0)*u); rr=r0+(r1-r0)*k*(.90+.10*math.sin(u*math.pi)); x=c[0]+rr*math.cos(g); z=c[1]+rr*math.sin(g)*.92
            p=kp(max(-1.75,min(2.6,x)),z,off+.62*math.sin(min(1,k*1.15)*math.pi*.62)+.085*k**.8*math.sin(pl*2*math.pi*u+.8)); p=V(x,p[1]+.10*max(0,abs(x-.4)-1.5),z); vv.append(p)
    o=mesh(name,vv,grid(vv,n,7),mat,'dark',.016,0,G); 
    if o.data.polygons[len(o.data.polygons)//2].normal[1]>0: o.data.flip_normals()
    e2=spline(np.array(vv[-2*n:-n]),n*2); sm_=[p+V(0,-.03,0)+(q-p)*w_ for w_ in(-.10,.22) for p,q in zip(e2,spline(np.array(vv[-n:]),n*2))]; o=mesh(name+'Line',sm_,grid(sm_,len(e2),2),'frill',None,c=G)
    for w0 in(.40,.62):
        a=spline(np.array(vv[-3*n:-2*n]),n*2); sm_=[p+V(0,-.02,0)+(q-p)*w_ for w_ in(w0,w0+.09) for p,q in zip(a,e2)]; mesh(name+f'Dark{w0}',sm_,grid(sm_,len(e2),2),'lavd',None,c=G)
    # lace rim
    e=np.array(vv[-n:]); e=spline(e,n*2); cc=V(c[0],e[0][1],c[1]); rim=[]
    for k in(0,.5,1): rim+=[p+nrm((p-cc)*V(1,0,1))*k*(.16+.10*abs(math.sin(i*.55)))+V(0,-.02,0) for i,p in enumerate(e)]
    o=mesh(name+'Rim',rim,grid(rim,len(e),3),'frill','hair',.012,0,G)
    if o.data.polygons[len(e)].normal[1]>0: o.data.flip_normals()
fan('FanL',(.62,-6.30),172,236,.25,2.30,'lav',.16,3); fan('FanR',(.62,-6.40),-68,-16,.25,2.20,'lav',.20,3)
fan('FanL2',(.50,-6.55),222,252,.25,1.78,'lav',.06,2); fan('FanR2',(.72,-6.55),-94,-66,.25,1.85,'lav',.08,2)
fr=lambda p,q:V(0,-1,.05)
def rib(name,P,w,mat,prof_=(.6,1,1,1,1),off=.34,n=18,th=.03,surf=True,ol=.012): 
    pts=[kp(x,z,off+o_) if surf else V(x,o_,z) for x,z,o_ in P]; return clump(name,pts,w,th,list(prof_),hug=False,nf=fr,n=n,mat=mat,c=G,ol=ol,flat=1)
rib('RedTail1',[(.68,-6.95,.62),(.72,-8.0,.50),(.86,-9.1,.15),(.92,-10.25,0)],.13,'red'); rib('RedTail2',[(.72,-6.95,.62),(1.0,-7.7,.62),(1.35,-8.35,.30),(1.62,-9.1,0)],.13,'red')
for s in(-1,1): rib(f'RedLoop{s}',[(.68,-7.0,.66),(.68+s*.30,-7.18,.74),(.68+s*.52,-7.55,.76),(.68+s*.30,-7.82,.72),(.72,-7.15,.70)],.065,'red',(1,1,1,1,1),n=22)
yp=Tyf(-5.9)-.30; hc=V(.55,yp-.16,-5.86); HS=(.80,.70,.80)
hd=ball('PlushHead',hc,1.,'white',G,False,HS)
for v in hd.data.vertices:      # pear shape: narrow crown, full cheeks
    k=1+.10*float(sm_(.35,-.55,v.co.z)); v.co.x*=k; v.co.y*=k
for q in (OL['dark'],M['glove'],OL['dark']): hd.data.materials.append(q)
for f_ in hd.data.polygons: f_.material_index=2 if f_.center[0]<-.02 and f_.center[2]>-.46-.10*f_.center[0] else 0
q=hd.modifiers.new('Outline','SOLIDIFY'); q.thickness=.022; q.offset=1; q.use_flip_normals=True; q.material_offset=1; q.use_rim=False
def hp(x,z,o=.0):   # point on the front of the head
    k=1+.10*float(sm_(.35,-.55,z/HS[2])); return V(hc[0]+x,hc[1]-HS[1]*k*math.sqrt(max(0,1-(x/HS[0]/k)**2-(z/HS[2])**2))-o,hc[2]+z)
for n_,P,mt_ in (('A',[(1.00,yp-.05,-5.36),(1.20,yp-.10,-4.78),(1.30,yp-.10,-3.98)],'white'),('B',[(.12,yp-.05,-5.36),(-.06,yp-.12,-4.86),(-.18,yp-.14,-4.12)],'glove')):
    clump('PlushEar'+n_,P,.24,.11,[.65,1,1.05,.80,.12],hug=False,nf=fr,n=18,mat=mt_,c=G,flat=.8); o=clump('PlushEarIn'+n_,[V(*p)+V(0,-.10,-.04) for p in P],.145,.03,[.1,.9,1,.75,.05],hug=False,nf=fr,n=16,mat='pink',c=G); o.modifiers.remove(o.modifiers['Outline'])
# little top hat with a red band
ha=nrm(V(.02,-.10,1)); h0=V(.57,yp-.30,-5.13); loft('PlushHatBrim',[h0,h0+ha*.05],[.46],[.38],(1,0,0),'cloth','dark',.014,28,G); loft('PlushHatBand',[h0+ha*.05,h0+ha*.17],[.300],[.255],(1,0,0),'red','dark',.008,28,G); loft('PlushHatTop',[h0+ha*.17,h0+ha*.66],[.285,.345],[.24,.29],(1,0,0),'cloth','dark',.014,28,G)
# monocle: bronze ring, half-lidded red eye
def disc(name,c_,n_,rx,rz,d0,d1,mat,ol=None,K=28): return loft(name,[c_+n_*d0,c_+n_*d1],[rx],[rz],tuple(nrm(np.cross(n_,V(0,0,1)))),mat,ol or 'dark',.008 if ol else .0008,K,G)
ec=hp(-.30,.10); en=nrm(ec-hc); ring('PlushMono',ec+en*.05,en,.245,.036,'bronze'); disc('PlushEyeK',ec,en,.225,.225,-.03,.035,'cloth'); disc('PlushEyeR',ec-V(0,0,.03),en,.165,.150,.0,.060,'red'); clump('PlushLid',[ec+en*.075+V(-.17,.0,.07),ec+en*.085+V(0,0,.05),ec+en*.075+V(.17,0,.07)],.07,.03,[.8,1,.8],hug=False,nf=lambda p,q:en,n=10,mat='glove',ol=.004,c=G,flat=1); ball('PlushMonoHi',ec+en*.07+V(-.07,0,-.06),.026,'white',G,False)
pe=hp(.33,.10); pn=nrm(pe-hc); disc('PlushEye1',pe,pn,.095,.135,-.03,.022,'cloth'); ball('PlushEyeHi',pe+pn*.03+V(-.03,0,.05),.028,'white',G,False)
for q in(-1,1): ball(f'PlushMuzzle{q}',hp(q*.13,-.26,-.06),.19,'white',G,False,(1.05,.6,.80),ol=None) if 0 else ball(f'PlushMuzzle{q}',hp(q*.13,-.28,-.05),.18,'white',G,False,(1.08,.62,.80))
ball('PlushNose',hp(0,-.16,.075),.055,'pink',G,False,(1.35,.6,.8))
for q in(-1,1): clump(f'PlushMouth{q}',[hp(0,-.24,.08),hp(q*.05,-.34,.085),hp(q*.15,-.34,.07)],.014,.012,[1,1,.6],hug=False,nf=fr,n=8,mat='cloth',ol=.0008,c=G,flat=1)
clump('PlushSeam',[hp(-.012,z,.004) for z in(.74,.5,.2,-.08)],.014,.010,[1]*4,hug=False,nf=fr,n=16,mat='cloth',ol=.0008,c=G,flat=1)
for i in range(5): z=.62-.15*i; clump(f'PlushStitch{i}',[hp(-.07,z,.010),hp(.055,z-.02,.010)],.012,.010,[1,1],hug=False,nf=fr,n=4,mat='silver',ol=.0008,c=G,flat=1)
for s in(-1,1): clump(f'BlueBow{s}',[(.62,yp-.72,-6.76),(.62+s*.28,yp-.84,-6.68),(.62+s*.54,yp-.80,-6.72),(.62+s*.72,yp-.70,-6.78)],.27,.12,[.35,.95,1.15,.95],hug=False,nf=fr,n=12,mat='blue',c=G,flat=.8)
bb=V(.62,yp-.92,-6.78); ball('BlueBell',bb,.20,'bell',G,False); loft('BlueBellRim',[bb+V(0,0,.015),bb-V(0,0,.015)],[.212],[.212],(1,0,0),'bellrim','dark',.006,18,G); clump('BlueBellSlit',[bb+V(0,-.19,-.05),bb+V(0,-.16,-.13)],.022,.02,[1,.6],hug=False,nf=fr,n=5,mat='cloth',ol=.0008,c=G,flat=1)
# back bow
bk=lambda p,q:V(0,1,.05); by=Tyb(-6.3)+.2; bx=-.62
for s in(-1,1): clump(f'BackLoop{s}',[(bx,by+.06,-6.30),(bx+s*.30,by+.20,-5.98),(bx+s*.72,by+.18,-5.88),(bx+s*.96,by+.10,-6.25),(bx+s*.84,by+.14,-6.68),(bx+s*.45,by+.20,-6.72),(bx+s*.05,by+.12,-6.36)],.085,.05,[1]*4,hug=False,nf=bk,n=30,mat='red',c=G,flat=1)
ball('BackBell',(bx,by+.24,-6.30),.27,'bell',G,False); loft('BackBellRim',[V(bx,by+.24,-6.285),V(bx,by+.24,-6.315)],[.285],[.285],(1,0,0),'bellrim','dark',.006,20,G); loft('BackBellSlot',[V(bx,by+.44,-6.36),V(bx,by+.50,-6.36)],[.13],[.03],(1,0,0),'cloth',None,0,10,G)
for k,(dx,z1) in enumerate(((-.30,-8.2),(.06,-7.6),(-.62,-7.9))): 
    P=[V(bx,by+.05,-6.35)]+[surfpt(KP,bx+dx*u,-6.4+(z1+6.4)*u,True,.12) for u in(.33,.66,1)]; clump(f'BackTail{k}',P,.14,.03,[.6,1,1,1],hug=False,nf=bk,n=16,mat='red',c=G,flat=1)
# white hem bow
hb=V(2.55,2.25,-12.1); hn=nrm(V(.75,.65,0)); hs_=nrm(np.cross(V(0,0,1),hn))
for s in(-1,1):
    clump(f'HemBow{s}',[hb,hb+hs_*s*.40+V(0,0,.12),hb+hs_*s*.78+V(0,0,-.10)],.26,.08,[.3,1,.8],hug=False,nf=lambda p,q:hn,n=12,mat='frill',c=G,flat=.8)
    clump(f'HemTail{s}',[hb,hb+hs_*s*.16+V(0,0,-.9),hb+hs_*s*.26+hn*.1+V(0,0,-2.45+(.6 if s>0 else 0))],.15,.03,[.5,1,1.1],hug=False,nf=lambda p,q:hn,n=12,mat='frill',c=G,flat=1)
ball('HemKnot',hb+hn*.06,.12,'frill',G,False)
# cards tucked behind the right upper arm
for i,(x,y,z,rz,ry,mk) in enumerate(((-3.55,1.05,-2.45,.45,.3,'red'),(-2.95,1.25,-2.75,-.25,.1,'dred'),(-3.45,1.2,-3.45,.20,-.2,'cloth'),(-3.85,1.1,-4.25,.75,.2,None),(-2.55,1.2,-3.6,-.5,.0,'cloth'))):
    R=Matrix.Translation((x,y,z))@Matrix.Rotation(ry,4,'Z')@Matrix.Rotation(rz,4,'Y'); o=flat(f'Card{i}',[(-.34,-.46),(.34,-.46),(.34,.46),(-.34,.46)],V(0,0,0),.02,'white' if mk not in('dred',None) else 'photo' if mk else 'silver',G); o.matrix_world=R
    if mk=='dred': o=flat('CardPhoto',[(-.27,-.38),(.27,-.38),(.27,.38),(-.27,.38)],V(0,0,0),.026,'edge',G); o.matrix_world=R; o.modifiers.remove(o.modifiers['Outline']); mk='photo'
    if mk: nol=1; h=[(.16*math.sin(a)**3*1.2,(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))*.0135*(1 if mk!='cloth' else -1)) for a in np.linspace(0,2*np.pi,28,endpoint=False)]; o=flat(f'CardMark{i}',h,V(0,0,0),.03,mk,G); o.matrix_world=R; o.modifiers.remove(o.modifiers['Outline'])
# silver cuff bow on the left sleeve
cb=V(6.45,-.62,-7.25)
bn=nrm(V(.72,0,.69)); bc=V(7.44,-.10,-7.22)+bn*.10; al=V(.69,0,-.72)
for s in(-1,1):
    clump(f'CuffBow{s}',[bc,bc+V(0,s*.28,0)+bn*.10+al*.03,bc+V(0,s*.52,0)+bn*.06+al*.05,bc+V(0,s*.68,0)-bn*.08+al*.06],.21,.07,[.35,.95,1.1,.85],hug=False,nf=lambda p,q:bn,n=14,mat='silver',c=G,flat=.8)
    clump(f'CuffBowTail{s}',[bc,bc+V(0,s*.25,0)+al*.25+bn*.06,bc+V(0,s*.45,0)+al*.52-bn*.04],.12,.03,[.6,1,1.1],hug=False,nf=lambda p,q:bn,n=10,mat='silver',c=G,flat=1)
ball('CuffKnot',bc+bn*.05,.12,'silver',G,False)
loft('CuffRing',[cb+V(-.05,-.05,-.16),cb+V(-.05,-.17,-.16)],[.34],[.34],(1,0,0),'silver','dark',.012,24,G); loft('CuffButton',[cb+V(-.05,-.05,-.12),cb+V(-.05,-.22,-.12)],[.30],[.30],(1,0,0),'cloth','dark',.014,22,G); loft('CuffSlot',[cb+V(-.05,-.2,-.12),cb+V(-.05,-.25,-.12)],[.20],[.05],(1,0,0),'silver',None,.0,10,G)
# ================= CAMERAS (whole body)
exec("# "+cams.split("# "+"x"*50)[0].split("S.render.engine='CYCLES'")[0])
TB=(0,.9,-10.1)
orb('bF',0,2,TB,75,72); orb('bT',35,3,TB,75,72); orb('bS',-90,2,TB,75,72); orb('bB',180,2,TB,75,72); orb('bTL',-40,3,TB,75,72); orb('bBQ',145,3,TB,75,72); orb('uF',12,2,(0,0,-4.6),42,85); orb('uB',165,3,(0,.5,-4.6),42,85); orb('lF',18,3,(0,0,-17.5),60,100)
def orth2(n,loc,rot): ortho(n,loc,rot); bpy.data.objects[n].data.ortho_scale=33
orth2('xF',(0,-60,-10.0),(h,0,0)); orth2('xL',(-60,0,-10.0),(h,0,-h)); orth2('xR',(60,0,-10.0),(h,0,h)); orth2('xB',(0,60,-10.0),(h,0,2*h))
rest="S.render.engine='CYCLES'"+cams.split("S.render.engine='CYCLES'")[1]
rest=rest.replace("S.render.resolution_x=S.render.resolution_y=res","S.render.resolution_y=res; S.render.resolution_x=int(res*.72)").replace("{D}r_{c}.png","{BD}r_{c}.png").replace("D+'head_draft.blend'","BD+'body_draft.blend'")
rest=rest.replace("bpy.data.objects['ThreeQuarter']","bpy.data.objects['bT']")
exec(rest)
