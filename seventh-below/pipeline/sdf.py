"""Sculpting with signed distance fields. A Sculpt is an ordered list of primitives, each with a
material and an owning bone. The same field gives the mesh, the skin weights and the baked maps."""
import numpy as np
from numba import njit, prange
# prim types
SPH,CAP,BOX,ELL,CYL,TOR,CONE=range(7)
# ops: 0 union (smooth k) 1 subtract (smooth k) 2 intersect
F=np.float32
@njit(fastmath=True,cache=True)
def _smin(a,b,k):
    if k<=0: return min(a,b)
    h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25
@njit(fastmath=True,cache=True)
def prim(t,p,x,y,z):
    # p: 0-2 pos, 3-11 inverse rotation rows, 12-17 params, 18 round, 19 shell, 20-22 bend/taper extras
    dx=x-p[0];dy=y-p[1];dz=z-p[2]
    X=p[3]*dx+p[4]*dy+p[5]*dz;Y=p[6]*dx+p[7]*dy+p[8]*dz;Z=p[9]*dx+p[10]*dy+p[11]*dz
    a=p[12];b=p[13];c=p[14];r=p[18]
    if p[22]!=0: X=abs(X)-p[22]          # local mirror
    if p[20]!=0: X=X-p[20]*Y*Y           # bend x by y
    if p[21]!=0: Z=Z-p[21]*Y*Y
    if p[25]!=0: Z=Z-p[25]*X*X           # wrap sheet round the body
    wv=p[23]
    if wv!=0: Z=Z-wv*np.sin(p[24]*X+1.3*np.sin(Y*2.6+p[24]))*min(max(.55-Y*p[26],.12),1.5)  # hanging folds, deeper toward the hem
    if t==SPH: d=np.sqrt(X*X+Y*Y+Z*Z)-a
    elif t==CAP:   # along y from 0..a radius b->c
        h=min(max(Y/a,0.),1.) if a>0 else 0.; rr=b+(c-b)*h; e=p[15]
        sx=X; sz=Z/(e if e>0 else 1.); yy=Y-a*h
        d=(np.sqrt(sx*sx+yy*yy+sz*sz)-rr)*(min(1.,e) if e>0 else 1.)
    elif t==BOX:   # half extents, taper p15 (x), p16 (z) per unit y
        tx=1.+p[15]*Y; tz=1.+p[16]*Y
        tx=max(tx,.05);tz=max(tz,.05)
        qx=abs(X)-a*tx+r;qy=abs(Y)-b+r;qz=abs(Z)-c*tz+r
        o=np.sqrt(max(qx,0.)**2+max(qy,0.)**2+max(qz,0.)**2); d=o+min(max(qx,max(qy,qz)),0.)-r
        d*=.85 if (p[15]!=0 or p[16]!=0) else 1.
    elif t==ELL:
        k0=np.sqrt((X/a)**2+(Y/b)**2+(Z/c)**2);k1=np.sqrt((X/(a*a))**2+(Y/(b*b))**2+(Z/(c*c))**2)
        d=k0*(k0-1.)/k1 if k1>1e-6 else -min(a,min(b,c))
    elif t==CYL:   # radius a half height b, ellipse c (z scale), taper p15
        rad=np.sqrt(X*X+(Z/(c if c>0 else 1.))**2); ra=a*max(1.+p[15]*Y,.02)
        qx=rad-ra+r;qy=abs(Y)-b+r
        d=min(max(qx,qy),0.)+np.sqrt(max(qx,0.)**2+max(qy,0.)**2)-r
        d*=.8 if p[15]!=0 else 1.
    elif t==TOR:   # in xz plane, radius a, tube b, z scale c
        q=np.sqrt(X*X+(Z/(c if c>0 else 1.))**2)-a; d=np.sqrt(q*q+Y*Y)-b
    else:          # CONE tip at y=a base radius b
        h=min(max(Y/a,0.),1.); rr=b*(1.-h)+c*h; yy=Y-a*h; d=np.sqrt(X*X+Z*Z+yy*yy)-rr
    if p[19]>0: d=abs(d)-p[19]
    if p[17]!=0 and Y<p[17]: d=max(d,p[17]-Y)
    return d*.72 if wv!=0 else d
