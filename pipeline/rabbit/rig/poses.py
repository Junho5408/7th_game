from lib import *
def arms_down(a): 
    both(a,'upperarm',(Y,28)); 
    for c in range(3): both(a,f'sleeve{c}0',(Y,-24))
def raise_(a):
    both(a,'clavicle',(Y,-12)); both(a,'upperarm',(Y,-62)); both(a,'forearm',(Y,-20))
    for c in range(3): both(a,f'sleeve{c}0',(Y,60),(X,20))
def walk(a):
    rot(a,'thigh.L',(X,-32)); rot(a,'shin.L',(X,12)); rot(a,'thigh.R',(X,24)); rot(a,'shin.R',(X,38)); rot(a,'foot.R',(X,20)); rot(a,'upperarm.L',(Y,24),(X,25)); rot(a,'upperarm.R',(Y,-24),(X,-28)); rot(a,'forearm.R',(X,-25)); rot(a,'chest',(Zz,-6)); rot(a,'hips',(Zz,5))
    for c,d in((0,-30),(1,-27),(9,-14),(2,-10),(5,12),(6,18),(4,8)): rot(a,f'skirt{c}0',(X,d))
def bend(a):
    both(a,'upperarm',(Y,15),(X,-25)); both(a,'forearm',(X,-75),(Zz,-15)); rot(a,'head',(Zz,30),(X,8)); rot(a,'neck',(Zz,10)); rot(a,'spine',(X,10)); 
    for S in'LR':
        for i in range(1,5): 
            for k in'ab': rot(a,f'finger{i}{k}.{S}',(Y,(45 if S=='L' else -45)))
    for c in range(3): both(a,f'sleeve{c}0',(X,40))
def sit(a): both(a,'thigh',(X,-70)); both(a,'shin',(X,75)); [rot(a,f'skirt{c}0',(X,-55)) for c in(0,1,9)]; [rot(a,f'skirt{c}0',(X,-22)) for c in(2,8)]
def hair(a):
    for S in'LR':
        for i in range(1,9): 
            for n in('tail','braid'):
                if i<8 or n=='tail': rot(a,f'{n}{i}.{S}',(X,-6))
P=dict(down=arms_down,up=raise_,walk=walk,bend=bend,sit=sit,hair=hair)
if __name__=='__main__':
    a=load(); dg=bpy.context.evaluated_depsgraph_get(); mx=0
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        st=[(m,m.show_viewport) for m in o.modifiers]; [setattr(m,'show_viewport',m.type=='ARMATURE') for m in o.modifiers]
    dg.update()
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        e=o.evaluated_get(dg); M=e.matrix_world; n=len(o.data.vertices); q=np.empty(n*3,'f'); e.data.vertices.foreach_get('co',q); r=np.empty(n*3,'f'); o.data.attributes['rest'].data.foreach_get('vector',r); q=(np.c_[q.reshape(-1,3),np.ones(n)]@np.array(M).T)[:,:3]; mx=max(mx,np.abs(q-r.reshape(-1,3)).max())
        [setattr(m,'show_viewport',True) for m in o.modifiers]
    print('REST MAX DEV',mx)
    S=sc(520,660); T=sys.argv[1].split(',')
    for n in T:
        reset(a); P[n](a)
        for g in(30,150) if n!='sit' else(30,90): cam(S,g); S.render.filepath=f'{R}rig/p_{n}_{g}.png'; bpy.ops.render.render(write_still=True)
