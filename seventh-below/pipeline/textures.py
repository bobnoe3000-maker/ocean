"""Tiling ground textures, FX atlas, decals.  textures.py ground|fx"""
import numpy as np, sys, os
from PIL import Image
from scipy import ndimage
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/assets')
N=512
yy,xx=np.mgrid[0:N,0:N]/N
def tn(seed,f,oct=5,pers=.5):
    """tileable fractal noise in 0..1 via random-phase spectrum per octave"""
    r=np.random.RandomState(seed);o=np.zeros((N,N));a=1.;t=0
    for i in range(oct):
        k=f*2**i
        if k>N//2: break
        g=r.rand(k,k);g=np.pad(g,2,mode='wrap'); u=xx*k;v=yy*k
        o+=a*ndimage.map_coordinates(g,[(v+2-.0).ravel(),(u+2).ravel()],order=3,mode='nearest').reshape(N,N); t+=a;a*=pers
    o/=t; return np.clip((o-o.min())/(o.max()-o.min()),0,1)
def vor(seed,n,warp=0,ws=5,jit=.9,aspect=1):
    """tileable jittered-grid voronoi: F1, F2-F1 border distance, cell id"""
    r=np.random.RandomState(seed);nx,ny=n,int(n*aspect);jx=(r.rand(ny,nx)-.5)*jit;jy=(r.rand(ny,nx)-.5)*jit
    X=(xx+warp*(tn(seed+1,ws)-.5))%1*nx;Y=(yy+warp*(tn(seed+2,ws)-.5))%1*ny
    ix=np.floor(X).astype(int);iy=np.floor(Y).astype(int);D=[];C=[]
    for a in range(-2,3):
        for b in range(-2,3):
            cx=(ix+a);cy=(iy+b);px=cx+.5+jx[cy%ny,cx%nx];py=cy+.5+jy[cy%ny,cx%nx];D.append(np.hypot((X-px)/nx*n,(Y-py)/ny*n));C.append((cy%ny)*nx+cx%nx)
    D=np.array(D);C=np.array(C);o=np.argsort(D,0)[:2];f=np.take_along_axis(D,o,0);c=np.take_along_axis(C,o[:1],0)[0];return f[0],f[1]-f[0],c
def blur(a,s): return ndimage.gaussian_filter(a,s,mode='wrap')
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def save(name,col,h,aux,strength=6.,rough=None):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength*N/512*8;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength*N/512*8
    n=1/np.sqrt(gx*gx+gy*gy+1); ao=np.clip(1-(blur(h,7)-h)*3.2,.25,1.15)
    col=np.clip(col*ao[...,None],0,1)
    Image.fromarray(np.uint8(col*255)).save(f'{OUT}/g_{name}_c.webp',quality=84,method=6)
    Image.fromarray(np.uint8(np.clip(np.dstack([-gx*n*.5+.5,gy*n*.5+.5,aux]),0,1)*255)).save(f'{OUT}/g_{name}_n.webp',quality=88,method=6)
