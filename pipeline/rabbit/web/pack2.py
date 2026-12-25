# raw arrays + simplified indices -> one GLB (merged draw groups, 128-bone skin, 11 clips)
import os,sys,json,pickle,struct,re,io,math; sys.path.insert(0,'../rig')
import numpy as np; from PIL import Image
import bpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree
D=pickle.load(open('raw/dump2.pkl','rb')); H=json.load(open('raw/simp_out.json')); B=open('raw/simp_out.bin','rb').read(); O=D['objs']; MT=D['mats']; bones=D['bones']; hi=bones.index('head')
for o,(off,n) in zip(O,H): o['tri']=np.frombuffer(B,'<u4',n,off).reshape(-1,3).astype(int)
import smile; smile.apply(O)
import braid; braid.apply(O)
import cheek; cheek.apply(O); import press; press.apply(O)
import finish; finish.apply(O,MT,D); mats_=[]
if os.environ.get('DUMP_PARTS'): pickle.dump([(o['name'],o['pos'],o['tri'],o['slots'][0]) for o in O],open(os.environ['DUMP_PARTS'],'wb'))
# drop triangles buried inside the head: everything here moves with the head bone, so what is hidden now stays hidden
hd=[o for o in O if o['W'][:,hi].min()>.999 and not o['morph'] and not re.match('Hat|Brim|Crown',o['name'])]; vs=[];fs=[];k=0
for o in hd: vs+=map(tuple,o['pos'].tolist()); fs+=[tuple(t) for t in (o['tri']+k).tolist()]; k+=len(o['pos'])
bv=BVHTree.FromPolygons(vs,fs); gi=np.arange(162)+.5; ph=np.arccos(1-2*gi/162); th=np.pi*(1+5**.5)*gi; RD=[Vector(v) for v in np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)].tolist()]
cut=0
for o in hd:
    if o['name'] in('Face',): continue
    keep=[]
    for t in o['tri']:
        a,b,c=o['pos'][t]; vis=False
        for p in ((a+b+c)/3,a*.8+(b+c)*.1,b*.8+(a+c)*.1,c*.8+(a+b)*.1):
            for d in RD:
                if bv.ray_cast(Vector(p)+d*.02,d,40)[0] is None: vis=True; break
            if vis: break
        keep.append(vis)
    keep=np.array(keep,bool); cut+=(~keep).sum(); o['tri']=o['tri'][keep]
print('hidden inside the head removed:',cut)
def grp(m,o):
    if o['name'].startswith('Prop'): return 'Phone'
    if m.startswith('Hammer'): return 'Hammer'
    t=MT[m]
    if t['type']=='hair': return 'Hair'
    if 'tex' in t: return m
    if o['name'].startswith('Lash'): return 'Lash'
    if o['name'].startswith('Lining'): return 'Lining'
    return 'Solid'
mids=[m for m in MT if MT[m]['type']!='line']; mi={m:i for i,m in enumerate(mids)}; lids=[m for m in MT if MT[m]['type']=='line']; li={m:i for i,m in enumerate(lids)}
G={}
for o in O:
    fm=o['mat'][o['tri'][:,0]]
    for s in np.unique(fm):
        m=o['slots'][s]; g=G.setdefault(grp(m,o),dict(P=[],N=[],UV=[],W=[],J=[],MA=[],OL=[],I=[],IL=[],M={},n=0)); T=o['tri'][fm==s]
        if not len(T): continue
        u,inv=np.unique(T,return_inverse=True); inv=inv.reshape(-1,3); n=len(u); P=o['pos'][u]; N=o['nrm'][u]
        if MT[m].get('proxy'): q=(o['rest'][u] if o['rest'] is not None else P)-np.array([0,.35,-.1]); N=q/np.linalg.norm(q,axis=1,keepdims=True)
        W=o['W'][u]; j=np.argsort(-W,axis=1)[:,:4]; w=np.take_along_axis(W,j,1); w/=w.sum(1,keepdims=True); wi=np.floor(w*255).astype(int); wi[:,0]+=255-wi.sum(1); j=np.where(wi>0,j,0)
        lm=o['slots'][min(s+1,len(o['slots'])-1)]; lc=li.get(lm,0); ln=np.linalg.norm(o['ol'][u],axis=1); od=o['ol'][u]/np.maximum(ln,1e-9)[:,None]
        g['P'].append(P); g['N'].append(N); uv=o['uv'][u].copy()
        if MT[m].get('tex'): uv[:,1]=1-uv[:,1]
        g['UV'].append(uv); g['W'].append(wi); g['J'].append(j); g['MA'].append(np.tile([mi[m],lc,0,0],(n,1))); g['OL'].append(np.c_[od*127,np.minimum(ln/.06,1)*127]); g['I'].append(inv+g['n'])
        if o['line']: g['IL'].append(inv+g['n'])
        for k,(a,b) in o['morph'].items(): g['M'].setdefault(k,[]).append((g['n'],a[u],b[u]*(0 if MT[m].get('proxy') else 1)))
        g['n']+=n
