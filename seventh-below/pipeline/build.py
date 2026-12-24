"""Sculpt -> low-poly skinned GLB with baked albedo, normal, ORM and emissive maps."""
import io, sys, time
import numpy as np
from numba import njit, prange
from PIL import Image
from skimage.measure import marching_cubes
from scipy import ndimage
import fast_simplification, xatlas
from sdf import *
from glb import Writer

def mesh(sc,lo,hi,step=.009,tris=4000):
    T,P,OP,K,M,D=sc.pack(); n=((np.array(hi)-lo)/step).astype(int)+1
    ax=[lo[i]+np.arange(n[i])*step for i in range(3)]
    V=np.empty(n,np.float32); yy,zz=np.meshgrid(ax[1],ax[2],indexing='ij'); X=np.empty((yy.size,3)); X[:,1]=yy.ravel(); X[:,2]=zz.ravel()
    for i,x in enumerate(ax[0]): X[:,0]=x; V[i]=evalpts(T,P,OP,K,M,D,X,False)[0].reshape(n[1],n[2])
    v,f,_,_=marching_cubes(V,0,spacing=(step,)*3); v=v+np.array(lo)
    # drop crumbs
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    g=coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(len(v),)*2); c,l=connected_components(g,False)
    cnt=np.bincount(l[f[:,0]],minlength=c); f=f[cnt[l[f[:,0]]]>60]
    v=v.astype(np.float32); f=f.astype(np.uint32)
    if len(f)>tris: v,f=fast_simplification.simplify(v,f,target_reduction=1-tris/len(f),agg=5)
    a=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    e=1e-3; q=v[f].mean(1).astype(float); T0=(T,P,OP,K,M,D)
    d0=evalpts(*T0,q,False)[0]; nn=a/(np.linalg.norm(a,axis=1,keepdims=True)+1e-12)
    d1=evalpts(*T0,q+nn*.004,False)[0]
    if np.median(d1-d0)<0: f=f[:,::-1]
    return v.astype(np.float32),f.astype(np.uint32)

def normals(sc,v):
    T0=sc.pack(); e=.006; g=np.zeros((len(v),3))
    for i in range(3):
        o=np.zeros(3);o[i]=e; g[:,i]=evalpts(*T0,v.astype(float)+o,False)[0]-evalpts(*T0,v.astype(float)-o,False)[0]
    return (g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)).astype(np.float32)

@njit(cache=True)
def raster(uv,f,S):
    tri=np.full((S,S),-1,np.int32);bc=np.zeros((S,S,3),np.float32)
    for t in range(len(f)):
        a,b,c=uv[f[t,0]]*S-.5,uv[f[t,1]]*S-.5,uv[f[t,2]]*S-.5
        A=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(A)<1e-9: continue
        x0=max(int(np.floor(min(a[0],b[0],c[0])))-1,0);x1=min(int(np.ceil(max(a[0],b[0],c[0])))+1,S-1);y0=max(int(np.floor(min(a[1],b[1],c[1])))-1,0);y1=min(int(np.ceil(max(a[1],b[1],c[1])))+1,S-1)
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                w0=((b[0]-x)*(c[1]-y)-(c[0]-x)*(b[1]-y))/A;w1=((c[0]-x)*(a[1]-y)-(a[0]-x)*(c[1]-y))/A;w2=1-w0-w1
                m=min(w0,w1,w2)
                if m>-1e-4 or (m>-.35 and tri[y,x]<0):
                    tri[y,x]=t; w0=max(w0,0);w1=max(w1,0);w2=max(w2,0);s=w0+w1+w2; bc[y,x]=(w0/s,w1/s,w2/s)
    return tri,bc

def webp(a,q=88):
    b=io.BytesIO(); Image.fromarray(a).save(b,'WEBP',quality=q,method=6); return b.getvalue()

@njit(parallel=True,fastmath=True,cache=True)
def nz(X,f,o):
    r=np.empty(len(X),np.float32)
    for i in prange(len(X)): r[i]=fbm(X[i,0]*f,X[i,1]*f,X[i,2]*f,o)
    return r

