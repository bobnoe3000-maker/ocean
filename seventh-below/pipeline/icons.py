"""item icon atlas: 11 columns (mace staff shield focus helm chest gloves boots ring amulet flask) x 3 qualities, 128 px"""
import numpy as np, os
from PIL import Image
import items as I
from build import render
C=128;im=np.zeros((C*3,C*11,4),np.uint8)
def ic(s,yaw,pitch,c,span):
    a=render(s,yaw,pitch,c,span,C*2,C*2,(0,0,0)).astype(float);b=render(s,yaw,pitch,c,span,C*2,C*2,(255,255,255)).astype(float);al=1-(b-a).max(2)/255.;rgb=a/np.maximum(al,1e-3)[...,None]
    o=np.dstack([np.clip(rgb*1.12,0,255),al*255]);o[...,:3]*=al[...,None];q=np.dstack([np.asarray(Image.fromarray(o[...,k].astype(np.float32)).resize((C,C),Image.BOX)) for k in range(4)]);q[...,:3]/=np.maximum(q[...,3:]/255.,1e-3);return np.uint8(np.clip(q,0,255))
from sdf import rot
def tilt(s,deg):   # rotate the whole sculpt so long weapons sit on the icon diagonal
    R=rot(0,0,deg)
    for p in s.P: p[:3]=R@p[:3];p[3:12]=(p[3:12].reshape(3,3)@R.T).reshape(-1)
    return s
def wp(f,span,c,yaw=12): s,x=f(); return ic(tilt(s,-42),yaw,8,(rot(0,0,-42)@np.array([0,c,0])),span)
for t in range(3):
    row=[wp((I.mace1,I.mace2,I.mace3)[t],(1.0,1.08,1.36)[t],(.24,.27,.33)[t]),wp((I.staff1,I.staff2,I.staff3)[t],(1.05,1.05,1.2)[t],(.74,.80,.86)[t]),ic((I.shield1,I.shield2,I.shield3)[t]()[0],-24,6,(0,(0,-.05,0)[t],0),(.68,.88,1.0)[t]),ic((I.focus1,I.focus2,I.focus3)[t]()[0],-22,10,(0,(.03,.04,.05)[t],0),(.36,.56,.46)[t]),
      ic(I.helm(t),-28,8,(0,.07,0),(.52,.62,.80)[t]),ic(I.cuirass(t),-22,8,(0,-.02,0),.74),ic(I.glove(t),-20,6,(0,.02,0),.66),ic(I.boot(t),-62,10,(0,.03,.02),.70),ic(I.ring(t),-24,14,(0,.02,0),.50),ic(I.amulet(t),-14,4,(0,.05,0),.62),ic(I.flask(),-20,8,(0,.0,0),.56)]
    for k,q in enumerate(row): im[t*C:(t+1)*C,k*C:(k+1)*C]=q
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/assets/icons.webp');Image.fromarray(im).save(p,quality=90,method=6);print(os.path.getsize(p))
