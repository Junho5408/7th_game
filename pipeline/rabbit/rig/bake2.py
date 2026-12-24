import sys,pickle
from bake import *
import battle2 as B2
a=load(); bpy.context.scene.render.fps=FPS
import battle as bb; bb.DT=1/FPS/SUB
bb.ROLL={}; once(a,'Sweep',B2.sweep,B2.SW); bb.ROLL={}; once(a,'Spin',B2.spin,B2.SP); bb.ROLL={}; once(a,'Attack',B2.attack,B2.AT); bb.ROLL={}; once(a,'Skill',B2.skill,B2.KT)
for n_,f_,T_ in(('UltA',B2.ulta,B2.PA),('UltB',B2.ultb,B2.PB),('UltC',B2.ultc,B2.PC),('UltP',B2.ultp,B2.PD),('UltS',B2.ults,B2.PE),('UltW',B2.ultw,B2.PF)): bb.ROLL={}; once(a,n_,f_,T_)
bones=[b.name for b in a.data.bones]; rest={n:a.data.bones[n].matrix_local.copy() for n in bones}; par={n:(a.data.bones[n].parent.name if a.data.bones[n].parent else None) for n in bones}; rel={n:(rest[par[n]].inverted()@rest[n] if par[n] else rest[n]) for n in bones}
for o in [o for o in bpy.data.objects if o.type=='MESH']: bpy.data.objects.remove(o)
PR=('blink','joy','mouth_open','weapon','fist','short','puff','phone'); S=bpy.context.scene; D=pickle.load(open(R+'web/raw/dump.pkl','rb')); assert D['bones']==bones
for nm in ('Sweep','Spin','Attack','Skill','UltA','UltB','UltC','UltP','UltS','UltW'):
    act=bpy.data.actions[nm]; a.animation_data.action=act; F=int(act.frame_end); q=np.zeros((F,128,4)); t=np.zeros((F,3)); pr={p:[] for p in PR}
    for f in range(1,F+1):
        S.frame_set(f)
        for i,n in enumerate(bones): q[f-1,i]=rel[n].to_quaternion()@a.pose.bones[n].rotation_quaternion
        t[f-1]=rel['root']@a.pose.bones['root'].location
        for p in PR: pr[p].append(round(float(a[p]),4))
    for f in range(1,F): s=np.sign((q[f]*q[f-1]).sum(1,keepdims=True)); q[f]*=np.where(s==0,1,s)
    D['anims'][nm]=dict(q=q,t=t,props=pr,cyclic=False,marks={})
pickle.dump(D,open(R+'web/raw/dump2.pkl','wb')); print('ok',list(D['anims']))