def shade(sc,O,G,A,C,W,ground=0.):
    """material evaluation shared by the baker and the preview renderer (sRGB albedo)"""
    ml=sc.ml; mi=np.array(sc.M)[np.clip(W,0,None)]
    g=lambda k: np.array([m[k] for m in ml],float)[mi]
    c=g('c');c2=g('c2');n1=nz(O,6.,4);n2=nz(O+5,28.,3)
    col=c+(c2-c)*np.clip(n1*1.6+.5,0,1)[:,None]; col=col*(1+g('var')*(n2*1.6+n1))[:,None]
    r=g('r')+n2*.18; me=g('m')
    cav=np.clip(-C*2.2-.05,0,1)[:,None]; col=col*(1-cav*(1-g('dirt')))
    has=np.array([m['edge'] is not None for m in ml])[mi]; ec=np.array([m['edge'] if m['edge'] is not None else (0,0,0) for m in ml])[mi]
    ed=np.clip((C-.16+n2*.22)*4.5,0,1)*has; col=col+(ec-col)*(ed*.85)[:,None]; r=r-ed*.22
    grime=np.clip(nz(O+9,11.,4)*2.2-.15,0,1)*(me>.3); r=r+grime*.25; col=col*(1-.35*grime)[:,None]
    ao=np.clip(A,0,1); col=col*(.28+.72*ao[:,None]**1.1)*np.array([1,.985+0*1,.97])
    em=g('e')*(1+.5*n2)[:,None]
    return np.clip(col,0,1),np.clip(r,.12,1),me*(1-.5*grime),ao,np.clip(em,0,1)