# ---- GLB
bin_=bytearray(); BV=[];AC=[]
def acc(a,ct,ty,norm=False,target=None,mm=False):
    while len(bin_)%4: bin_.append(0)
    dt={5120:'<i1',5121:'<u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[ct]; a=np.asarray(a); d=a.astype(dt).tobytes(); BV.append({'buffer':0,'byteOffset':len(bin_),'byteLength':len(d),**({'target':target} if target else {})}); bin_.extend(d)
    q={'bufferView':len(BV)-1,'componentType':ct,'count':len(a),'type':ty}
    if norm: q['normalized']=True
    if mm: f=a.astype('f4').reshape(len(a),-1); q['min']=f.min(0).tolist(); q['max']=f.max(0).tolist()
    AC.append(q); return len(AC)-1
def img(p,size=None,q=90,**k):
    im=Image.open('raw/'+p); im=im.convert('RGB' if im.mode!='RGBA' or im.getextrema()[3][0]==255 else 'RGBA'); im=im.resize(size,Image.LANCZOS) if size else im; f=io.BytesIO(); im.save(f,'WEBP',quality=q,method=6,**k); return f.getvalue()
images=[];textures=[];mats=[];tx={}
for n,s,q in(('face.png',(2048,2048),94),('face_noeye.png',(1024,1024),92),('mouth.png',(256,256),90),('lace.png',None,95),('skirt.png',None,92),('sl_b.png',None,93),('sl_r.png',None,93),('torso.png',None,92),('ruffleA.png',None,90),('ruffleB.png',None,90),('cape.png',None,90),('sl_r2.png',None,93),('sl_b2.png',None,93)):
    d=img(n,s,q)
    while len(bin_)%4: bin_.append(0)
    BV.append({'buffer':0,'byteOffset':len(bin_),'byteLength':len(d)}); bin_.extend(d); images.append({'bufferView':len(BV)-1,'mimeType':'image/webp','name':n[:-4]}); textures.append({'sampler':1 if n=='lace.png' else 0,'extensions':{'EXT_texture_webp':{'source':len(images)-1}}}); tx[n]=len(textures)-1; print(n,len(d)//1024,'KB')
i16=lambda q:np.round(np.clip(q,-1,1)*32767)
nodes=[]; NB=len(bones)
for n in bones:
    t,q=D['rel'][n]; nodes.append({'name':n,'translation':t,'rotation':[q[1],q[2],q[3],q[0]]})
for i,n in enumerate(bones):
    if D['par'][n]: nodes[bones.index(D['par'][n])].setdefault('children',[]).append(i)
IB=np.stack([np.linalg.inv(np.array(D['rest'][n])).T for n in bones]).reshape(NB,16)
meshes=[]; tot=0; ol=0; order=['Solid','Hair','Face','Lid','Mouth','Lash','Torso','Skirt','Lace','SleeveRed','SleeveBlack','Lining','Hammer','Phone','RuffleA','RuffleB','Cape','SleeveRedB','SleeveBlackB']; assert set(G)==set(order),set(G)
mn=[]
for gn in order:
    g=G[gn]; C=np.concatenate; n=g['n']; P=C(g['P']); I=C(g['I']); at={'POSITION':acc(P,5126,'VEC3',mm=True,target=34962),'NORMAL':acc(C(g['N']),5126,'VEC3',target=34962) if 0 else acc(np.c_[np.round(np.clip(C(g['N']),-1,1)*127),np.zeros(n)],5120,'VEC3',True,34962)}
    BV[AC[at['NORMAL']]['bufferView']]['byteStride']=4
    at['TEXCOORD_0']=acc(C(g['UV']),5126,'VEC2',target=34962); at['JOINTS_0']=acc(C(g['J']),5121,'VEC4',target=34962); at['WEIGHTS_0']=acc(C(g['W']),5121,'VEC4',True,34962); at['_MAT']=acc(C(g['MA']),5121,'VEC4',target=34962); at['_OL']=acc(np.round(C(g['OL'])),5120,'VEC4',True,34962)
    ct=5123 if n<65536 else 5125; ks=list(g['M']); tg=[]
    for k in ks:
        dp=np.zeros((n,3)); dn=np.zeros((n,3))
        for s,a,b in g['M'][k]: dp[s:s+len(a)]=a; dn[s:s+len(a)]=b
        tg.append({'POSITION':acc(dp,5126,'VEC3',mm=True),'NORMAL':acc(dn,5126,'VEC3')})
    t=MT[gn].get('tex') if gn in MT else None; m={'name':gn,'doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':1}}
    if t: m['pbrMetallicRoughness']['baseColorTexture']={'index':tx[t]}
    mats.append(m); pr={'attributes':at,'indices':acc(I.ravel(),ct,'SCALAR',target=34963),'material':len(mats)-1}
    if tg: pr['targets']=tg
    ex={}
    if g['IL']: ex['line']=acc(C(g['IL']).ravel(),ct,'SCALAR',target=34963); ol+=sum(map(len,g['IL']))
    if ks: ex['targetNames']=ks
    meshes.append({'name':gn,'primitives':[pr],'extras':ex,**({'weights':[0]*len(ks)} if ks else {})}); tot+=len(I); nodes.append({'name':gn,'mesh':len(meshes)-1,'skin':0}); mn.append(len(nodes)-1); print(f'{gn:12} verts {n:6} tris {len(I):6} morphs {ks}')
nodes.append({'name':'Character','rotation':[-math.sqrt(.5),0,0,math.sqrt(.5)],'children':[0]+mn}); root=len(nodes)-1
anims=[]
for an,A in D['anims'].items():
    F=len(A['q']); ti=acc(np.arange(F)/30,5126,'SCALAR',mm=True); sm=[];chn=[]
    def tr(node,path,a): sm.append({'input':ti,'output':a,'interpolation':'LINEAR'}); chn.append({'sampler':len(sm)-1,'target':{'node':node,'path':path}})
    for i in range(NB): q=A['q'][:,i]; tr(i,'rotation',acc(i16(q[:,[1,2,3,0]]),5122,'VEC4',True))
    tr(0,'translation',acc(A['t'],5126,'VEC3')); anims.append({'name':an,'samplers':sm,'channels':chn,'extras':{'props':A['props'],'cyclic':A['cyclic'],'marks':A['marks'],'duration':(F-1)/30}})
while len(bin_)%4: bin_.append(0)
rig=json.load(open('../rig/rig.json')); rig['bones']={k:[[round(x,4) for x in v[0]],[round(x,4) for x in v[1]],v[2]] for k,v in rig['bones'].items()}
pal=[]
for m in mids:
    t=MT[m]; r=lambda c:[round(x,5) for x in c]
    pal.append({k:(r(v) if isinstance(v,list) and v and not isinstance(v[0],(list,tuple)) else v) for k,v in t.items()})
J={'asset':{'version':'2.0','generator':'7th_game packer'},'scene':0,'scenes':[{'nodes':[root]}],'nodes':nodes,'meshes':meshes,'skins':[{'joints':list(range(NB)),'inverseBindMatrices':acc(IB,5126,'MAT4'),'skeleton':0}],'materials':mats,'textures':textures,'images':images,'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071},{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}],'animations':anims,'accessors':AC,'bufferViews':BV,'buffers':[{'byteLength':len(bin_)}],'extensionsUsed':['EXT_texture_webp'],'extensionsRequired':['EXT_texture_webp'],'extras':{'palette':pal,'lines':[MT[m]['color'] for m in lids],'rig':rig}}
j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); out=struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(bin_))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(bin_),b'BIN\0')+bytes(bin_); open('out/character.glb','wb').write(out)
print('TOTAL tris',tot,'outline tris',ol,'verts',sum(g['n'] for g in G.values()),'draw groups',len(order),'GLB',round(len(out)/1e6,2),'MB json',len(j)//1024,'KB'); print(lids)
