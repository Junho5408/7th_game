# char_moves.blend -> raw per-object arrays, material table, skeleton, animations
import sys; sys.path.insert(0,'../rig')
from lib import *
import json,re,pickle
bpy.ops.wm.open_mainfile(filepath=R+'rig/char_moves.blend'); arm=bpy.data.objects['CharacterRig']; S=bpy.context.scene
bones=[b.name for b in arm.data.bones]; BI={n:i for i,n in enumerate(bones)}
rest={n:arm.data.bones[n].matrix_local.copy() for n in bones}; par={n:(arm.data.bones[n].parent.name if arm.data.bones[n].parent else None) for n in bones}; rel={n:(rest[par[n]].inverted()@rest[n] if par[n] else rest[n]) for n in bones}
PR=('blink','joy','mouth_open','weapon','fist','short','puff','phone')
# ---- materials, read back from the node trees
def src(s): return s.links[0].from_node if s.links else None
def col(s): return list(s.default_value)[:3]
def mat(m):
    nt=m.node_tree; N=nt.nodes; out=dict(name=m.name); T=lambda t:[n for n in N if n.type==t]
    if m.name.startswith('OL_') or m.name=='HammerLine': out.update(type='line',color=col(T('EMISSION')[0].inputs[0])); return out
    if m.name.startswith('Hammer'):
        rs=T('VALTORGB'); main=[r for r in rs if len(r.color_ramp.elements)!=2 or len(rs)==1]; main=main[0] if main else rs[0]
        if len(rs)==2: main=max(rs,key=lambda r:len(r.color_ramp.elements)); tip=min(rs,key=lambda r:len(r.color_ramp.elements)); out['tip']=[(e.position*2-1,list(e.color)[:3]) for e in tip.color_ramp.elements]
        out.update(type='steps',steps=[(e.position*2-1,list(e.color)[:3]) for e in main.color_ramp.elements]); return out
    e=T('EMISSION')[0]; top=src(e.inputs[0]); 
    if m.name=='Hair': out['type']='hair'; r=[n for n in T('MATERIAL_RAYCAST')+T('RAYCAST')]; out['cast']=r[0].inputs['Length'].default_value; return out
    out['type']='toon'; out['spec']=None
    f=src(top.inputs[0])
    if f and f.type=='MATH' and f.operation=='MULTIPLY' and any(src(i) and src(i).type=='MATH' and src(i).operation=='GREATER_THAN' for i in f.inputs[:2]):
        g=[src(i) for i in f.inputs[:2] if src(i) and src(i).type=='MATH' and src(i).operation=='GREATER_THAN'][0]; out['spec']=(col(top.inputs[7]),g.inputs[1].default_value); top=src(top.inputs[6])
    ss=[n for n in T('MAP_RANGE')][0]; out['lo'],out['hi']=ss.inputs[1].default_value,ss.inputs[2].default_value
    a=src(top.inputs[7]); b=src(top.inputs[6])
    if a and a.type=='TEX_IMAGE': out['tex']=a.image.name; out['base']=[1,1,1]; out['shade']=col(b.inputs[7])
    else: out['base']=col(top.inputs[7]); out['shade']=col(top.inputs[6])
    rc=T('MATERIAL_RAYCAST')+T('RAYCAST'); out['cast']=rc[0].inputs['Length'].default_value if rc else 0
    out['fill']=any(n.type=='MATH' and n.operation=='MAXIMUM' for n in N); out['proxy']=bool(T('ATTRIBUTE')); return out
MT={m.name:mat(m) for m in bpy.data.materials if m.node_tree and m.users}
# ---- geometry in rest pose
arm.data.pose_position='REST'; objs=[]
for o in bpy.data.objects:
    if o.type=='MESH' and o.animation_data:
        for d in list(o.animation_data.drivers): o.animation_data.drivers.remove(d) if d.data_path=='hide_render' else None
    if o.type=='MESH' and o.data.shape_keys and o.data.shape_keys.animation_data:
        for d in list(o.data.shape_keys.animation_data.drivers): o.data.shape_keys.animation_data.drivers.remove(d)
        for k in o.data.shape_keys.key_blocks: k.value=0