mix=lambda a,b,t:np.array(a)*(1-t[...,None])+np.array(b)*t[...,None]
def rnd(seed,c): return np.random.RandomState(seed).rand(4096)[c]
def ground():
    # A flagstone: worn irregular slabs, one in a few carries a carved sigil
    f,e,c=vor(3,7,.035,4,.55);fine=tn(5,8,6);cr=1-ss(.0,.02,abs(tn(9,5,4)-.5));cr*=ss(.45,.6,tn(12,3,3))
    slab=ss(.02,.14,e);h=slab*(.55+.22*rnd(1,c))+fine*.16*slab+tn(6,40,3)*.05-cr*.22*slab;ch=1-ss(.02,.10,e)
    t=np.clip(rnd(2,c)*.5+fine*.6-.05,0,1);col=mix((.25,.24,.26),(.50,.48,.48),t);col=mix((.12,.11,.12),0,ch*0)*ch[...,None]+col*(1-ch[...,None]);col*=(1-.45*cr[...,None]);save('flag',col,h,ch*(.4+.6*tn(20,6,3)))
    # B cracked basalt with glowing fissures
    f,e,c=vor(13,5,.14,4,.95);f2,e2,c2=vor(17,14,.10,6,.95);fine=tn(15,10,6);cr=1-ss(.0,.085,e);cr2=(1-ss(0,.07,e2))*.45
    h=.6*ss(0,.25,e)+.18*ss(0,.2,e2)+fine*.30-cr*.12;t=np.clip(fine*.8+rnd(3,c)*.25,0,1);col=mix((.17,.155,.155),(.42,.385,.37),t);col*=(1-.65*np.maximum(cr,cr2))[...,None];save('rock',col,h,np.clip(cr*ss(.35,.62,tn(21,4,3))*1.25,0,1))
    # C flesh: wet folds, veins, pores
    a=tn(31,4,5);fold=1-np.abs(tn(32,4,4)*2-1);fold=fold**5;f,e,c=vor(33,16,.09,5,.9);vein=1-ss(.0,.035,np.abs(tn(35,5,3)-.5));h=blur(ss(0,.42,e),1.5)*.30+a*.45-fold*.35+vein*.12
    col=mix((.36,.17,.17),(.60,.36,.30),np.clip(a*.9+.35*rnd(4,c)-.1,0,1));col=mix(0,0,a*0)+col*(1-.55*fold[...,None]);col=col*(1-.45*vein[...,None])+np.array((.30,.10,.20))*.45*vein[...,None];save('flesh',col,h,np.clip(fold*1.1,0,1),5)
    # D gilded tiles: square plates with inlaid gold lines and coins of light
    n=4;u=(xx*n)%1;v=(yy*n)%1;id_=(np.floor(yy*n)*n+np.floor(xx*n)).astype(int);d=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v));fine=tn(41,9,6)
    r=np.hypot(u-.5,v-.5);dia=np.abs(u-.5)+np.abs(v-.5);line=np.maximum(1-ss(.008,.022,np.abs(d-.10)),(1-ss(.008,.022,np.abs(dia-.33)))*(rnd(7,id_)>.35));line=np.maximum(line,(1-ss(.008,.022,np.abs(r-.15)))*(rnd(8,id_)>.5));line*=ss(.2,.42,tn(43,5,4))
    j=1-ss(.008,.030,d);h=.6*(1-j)+.12*rnd(9,id_)+fine*.20+line*.06;col=mix((.20,.165,.15),(.40,.34,.29),np.clip(fine*.8+rnd(9,id_)*.3,0,1));col*=(1-.7*j)[...,None];col=mix(0,0,line*0)+col*(1-line[...,None])+np.array((.80,.58,.24))*line[...,None]*(.6+.5*fine[...,None]);save('gild',col,h,line)
    # E ice: deep cracks, trapped bubbles, snow drift
    fine=tn(51,6,6);f,e,c=vor(53,5,.05,3,.95);cr=1-ss(0,.030,e);f2,e2,_=vor(57,11,.06,4,.95);cr2=(1-ss(0,.022,e2))*.6;snow=ss(.52,.74,tn(55,3,5));h=fine*.16+rnd(5,c)*.18-cr*.10+snow*.40+tn(56,50,2)*.05*snow
    col=mix((.17,.30,.42),(.40,.60,.72),np.clip(fine*.7+rnd(6,c)*.35,0,1));k=np.clip(cr+cr2,0,1);col=col*(1-.6*k[...,None])+np.array((.78,.90,.97))*.6*k[...,None];col=mix(0,0,snow*0)+col*(1-snow[...,None])+np.array((.76,.83,.90))*snow[...,None];save('ice',col,h,np.clip(cr*(1-snow),0,1),4)
    # F marble: polished slabs with gold-filled veins
    n=3;u=(xx*n)%1;v=(yy*n)%1;id_=(np.floor(yy*n)*n+np.floor(xx*n)).astype(int);d=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v));j=1-ss(.005,.018,d);w=tn(61,3,6);ve=1-ss(0,.035,np.abs(w-.5));ve2=1-ss(0,.012,np.abs(tn(63,4,5)-.48));fine=tn(64,12,5)
    col=mix((.66,.63,.62),(.86,.84,.82),np.clip(w*.8+rnd(11,id_)*.3,0,1));dk=((np.floor(xx*n)+np.floor(yy*n))%2)[...,None]*0;col=col*(1-.38*ve[...,None]);g=ve2*ss(.4,.6,tn(66,4,3));col=col*(1-g[...,None])+np.array((.86,.64,.28))*g[...,None];col*=(1-.55*j)[...,None];h=.5*(1-j)+fine*.05+.06*rnd(12,id_)-g*.05;save('marble',col,h,g,4)
