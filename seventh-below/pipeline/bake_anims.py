"""Retarget the CC0 KayKit clip library onto our rig (rig.py) and pack it. usage: bake_anims.py out.bin a.glb b.glb"""
import sys, json, struct
import numpy as np
from glb import Glb
from rig import *
FPS=24
WANT={ # ours: (source, grounded, loop)
 'idle':('Idle',1,1),'idle2h':('2H_Melee_Idle',1,1),'idleC':('Idle_Combat',1,1),'unarmed':('Unarmed_Idle',1,1),'idleB':('Idle_B',1,1),
 'run':('Running_A',0,1),'runB':('Running_B',0,1),'runC':('Running_C',0,1),'walk':('Walking_A',1,1),'walkD':('Walking_D_Skeletons',1,1),
 'chop':('1H_Melee_Attack_Chop',1,0),'slashD':('1H_Melee_Attack_Slice_Diagonal',1,0),'slashH':('1H_Melee_Attack_Slice_Horizontal',1,0),'stab':('1H_Melee_Attack_Stab',1,0),
 'jumpchop':('1H_Melee_Attack_Jump_Chop',0,0),'chop2':('2H_Melee_Attack_Chop',1,0),'slice2':('2H_Melee_Attack_Slice',1,0),'spin2':('2H_Melee_Attack_Spin',0,0),'spinning':('2H_Melee_Attack_Spinning',0,1),
 'dualchop':('Dualwield_Melee_Attack_Chop',1,0),'dualslice':('Dualwield_Melee_Attack_Slice',1,0),'punchA':('Unarmed_Melee_Attack_Punch_A',1,0),'punchB':('Unarmed_Melee_Attack_Punch_B',1,0),'kick':('Unarmed_Melee_Attack_Kick',1,0),
 'throw':('Throw',1,0),'cast':('Spellcast_Shoot',1,0),'castraise':('Spellcast_Raise',1,0),'castlong':('Spellcast_Long',1,0),'casting':('Spellcasting',1,1),'summon':('Spellcast_Summon',1,0),
 'dodgeF':('Dodge_Forward',0,0),'dodgeB':('Dodge_Backward',0,0),'hitA':('Hit_A',1,0),'hitB':('Hit_B',1,0),'block':('Block_Hit',1,0),
 'deathA':('Death_A',2,0),'deathB':('Death_B',2,0),'deathC':('Death_C_Skeletons',2,0),'resurrect':('Death_C_Skeletons_Resurrect',2,0),
 'lie':('Lie_Idle',2,1),'standup':('Lie_StandUp',2,0),'cheer':('Cheer',1,0),'taunt':('Taunt',1,0),'tauntL':('Taunt_Longer',1,0),'use':('Use_Item',1,0),
 'spawn':('Spawn_Ground',0,0),'spawnair':('Spawn_Air',0,0),'awaken':('Skeletons_Awaken_Floor',0,0),'jump':('Jump_Full_Short',0,0),'interact':('Interact',1,0)}
out=sys.argv[1]; srcs=[Glb(p) for p in sys.argv[2:]]
def find(name):
    for g in srcs:
        for a in g.j['animations']:
            if a['name']==name: return g,a
    raise KeyError(name)
def slerp(a,b,t):
    d=(a*b).sum(-1,keepdims=True); b=np.where(d<0,-b,b); d=np.clip(abs(d),0,1); th=np.arccos(d); s=np.sin(th); t=t[:,None]
    lin=s<1e-4; s=np.where(lin,1,s)
    return qnorm(np.where(lin,a+(b-a)*t,(np.sin((1-t)*th)*a+np.sin(t*th)*b)/s))
def sample(g,a,times):
    N=g.j['nodes']; tr={}
    for c in a['channels']:
        s=a['samplers'][c['sampler']]; k=(c['target']['node'],c['target']['path'])
        if k[1]=='scale': continue
        ti=g.acc(s['input'])[:,0].astype(float); v=g.acc(s['output']).astype(float)
        if s.get('interpolation')=='CUBICSPLINE': v=v[1::3]
        i=np.clip(np.searchsorted(ti,times,'right')-1,0,max(len(ti)-2,0)); n=min(1,len(ti)-1)
        dt=(ti[i+n]-ti[i]); f=np.clip((times-ti[i])/np.where(dt>0,dt,1),0,1)
        if s.get('interpolation')=='STEP': f=f*0
        tr[k]=slerp(v[i],v[i+n],f) if k[1]=='rotation' else v[i]+(v[i+n]-v[i])*f[:,None]
    par={c:i for i,n in enumerate(N) for c in n.get('children',[])}; W={}
    def world(i):
        if i in W: return W[i]
        n=N[i]; T=len(times)
        r=tr.get((i,'rotation'),np.tile(np.array(n.get('rotation',[0,0,0,1.])),(T,1))); p=tr.get((i,'translation'),np.tile(np.array(n.get('translation',[0,0,0.])),(T,1)))
        if i in par:
            pr,pp=world(par[i]); W[i]=(qnorm(qmul(pr,r)),pp+qrot(pr,p))
        else: W[i]=(r,p)
        return W[i]
    idx={n.get('name'):i for i,n in enumerate(N)}
    return {b:world(idx[b]) for b in BONES}
