"""Shared humanoid rig. Every bone rests with identity world rotation (hand slots excepted),
so one clip library drives every body whatever its proportions."""
import numpy as np
BONES = ['root','hips','spine','chest','head',
 'upperarm.l','lowerarm.l','hand.l','handslot.l','upperarm.r','lowerarm.r','hand.r','handslot.r',
 'upperleg.l','lowerleg.l','foot.l','toes.l','upperleg.r','lowerleg.r','foot.r','toes.r']
PARENT = {'root':None,'hips':'root','spine':'hips','chest':'spine','head':'chest',
 **{f'upperarm.{s}':'chest' for s in 'lr'}, **{f'lowerarm.{s}':f'upperarm.{s}' for s in 'lr'},
 **{f'hand.{s}':f'lowerarm.{s}' for s in 'lr'}, **{f'handslot.{s}':f'hand.{s}' for s in 'lr'},
 **{f'upperleg.{s}':'hips' for s in 'lr'}, **{f'lowerleg.{s}':f'upperleg.{s}' for s in 'lr'},
 **{f'foot.{s}':f'lowerleg.{s}' for s in 'lr'}, **{f'toes.{s}':f'foot.{s}' for s in 'lr'}}

def joints(H=.92, torso=.62, sh=.21, arm=.29, fore=.27, hipw=.11, neck=.13, lean=0.0):
    """y-up, facing +z, T-pose. H = hip-joint height, torso = hips to shoulder line."""
    j = {'root':(0,0,0),'hips':(0,H+.02,0),'spine':(0,H+torso*.28,-.01),'chest':(0,H+torso*.62,-.02+lean*.5),
         'head':(0,H+torso+neck,lean)}
    for s, m in (('l',1),('r',-1)):
        y = H+torso
        j[f'upperarm.{s}']=(m*sh,y,lean*.8-.01); j[f'lowerarm.{s}']=(m*(sh+arm),y,lean*.8-.015)
        j[f'hand.{s}']=(m*(sh+arm+fore),y,lean*.8); j[f'handslot.{s}']=(m*(sh+arm+fore+.09),y-.035,lean*.8+.01)
        j[f'upperleg.{s}']=(m*hipw,H,0); j[f'lowerleg.{s}']=(m*hipw,H*.53,.012)
        j[f'foot.{s}']=(m*hipw,H*.095,-.012); j[f'toes.{s}']=(m*hipw,H*.03,.12)
    return {k:np.array(v,float) for k,v in j.items()}

# quaternions xyzw
def qmul(a,b):
    ax,ay,az,aw=np.moveaxis(a,-1,0); bx,by,bz,bw=np.moveaxis(b,-1,0)
    return np.stack([aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz],-1)
def qinv(a): return a*np.array([-1,-1,-1,1.])
def qrot(q,v):
    u=q[...,:3]; w=q[...,3:]; t=2*np.cross(u,np.broadcast_to(v,u.shape)); return v+w*t+np.cross(u,t)
def qnorm(q): return q/np.linalg.norm(q,axis=-1,keepdims=True)
SLOT = {'l':np.array([0,0,-.70710678,.70710678]),'r':np.array([0,0,.70710678,.70710678])}