def fx():
    M=256;y,x=np.mgrid[0:M,0:M];x=(x+.5)/M*2-1;y=(y+.5)/M*2-1;r=np.hypot(x,y);a=np.arctan2(y,x);T=[];nz=lambda s,f,o=5:np.asarray(Image.fromarray(np.float32(tn(s,f,o))).resize((M,M)))
    edge=1-ss(.80,1.,r)
    T.append(np.exp(-r*r*7)*edge+ (np.exp(-r*r*60))*.6)                                    # 0 glow
    for s in (71,72,73):                                                                    # 1-3 flame licks
        n1=nz(s,3);n2=nz(s+10,6);xx_=x+(n1-.5)*.9*(1-(y+1)/2);w=.62*np.sqrt(np.clip((1+y)/2,0,1))*np.sqrt(np.clip((1-y)/1.15,0,1))*1.5;f=ss(0,.55,w-np.abs(xx_)+(n2-.5)*.62);T.append(np.clip(f*(1-ss(.78,1,np.abs(y)))*(.45+n2),0,1)*(1-ss(.8,1,np.abs(x))))
    for s in (81,82,83): n1=nz(s,3,6);T.append(np.clip(ss(.95,.15,r+(n1-.5)*1.05)*(.35+.9*nz(s+5,5)),0,1)*edge)   # 4-6 smoke
    T.append(np.exp(-(x*9)**2)*np.exp(-(y*1.9)**2*1.4)*(1-ss(.8,1,np.abs(y))))               # 7 spark streak
    T.append((np.exp(-((r-.78)*16)**2)+.35*np.exp(-((r-.70)*6)**2)*(r<.8))*(.75+.5*nz(90,8))*(1-ss(.93,1,r)))  # 8 ring
    ang=(a+np.pi)/(2*np.pi);T.append(np.clip(np.exp(-((r-.74-.0*ang)*(9+30*(1-ang)))**2)*ss(.12,.9,ang)*(1-ss(.985,1.,ang))*(.55+.8*nz(92,10)),0,1)*(1-ss(.94,1,r)))            # 9 slash arc
    T.append(np.clip(np.exp(-np.abs(x)*26)*np.exp(-y*y*5)+np.exp(-np.abs(y)*26)*np.exp(-x*x*5)+np.exp(-r*r*40),0,1)*edge)  # 10 star flare
    sh=np.clip(1-np.maximum(np.abs(x)*3.1+np.abs(y)*.95+.0,0),0,1);T.append(np.clip(ss(0,.12,sh)*(.45+.55*(x>0))+.6*np.exp(-(x*14)**2)*ss(0,.2,sh),0,1))   # 11 shard
    n1=nz(95,4);T.append(ss(.60,.50,r+(n1-.5)*1.1)*edge)                                   # 12 splat
    b=np.zeros((M,M));rs=np.random.RandomState(4)                                          # 13 cracks
    for k in range(9):
        t=k/9*6.283+rs.uniform(-.2,.2);p=np.array([0.,0.])
        for i in range(26):
            t+=rs.uniform(-.42,.42);q=p+np.array([np.cos(t),np.sin(t)])*.042;d=np.hypot(x-q[0],y-q[1]);b=np.maximum(b,np.exp(-(d/(.030*(1-i/28)+.006))**2));p=q
    T.append(b*(1-ss(.85,1,r)))
    fe=np.exp(-((np.abs(x)-.0)*1.0)**2)*(np.abs(x)<(.30*np.sqrt(np.clip(1-y*y,0,1))*(1.1-.5*y)))*(.62+.38*np.sin((y*1+np.abs(x)*1.4)*46));T.append(np.clip(ndimage.gaussian_filter(np.where(np.abs(x)<.025,1,fe),1.2),0,1)*(np.abs(y)<.95))    # 14 feather
    T.append(np.clip(np.exp(-((r-.5)*3.2)**2)*np.abs(np.sin(a*3+r*7+nz(97,4)*3))**6+np.exp(-r*r*18)*.5,0,1)*edge)    # 15 swirl
    im=np.zeros((M*4,M*4));
    for i,t in enumerate(T): im[(i//4)*M:(i//4+1)*M,(i%4)*M:(i%4+1)*M]=t
    Image.fromarray(np.uint8(np.clip(im,0,1)*255)).save(f'{OUT}/fx.webp',quality=90,method=6)
    # rune circles 2x2 of 512: holy sun, arcane, demon seal, soft disc telegraph
    M=1024;y,x=np.mgrid[0:M,0:M];x=(x+.5)/M*2-1;y=(y+.5)/M*2-1;r=np.hypot(x,y);a=np.arctan2(y,x);L=lambda d,w:np.clip(1-np.abs(d)/w,0,1)**.8;R=[]
    def glyphs(rad,n,seed,sz):
        rs=np.random.RandomState(seed);o=np.zeros((M,M))
        for i in range(n):
            t=i/n*2*np.pi;cx,cy=rad*np.cos(t),rad*np.sin(t);u=(x-cx)*-np.sin(t)+(y-cy)*np.cos(t);v=(x-cx)*np.cos(t)+(y-cy)*np.sin(t);P=rs.uniform(-1,1,(4,2))*sz;P=np.round(P/sz*1.5)/1.5*sz
            for k in range(3):
                p,q=P[k],P[k+1];d=q-p;l=d@d+1e-9;tt=np.clip(((u-p[0])*d[0]+(v-p[1])*d[1])/l,0,1);o=np.maximum(o,L(np.hypot(u-p[0]-tt*d[0],v-p[1]-tt*d[1]),.009))
        return o
    def poly(n,rad,step,rot):
        o=np.zeros((M,M));V=[np.array([np.cos(rot+i*2*np.pi/n),np.sin(rot+i*2*np.pi/n)])*rad for i in range(n)]
        for i in range(n): p,q=V[i],V[(i+step)%n];d=q-p;tt=np.clip(((x-p[0])*d[0]+(y-p[1])*d[1])/(d@d),0,1);o=np.maximum(o,L(np.hypot(x-p[0]-tt*d[0],y-p[1]-tt*d[1]),.010))
        return o
    ray=np.clip(np.cos(a*12),0,1)**24*ss(.34,.42,r)*(1-ss(.56,.62,r));R.append(np.clip(L(r-.96,.012)+L(r-.80,.010)+L(r-.62,.008)+L(r-.30,.014)+ray+glyphs(.88,24,1,.045)+np.exp(-((r-.94)*9)**2)*.22+L(np.minimum(np.abs(x)+ (np.abs(y)>.26)*9,np.abs(y)+(np.abs(x)>.18)*9),.02),0,1))
    R.append(np.clip(L(r-.96,.010)+L(r-.78,.010)+L(r-.40,.008)+poly(6,.78,2,.0)+poly(3,.40,1,.5)+poly(12,.96,5,0)*.35+glyphs(.87,30,2,.045)+glyphs(.55,9,5,.06)+np.exp(-((r-.94)*9)**2)*.2,0,1))
    R.append(np.clip(L(r-.95,.018)+L(r-.74,.010)+poly(5,.74,2,-np.pi/2)*1.1+glyphs(.845,18,7,.055)+L(r-.20,.010)+np.exp(-((r-.93)*8)**2)*.3+np.exp(-r*r*30)*.4,0,1))
    R.append(np.clip(np.exp(-((r-.95)*22)**2)+.26*(r<.96)*(.5+.5*r)+.16*(np.abs(np.sin((x+y)*26))>.75)*(r<.95),0,1))
    im=np.zeros((M,M))
    for i,t in enumerate(R): im[(i//2)*512:(i//2+1)*512,(i%2)*512:(i%2+1)*512]=np.asarray(Image.fromarray(np.uint8(t*255)).resize((512,512),Image.LANCZOS))
    Image.fromarray(np.uint8(im)).save(f'{OUT}/runes.webp',quality=88,method=6)
    # generic tiling noise RGBA-ish (R fbm, G ridged, B cells) for shaders
    f,e,_=vor(103,8,.05,4);Image.fromarray(np.uint8(np.dstack([tn(101,4,6),1-np.abs(tn(102,4,5)*2-1),np.clip(e*1.3,0,1)])*255)).resize((256,256),Image.BOX).save(f'{OUT}/noise.png')
if __name__=='__main__': {'ground':ground,'fx':fx}[sys.argv[1]]()