std=joints(); H=std['upperleg.l'][1]
rests={}
for g in srcs:
    sk=g.j['skins'][0]; ibm=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    from scipy.spatial.transform import Rotation as R
    r={}
    for k,m in zip(sk['joints'],ibm):
        w=np.linalg.inv(m); u=w[:3,:3]/np.linalg.norm(w[:3,:3],axis=0); r[g.j['nodes'][k]['name']]=(R.from_matrix(u).as_quat(),w[:3,3])
    rests[id(g)]=r
SH=.52
heads=[]; blob=bytearray()
for name,(src,ground,loop) in WANT.items():
    g,a=find(src); end=max(g.acc(s['input']).max() for s in a['samplers']); n=max(2,int(round(end*FPS))+1); t=np.linspace(0,end,n)
    W=sample(g,a,t); rest=rests[id(g)]; M={}
    for b in BONES:
        D=qmul(W[b][0],qinv(rest[b][0])); M[b]=qnorm(qmul(D,SLOT[b[-1]])) if b.startswith('handslot') else qnorm(D)
    L=np.zeros((n,len(BONES),4))
    for i,b in enumerate(BONES):
        q=M[b] if PARENT[b] is None else qmul(qinv(M[PARENT[b]]),M[b])
        for k in range(1,n):
            if (q[k]*q[k-1]).sum()<0: q[k]=-q[k]
        L[:,i]=q
    hips=(W['hips'][1]-rest['hips'][1])/SH   # hip offset in leg lengths
    root=(W['root'][1])/SH
    hips=hips*1.0
    def low(P):  # lowest foot point with our proportions
        res=[]
        pos={'root':np.zeros((n,3))}; pos['hips']=std['hips']+P*H
        for b in BONES[2:]:
            p=PARENT[b]; pos[b]=pos[p]+qrot(M[p],std[b]-std[p])
        for s in 'lr':
            for pt in ((0,-.03,.09),(0,-.0,0)): res.append((pos[f'toes.{s}']+qrot(M[f'toes.{s}'],np.array(pt)))[:,1])
            res.append((pos[f'foot.{s}']+qrot(M[f'foot.{s}'],np.array((0,-.09,-.06))))[:,1])
        return np.min(res,0),pos
    lo,pos=low(hips)
    if ground==2:  # whole-body contact: the lowest limb touches the floor
        R={'hips':.12,'spine':.13,'chest':.15,'head':.02,'lowerarm.l':.05,'lowerarm.r':.05,'hand.l':.05,'hand.r':.05,'lowerleg.l':.07,'lowerleg.r':.07,'foot.l':.08,'foot.r':.08}
        c=np.min([pos[b][:,1]-r for b,r in R.items()]+[lo,(pos['head']+qrot(M['head'],np.array((0,.13,0))))[:,1]-.12],0)
        hips[:,1]-=c/H
    elif ground: hips[:,1]-=lo/H
    elif name.startswith('run'): hips[:,1]-=np.convolve(np.pad(lo,4,mode='wrap'),np.ones(9)/9,'valid').min()/H*0+lo.min()/H
    lo,pos=low(hips)
    o=len(blob); blob+=np.round(L*32767).astype('<i2').tobytes(); p=len(blob); blob+=hips.astype('<f4').tobytes()
    heads.append({'name':name,'n':n,'fps':(n-1)/float(end),'loop':loop,'q':o,'p':p})
    print(f'{name:10s} {end:.2f}s lowfoot {lo.min():+.3f}..{lo.max():+.3f}  hip dy {hips[:,1].min():+.2f}..{hips[:,1].max():+.2f} root {np.abs(root).max():.2f}')
h=json.dumps({'bones':BONES,'parent':[BONES.index(PARENT[b]) if PARENT[b] else -1 for b in BONES],'clips':heads}).encode(); h+=b' '*(-len(h)%4)
open(out,'wb').write(struct.pack('<I',len(h))+h+blob); print('bytes',len(h)+len(blob))