def ev(o):
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); return e,me
skip=[]
for o in [o for o in bpy.data.objects if o.type=='MESH']:
    prop=o.name.startswith(('Hm','Prop'))
    if o.hide_render and not prop: skip.append(o.name); continue
    ol=o.modifiers.get('Outline'); th=ol.thickness if ol and ol.show_render else 0
    for m in o.modifiers:
        if m.type in('ARMATURE','SOLIDIFY'): m.show_viewport=False
        elif m.type=='SUBSURF': m.levels=m.render_levels
    bpy.context.view_layer.update(); e,me=ev(o); M=np.array(o.matrix_world); A=M[:3,:3]; IT=np.linalg.inv(A).T; me.calc_loop_triangles()
    nl=len(me.loops); vi=np.empty(nl,int); me.loops.foreach_get('vertex_index',vi)
    co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); vn=np.array([v.normal for v in me.vertices]).reshape(-1,3)
    cn=np.array([c.vector for c in me.corner_normals]).reshape(-1,3); uv=np.zeros((nl,2))
    if me.uv_layers: u=np.empty(nl*2); me.uv_layers[0].data.foreach_get('uv',u); uv=u.reshape(-1,2)
    if o.name=='HmHand': t=np.empty(len(me.vertices)); me.attributes['tip'].data.foreach_get('value',t); uv=np.c_[t[vi],np.zeros(nl)]
    lm=np.zeros(nl,int)
    for p in me.polygons: lm[p.loop_start:p.loop_start+p.loop_total]=p.material_index
    tri=np.array([t.loops for t in me.loop_triangles]).reshape(-1,3); W=np.zeros((len(me.vertices),128)); 
    if o.parent_type=='BONE': W[:,BI[o.parent_bone]]=1
    else:
        gn=[g.name for g in o.vertex_groups]
        for v in me.vertices:
            for g in v.groups: W[v.index,BI[gn[g.group]]]=g.weight
    ra=me.attributes.get('rest'); rst=None
    if ra: rst=np.empty(len(me.vertices)*3); ra.data.foreach_get('vector',rst); rst=rst.reshape(-1,3)[vi]
    morph={}; 
    if o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks[1:]:
            e.to_mesh_clear(); k.value=1; bpy.context.view_layer.update(); e,m2=ev(o); c2=np.array([v.co for v in m2.vertices]); n2=np.array([c.vector for c in m2.corner_normals]); morph[k.name]=((c2-co)@A.T,n2); k.value=0
    nn=lambda x:x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9)
    CN=nn(cn@IT.T); OV=(vn@A.T)*th; P=co@A.T+M[:3,3]; flip=np.linalg.det(A)<0
    if flip: tri=tri[:,::-1]
    sl=[s.material.name if s.material else None for s in o.material_slots]
    key=np.c_[vi,lm,np.round(uv*4096).astype(int),np.round(CN*60).astype(int)]; _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
    objs.append(dict(name=o.name,rest=None if rst is None else rst[ix],pos=P[vi[ix]],nrm=CN[ix],uv=uv[ix],W=W[vi[ix]],mat=lm[ix],slots=sl,ol=OV[vi[ix]],tri=inv[tri],morph={k:(a[vi[ix]],nn(b@IT.T)[ix]-CN[ix]) for k,(a,b) in morph.items()},line=th>0)); e.to_mesh_clear()
hd=[]; bn=b''
for o in objs:
    n=len(o['pos']); hd.append(dict(name=o['name'],nv=n,ni=int(o['tri'].size),mat=[o['slots'][int(i)] for i in sorted(set(o['mat'].tolist()))],off=len(bn),morph=len(o['morph']))); mv=[a for a,b in o['morph'].values()]+[np.zeros((n,3))]*2
    bn+=np.hstack([o['pos'],o['nrm'],o['uv'],o['mat'][:,None],mv[0],mv[1]]).astype('<f4').tobytes()+o['tri'].astype('<u4').tobytes()
json.dump(hd,open('raw/simp.json','w')); open('raw/simp.bin','wb').write(bn)
print('objects',len(objs),'skipped hidden',skip,'verts',sum(len(o['pos']) for o in objs),'tris',sum(len(o['tri']) for o in objs))
z=[o['name'] for o in objs if o['W'].sum(1).min()<.5]; print('UNWEIGHTED',z)
# ---- animations
arm.data.pose_position='POSE'
for o in [o for o in bpy.data.objects if o.type=='MESH']: bpy.data.objects.remove(o)
AN={}
for act in bpy.data.actions:
    arm.animation_data.action=act; F=int(act.frame_end if act.use_frame_range else act.frame_range[1]); q=np.zeros((F,128,4)); t=np.zeros((F,3)); pr={p:[] for p in PR}
    for f in range(1,F+1):
        S.frame_set(f)
        for i,n in enumerate(bones): q[f-1,i]=rel[n].to_quaternion()@arm.pose.bones[n].rotation_quaternion
        t[f-1]=rel['root']@arm.pose.bones['root'].location
        for p in PR: pr[p].append(round(float(arm[p]),4))
    for f in range(1,F): s=np.sign((q[f]*q[f-1]).sum(1,keepdims=True)); q[f]*=np.where(s==0,1,s)
    AN[act.name]=dict(q=q,t=t,props=pr,cyclic=act.use_cyclic,marks={m.name:(m.frame-1)/30 for m in act.pose_markers}); print(act.name,F)
for n in ('face.png','face_noeye.png','mouth.png','lace.png','skirt.png','sl_b.png','sl_r.png','torso.png'):
    im=bpy.data.images[n]; open('raw/'+n,'wb').write(im.packed_file.data)
pickle.dump(dict(objs=objs,mats=MT,bones=bones,par=par,rel={n:(list(rel[n].translation),list(rel[n].to_quaternion())) for n in bones},rest={n:[list(r) for r in rest[n]] for n in bones},anims=AN),open('raw/dump.pkl','wb'))
json.dump(MT,open('raw/mats.json','w'),indent=0)
for k in('Face','Skin','BellPearl','Torso','BeltDark','Red','HammerRed','HammerSteel','OL_Dark','Hair','Lid'): print(MT[k])
