"""Several pictures of one character measured at once: the cameras and the 3D place of each marked point are solved together, with known points of the face as the anchor.
python measure.py parts.pkl out.pkl     parts.pkl: {part name: [points]} of the finished model. The marks below are the horns of the white-hat lady, read off six pictures in pixels.
Left and right are taken as mirror images. Errors are printed in model units: about .05 is good, .2 means a point was read wrong. out.pkl holds the cameras, for pictures of the model from the same eye."""
import sys, pickle, numpy as np
from scipy.optimize import least_squares
P=pickle.load(open(sys.argv[1], 'rb')); F=P['Face'][0]
def surf(x,z):
    d=np.hypot(F[:,0]-x,F[:,2]-z); i=np.argsort(d)[:4]; i=i[F[i,1]<0]; return np.array([x,F[i,1].mean(),z])
nt=F[np.argmin(F[:,1])]; print('nose',nt)
X=dict(iL=surf(.77,.2),iR=surf(-.77,.2),mL=surf(.29,-.85),mR=surf(-.29,-.85),nd=nt,nt=nt,mc=surf(0,-.86),ch=np.array([0,-.98,-1.38])); print({k:v.round(2) for k,v in X.items()})
# per picture: side of the horn seen, face points, horn points
I={'07':(-1,dict(nt=(382,239),mR=(361,270.5),ch=(350,302)),dict(T=(372,230),P=(323,201),N2=(286,203.5),B=(278,226),K=(250,189),N1=(227,158.6),O=(191,169),Y=(211,170),S1=(265.5,145),C=(246,137.5)),(-70,-14)),
'06':(-1,dict(iR=(361.3,205),iL=(407.3,226),mR=(381,262.5),mL=(399.6,271),nd=(400.8,234.8),ch=(388,301)),dict(T=(385.4,225),P=(338,202.3),N2=(293,208.8),B=(289,230),K=(259.8,193.5),N1=(238.7,178),O=(208,191.6),Y=(224.5,190.4),S1=(281.6,159),C=(259.8,156)),(-45,-18)),
'05':(0,dict(iR=(340.6,211),iL=(430.4,211),mR=(372.8,277.4),mL=(408.8,277.4),nd=(388.5,241.5),ch=(389,317.5)),dict(R=dict(T=(345,248),P=(300.5,227.6),N2=(252,247),B=(247.5,272.4),N1=(226.7,221.7),O=(202.3,237.8),S1=(260,181)),L=dict(T=(447.5,247),P=(481,227.6),N2=(503,247),B=(515.7,272),N1=(512,219),O=(521,232))),(5,2)),
'02':(1,dict(nt=(281,245.6),mL=(311.3,274.3),ch=(314.7,308.9)),dict(T=(285,239),P=(328.6,206.3),N2=(365,208.4),B=(377.7,232.9),K=(403,194),N1=(427.3,161.2),O=(463.9,165.4),Y=(445,173),S1=(390.3,147.7),S2=(426,132.5),C=(411,138)),(78,-20)),
'03':(1,dict(iL=(381.5,233.8),iR=(331.7,255.8),mL=(362.5,297.6),mR=(342,306.4),ch=(357,338.6)),dict(T=(358,259.5),P=(405.7,231.7),N2=(460.8,237),B=(472.7,261.7),K=(493.8,219.8),N1=(513.6,193.4),O=(549,214),Y=(531.3,208.4),S1=(468,180.2),S2=(493,171.5),C=(487,174.5)),(50,-15)),
'11':(-1,dict(nt=(328,229.4),mR=(301,262.8),ch=(291,300)),dict(T=(314.3,233),P=(267.6,202.9),N2=(220,215),B=(213,243.7),K=(178.3,196.7),N1=(149.6,166),O=(111.5,184.4),Y=(131,180.3)),(-80,-4))}
H=['T','P','N2','B','K','N1','O','Y','S1','S2','C']; H0=np.array([(.85,-1.5,-.27),(1.3,-1.3,0),(1.75,-1.,.1),(1.78,-.95,-.25),(2.1,-.6,.2),(2.4,-.2,.35),(2.6,.3,-.1),(2.5,.1,.1),(2.1,.1,.95),(2.2,.6,1.),(2.1,.3,1.)])
def proj(c,p):
    az,el,ro,s,tx,ty,D=c; a,e,r=np.radians([az,el,ro]); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); rt=np.array([np.cos(a),np.sin(a),0]); up=np.cross(d,rt)
    if up[2]<0: up=-up
    q=p-np.array([0,-.3,0]); w=D*10/(D*10-q@d); x=(q@rt)*w; y=(q@up)*w
    return np.stack([tx+s*(np.cos(r)*x-np.sin(r)*y),ty-s*(np.sin(r)*x+np.cos(r)*y)],-1)
K=list(I); n=len(K)
def unpack(v): return v[:7*n].reshape(n,7),v[7*n:].reshape(-1,3)
def res(v,det=False):
    c,h=unpack(v); r=[]; D={}
    for i,k in enumerate(K):
        sd,fp,hp,a=I[k]
        A=np.array([X[q] for q in fp]); e=(proj(c[i],A)-np.array(list(fp.values())))/45; r.append(e.ravel()*1.); D[k,'face']=(np.abs(e).mean()).round(3)
        for s,g in ([(sd,hp)] if sd else [(-1,hp['R']),(1,hp['L'])]):
            A=np.array([h[H.index(q)]*[s,1,1] for q in g]); e=(proj(c[i],A)-np.array(list(g.values())))/45; r.append(e.ravel()); D[k,s]=dict(zip(g,np.linalg.norm(e,axis=1).round(2)))
        r.append([(c[i][0]-a[0])/200,(c[i][1]-a[1])/200,c[i][2]/100,(c[i][6]-1.5)/4])
    r.append(((h-H0)*.02).ravel()); return D if det else np.concatenate(r)
v0=np.concatenate([np.concatenate([[a[0],a[1],0,50,300,230,1.5] for *_,a in I.values()]),H0.ravel()])
v0=v0.copy()
for i,k in enumerate(K):
    sd,fp,hp,a=I[k]; v0[7*i+4:7*i+6]=np.array(list(fp.values())).mean(0)
lo=np.full(len(v0),-np.inf); hi=-lo; lo[6:7*n:7]=.8; hi[6:7*n:7]=4; lo[3:7*n:7]=20
b=least_squares(res,v0,loss='soft_l1',f_scale=.1,bounds=(lo,hi),max_nfev=2000); c,h=unpack(b.x); D=res(b.x,True)
for i,k in enumerate(K): print(k,c[i].round(2),D[k,'face'],[D[q] for q in D if q[0]==k and q[1]!='face'])
for a_,q in zip(H,h): print(a_,q.round(2))
pickle.dump((K,c,H,h),open(sys.argv[2], 'wb'))