def export(sc,joints,parent,order,path,lo,hi,tris=4000,size=1024,step=.009,soft={},slotrot={},extra=None,verbose=True):
    t0=time.time(); v,f=mesh(sc,lo,hi,step,tris); n=normals(sc,v)
    at=xatlas.Atlas(); at.add_mesh(v,f,n); co=xatlas.ChartOptions(); co.max_iterations=2; co.normal_deviation_weight=1.2; po=xatlas.PackOptions(); po.padding=max(2,size//340); po.resolution=size; po.bilinear=True; po.create_image=False
    at.generate(co,po); vm,f2,uv=at[0]; v=v[vm]; n=n[vm]; f=f2.astype(np.uint32); uv=uv.astype(np.float32); uv=uv/max(1.,uv.max())
    # tangents
    e1=v[f[:,1]]-v[f[:,0]];e2=v[f[:,2]]-v[f[:,0]];d1=uv[f[:,1]]-uv[f[:,0]];d2=uv[f[:,2]]-uv[f[:,0]];r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; r=np.where(abs(r)<1e-12,1e-12,r)
    tt=(e1*d2[:,1:]-e2*d1[:,1:])/r[:,None]; bb=(e2*d1[:,:1]-e1*d2[:,:1])/r[:,None]; T_=np.zeros_like(v);B_=np.zeros_like(v)
    for k in range(3): np.add.at(T_,f[:,k],tt/(np.linalg.norm(tt,axis=1,keepdims=True)+1e-9)); np.add.at(B_,f[:,k],bb/(np.linalg.norm(bb,axis=1,keepdims=True)+1e-9))
    T_-=n*(T_*n).sum(1,keepdims=True); T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9; h=np.where((np.cross(n,T_)*B_).sum(1)<0,-1.,1.); tan=np.c_[T_,h].astype(np.float32)
    # bake
    tri,bc=raster(uv,f.astype(np.int64),size); ys,xs=np.nonzero(tri>=0); t=tri[ys,xs]; b=bc[ys,xs][:,:,None]; I=lambda a:(a[f[t]]*b).sum(1)
    X=I(v).astype(float);N=I(n);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;TT=I(tan[:,:3]);TT/=np.linalg.norm(TT,axis=1,keepdims=True)+1e-9
    BT=I(np.cross(n,tan[:,:3])*tan[:,3:]);BT/=np.linalg.norm(BT,axis=1,keepdims=True)+1e-9
    O,G,A,C,W=bakepts(*sc.pack(),X,N.astype(float),.03); col,ro,me,ao,em=shade(sc,O.astype(float),G,A,C,W)
    MM=np.stack([TT,BT,N],2); ts=np.linalg.solve(MM+np.eye(3)*1e-6,G[:,:,None].astype(float))[:,:,0]; ts[:,2]=np.maximum(ts[:,2],.15); ts/=np.linalg.norm(ts,axis=1,keepdims=True)
    mask=np.zeros((size,size),bool);mask[ys,xs]=True; ix=ndimage.distance_transform_edt(~mask,return_distances=False,return_indices=True)
    def img(a,q,div=1):
        z=np.zeros((size,size,3),np.float32);z[ys,xs]=a;z=z[ix[0],ix[1]];im=np.uint8(np.clip(z*255+.5,0,255))
        if div>1: im=np.asarray(Image.fromarray(im).resize((size//div,)*2,Image.BOX))
        return webp(im,q)
    imgs=[img(col,86),img(ts*.5+.5,90),img(np.c_[ao,ro,me],82,2)]; hasem=em.max()>.02
    if hasem: imgs.append(img(em,84,2))
    # weights
    nb=len(order); bd=bonedist(*sc.pack()[:3],np.array(sc.B,np.int64),nb,v.astype(float)); wp=evalpts(*sc.pack(),v.astype(float),False)[1]
    mn=[m['name'] for m in sc.ml]; sf=np.array([soft.get(mn[sc.M[i]],.03) for i in wp]); w=np.exp(-np.clip(bd-bd.min(1,keepdims=True),0,9)/sf[:,None])
    ji=np.argsort(-w,1)[:,:4]; jw=np.take_along_axis(w,ji,1); jw=np.where(jw<.03,0,jw); jw/=jw.sum(1,keepdims=True)
    wq=np.round(jw*255).astype(int); wq[:,0]+=255-wq.sum(1)
    g=Writer(); at_={'POSITION':g.acc(v.astype(np.float32),'VEC3',34962,mm=True),'NORMAL':g.acc(n.astype(np.float32),'VEC3',34962),'TANGENT':g.acc(tan,'VEC4',34962),'TEXCOORD_0':g.acc(uv,'VEC2',34962),'JOINTS_0':g.acc(ji.astype(np.uint8),'VEC4',34962),'WEIGHTS_0':g.acc(wq.astype(np.uint8),'VEC4',34962,norm=True)}
    ii=g.acc(f.astype(np.uint16 if len(v)<65535 else np.uint32).reshape(-1,1),'SCALAR',34963)
    J=np.array([joints[b] for b in order]); nodes=[]
    from rig import qmul,qinv,qrot
    WR={b:slotrot.get(b,np.array([0,0,0,1.])) for b in order}
    for i,bn in enumerate(order):
        p=parent[bn]; nd={'name':bn}
        if p: nd['translation']=[float(x) for x in qrot(qinv(WR[p]),J[i]-J[order.index(p)])]; q=qmul(qinv(WR[p]),WR[bn])
        else: nd['translation']=[float(x) for x in J[i]]; q=WR[bn]
        if abs(q[3])<.9999: nd['rotation']=[float(x) for x in q]
        ch=[k for k,c in enumerate(order) if parent[c]==bn]
        if ch: nd['children']=ch
        nodes.append(nd)
    ib=[]
    from scipy.spatial.transform import Rotation as Rr
    for i,bn in enumerate(order):
        m=np.eye(4);m[:3,:3]=Rr.from_quat(WR[bn]).as_matrix();m[:3,3]=J[i];ib.append(np.linalg.inv(m).T.reshape(-1))
    nodes.append({'name':'mesh','mesh':0,'skin':0}); roots=[i for i,b_ in enumerate(order) if not parent[b_]]
    im=[g.image(x) for x in imgs]; g.j['samplers']=[{'magFilter':9729,'minFilter':9987}]; g.j['textures']=[{'source':k,'sampler':0} for k in im]
    mt={'name':'body','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}},'normalTexture':{'index':1},'occlusionTexture':{'index':2,'strength':.6}}
    if hasem: mt['emissiveTexture']={'index':3}; mt['emissiveFactor']=[1,1,1]
    g.j.update(materials=[mt],meshes=[{'primitives':[{'attributes':at_,'indices':ii,'material':0}]}],skins=[{'joints':list(range(nb)),'inverseBindMatrices':g.acc(np.array(ib,np.float32),'MAT4')}],nodes=nodes,scenes=[{'nodes':roots+[len(nodes)-1]}],scene=0)
    if extra: g.j['asset']['extras']=extra
    g.save(path)
    if verbose: print(f'{path.split("/")[-1]:20s} tris {len(f)} verts {len(v)} fill {mask.mean():.2f} bytes {len(g.bin)/1024:.0f}K  {time.time()-t0:.1f}s',flush=True)

def export_static(parts,path,verbose=True,size=512,step=.012):
    """several un-skinned props sharing nothing but a file: [(name, sculpt, lo, hi, tris, size)]"""
    g=Writer(); g.j.update(meshes=[],nodes=[],materials=[],textures=[],samplers=[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}])
    for name,sc,lo,hi,tris,sz,*st in parts:
        v,f=mesh(sc,lo,hi,st[0] if st else step,tris); n=normals(sc,v)
        at=xatlas.Atlas(); at.add_mesh(v,f,n); po=xatlas.PackOptions(); po.padding=2; po.resolution=sz; co=xatlas.ChartOptions(); at.generate(co,po); vm,f2,uv=at[0]; v=v[vm];n=n[vm];f=f2.astype(np.uint32);uv=uv.astype(np.float32);uv/=max(1.,uv.max())
        e1=v[f[:,1]]-v[f[:,0]];e2=v[f[:,2]]-v[f[:,0]];d1=uv[f[:,1]]-uv[f[:,0]];d2=uv[f[:,2]]-uv[f[:,0]];r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];r=np.where(abs(r)<1e-12,1e-12,r)
        tt=(e1*d2[:,1:]-e2*d1[:,1:])/r[:,None];bb=(e2*d1[:,:1]-e1*d2[:,:1])/r[:,None];T_=np.zeros_like(v);B_=np.zeros_like(v)
        for k in range(3): np.add.at(T_,f[:,k],tt/(np.linalg.norm(tt,axis=1,keepdims=True)+1e-9));np.add.at(B_,f[:,k],bb/(np.linalg.norm(bb,axis=1,keepdims=True)+1e-9))
        T_-=n*(T_*n).sum(1,keepdims=True);T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9;h=np.where((np.cross(n,T_)*B_).sum(1)<0,-1.,1.);tan=np.c_[T_,h].astype(np.float32)
        tri,bc=raster(uv,f.astype(np.int64),sz);ys,xs=np.nonzero(tri>=0);t=tri[ys,xs];b=bc[ys,xs][:,:,None];I=lambda a:(a[f[t]]*b).sum(1)
        X=I(v).astype(float);N=I(n);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;TT=I(tan[:,:3]);TT/=np.linalg.norm(TT,axis=1,keepdims=True)+1e-9;BT=I(np.cross(n,tan[:,:3])*tan[:,3:]);BT/=np.linalg.norm(BT,axis=1,keepdims=True)+1e-9
        O,G,A,C,W=bakepts(*sc.pack(),X,N.astype(float),.05);col,ro,me,ao,em=shade(sc,O.astype(float),G,A,C,W)
        ts=np.linalg.solve(np.stack([TT,BT,N],2)+np.eye(3)*1e-6,G[:,:,None].astype(float))[:,:,0];ts[:,2]=np.maximum(ts[:,2],.15);ts/=np.linalg.norm(ts,axis=1,keepdims=True)
        mask=np.zeros((sz,sz),bool);mask[ys,xs]=True;ix=ndimage.distance_transform_edt(~mask,return_distances=False,return_indices=True)
        def img(a,q,div=1):
            z=np.zeros((sz,sz,3),np.float32);z[ys,xs]=a;z=z[ix[0],ix[1]];im=np.uint8(np.clip(z*255+.5,0,255))
            if div>1: im=np.asarray(Image.fromarray(im).resize((sz//div,)*2,Image.BOX))
            return webp(im,q)
        im=[img(col,84),img(ts*.5+.5,88),img(np.c_[ao,ro,me],80,2)]
        if em.max()>.02: im.append(img(em,84,2))
        b0=len(g.j['textures'])
        for x in im: g.j['textures'].append({'source':g.image(x),'sampler':0})
        mt={'name':name,'pbrMetallicRoughness':{'baseColorTexture':{'index':b0},'metallicRoughnessTexture':{'index':b0+2}},'normalTexture':{'index':b0+1}}
        if len(im)>3: mt['emissiveTexture']={'index':b0+3};mt['emissiveFactor']=[1,1,1]
        g.j['materials'].append(mt)
        at_={'POSITION':g.acc(v.astype(np.float32),'VEC3',34962,mm=True),'NORMAL':g.acc(n.astype(np.float32),'VEC3',34962),'TANGENT':g.acc(tan,'VEC4',34962),'TEXCOORD_0':g.acc(uv,'VEC2',34962)}
        g.j['meshes'].append({'name':name,'primitives':[{'attributes':at_,'indices':g.acc(f.astype(np.uint16 if len(v)<65535 else np.uint32).reshape(-1,1),'SCALAR',34963),'material':len(g.j['materials'])-1}]})
        g.j['nodes'].append({'name':name,'mesh':len(g.j['meshes'])-1})
        if verbose: print(f'  {name:16s} tris {len(f)}',flush=True)
    g.j.update(scenes=[{'nodes':list(range(len(g.j['nodes'])))}],scene=0); g.save(path); print(path.split('/')[-1],len(g.bin)//1024,'K')

@njit(parallel=True,fastmath=True,cache=True)
def march(T,P,OP,K,M,D,RO,rd,tmax):
    n=len(RO);H=np.full(n,-1.,np.float32)
    for i in prange(n):
        t=0.
        for _ in range(110):
            d,w=field(T,P,OP,K,RO[i,0]+rd[0]*t,RO[i,1]+rd[1]*t,RO[i,2]+rd[2]*t,M,D,False)
            if d<.0012: H[i]=t;break
            t+=d*.85
            if t>tmax: break
    return H
def render(sc,yaw=25,pitch=12,center=(0,1,0),span=2.2,w=420,h=520,bg=(24,22,28)):
    R=rot(0,yaw,0)@rot(-pitch,0,0); fwd=R@np.array([0,0,-1.]);right=R@np.array([1.,0,0]);up=R@np.array([0,1.,0])
    if pitch: pass
    xs=(np.arange(w)-w/2)/h*span;ys=-(np.arange(h)-h/2)/h*span;gx,gy=np.meshgrid(xs,ys);RO=np.array(center)-fwd*3+gx.reshape(-1,1)*right+gy.reshape(-1,1)*up
    H=march(*sc.pack(),RO,fwd,7.);hit=H>0;X=(RO+H[:,None]*fwd)[hit];N=normals(sc,X)
    O,G,A,C,W=bakepts(*sc.pack(),X,N.astype(float),.01);col,ro,me,ao,em=shade(sc,O.astype(float),G,A,C,W);lin=col**2.2
    out=np.zeros((len(X),3))
    for ld,lc in (((-.5,.8,.55),(3.1,2.7,2.3)),((.8,.25,-.6),(1.1,1.5,2.6)),((.7,.1,.6),(.5,.35,.3))):
        l=R@(np.array(ld)/np.linalg.norm(ld)); nl=np.clip(G@l,0,1);hv=l-fwd;hv/=np.linalg.norm(hv);nh=np.clip(G@hv,0,1);a=ro**2;dn=(nh*nh*(a*a-1)+1);sp=a*a/(np.pi*dn*dn+1e-6)*.25
        f0=.04+(lin-.04)*me[:,None]; out+=nl[:,None]*np.array(lc)*(lin*(1-me[:,None])/np.pi*1.6+f0*np.minimum(sp,6)[:,None]*1.3)
    out+=lin*ao[:,None]*np.array([.16,.15,.2])*(1+me[:,None])+em**2.2*2.2; out=out*1.25;out=(out*(2.51*out+.03))/(out*(2.43*out+.59)+.14)
    im=np.tile(np.array(bg)/255.,(w*h,1));im[hit]=np.clip(out,0,1)**(1/2.2); return np.uint8(im.reshape(h,w,3)*255)
def sheet(sc,path,center=(0,1,0),span=2.2,views=((25,10),(-150,14),(35,48)),w=300,h=360):
    Image.fromarray(np.concatenate([render(sc,y,p,center,span,w,h) for y,p in views],1)).save(path)
