# one cheek blown up like a balloon, the mouth pushed aside by it, and a one-eyed wink on the same side
import numpy as np
C=np.array([.74,-1.20,-.74]); O_=np.array([.30,-.45,-.56])
def puff(P,C,R,A,e=.8):
    d=np.linalg.norm((P-C)*np.array([1,1,.90]),axis=1); u=np.clip(1-(d/R)**2,0,1); return u,A*u**e*np.clip((.35-P[:,1])/.5,0,1)*np.clip((-.10-P[:,2])/.24,0,1)**.7
def disp(P):
    n=P-O_; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6); u,a=puff(P,C+np.array([.07,0,-.02]),.76,.33); q=n*a[:,None]
    m=P-O_*np.array([-1,1,1]); m/=np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-6); v,b=puff(P,C*np.array([-1,1,1])+np.array([-.10,0,-.04]),.70,.24); q+=m*b[:,None]   # both cheeks, the near one fuller
    g=np.exp(-((P[:,0]+.02)**2+(P[:,2]+.86)**2)/.05)*(P[:,1]<-.6)*(1-u**.5); q+=g[:,None]*np.array([-.05,-.03,.05])   # the mouth is squeezed up between them
    k=np.exp(-(P[:,0]**2)/.30-((P[:,2]+1.40)**2)/.05)*(P[:,1]<-.4); return q+k[:,None]*np.array([0,-.05,-.05])   # and the chin rounds out
def apply(O):
    for o in O:
        nm=o['name']
        if nm in('Face','MouthIn'): d=disp(o['pos'] if nm=='Face' else o['pos']); o['morph']={**o['morph'],'cheek':(d,np.zeros_like(d))}
        if nm in('Lash1','Lid1'):
            b,j=o['morph']['blink'],o['morph']['joy']; h=.30; o['morph']={**o['morph'],'wink':((j[0]-h*b[0])/(1-h),(j[1]-h*b[1])/(1-h))}   # made to add up to a full smile-shaped lid on top of a 30% blink
            q=disp(o['pos']+j[0])*1.05; o['morph']['cheek']=(q,np.zeros_like(q))
        if nm in('Lash-1','Lid-1'): q=disp(o['pos']+o['morph']['joy'][0])*1.05; o['morph']['cheek']=(q,np.zeros_like(q))   # lid and lashes ride on the cheek
