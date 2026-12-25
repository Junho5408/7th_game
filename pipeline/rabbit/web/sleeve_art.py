# the two sleeves painted over the front view of the sheet: every shape is traced in the sheet's own pixels, then carried to the cloth
import sys,pickle,math,os; import numpy as np; from PIL import Image,ImageDraw
from scipy.interpolate import RBFInterpolator,LinearNDInterpolator,NearestNDInterpolator
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../body')); import tex
SS=3; SLATE=(94,104,117); SL2=(70,79,92); INKB=(17,17,19)
C0,C1,C2=(222,214,216),(178,182,194),(136,140,158)
class Art:
    def __init__(s,W,H,bg): s.im=Image.new('RGB',(W*SS,H*SS),bg); s.d=ImageDraw.Draw(s.im)
    def poly(s,P,c): s.d.polygon([(x*SS,y*SS) for x,y in P],fill=c)
    def line(s,P,c,w): s.d.line([(x*SS,y*SS) for x,y in P],fill=c,width=max(1,int(w*SS)),joint='curve')
    def blob(s,P,c,it=3):
        Q=np.array(P,float)
        for _ in range(it): N=np.roll(Q,-1,0); Q=np.stack([Q*.75+N*.25,Q*.25+N*.75],1).reshape(-1,2)
        s.poly(Q.tolist(),c)
    def disc(s,x,y,a,b,c,rot=0): s.poly([(x+a*math.cos(g)*math.cos(rot)-b*math.sin(g)*math.sin(rot),y+a*math.cos(g)*math.sin(rot)+b*math.sin(g)*math.cos(rot)) for g in np.linspace(0,2*math.pi,40,endpoint=False)],c)
    def ring(s,x,y,a,b,c,w,rot=0): s.line([(x+a*math.cos(g)*math.cos(rot)-b*math.sin(g)*math.sin(rot),y+a*math.cos(g)*math.sin(rot)+b*math.sin(g)*math.cos(rot)) for g in np.linspace(0,2*math.pi,41)],c,w)
    def crease(s,P,w,c): P=np.array(P,float); t=np.linspace(0,len(P)-1,20); Q=np.c_[np.interp(t,range(len(P)),P[:,0]),np.interp(t,range(len(P)),P[:,1])]; d=np.gradient(Q,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); n=np.c_[-d[:,1],d[:,0]]; k=(np.sin(np.linspace(0,1,20)*math.pi)**.8*w)[:,None]; s.poly(np.vstack([Q,(Q+n*k)[::-1]]).tolist(),c)
def rabbit(a,x,y,k,m=1):   # torn toy: m=-1 mirrors it
    T=lambda P:[(x+m*k*p,y-k*q) for p,q in P]; BR=(70,42,42)
    for P in ([(-.7,-.35),(-1.75,-.55)],[(-.6,-.75),(-1.6,-1.05)],[(.75,-.35),(1.9,-.30)],[(.7,-.65),(1.8,-.75)]): a.line(T(P),BR,5)
    for q,b,r in ((-1.45,1.55,.5),(1.75,.45,-.4)): X,Y=T([(q,b)])[0]; a.ring(X,Y,.16*k,.42*k,(120,122,132),2.2,m*r)
    # the arm slung across, with its torn, clawed end
    a.poly(T([(-1.25,-.85),(-.2,-1.15),(1.0,-1.55),(1.75,-1.75),(2.10,-2.25),(2.05,-3.1),(1.62,-3.35),(1.45,-2.75),(.55,-2.25),(-.55,-2.0),(-1.55,-1.75)]),SLATE)
    for i in range(6): a.poly(T([(2.02,-2.05-.23*i),(2.38,-2.12-.23*i),(2.02,-2.22-.23*i)]),(186,184,186))
    a.line(T([(-1.0,-1.35),(.3,-1.6),(1.35,-2.05),(1.75,-2.7)]),SL2,3); a.line(T([(-.2,-1.75),(.9,-2.05)]),SL2,3)
    a.blob(T([(-.62,.30),(-1.15,.72),(-1.45,.42),(-1.10,-.02),(-.70,-.10)]),C1); a.blob(T([(-.80,.28),(-1.10,.52),(-1.22,.36),(-.95,.12)]),C2)
    a.blob(T([(-.45,.55),(-.72,1.75),(-.52,2.45),(-.10,2.35),(.08,1.55),(.10,.55)]),C1); a.blob(T([(-.34,.8),(-.50,1.7),(-.38,2.1),(-.20,2.0),(-.10,1.45),(-.08,.8)]),C2)
    a.blob(T([(.35,.45),(.75,1.15),(1.25,1.30),(1.48,.85),(1.05,.62),(.85,.15)]),C1); a.blob(T([(.62,.62),(.85,.98),(1.15,1.05),(1.25,.86),(.95,.66)]),C2)
    a.blob(T([(-.92,.05),(-.70,.62),(.0,.80),(.62,.64),(.92,.10),(.85,-.50),(.45,-.95),(-.35,-.98),(-.82,-.55)]),C1); a.blob(T([(.62,.62),(.92,.10),(.85,-.50),(.45,-.95),(.25,-.9),(.62,-.35),(.70,.15)]),C2)
    for i in range(4):
        for j in range(2): p=-.45+.25*i+.12*j; q=.52-.17*j; a.line(T([(p-.06,q+.05),(p,q-.03),(p+.06,q+.05)]),C2,1.6)
    a.blob(T([(-.45,-.42),(.0,-.28),(.62,-.38),(.80,-.85),(.35,-1.28),(-.20,-1.18),(-.50,-.80)]),(212,204,208)); a.blob(T([(-.28,-.48),(.10,-.42),(.48,-.52),(.52,-.82),(.18,-1.08),(-.15,-.90)]),(176,34,42)); a.blob(T([(.0,-.78),(.25,-.72),(.42,-.82),(.20,-1.0)]),(214,100,100))
    a.poly(T([(-.18,-.44),(.0,-.43),(-.09,-.60)]),(240,238,240)); a.poly(T([(.26,-.46),(.42,-.50),(.34,-.64)]),(240,238,240))
    X,Y=T([(-.42,.0)])[0]; a.disc(X,Y,.13*k,.15*k,INKB); a.line(T([(.24,.10),(.52,-.18)]),INKB,3.2); a.line(T([(.52,.10),(.24,-.18)]),INKB,3.2)
