from moves import *
FPS=30; SUB=2
def loop(a,name,fn,T,dr):
    m=Mover(a); n=round(T*FPS); act=newact(a,name); cyc_=max(3,math.ceil(4/T)); rec=[]
    for i in range(-2,cyc_*n*SUB+1):
        t=max(0,i)/SUB/FPS; P,r,f=fn(t%T if fn is not jump else t); B,M=m.step(m.quats(P),r3(r),dr,1/FPS/SUB)
        if i>=(cyc_-1)*n*SUB and i%SUB==0: rec.append((B,r3(r),f))
    err=max(math.degrees(2*math.acos(min(1,abs(rec[0][0][b].dot(rec[-1][0][b]))))) for b in N); last={}
    rec[-1]=rec[0]
    for i,(B,r,f) in enumerate(rec): key(a,i+1,B,r,f,last,m.rg)
    act.use_frame_range=True; act.frame_start=1; act.frame_end=n+1; act.use_cyclic=True; print('LOOP',name,n,'frames, seam before closing',round(err,3),'deg; leg overreach',round(max(WARN or [0]),3)); WARN.clear()
def once(a,name,fn,T,marks=()):
    m=Mover(a); act=newact(a,name); last={}
    for i in range(-60,round(T*FPS)*SUB+1):
        t=max(0,i)/SUB/FPS; P,r,f=fn(t); B,M=m.step(m.quats(P),r3(r),0,1/FPS/SUB)
        if i>=0 and i%SUB==0: key(a,i//SUB+1,B,r3(r),f,last,m.rg)
    for nm,t in marks: k=act.pose_markers.new(nm); k.frame=round(t*FPS)+1
    act.use_frame_range=True; act.frame_start=1; act.frame_end=round(T*FPS)+1; print('ONCE',name,'leg overreach',round(max(WARN or [0]),3)); WARN.clear()
if __name__=='__main__':
    a=load(); bpy.context.scene.render.fps=FPS
    loop(a,'Idle',idle,4.0,0); loop(a,'Walk',walk,WALK['T'],DR['walk']); loop(a,'Run',run,.6,DR['run']) if 0 else loop(a,'Run',run,RUN['T'],DR['run']); loop(a,'Sprint',sprint,SPRINT['T'],DR['sprint']); once(a,'Jump',jump,J2,(('start',0),('takeoff',J0),('land',J1),('end',J2))); once(a,'Stop',stop,ST+.25,(('brace',.14),('rise',.85),('end',ST))); once(a,'IdlePose',gesture,GT,()); loop(a,'BattleIdle',battle,4.0,0); once(a,'Attack',attack,AT,(('swing',.80),('hit',.93),('end',AT))); once(a,'Sweep',sweep,SW,(('hit',.36),('end',SW))); once(a,'Skill',skill,KT,(('raise',.62),('end',KT)))
    print('SPEED walk %.1f run %.1f units/s'%(speed(WALK),speed(RUN))); a.animation_data.action=bpy.data.actions['Idle']; bpy.context.scene.frame_start=1; bpy.context.scene.frame_end=121; bpy.ops.wm.save_as_mainfile(filepath=R+'rig/char_moves.blend',compress=True)
