# eyelids, lashes and mouth as shape keys
from mathutils.bvhtree import BVHTree
_f=bpy.data.objects['Face'].data; _b=BVHTree.FromPolygons([tuple(v.co) for v in _f.vertices],[tuple(p.vertices) for p in _f.polygons])
def surf(x,z):
    h=_b.ray_cast(Vector((x,-5,z)),Vector((0,1,0)))[0]; return h.y if h else -1.
FACEREST={}
def matcopy(img,name):
    m=[q for q in bpy.data.materials if q.name=='Face'][0].copy(); m.name=name
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE': n.image=bpy.data.images.load(R+img)
    return m
def pmesh(name,base,keys,nx,nz,mat,uv,rest):
    f=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(nz-1) for i in range(nx-1)]
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in base],[],f); me.materials.append(mat); o=bpy.data.objects.new(name,me); bpy.data.collections['Face'].objects.link(o)
    l=me.uv_layers.new(name=_f.uv_layers[0].name); [setattr(l.data[i],'uv',tuple(uv[v.vertex_index])) for i,v in enumerate(me.loops)]
    [setattr(p,'use_smooth',True) for p in me.polygons]; me.update()
    o.shape_key_add(name='Basis')
    for k,v in keys.items(): q=o.shape_key_add(name=k,from_mix=False); q.data.foreach_set('co',v.astype('f').ravel())
    FACEREST[name]=rest; return o
def cv(pts,t): p=np.array(pts,float); q=spline(p,200); x=q[:,0]; return np.interp(t,x,q[:,1])
ex=lambda a:.77+a*1.03; ez=lambda b:b*np.where(np.asarray(b)>0,1.16,1.06)
TOP=[(-.42,.10),(-.30,.16),(-.11,.215),(.08,.243),(.25,.232),(.42,.205),(.55,.185)]
SHUT=[(-.42,-.06),(-.32,-.135),(-.15,-.195),(.05,-.222),(.24,-.205),(.40,-.125),(.55,-.01)]
LOW=[(-.42,-.12),(-.32,-.20),(-.15,-.255),(.05,-.268),(.24,-.272),(.42,-.262),(.55,-.18)]
SMILE=[(-.42,-.135),(-.28,-.035),(-.10,.030),(.08,.045),(.25,.010),(.40,-.075),(.55,-.21)]
lidm=matcopy('rig/face_noeye.png','Lid'); mm=matcopy('rig/mouth.png','Mouth')
nx,nz=36,12; ax=np.linspace(-.42,.55,nx)
def onf(sd,a,z,off): return np.array([(sd*ex(p),surf(sd*ex(p),q)-off,q) for p,q in zip(a,z)])
for sd in(-1,1):
    zt=ez(cv(TOP,ax)); zs=ez(cv(SHUT,ax)-.012); zl=ez(cv(LOW,ax)); base=np.vstack([onf(sd,ax,zt,.014)]*nz); K={}
    for k,zb in(('blink',zs),('joy',zl)): K[k]=np.vstack([onf(sd,ax,zt*(1-u)+zb*u,.016 if 0<u else .002) for u in np.linspace(0,1,nz)])
    uvp=K['joy']; 
    # texture is looked up where the closed lid ends up
    uv=np.c_[(K['joy'][:,0]+1.6)/3.2,(K['joy'][:,2]+1.6)/3.2]; pmesh(f'Lid{sd}',base,K,nx,nz,lidm,uv,K['joy'])
    L=bpy.data.objects[f'Lash{sd}']; P=np.array([v.co for v in L.data.vertices]); a=(P[:,0]*sd-.77)/1.03; T=np.linspace(-.40,.50,24)
    L.shape_key_add(name='Basis'); C=P[24:48]*.5+P[72:96]*.5
    w=np.interp(np.linspace(0,1,24),[0,.2,.6,.9,1],[.10,.55,1,.9,.10])*.030
    for k,cu in(('blink',SHUT),('joy',SMILE)):
        z=ez(cv(cu,T)); q=np.stack([onf(sd,T,z+w*a_,.024+c_) for a_,c_ in((1.0,-.03),(1.0,.022),(-1.0,.022),(-1.0,-.03))],1).reshape(-1,3); kb=L.shape_key_add(name=k,from_mix=False); kb.data.foreach_set('co',q.astype('f').ravel())
# mouth: dark cavity that opens below the painted smile line
from PIL import Image as _I,ImageDraw as _D,ImageFilter as _F
im=_I.new('RGB',(512,512),(122,30,48)); d=_D.Draw(im); d.ellipse((90,300,422,640),fill=(232,112,124)); d.rectangle((60,0,452,96),fill=(255,250,248)); d.rectangle((0,0,512,20),fill=(120,44,56)); im.save(R+'rig/mouth.png'); [i.reload() for i in bpy.data.images if i.name.startswith('mouth')]
nx,nz=25,9; t=np.linspace(-1,1,nx); LINE=[(-.215,-.815),(-.19,-.843),(-.11,-.874),(0,-.885),(.11,-.874),(.19,-.843),(.215,-.815)]
def mp(w,top,h,off):
    x=t*w; zt=np.interp(x,np.linspace(-.215,.215,60),cv(LINE,np.linspace(-.215,.215,60)))+.006 if top else -.895+.055*np.sqrt(np.maximum(0,1-t*t)); zb=zt-h*np.sqrt(np.maximum(0,1-t**2))*(1-.12*t*t); return np.vstack([[(a,surf(a,z)-off,z) for a,z in zip(x,zt*(1-u)+zb*u)] for u in np.linspace(0,1,nz)])
base=mp(.17,True,.0,-.004); K={'mouth_open':mp(.165,True,.19,.012)}
uv=np.array([(.5+.5*q,1-u) for u in np.linspace(0,1,nz) for q in t]); pmesh('MouthIn',base,K,nx,nz,mm,uv,K['mouth_open'])