@njit(fastmath=True,cache=True)
def _hash(i,j,k):
    n=(i*374761393+j*668265263+k*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
@njit(fastmath=True,cache=True)
def noise(x,y,z):
    i=int(np.floor(x));j=int(np.floor(y));k=int(np.floor(z));f=x-i;g=y-j;h=z-k
    f=f*f*(3-2*f);g=g*g*(3-2*g);h=h*h*(3-2*h);r=0.
    for a in range(2):
        for b in range(2):
            for c in range(2):
                r+=_hash(i+a,j+b,k+c)*(f if a else 1-f)*(g if b else 1-g)*(h if c else 1-h)
    return r*2-1
@njit(fastmath=True,cache=True)
def fbm(x,y,z,o):
    a=.5;s=0.
    for _ in range(o): s+=a*noise(x,y,z);x=x*2.03+7.1;y=y*2.03+3.7;z=z*2.03+1.3;a*=.5
    return s
@njit(fastmath=True,cache=True)
def field(T,P,OP,K,x,y,z,mat,D,detail):
    """distance, index of winning prim, second-best blend"""
    d=1e3;w=-1
    for i in range(len(T)):
        q=P[i];ux=x-q[27];uy=y-q[28];uz=z-q[29];dd=ux*ux+uy*uy+uz*uz      # bounding-sphere reject
        lim=q[30]+(d+K[i] if OP[i]==0 else K[i]-d)
        if OP[i]<2 and lim<1e2 and (lim<=0 or dd>lim*lim): continue
        e=prim(T[i],P[i],x,y,z)
        if OP[i]==0:
            if detail and e<.06:
                m=mat[i]; am=D[m,0]
                if am>0:
                    f=D[m,1]; ty=int(D[m,2])
                    if ty==0: e-=am*fbm(x*f,y*f,z*f,4)
                    elif ty==1: e-=am*(1-2*abs(fbm(x*f,y*f*.35,z*f,3)))           # sinew / bark, runs along y
                    elif ty==2: # cloth folds
                        e-=am*np.sin((x+z*.6)*f+3*fbm(x*4,y*1.5,z*4,2))*.7+am*.5*fbm(x*f*.7,y*f*.2,z*f*.7,3)
                    elif ty==3: # hammered plate with scratches
                        n=fbm(x*f,y*f,z*f,2); e-=am*n; s=abs(noise(x*90,y*22,z*60)); e+=am*.7*max(0.,.05-s)*12
                    elif ty==4: # cracked bone
                        n=abs(fbm(x*f,y*f*.6,z*f,3)); e+=am*max(0.,.07-n)*14; e-=am*.4*fbm(x*f*3,y*f*3,z*f*3,2)
                    elif ty==5: # scales
                        u=x*f+z*f;v=y*f;row=np.floor(v);u2=u+.5*(row%2);cx=u2-np.floor(u2)-.5;cy=v-row; e-=am*(1-(cx*cx*4+ (1-cy)*(1-cy))) 
            if e<d: w=i
            d=_smin(d,e,K[i])
        elif OP[i]==1:
            if -e>d-K[i]*.5: w=i if -e>d else w
            d=-_smin(-d,e,K[i])
        else: d=max(d,e)
    return d,w
@njit(parallel=True,fastmath=True,cache=True)
def evalpts(T,P,OP,K,M,D,X,detail):
    n=len(X);d=np.empty(n,np.float32);w=np.empty(n,np.int32)
    for i in prange(n): d[i],w[i]=field(T,P,OP,K,X[i,0],X[i,1],X[i,2],M,D,detail)
    return d,w
@njit(parallel=True,fastmath=True,cache=True)
def bonedist(T,P,OP,B,nb,X):
    n=len(X);r=np.full((n,nb),9.,np.float32)
    for i in prange(n):
        for j in range(len(T)):
            if OP[j]==0 and B[j]>=0:
                e=prim(T[j],P[j],X[i,0],X[i,1],X[i,2])
                if e<r[i,B[j]]: r[i,B[j]]=e
    return r
@njit(parallel=True,fastmath=True,cache=True)
def bakepts(T,P,OP,K,M,D,X,N,rng):
    """project texels to the detailed surface: returns pos, normal, ao, curvature, winning prim"""
    n=len(X);O=np.empty((n,3),np.float32);G=np.empty((n,3),np.float32);A=np.empty(n,np.float32);C=np.empty(n,np.float32);W=np.empty(n,np.int32)
    for i in prange(n):
        x,y,z=X[i,0],X[i,1],X[i,2];nx,ny,nz=N[i,0],N[i,1],N[i,2]
        for _ in range(4):
            d,w=field(T,P,OP,K,x,y,z,M,D,False); d=max(-rng,min(rng,d)); x-=nx*d*.9;y-=ny*d*.9;z-=nz*d*.9
        e=.0022
        a,_1=field(T,P,OP,K,x+e,y-e,z-e,M,D,True);b,_2=field(T,P,OP,K,x-e,y-e,z+e,M,D,True);c,_3=field(T,P,OP,K,x-e,y+e,z-e,M,D,True);f,_4=field(T,P,OP,K,x+e,y+e,z+e,M,D,True)
        gx=a-b-c+f;gy=-a-b+c+f;gz=-a+b-c+f;l=np.sqrt(gx*gx+gy*gy+gz*gz)+1e-9;gx/=l;gy/=l;gz/=l
        if gx*nx+gy*ny+gz*nz<-.2: gx,gy,gz=nx,ny,nz
        d0,w=field(T,P,OP,K,x,y,z,M,D,True)
        ao=0.;sc=1.;hh=0.
        for s in range(1,7):
            h=.012*s*s*.55+.004
            q,_5=field(T,P,OP,K,x+nx*h*.5+gx*h*.5,y+ny*h*.5+gy*h*.5,z+nz*h*.5+gz*h*.5,M,D,False); ao+=(h-q)*sc/h;hh+=sc;sc*=.8
        h=.012;cv=0.
        for (ax,ay,az) in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            q,_6=field(T,P,OP,K,x+ax*h,y+ay*h,z+az*h,M,D,True);cv+=q
        O[i]=(x,y,z);G[i]=(gx,gy,gz);A[i]=max(0.,min(1.,1-ao/hh));C[i]=(cv-6*d0)/h;W[i]=w
    return O,G,A,C,W

def rot(rx=0,ry=0,rz=0):
    a,b,c=np.radians([rx,ry,rz]);X=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);Y=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]);Z=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]])
    return Y@X@Z