def red():
    a=Art(720,1120,(198,32,44)); D1,D2=(112,24,30),(150,26,36)
    e1,e2=np.array([36.,21.]),np.array([-19.,35.])   # small checks over the shoulder
    for i in range(-7,9):
        for j in range(-7,9):
            c=np.array([112,120.])+e1*i+e2*j; a_=(c[0]-60)*.72+(c[1]-60)*.69
            if (i+j)%2 or a_>185: continue
            a.poly([(c+(-e1-e2)*.5).tolist(),(c+(e1-e2)*.5).tolist(),(c+(e1+e2)*.5).tolist(),(c+(-e1+e2)*.5).tolist()],D1)
    for P,w in (([(232,208),(196,246),(176,330)],16),([(100,180),(140,222),(168,262)],-11),([(150,330),(205,290),(262,276)],10),([(255,235),(268,262),(262,300)],7)): a.crease(P,w,(158,22,34))
    RC=(160,24,44); W=(226,224,233)   # argyle by the cuff
    a.poly([(178,384),(262,335),(336,318),(400,345),(450,395),(480,480),(470,620),(436,600),(300,535)],RC)
    a.poly([(262,335),(330,329),(376,404),(300,408)],W); a.poly([(230,428),(302,434),(342,508),(276,502)],W); a.poly([(362,512),(408,518),(432,572),(388,556)],W)
    a.poly([(300,408),(376,404),(408,460),(342,508),(302,434)],(176,26,46)); a.poly([(262,335),(300,408),(302,434),(230,428),(196,384)],(186,28,46))
    for P in ([(296,332),(420,530)],[(232,372),(352,540)],[(282,372),(392,330)],[(250,468),(388,404)],[(310,510),(430,470)]): a.line(P,(206,120,140),1.5)
    DK=(60,58,63); a.poly([(332,318),(398,342),(470,395),(500,330),(400,250)],DK); a.poly([(345,352),(440,392),(400,398),(368,392)],RC)
    a.poly([(430,372),(580,360),(580,500),(500,480),(452,410)],DK)
    a.poly([(368,404),(452,410),(500,470),(440,526),(414,522),(386,452)],DK); a.line([(368,404),(452,410)],(206,206,214),4); a.line([(368,404),(386,452),(414,522),(440,528)],(206,206,214),4)
    # below the slant: black with slate straps
    E=[(60,300),(100,332),(160,380),(214,420),(288,520),(360,556),(440,600),(480,620),(480,1120),(0,1120),(0,300)]; a.poly(E,INKB)
    for P in ([(112,346),(172,392),(180,470),(160,520),(140,440)],[(226,446),(286,520),(288,585),(236,560),(210,480)],[(345,556),(440,600),(425,660),(352,630)],[(168,560),(215,585),(245,690),(238,790),(190,690)],[(312,700),(352,716),(318,858),(262,820)],[(398,588),(446,604),(410,930),(352,900)]): a.poly(P,SLATE)
    a.poly([(238,470),(286,526),(284,560),(246,540)],SL2); a.line([(160,392),(196,490),(188,560)],INKB,9)
    rabbit(a,262,606,49); return a.im
