import bpy,math,sys,numpy as np
from mathutils import Vector,Quaternion,Matrix
R='/tmp/work/'
X,Y,Zz=(1,0,0),(0,1,0),(0,0,1)
def load(p='rig/char_rig.blend'):
    bpy.ops.wm.open_mainfile(filepath=R+p); a=bpy.data.objects['CharacterRig']
    for b in a.pose.bones: b.rotation_mode='QUATERNION'
    return a
def rot(a,n,*ar):   # rotations given about rest-pose world axes (deg), applied in order
    q=Quaternion()
    for ax,d in ar: q=Quaternion(ax,math.radians(d))@q
    r=a.data.bones[n].matrix_local.to_quaternion(); a.pose.bones[n].rotation_quaternion=r.inverted()@q@r
def reset(a):
    for b in a.pose.bones: b.matrix_basis=Matrix()
def both(a,n,*ar):  # mirrored left/right
    for S,s in(('L',1),('R',-1)): rot(a,f'{n}.{S}',*[(ax,d if ax==X else d*s) for ax,d in ar])
def sc(w,h,smp=8,thr=4):
    S=bpy.context.scene; S.render.resolution_x=w; S.render.resolution_y=h; S.render.resolution_percentage=100; S.cycles.samples=smp; S.render.threads_mode='FIXED'; S.render.threads=thr; S.render.use_persistent_data=False; return S
def cam(S,ang,tz=-10.1,dist=75,lens=74,ty=.9,tx=0,up=4):
    c=S.camera; c.data.type='PERSP'; c.data.lens=lens; t=Vector((tx,ty,tz)); g=math.radians(ang); c.location=t+Vector((dist*math.sin(g),-dist*math.cos(g),up)); c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler()