def look(d):
    """rotation whose y axis points along d"""
    d=np.array(d,float);d/=np.linalg.norm(d);r=np.array([0,0,1.]) if abs(d[2])<.95 else np.array([1.,0,0]);x=np.cross(d,r);x/=np.linalg.norm(x);z=np.cross(x,d);return np.stack([x,d,z],1)

class Sculpt:
    def __init__(s,bones): s.bones=list(bones);s.T=[];s.P=[];s.OP=[];s.K=[];s.M=[];s.B=[];s.mats={};s.ml=[];s.cur=('hips',None,.02)
    def mat(s,name,color,rough=.7,metal=0.,emis=None,detail=(0,1,0),edge=None,dirt=(.35,.3,.28),var=.12,color2=None):
        s.mats[name]=len(s.ml);s.ml.append(dict(name=name,c=np.array(color,float),r=rough,m=metal,e=np.array(emis if emis is not None else (0,0,0),float),d=detail,edge=None if edge is None else np.array(edge,float),dirt=np.array(dirt),var=var,c2=np.array(color2 if color2 is not None else color,float)))
    def add(s,t,pos,R,params,bone,mat,k=.02,op=0,rnd=0.,shell=0.,bx=0.,bz=0.,mx=0.,cut=0.,wave=0.,wf=20.,wrap=0.,wg=1.):
        p=np.zeros(31);p[:3]=pos;p[3:12]=(np.eye(3) if R is None else R).T.reshape(-1);p[12:12+len(params)]=params;p[17]=cut;p[18]=rnd;p[19]=shell;p[20]=bx;p[21]=bz;p[22]=mx;p[23]=wave;p[24]=wf;p[25]=wrap;p[26]=wg
        s.T.append(t);s.P.append(p);s.OP.append(op);s.K.append(k);s.M.append(s.mats[mat]);s.B.append(s.bones.index(bone) if bone else -1);return s
    def sph(s,p,r,b,m,**k): return s.add(SPH,p,None,[r],b,m,**k)
    def cap(s,a,b_,r0,r1,b,m,flat=0,**k):
        a=np.array(a,float);d=np.array(b_,float)-a;L=np.linalg.norm(d);return s.add(CAP,a,look(d),[L,r0,r1,flat],b,m,**k)
    def ell(s,p,r,b,m,R=None,**k): return s.add(ELL,p,R,r,b,m,**k)
    def box(s,p,h,b,m,R=None,tx=0,tz=0,**k): return s.add(BOX,p,R,[*h,tx,tz],b,m,**k)
    def cyl(s,p,r,h,b,m,R=None,e=1,taper=0,**k): return s.add(CYL,p,R,[r,h,e,taper],b,m,**k)
    def tor(s,p,r,t,b,m,R=None,e=1,**k): return s.add(TOR,p,R,[r,t,e],b,m,**k)
    def cone(s,a,b_,r0,b,m,r1=.002,**k):
        a=np.array(a,float);d=np.array(b_,float)-a;L=np.linalg.norm(d);return s.add(CONE,a,look(d),[L,r0,r1],b,m,**k)
    def curve(s,pts,r0,r1,b,m,n=10,ridges=0,**k):
        """tapered tube through control points (Catmull-Rom); used for horns, tails, claws, limbs"""
        P=np.array(pts,float);Q=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]);o=[]
        for i in range(n+1):
            u=i/n*(len(P)-1);j=min(int(u),len(P)-2);t=u-j;a,b0,c,d=Q[j:j+4];o.append(.5*((2*b0)+(-a+c)*t+(2*a-5*b0+4*c-d)*t*t+(-a+3*b0-3*c+d)*t**3))
        for i in range(n):
            f=lambda q:(r0+(r1-r0)*q)*(1+(ridges*(1 if (i%2)==0 else -1)))
            s.cap(o[i],o[i+1],f(i/n),f((i+1)/n),b if isinstance(b,str) or b is None else b[min(int(i/n*len(b)),len(b)-1)],m,**k)
        return s
    def lr(s,f):
        for sd,m in (('l',1),('r',-1)): f(sd,m)
        return s
    def pack(s):
        for t,p in zip(s.T,s.P):
            R=p[3:12].reshape(3,3).T; a,b,c=p[12:15]; o=np.zeros(3)
            if t==SPH: r=a
            elif t==ELL: r=max(a,b,c)
            elif t in (CAP,CONE): o[1]=a/2; r=a/2+max(b,c)*max(1.,p[15] if t==CAP else 1.)
            elif t==BOX: r=np.sqrt((a*(1+abs(p[15])*b))**2+b*b+(c*(1+abs(p[16])*b))**2)
            elif t==CYL: r=np.hypot(a*(1+abs(p[15])*b)*max(1.,c or 1.),b)
            else: r=(a+b)*max(1.,c or 1.)
            r+=abs(p[19])+abs(p[23])*1.6+abs(p[25])*a*a+(abs(p[20])+abs(p[21]))*b*b
            if p[22]: r+=p[22]
            p[27:30]=p[:3]+R@o; p[30]=r+.004
        D=np.array([[*m['d']] for m in s.ml],float);return (np.array(s.T,np.int64),np.array(s.P,float),np.array(s.OP,np.int64),np.array(s.K,float),np.array(s.M,np.int64),D)
