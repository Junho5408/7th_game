# a cheek pressed flat against the glass: worked out in the picture plane of the close shot (px of a 1280x720 frame), see aff.cjs
import numpy as np
X=np.array([46.764,58.810,-17.296,447.37]); Y=np.array([-11.088,-15.715,-72.418,330.30]); K=76.
R=X[:3]/np.linalg.norm(X[:3]); D=np.cross(X[:3],Y[:3]); D/=np.linalg.norm(D); D*=-np.sign(D[1]); U=-Y[:3]/np.linalg.norm(Y[:3])   # right, towards the lens, up
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def disp(P):
    x=P@X[:3]+X[3]; y=P@Y[:3]+Y[3]; q=np.zeros_like(P); front=np.clip((-.1-P[:,1])/.4,0,1)*np.clip((.30-P[:,2])/.4,0,1)
    g=np.exp(-((x-438)**2/(2*26**2)+(y-425)**2/(2*26**2)))*front   # the squeezed-out corner of the jaw
    q+=g[:,None]*(R*15/K-U*7/K+D*1.05)
    d=np.exp(-((x-422)**2/(2*34**2)+(y-392)**2/(2*38**2)))*front; q+=d[:,None]*D*.30   # the plate of flesh itself comes forward to the glass
    f=np.exp(-((x-348)**2/(2*22**2)+(y-428)**2/(2*31**2)))*front; q+=f[:,None]*(-R*20/K-U*2/K+D*.1)   # the far cheek is pushed out sideways
    h=np.exp(-((x-407)**2/(2*24**2)+(y-457)**2/(2*18**2)))*front; q+=h[:,None]*(-R*13/K+U*1/K)   # the chin is dragged along towards the far side
    e=S(-P[:,0],.55,1.15)*front*S(P[:,2],-.55,-.15); q+=e[:,None]*(-R*20/K+D*.25)   # the far eye stays wide although the head is turned
    return q
def apply(O):
    for o in O:
        nm=o['name']
        if nm in('Face','MouthIn'): d=disp(o['pos']); o['morph']={**o['morph'],'press':(d,np.zeros_like(d))}
        if nm in('Lash-1','Lid-1'): d=disp(o['pos']+.5*o['morph']['joy'][0]); o['morph']={**o['morph'],'press':(d,np.zeros_like(d))}