def black():
    a=Art(720,1120,(62,60,65)); R=(190,30,42); W=(240,238,243)
    a.poly([(600,60),(760,20),(760,150),(700,170),(690,132),(622,150)],R); a.poly([(538,200),(618,166),(626,236),(542,276)],R); a.poly([(690,132),(760,120),(760,210),(712,190)],(150,26,36)); a.poly([(622,150),(690,132),(700,190),(626,216)],(72,64,68))
    for P in ([(446,266),(500,217),(540,190),(520,240),(463,284)],[(498,186),(550,150),(600,112),(566,166),(511,204)]): a.poly(P,W)
    a.poly([(352,342),(438,330),(404,408),(344,428),(318,404)],R); a.poly([(378,434),(484,412),(440,490),(384,512),(342,502)],R); a.poly([(290,520),(356,508),(322,556),(268,570)],(172,28,38)); a.poly([(262,434),(300,440),(276,478),(232,466)],R)
    B1=(122,108,108); a.blob([(212,392),(258,362),(312,376),(330,424),(304,462),(244,456),(204,430)],B1); a.blob([(292,392),(318,344),(390,322),(418,340),(384,374),(322,404)],B1); a.blob([(222,390),(246,344),(300,326),(316,346),(284,376),(256,396)],(108,95,96)); a.disc(252,412,4.5,6,INKB); a.disc(290,428,4.5,6,INKB); a.line([(262,430),(270,438),(280,436)],INKB,2.5)
    a.disc(368,420,28,16,W,-.72)
    for q in(-1,0,1): a.disc(368+10*q,420-9*q,3.4,3.4,INKB)
    for P,w in (([(500,300),(520,350),(515,392)],12),([(560,280),(588,300),(596,340)],9),([(430,300),(470,320),(500,318)],8)): a.crease(P,w,(44,42,48))
    E=[(200,585),(268,578),(384,512),(482,436),(556,386),(612,330),(690,250),(760,250),(760,1120),(200,1120)]; a.poly(E,INKB)
    for P in ([(262,574),(306,584),(322,690),(384,884),(340,930),(296,700)],[(530,430),(584,378),(566,480),(548,476)],[(380,542),(446,500),(442,566),(396,580)],[(556,470),(612,400),(600,560),(560,640)],[(404,738),(446,728),(470,850),(428,870)],[(520,640),(552,600),(545,720),(505,700)]): a.poly(P,SLATE)
    rabbit(a,440,600,49,-1); return a.im
# sheet pixels of the arm pictures <- our front view, by landmarks
LM=dict(L=[((520,455),(560,430)),((395,905),(365,880)),((440,590),(455,530)),((100,330),(110,290)),((195,690),(180,690)),((300,840),(290,820)),((250,220),(300,180)),((110,90),(150,90)),((455,460),(448,445))],
        R=[((185,440),(190,440)),((330,905),(368,885)),((262,560),(292,525)),((615,300),(638,290)),((545,650),(585,640)),((440,825),(470,810)),((440,235),(400,205)),((560,120),(560,110))])
def bake(o,art,lm,x0,out,W=1980,H=2700):
    ref=np.array([a for a,b in lm],float); our=np.array([b for a,b in lm],float); back=RBFInterpolator(our,ref,kernel='thin_plate_spline',smoothing=20)
    # front skin of the sleeve: the triangles that look towards the viewer
    P=o['pos']; key=np.round(o['uv'],3); q=np.lexsort((P[:,1],key[:,1],key[:,0])); _,first=np.unique(key[q],axis=0,return_index=True); u=q[first]   # of two points with the same place on the chart, the one nearer the viewer
    X=(P[u,0]*46.8+465-x0)*2; Y=(735-(P[u,2]+10.26)*46.8-380)*2; uv=o['uv'][u]
    print(out,'front uv',uv.min(0).round(2),uv.max(0).round(2),'screen',X.min().round(),X.max().round(),Y.min().round(),Y.max().round())
    key=np.round(uv,4); _,k=np.unique(key,axis=0,return_index=True); gu,gv=np.meshgrid((np.arange(W//4)+.5)/(W//4),1-(np.arange(H//4)+.5)/(H//4)); S=np.stack([X,Y],1)[k]; L=LinearNDInterpolator(uv[k],S)(gu,gv); N=NearestNDInterpolator(uv[k],S)(gu,gv); L=np.where(np.isnan(L),N,L)
    R=back(L.reshape(-1,2)).reshape(H//4,W//4,2); A=np.asarray(art); im=[np.asarray(Image.fromarray(R[...,c].astype('f4')).resize((W,H),Image.BICUBIC)) for c in(0,1)]
    xi=np.clip((im[0]*SS).astype(int),0,A.shape[1]-1); yi=np.clip((im[1]*SS).astype(int),0,A.shape[0]-1); I=A[yi,xi].copy(); L_=6.6; px=W/L_
    for a_,b_,c in ((.30,.245,(206,206,214)),(.245,.06,(24,23,29)),(.06,-.01,(250,247,250))): I[:,int((L_-a_)*px):int((L_-b_)*px)]=c
    Image.fromarray(I).resize((W//2,H//2),Image.LANCZOS).save(out)
if __name__=='__main__':
    D=pickle.load(open('raw/dump2.pkl','rb')); O={o['name']:o for o in D['objs']}; print('flip?',O['Sleeve1']['uv'][:,1].min())
    a=red(); b=black(); a.save('raw/art_l.png'); b.save('raw/art_r.png')
    bake(O['Sleeve1'],a,LM['L'],540,'raw/sl_r.png'); bake(O['Sleeve-1'],b,LM['R'],20,'raw/sl_b.png')
