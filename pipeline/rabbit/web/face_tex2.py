from PIL import Image, ImageDraw, ImageFilter
import numpy as np
N=4096; R=1.6
def P(x,z): return ((x+R)/(2*R)*N,(R-z)/(2*R)*N)
def sc(d): return d/(2*R)*N
def bez(pts,n=24):
    # Catmull-Rom through pts
    p=[np.array(a,float) for a in pts]; p=[2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]; o=[]
    for i in range(1,len(p)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=p[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return [tuple(q) for q in o]+[tuple(p[-2])]
SK=(255,233,223)
img=Image.new('RGB',(N,N),SK)
def layer(fn,blur=0,alpha=1.0):
    global img
    L=Image.new('RGBA',(N,N),(0,0,0,0)); fn(ImageDraw.Draw(L))
    if blur:
        a=np.array(L); m=a[...,3]>0
        if m.any(): a[~m,:3]=a[m][0,:3]
        L=Image.fromarray(a).filter(ImageFilter.GaussianBlur(sc(blur)))
    if alpha<1: L.putalpha(L.getchannel('A').point(lambda v:int(v*alpha)))
    img=Image.alpha_composite(img.convert('RGBA'),L).convert('RGB')
def ell(d,x,z,a,b,c): 
    x0,y0=P(x-a,z+b); x1,y1=P(x+a,z-b); d.ellipse([x0,y0,x1,y1],fill=c)
def poly(d,pts,c): d.polygon([P(*p) for p in pts],fill=c)
def stroke(d,pts,ws,c):
    b=np.array(bez(pts)); q=np.r_[0,np.cumsum(np.hypot(*np.diff(b,axis=0).T))]; u=np.linspace(0,q[-1],500); t=np.interp(u,q,np.linspace(0,1,len(b))); b=np.c_[np.interp(u,q,b[:,0]),np.interp(u,q,b[:,1])]; n=len(b)
    for i,(x,z) in enumerate(b):
        w=np.interp(t[i],np.linspace(0,1,len(ws)),ws); ell(d,x,z,w,w,c)
# painted light
SH=(246,196,188,255)
layer(lambda d:poly(d,[(-1.6,1.6),(1.6,1.6),(1.6,-.2),(1.30,-.15),(1.12,.16),(.80,.30),(.55,.27),(.40,.20),(0,.14),(-.42,.20),(-.55,.27),(-.80,.30),(-1.12,.16),(-1.30,-.15),(-1.6,-.2)],SH),.045,.62)
layer(lambda d:[ell(d,k*.86,-.60,.30,.17,(255,176,170,255)) for k in(-1,1)],.13,.24)
layer(lambda d:[ell(d,k*.80,-.50,.17,.05,(255,150,150,255)) for k in(-1,1)],.06,.14)
layer(lambda d:poly(d,bez([(-.075,-.555),(-.085,-.50),(-.03,-.425),(.0,-.41),(.03,-.425),(.085,-.50),(.075,-.555),(0,-.585),(-.075,-.555)]),(250,186,180,255)),.020,.34)
# mouth: lip tint, glossy lower lip, line with lifted corners
layer(lambda d:ell(d,0,-.905,.13,.040,(246,158,156,255)),.024,.28)
layer(lambda d:ell(d,.005,-.918,.060,.011,(255,250,247,255)),.010,.95)
layer(lambda d:stroke(d,[(-.185,-.838),(-.165,-.854),(-.10,-.872),(0,-.879),(.10,-.872),(.165,-.854),(.185,-.838)],[.002,.006,.0055,.006,.0055,.006,.002],(228,180,176,255)))
layer(lambda d:stroke(d,[(-.045,-.968),(0,-.974),(.045,-.968)],[.002,.007,.002],(226,158,150,255)),.008,.7)
def eye(s):
    global img
    f=lambda pts:[(s*(.77+x*1.03),z*(1.16 if z>0 else 1.06)) for x,z in pts]
    up=bez([(-.345,-.055),(-.255,.065),(-.11,.142),(.08,.160),(.24,.112),(.34,.01),(.37,-.08)])
    lo=bez([(.37,-.08),(.31,-.175),(.19,-.232),(0,-.250),(-.18,-.236),(-.29,-.16),(-.345,-.055)])
    layer(lambda d:stroke(d,f([(-.22,.215),(-.03,.27),(.16,.27),(.32,.215)]),[.002,.008,.008,.002],(205,130,130,255)))
    layer(lambda d:stroke(d,f([(-.34,.43),(-.08,.475),(.18,.47),(.38,.41)]),[.003,.009,.009,.002],(150,112,122,255)))
    mask=Image.new('L',(N,N),0); ImageDraw.Draw(mask).polygon([P(*q) for q in f(up+lo)],fill=255)
    base=img.copy(); img=Image.new('RGB',(N,N),(252,246,249))
    ix,iz=s*.76,-.004; rx,ry=.262,.262
    g=np.array(img).astype(float); yy,xx=np.mgrid[0:N,0:N]; X=xx/N*2*R-R; Z=R-yy/N*2*R
    m0=((X-ix)/rx)**2+((Z-iz)/ry)**2<1; w=np.clip((.08-Z)/.26,0,1)[...,None]; rim=np.array((58,26,72.))*(1-w)+np.array((112,36,86.))*w; g[m0]=rim[m0]
    m=((X-ix)/(rx*.915))**2+((Z-iz)/(ry*.89))**2<1
    k=np.clip((.15-Z)/.33,0,1)[...,None]*4
    c=[np.array(q,float) for q in ((152,114,144),(164,112,154),(190,106,154),(230,134,178),(252,192,216))]
    col=c[0]+0*k
    for a in range(4): col=np.where(k>a,c[a]+(c[a+1]-c[a])*np.clip(k-a,0,1),col)
    g[m]=col[m]; img=Image.fromarray(g.astype('uint8'))
    layer(lambda d:[poly(d,bez([(ix,-.125),(ix+q*.07,-.075),(ix+q*.165,-.085),(ix+q*.15,-.155),(ix+q*.05,-.185),(ix,-.125)]),(255,214,230,255)) for q in(-1,1)],.010,.80)
    layer(lambda d:poly(d,[(ix,.03),(ix+.045,-.05),(ix,-.135),(ix-.045,-.05)],(70,8,58,255)),.010,.95)
    layer(lambda d:poly(d,f(up+[(.42,-.10),(.31,.02),(.08,.095),(-.12,.075),(-.29,-.02)]),(62,28,66,255)),.022,.22)
    layer(lambda d:ell(d,ix-.005,.045,.038,.046,(255,255,255,255)),.002)
    base.paste(img,(0,0),mask); img=base
    LA=(58,22,36,255)
    layer(lambda d:stroke(d,f([(-.385,-.045),(-.275,.075),(-.11,.162),(.08,.186),(.25,.148),(.365,.050),(.405,-.045)]),[.002,.011,.026,.042,.054,.052,.034],LA))
    layer(lambda d:[poly(d,f(bez(q)),LA) for q in (
        [(.14,.185),(.28,.175),(.47,.165),(.40,.10),(.38,.04),(.14,.185)],
        [(.34,.12),(.42,.10),(.51,.06),(.45,-.005),(.38,-.05),(.34,.12)],
        [(.36,.02),(.425,-.04),(.39,-.13),(.29,-.205),(.33,-.13),(.36,.02)])])
    layer(lambda d:[stroke(d,f(q),[.009,.006,.001],LA) for q in ([(-.24,.105),(-.32,.075),(-.385,.030)],[(-.17,.145),(-.26,.130),(-.335,.095)])])
    layer(lambda d:stroke(d,f([(.335,-.160),(.21,-.228),(.0,-.250),(-.18,-.236)]),[.014,.014,.012,.006],(120,48,66,255)))
    layer(lambda d:[stroke(d,f(q),[.009,.002],LA) for q in ([(.27,-.212),(.31,-.258)],[(.20,-.232),(.225,-.268)])])
eye(-1); eye(1)
# heart (viewer left) and diamond (viewer right)
def heart(d):
    t=np.linspace(0,2*np.pi,80); x=16*np.sin(t)**3; z=13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)
    poly(d,[(-.78+a*.0028,-.375+b*.0032) for a,b in zip(x,z)],(196,30,62,255))
layer(heart)
def dia(d):
    q=[(.80,-.33),(.835,-.395),(.80,-.46),(.765,-.395),(.80,-.33)]
    d.line([P(*p) for p in q],fill=(214,130,140,255),width=int(sc(.010)))
layer(dia)
for q in(-1,1): layer(lambda d:stroke(d,[(q*x,z+.010) for x,z in((0,-1.459),(.08,-1.457),(.16,-1.43),(.26,-1.376),(.36,-1.335),(.47,-1.285))],[.011,.012,.011,.009,.004],(158,132,130,255)),.002)   # the pen line under the chin
img.resize((3072,3072),Image.LANCZOS).save('raw0/face2.png')
