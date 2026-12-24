import numpy as np
from sdf import *
from rig import joints, BONES, PARENT
from heroes import rig, hand, robe, sleeve, capesheet, limbs_plain, CAPE
A3=lambda *a: np.array(a,float)
SOFT={'flesh':.035,'bone':.012,'iron':.008,'gold':.008,'horn':.02,'robe':.05,'cloth':.05,'emb':.02,'dark':.02,'tooth':.008,'wing':.03,'ice':.01,'plate':.008,'feather':.02,'glow':.01,'hide':.035}

def flesh(s,J,mat,bulk=1.,arm=1.,leg=1.,belly=0.,chest=1.,waist=1.,det=True):
    """anatomical body: muscle masses over the skeleton"""
    H=J['upperleg.l'][1]; sy=J['upperarm.l'][1]; T=sy-H; shx=J['upperarm.l'][0]; cz=J['chest'][2]
    s.ell([0,H+.04,0],[.150*bulk*waist,.115,.115*bulk],'hips',mat,k=.06)
    s.ell([0,H+T*.33,0],[.128*bulk*waist,T*.30,.100*bulk],'spine',mat,k=.07)
    s.ell([0,H+T*.72,cz],[.185*bulk*chest,T*.34,.125*bulk*chest],'chest',mat,k=.07)
    if belly: s.ell([0,H+T*.28,.05*belly],[.16*bulk+.13*belly,T*.42+.05*belly,.12*bulk+.16*belly],'spine',mat,k=.09)
    for sd,m in (('l',1),('r',-1)):
        a=J[f'upperarm.{sd}'];l=J[f'lowerarm.{sd}'];h=J[f'hand.{sd}'];u=J[f'upperleg.{sd}'];kn=J[f'lowerleg.{sd}'];f=J[f'foot.{sd}'];t=J[f'toes.{sd}']
        if det:
            s.ell([m*.078*bulk*chest,H+T*.80,cz+.100*bulk*chest],[.085*bulk*chest,.062*bulk,.045*bulk],'chest',mat,R=rot(-10,0,m*14),k=.035)     # pec
            s.ell([m*.115*bulk*chest,H+T*.68,cz-.075*bulk],[.075*bulk*chest,.13*bulk,.055*bulk],'chest',mat,R=rot(0,0,m*-14),k=.05)               # lat
            for i in range(3): s.ell([m*.038*bulk,H+T*(.56-.13*i),.098*bulk],[.034*bulk,.030*bulk,.022*bulk],'spine',mat,k=.022)                      # abs
            s.cap([m*.05,sy+.05,cz-.02],a+A3(m*.02,.025,-.01),.045*bulk,.055*bulk*arm,'chest',mat,k=.06)                                            # trap
        s.ell(a+A3(m*.025,.006,0),[.085*arm,.076*arm,.080*arm],f'upperarm.{sd}',mat,k=.05)
        s.cap(a,l,.056*arm,.042*arm,f'upperarm.{sd}',mat,k=.04)
        s.ell(a*.52+l*.48+A3(0,.010*arm,.018*arm),[.085*arm,.038*arm,.040*arm],f'upperarm.{sd}',mat,k=.03).ell(a*.5+l*.5+A3(0,-.014*arm,-.018*arm),[.085*arm,.036*arm,.038*arm],f'upperarm.{sd}',mat,k=.03)
        s.cap(l,h,.045*arm,.028*arm,f'lowerarm.{sd}',mat,k=.035).ell(l*.70+h*.30+A3(0,0,.006),[.085*arm,.046*arm,.046*arm],f'lowerarm.{sd}',mat,k=.04)
        s.cap(u,kn,.092*leg,.056*leg,f'upperleg.{sd}',mat,k=.05).ell(u*.6+kn*.4+A3(m*.008,0,.028),[.062*leg,.14*leg,.056*leg],f'upperleg.{sd}',mat,k=.045)
        s.cap(kn,f,.054*leg,.036*leg,f'lowerleg.{sd}',mat,k=.035).ell(kn*.68+f*.32+A3(0,0,-.028),[.045*leg,.105*leg,.046*leg],f'lowerleg.{sd}',mat,k=.035)
        s.sph(kn+A3(0,0,.025*leg),.044*leg,f'lowerleg.{sd}',mat,k=.03)
        s.cap(f+A3(0,-.035,-.02),t+A3(0,.012,0),.040*leg,.034*leg,f'foot.{sd}',mat,k=.03)
        for i in range(3): s.cap(t+A3((i-1)*.026*leg,.008,-.01),t+A3((i-1)*.034*leg,-.002,.055*leg),.018*leg,.013*leg,f'toes.{sd}',mat,k=.012)

def claws(s,J,sd,m,mat,claw,q=1.,L=1.):
    h=J[f'hand.{sd}'];b=f'hand.{sd}'; s.ell(h+A3(m*.045*q,-.002,0),[.052*q,.020*q,.044*q],b,mat,k=.025)
    for i in range(4):
        z=(.042-.027*i)*q; a=h+A3(m*.075*q,0,z); c=a+A3(m*.055*q*L,.010*q,z*.35); d=c+A3(m*.050*q*L,-.026*q,z*.25)
        s.cap(a,c,.0125*q,.0105*q,b,mat,k=.012).cap(c,d,.0105*q,.009*q,b,mat,k=.004).cone(d,d+A3(m*.045*q*L,-.040*q*L,z*.1),.0095*q,b,claw,k=.004)
    t=h+A3(m*.02*q,-.006,.04*q); s.cap(t,t+A3(m*.045*q,-.018*q,.035*q),.014*q,.011*q,b,mat,k=.012).cone(t+A3(m*.045*q,-.018*q,.035*q),t+A3(m*.085*q,-.05*q,.055*q),.010*q,b,claw,k=.004)

def skull(s,y,z,mat,dark,glow,tooth=None,q=1.,bone='head',jaw=.03,long=0.,sock=1.):
    s.ell([0,y+.115*q,z-.012],[.088*q,.092*q,.108*q],bone,mat,k=.03).ell([0,y+.045*q,z+.045*q+long*.4],[.056*q,.050*q,.058*q+long],bone,mat,k=.03)
    for m in (1,-1):
        s.cap([m*.020*q,y+.105*q,z+.088*q],[m*.068*q,y+.112*q,z+.058*q],.016*q,.014*q,bone,mat,k=.012)  # brow
        s.cap([m*.045*q,y+.055*q,z+.072*q],[m*.080*q,y+.068*q,z+.012*q],.013*q,.010*q,bone,mat,k=.012)  # cheek
        s.ell([m*.036*q,y+.083*q,z+.098*q],[.024*q*sock,.020*q*sock,.034*q],None,dark,op=1,k=.008).sph([m*.036*q,y+.083*q,z+.066*q],.0155*q,bone,glow,k=.001)
    s.cone([0,y+.040*q,z+.115*q+long],[0,y+.072*q,z+.100*q+long*.8],.012*q,None,dark,op=1,k=.004)
    s.cap([-.030*q,y-.030*q-jaw,z+.050*q],[.030*q,y-.030*q-jaw,z+.050*q],.022*q,.022*q,bone,mat,k=.02).cap([0,y-.030*q-jaw,z+.050*q],[0,y-.028*q-jaw,z+.078*q+long],.020*q,.018*q,bone,mat,k=.015)
    for m in (1,-1): s.cap([m*.048*q,y-.02*q-jaw,z+.045*q],[m*.066*q,y+.045*q,z+.0],.013*q,.013*q,bone,mat,k=.012)
    s.ell([0,y-.002*q-jaw*.5,z+.085*q+long*.7],[.036*q,.016*q+jaw*.55,.050*q+long*.5],None,dark,op=1,k=.006)
    if tooth:
        for i in range(7):
            x=(i-3)*.0105*q; zz=z+.102*q+long-abs(i-3)*.004*q; s.cone([x,y+.012*q,zz],[x,y-.012*q-jaw*.15,zz],.0058*q,bone,tooth,k=.001).cone([x,y-.022*q-jaw,zz-.006],[x,y-.002*q-jaw*.8,zz-.004],.0052*q,bone,tooth,k=.001)

def demonhead(s,J,mat,horn,tooth,glow,dark,q=1.,horns='bull',jaw=.02,H='head'):
    hd=J['head'];y=hd[1]-.02;z=hd[2]
    s.cap([0,y-.10,z-.03],[0,y+.06,z],.075*q,.070*q,H,mat,k=.06).ell([0,y+.115*q,z-.005],[.088*q,.090*q,.100*q],H,mat,k=.04)
    s.ell([0,y+.050*q,z+.075*q],[.060*q,.050*q,.062*q],H,mat,k=.035).cap([-.045*q,y+.012*q-jaw,z+.055*q],[.045*q,y+.012*q-jaw,z+.055*q],.034*q,.034*q,H,mat,k=.03).ell([0,y-.005*q-jaw,z+.085*q],[.045*q,.030*q,.045*q],H,mat,k=.03)
    for m in (1,-1):
        s.cap([m*.014*q,y+.108*q,z+.105*q],[m*.076*q,y+.142*q,z+.055*q],.020*q,.015*q,H,mat,k=.015)
        s.ell([m*.038*q,y+.098*q,z+.106*q],[.022*q,.0115*q,.020*q],None,dark,op=1,k=.006,R=rot(0,0,m*18)).ell([m*.037*q,y+.097*q,z+.088*q],[.018*q,.0095*q,.014*q],H,glow,R=rot(0,0,m*18),k=.001)
        s.cone([m*.080*q,y+.080*q,z-.01],[m*.165*q,y+.125*q,z-.055],.026*q,H,mat,k=.02)  # ear
        s.cone([m*.036*q,y-.006*q-jaw,z+.112*q],[m*.044*q,y+.056*q,z+.128*q],.011*q,H,tooth,k=.003)
        X=lambda *p:[A3(m*a*q,y+b*q,z+c*q) for a,b,c in p]
        if horns=='bull': s.curve(X((.055,.165,.02),(.155,.195,.03),(.225,.270,.06),(.215,.375,.12)),.036*q,.006*q,H,horn,n=11,ridges=.05,k=.006)
        if horns=='ram': s.curve(X((.055,.165,.0),(.150,.225,-.06),(.215,.140,-.12),(.205,.035,-.05),(.170,.030,.05),(.180,.090,.10)),.046*q,.008*q,H,horn,n=17,ridges=.06,k=.006)
        if horns=='up': s.curve(X((.045,.180,.02),(.085,.280,-.01),(.075,.380,-.03),(.030,.455,.02)),.028*q,.005*q,H,horn,n=10,ridges=.05,k=.006)
        if horns=='lord': s.curve(X((.055,.165,.01),(.175,.225,-.02),(.265,.345,-.03),(.235,.500,.05),(.165,.580,.11)),.048*q,.006*q,H,horn,n=15,ridges=.06,k=.006); s.curve(X((.060,.130,.03),(.130,.120,.07),(.165,.165,.13)),.020*q,.004*q,H,horn,n=6,ridges=.05,k=.005)
    s.ell([0,y+.026*q-jaw*.5,z+.128*q],[.040*q,.010*q+jaw*.4,.030*q],None,dark,op=1,k=.004)
    for i in range(6): x=(i-2.5)*.013*q; s.cone([x,y+.040*q,z+.128*q-abs(i-2.5)*.004*q],[x,y+.016*q,z+.130*q-abs(i-2.5)*.004*q],.0065*q,H,tooth,k=.001)

def wings(s,J,p,o,mat,horn,span=1.,up=.45,bones=('wing.l','wing.r')):
    c=J['chest']; root_y=J['upperarm.l'][1]-.06
    for sd,m in (('l',1),('r',-1)):
        a=A3(m*.07,root_y,-.13);e=a+A3(m*.34*span,up*.75*span,-.10);tip=e+A3(m*.62*span,.10*span,-.10)
        J[f'wing.{sd}']=a;J[f'wing2.{sd}']=e;p[f'wing.{sd}']='chest';p[f'wing2.{sd}']=f'wing.{sd}'
        for b in (f'wing.{sd}',f'wing2.{sd}'):
            if b not in o: o.append(b)
    return J,p,o
def wingmesh(s,J,mat,horn,span=1.,fingers=4,drop=.85):
    for sd,m in (('l',1),('r',-1)):
        a=J[f'wing.{sd}'];e=J[f'wing2.{sd}'];B1,B2=f'wing.{sd}',f'wing2.{sd}'
        s.cap(a,e,.036*span,.026*span,B1,mat,k=.03).cone(e,e+A3(m*.02,.13*span,.02),.020*span,B2,horn,k=.008)
        ends=[e+A3(m*x*span,yy*span,z*span) for x,yy,z in ((.66,.06,-.10),(.58,-.28,-.10),(.40,-.56,-.09),(.14,-.72,-.06))][:fingers]
        for q in ends: s.cap(e,q,.018*span,.006*span,B2,mat,k=.012).cone(q,q+(q-e)*.10,.007*span,B2,horn,k=.004)
        low=a+A3(m*.02,-.50*span,-.02)
        def web(p0,p1,p2,b):  # thin triangle as fan of capsules
            n=int(6+6*span)
            for i in range(n+1):
                t=i/n; q=p1*(1-t)+p2*t; sag=1-.24*np.sin(t*np.pi); s.cap(p0,p0+(q-p0)*sag,.0085,.0085*span**2,b,mat,k=.034*span)
        for i in range(len(ends)-1): web(e,ends[i],ends[i+1],B2)
        web(e,ends[-1],low,B1); web(a,e,low,B1)

def pal(s,**k):
    base=dict(dark=dict(color=(.02,.012,.014),rough=1.),tooth=dict(color=(.78,.70,.55),rough=.5,detail=(.0008,60,0),color2=(.55,.42,.28)),
      horn=dict(color=(.13,.10,.09),rough=.5,detail=(.003,44,1),edge=(.45,.38,.30),color2=(.28,.21,.16)),
      bone=dict(color=(.72,.66,.53),rough=.68,detail=(.0032,16,4),color2=(.52,.43,.31),dirt=(.30,.22,.16),edge=(.90,.86,.74)),
      iron=dict(color=(.23,.22,.23),rough=.58,metal=.9,detail=(.0028,12,3),edge=(.62,.60,.58),color2=(.27,.15,.10),var=.2),
      gold=dict(color=(.75,.52,.18),rough=.32,metal=1.,detail=(.0018,18,3),edge=(1.,.88,.52),color2=(.52,.32,.10)))
    for n,d in {**base,**k}.items():
        d={**base.get(n,{}),**d}; s.mat(n,d['color'],d.get('rough',.7),d.get('metal',0.),d.get('emis'),d.get('detail',(0,1,0)),d.get('edge'),d.get('dirt',(.35,.28,.28)),d.get('var',.14),d.get('color2'))

def ribs(s,J,mat,q=1.,n=6,bone='chest'):
    sy=J['upperarm.l'][1];c=J['chest'][2]
    for i in range(9): s.ell([0,sy+.01-.055*i*q,c-.075*q],[.022*q,.020*q,.026*q],'chest' if i<5 else 'spine',mat,k=.012).cone([0,sy+.01-.055*i*q,c-.09*q],[0,sy-.01-.055*i*q,c-.135*q],.012*q,'chest' if i<5 else 'spine',mat,k=.01)
    for i in range(n):
        y=sy-.045*q-.047*i*q; w=(.105+.050*np.sin((i+1.2)/n*2.6))*q; d=(.088+.026*np.sin((i+1)/n*2.6))*q
        for m in (1,-1): s.curve([A3(m*.012,y+.030*q,c-.075*q),A3(m*w*.80,y+.034*q,c-.055*q),A3(m*w,y,c+.015*q),A3(m*w*.62,y-.020*q,c+d*.92),A3(m*.018,y-.012*q+.010*i*q,c+d)],.0125*q,.0095*q,bone,mat,n=9,k=.005)
    s.box([0,sy-.13*q,c+.108*q],[.020*q,.10*q,.010*q],bone,mat,rnd=.008,k=.012)

def husk():
    J=joints(H=.84,torso=.56,sh=.185,arm=.30,fore=.29,hipw=.095,neck=.095,lean=.05);J,p,o=rig(J,False,True);s=Sculpt(o)
    pal(s,flesh=dict(color=(.40,.36,.38),rough=.62,detail=(.0034,30,1),color2=(.30,.20,.24),dirt=(.24,.12,.14),edge=(.58,.50,.48)),emb=dict(color=(.3,.08,.02),rough=.6,emis=(1.,.36,.08)),cloth=dict(color=(.24,.18,.15),rough=.95,detail=(.010,34,2),color2=(.13,.09,.08)))
    flesh(s,J,'flesh',bulk=.72,arm=.60,leg=.62,chest=1.04,waist=.80); ribs(s,J,'flesh',q=.86); sy=J['upperarm.l'][1];c=J['chest'][2]
    s.ell([0,sy-.18,c+.085],[.060,.090,.075],None,'dark',op=1,k=.014).ell([0,sy-.18,c+.045],[.050,.075,.040],'chest','emb',k=.006)
    ribs(s,J,'bone',q=.88,n=5)
    y=J['head'][1];z=J['head'][2]; s.cap([0,sy-.01,c],[0,y+.05,z],.045,.040,'head','flesh',k=.04); skull(s,y+.01,z,'flesh','dark','emb','tooth',q=1.04,jaw=.045,sock=1.15)
    for sd,m in (('l',1),('r',-1)):
        claws(s,J,sd,m,'flesh','horn',q=1.05,L=1.15); h=J[f'hand.{sd}'];s.cyl(h*.88+J[f'lowerarm.{sd}']*.12,.041,.026,f'lowerarm.{sd}','iron',R=rot(0,0,90),rnd=.006,k=.003)
        for i in range(3 if m>0 else 1): s.tor(h*.88+J[f'lowerarm.{sd}']*.12+A3(0,-.055-.042*i,0),.020,.0065,f'lowerarm.{sd}','iron',R=rot(90 if i%2 else 0,0,90),e=1.4,k=.0)
    s.tor([0,J['hips'][1]+.03,0],.118,.016,'hips','cloth',e=.80,k=.01)
    for b,z0 in (('skirtF',.10),('skirtB',-.10)): s.box([.01,.66,z0],[.085,.17,.009],b,'cloth',R=rot(-5 if z0>0 else 5,0,0),tx=-.6,rnd=.006,k=.01,wave=.016,wf=40)
    for x in (-.05,.0,.06): s.cone([x,.47,.11],[x+.01,.60,.11],.028,None,'cloth',op=1,k=.01).cone([x,.47,-.11],[x+.01,.60,-.11],.028,None,'cloth',op=1,k=.01)
    return s,J,p,o,dict(lo=(-1.05,-.02,-.30),hi=(1.05,1.80,.36),soft=SOFT)

def skel():
    J=joints(H=.88,torso=.56,sh=.195,arm=.28,fore=.26,hipw=.095,neck=.10);J,p,o=rig(J,False,True);s=Sculpt(o)
    pal(s,glow=dict(color=(.05,.2,.2),emis=(.30,1.,.85)),cloth=dict(color=(.20,.22,.25),rough=.95,detail=(.010,34,2),color2=(.10,.11,.14)))
    ribs(s,J,'bone',q=1.); sy=J['upperarm.l'][1];hy=J['hips'][1]
    s.ell([0,hy+.005,-.015],[.045,.055,.045],'hips','bone',k=.02)
    for i in range(4): s.ell([0,hy+.06+.05*i,-.035],[.026,.021,.028],'spine','bone',k=.012)
    for sd,m in (('l',1),('r',-1)):
        s.ell([m*.075,hy+.035,-.010],[.070,.062,.035],'hips','bone',R=rot(0,m*25,m*20),k=.02).ell([m*.082,hy+.030,.012],[.034,.030,.030],None,'dark',op=1,k=.01)
        a=J[f'upperarm.{sd}'];l=J[f'lowerarm.{sd}'];h=J[f'hand.{sd}'];u=J[f'upperleg.{sd}'];k_=J[f'lowerleg.{sd}'];f=J[f'foot.{sd}'];t=J[f'toes.{sd}']
        s.curve([[m*.02,sy-.02,.09],[m*.10,sy+.015,.085],[m*(a[0]*m-.01),sy+.018,.01]],.013,.014,'chest','bone',n=6,k=.01).ell([m*.115,sy-.075,-.095],[.055,.080,.014],'chest','bone',R=rot(8,0,m*14),k=.01)
        def lb(a,b,r,bn,n2=1):
            s.cap(a,b,r*.62,r*.58,bn,'bone',k=.012).sph(a,r*1.18,bn,'bone',k=.018).ell(b,[r*1.15,r*1.0,r*1.15],bn,'bone',k=.018)
        lb(a,l,.028,f'upperarm.{sd}'); lb(l+A3(0,.012,0),h+A3(0,.008,.008),.019,f'lowerarm.{sd}');lb(l+A3(0,-.012,0),h+A3(0,-.008,-.008),.017,f'lowerarm.{sd}')
        hand(s,J,sd,m,'bone',scale=.92,k=.003)
        lb(u,k_,.036,f'upperleg.{sd}');lb(k_+A3(0,-.01,.0),f,.031,f'lowerleg.{sd}');lb(k_+A3(m*.024,-.03,-.012),f+A3(m*.018,0,0),.015,f'lowerleg.{sd}');s.ell(k_+A3(0,.0,.035),[.026,.028,.016],f'lowerleg.{sd}','bone',k=.008)
        s.ell(f+A3(0,-.045,-.035),[.030,.028,.040],f'foot.{sd}','bone',k=.015)
        for i in range(4): x=(i-1.5)*.020; s.cap(f+A3(x*.5,-.030,.01),t+A3(x*1.3,.004,-.01),.012,.010,f'foot.{sd}','bone',k=.006).cap(t+A3(x*1.3,.004,-.005),t+A3(x*1.5,-.004,.052),.0105,.008,f'toes.{sd}','bone',k=.004)
        # corroded armour
        s.ell(a+A3(m*.040,.028,0),[.085,.080,.100],f'upperarm.{sd}','iron',k=.004,shell=.006,cut=.004).tor(a+A3(m*.040,.034,0),.092,.009,f'upperarm.{sd}','iron',e=1.12,k=.004)
        for i in range(3): s.cone(a+A3(m*(.02+.035*i),.098-.012*i,0),a+A3(m*(.035+.06*i),.160-.02*i,0),.016,f'upperarm.{sd}','iron',k=.006)
        s.cap(k_*.82+f*.18+A3(0,0,.014),f*.86+k_*.14+A3(0,0,.012),.050,.042,f'lowerleg.{sd}','iron',k=.004)
    y=J['head'][1];z=J['head'][2]; s.cap([0,sy,-.055],[0,y+.03,-.03],.022,.024,'head','bone',k=.012); skull(s,y,z,'bone','dark','glow','tooth',q=1.12,jaw=.018)
    s.ell([0,y+.155,z-.014],[.112,.095,.128],'head','iron',k=.003,shell=.006,cut=-.005).tor([0,y+.152,z-.014],.113,.011,'head','iron',e=1.14,k=.004).box([0,y+.115,z+.126],[.011,.055,.009],'head','iron',rnd=.004,k=.004).box([0,y+.225,z-.02],[.008,.045,.115],'head','iron',rnd=.004,k=.006)
    for m in (1,-1): s.curve([A3(m*.095,y+.165,z),A3(m*.170,y+.185,z+.01),A3(m*.205,y+.265,z+.04)],.024,.004,'head','horn',n=7,ridges=.05,k=.005)
    s.tor([0,hy+.055,-.005],.092,.017,'hips','cloth',e=.75,k=.008)
    for b,z0 in (('skirtF',.075),('skirtB',-.085)): s.box([0,.70,z0],[.070,.21,.008],b,'cloth',R=rot(-4 if z0>0 else 4,0,0),tx=-.5,rnd=.006,k=.01,wave=.014,wf=44)
    return s,J,p,o,dict(lo=(-.95,-.02,-.24),hi=(.95,1.90,.28),soft={**SOFT,'bone':.010})

def imp():
    J=joints(H=.60,torso=.42,sh=.165,arm=.24,fore=.23,hipw=.085,neck=.10,lean=.06);J,p,o=rig(J,False,False);wings(None,J,p,o,0,0,span=.62)
    J['tail1']=A3(0,.60,-.09);p['tail1']='hips';o.append('tail1');J['tail2']=A3(0,.44,-.30);p['tail2']='tail1';o.append('tail2');s=Sculpt(o)
    pal(s,flesh=dict(color=(.60,.13,.07),rough=.55,detail=(.0026,34,1),color2=(.30,.05,.06),dirt=(.25,.08,.10),edge=(.85,.36,.20)),emb=dict(color=(.4,.2,.02),emis=(1.,.72,.20)),wing=dict(color=(.32,.07,.06),rough=.6,detail=(.004,30,1),color2=(.55,.16,.06)))
    flesh(s,J,'flesh',bulk=.70,arm=.62,leg=.66,belly=.22); demonhead(s,J,'flesh','horn','tooth','emb','dark',q=1.28,horns='up',jaw=.022)
    for sd,m in (('l',1),('r',-1)): claws(s,J,sd,m,'flesh','horn',q=1.0)
    wingmesh(s,J,'wing','horn',span=.62)
    s.curve([[0,.60,-.07],[0,.50,-.20],[0,.42,-.33],[0,.50,-.46],[0,.62,-.50]],.030,.010,['tail1','tail1','tail2','tail2','tail2'],'flesh',n=10,k=.012).cone([0,.60,-.50],[0,.74,-.50],.034,'tail2','horn',k=.004)
    for i in range(5): s.cone([0,1.02-.07*i,-.085],[0,1.05-.07*i,-.150],.016,'chest' if i<3 else 'spine','horn',k=.008)
    s.tor([0,.625,0],.100,.018,'hips','horn',e=.8,k=.006)
    return s,J,p,o,dict(lo=(-.92,-.02,-.60),hi=(.92,1.62,.36),soft=SOFT)

def hexer():
    J=joints(H=.88,torso=.56,sh=.185,arm=.27,fore=.25,hipw=.10,neck=.10,lean=.03);J,p,o=rig(J,True,True);s=Sculpt(o);sy=J['upperarm.l'][1]
    pal(s,robe=dict(color=(.30,.08,.10),rough=.9,detail=(.012,32,2),color2=(.14,.03,.06),dirt=(.28,.14,.18),var=.18),glow=dict(color=(.2,.05,.2),emis=(1.,.30,.62)),flesh=dict(color=(.32,.28,.30),rough=.6,detail=(.005,40,1)),cloth=dict(color=(.13,.10,.12),rough=.95,detail=(.010,36,2)))
    robe(s,J,'robe',r1=.160); s.ell([0,1.10,0],[.130,.16,.105],'spine','robe',k=.06).ell([0,1.30,0],[.165,.16,.120],'chest','robe',k=.06)
    s.box([0,.62,.185],[.055,.40,.010],'skirtF','cloth',R=rot(-3.5,0,0),tx=-.3,rnd=.007,k=.006,wave=.01,wf=50)
    for y in (.40,.60,.80): s.cyl([0,y,.215-.05*y],.026,.005,'skirtF','bone',R=rot(86,0,0),k=.002)
    s.tor([0,1.0,.004],.140,.022,'hips','cloth',e=.84,k=.008)
    for i in range(5): a=np.radians(-60+30*i); s.sph([.150*np.sin(a),.955,.130*np.cos(a)],.026,'hips','bone',k=.004)
    s.cyl([0,sy-.01,0],.195,.050,'chest','cloth',e=.80,taper=-6.,rnd=.015,k=.04)
    for i in range(9): a=np.radians(-100+25*i); s.cone([.20*np.sin(a),sy-.045,.165*np.cos(a)],[.235*np.sin(a),sy-.150,.195*np.cos(a)],.017,'chest','bone',k=.004)
    for sd,m in (('l',1),('r',-1)): sleeve(s,J,sd,m,'robe'); hand(s,J,sd,m,'flesh',claw='horn'); s.ell(J[f'upperarm.{sd}']+A3(m*.045,.02,0),[.10,.062,.11],f'upperarm.{sd}','cloth',k=.04)
    y=J['head'][1];z=J['head'][2]; s.ell([0,y+.10,z-.03],[.128,.150,.135],'head','robe',k=.03).ell([0,y+.0,z-.01],[.13,.08,.12],'head','robe',k=.05).ell([0,y+.08,z+.12],[.085,.115,.10],None,'dark',op=1,k=.015)
    skull(s,y+.015,z+.045,'bone','dark','glow',None,q=1.02,jaw=.0,long=.045)
    for m in (1,-1): s.curve([A3(m*.05,y+.18,z+.04),A3(m*.145,y+.27,z-.0),A3(m*.225,y+.24,z-.05),A3(m*.255,y+.13,z-.03),A3(m*.225,y+.06,z+.04)],.030,.006,'head','horn',n=13,ridges=.07,k=.005)
    capesheet(s,sy-.02,'robe',.15,.27,.12,z0=-.13,lean=7,wave=.04,tat=7,seed=9)
    return s,J,p,o,dict(lo=(-.92,-.02,-.42),hi=(.92,1.95,.36),soft=SOFT)

def brute():
    J=joints(H=.92,torso=.78,sh=.36,arm=.36,fore=.34,hipw=.165,neck=.05,lean=.12);J,p,o=rig(J,False,True);s=Sculpt(o);sy=J['upperarm.l'][1]
    pal(s,flesh=dict(color=(.42,.20,.16),rough=.56,detail=(.0038,18,1),color2=(.24,.10,.11),dirt=(.24,.10,.10),edge=(.66,.38,.28)),emb=dict(color=(.4,.1,.02),emis=(1.,.42,.08)),cloth=dict(color=(.17,.12,.10),rough=.95,detail=(.012,28,2)))
    flesh(s,J,'flesh',bulk=1.62,arm=1.66,leg=1.42,belly=.35,chest=1.06); demonhead(s,J,'flesh','horn','tooth','emb','dark',q=1.16,horns='bull',jaw=.03)
    for i in range(6): s.cone([0,sy+.05-.10*i,-.20-.01*i],[0,sy+.13-.10*i,-.34],.034,'chest' if i<4 else 'spine','horn',k=.016)
    for sd,m in (('l',1),('r',-1)):
        hand(s,J,sd,m,'flesh',claw='horn',scale=1.75,k=.016); l=J[f'lowerarm.{sd}'];h=J[f'hand.{sd}'];a=J[f'upperarm.{sd}']
        s.cap(l*.72+h*.28,h*.94+l*.06,.088,.066,f'lowerarm.{sd}','iron',k=.006)
        for i in range(3): s.tor(l*(.66-.22*i)+h*(.34+.22*i),.090-.008*i,.012,f'lowerarm.{sd}','iron',R=rot(0,0,90),k=.004).cone(l*(.66-.22*i)+h*(.34+.22*i)+A3(0,.07,0),l*(.66-.22*i)+h*(.34+.22*i)+A3(0,.165,0),.022,f'lowerarm.{sd}','iron',k=.006)
        f=J[f'foot.{sd}'];s.tor(f+A3(0,.02,0),.070,.022,f'lowerleg.{sd}','iron',k=.004)
    a=J['upperarm.l'];s.ell(a+A3(.05,.05,0),[.165,.150,.180],'upperarm.l','iron',k=.006,shell=.010,cut=-.02).tor(a+A3(.05,.032,0),.170,.016,'upperarm.l','iron',e=1.08,k=.005)
    for x,z in ((.02,.0),(.10,.08),(.10,-.08),(.15,.0)): s.cone(a+A3(x,.15,z),a+A3(x*1.9,.33,z*1.8),.030,'upperarm.l','horn',k=.01)
    s.cap([-.30,sy+.02,.13],[.24,1.10,.20],.026,.026,'chest','cloth',flat=.5,k=.01).tor([0,.99,.02],.245,.036,'hips','cloth',e=.86,k=.01).cyl([0,.99,.235],.066,.020,'hips','iron',R=rot(88,0,0),rnd=.01,k=.005)
    skull(s,.955,.20,'bone','dark','dark',None,q=.62,bone='hips',jaw=0)
    for b,z0 in (('skirtF',.215),('skirtB',-.185)): s.box([0,.70,z0],[.150,.25,.014],b,'cloth',R=rot(-4 if z0>0 else 4,0,0),tx=-.6,rnd=.01,k=.02,wave=.022,wf=28)
    return s,J,p,o,dict(lo=(-1.42,-.02,-.44),hi=(1.42,2.26,.50),soft=SOFT)

HB=['root','hips','spine','chest','neck','head','jaw','tail1','tail2']+[f'{a}{i}.{s}' for a in ('fl','bl') for s in 'lr' for i in (1,2,3)]
HP={'root':None,'hips':'root','spine':'hips','chest':'spine','neck':'chest','head':'neck','jaw':'head','tail1':'hips','tail2':'tail1',**{f'fl1.{s}':'chest' for s in 'lr'},**{f'bl1.{s}':'hips' for s in 'lr'},**{f'{a}{i}.{s}':f'{a}{i-1}.{s}' for a in ('fl','bl') for s in 'lr' for i in (2,3)}}
def hound():
    J={k:np.array(v,float) for k,v in {'root':(0,0,0),'hips':(0,.66,-.36),'spine':(0,.70,-.12),'chest':(0,.73,.16),'neck':(0,.82,.38),'head':(0,.93,.56),'jaw':(0,.90,.60),'tail1':(0,.72,-.50),'tail2':(0,.66,-.76)}.items()}
    for sd,m in (('l',1),('r',-1)):
        for k,v in {'fl1':(.135,.68,.24),'fl2':(.140,.40,.19),'fl3':(.140,.11,.24),'bl1':(.115,.64,-.38),'bl2':(.125,.38,-.28),'bl3':(.125,.17,-.50)}.items(): J[f'{k}.{sd}']=np.array([m*v[0],v[1],v[2]])
    s=Sculpt(HB)
    pal(s,hide=dict(color=(.17,.12,.12),rough=.6,detail=(.0034,26,1),color2=(.33,.12,.09),dirt=(.2,.08,.08),edge=(.42,.28,.25)),emb=dict(color=(.4,.12,.02),emis=(1.,.44,.08)))
    s.ell([0,.70,.18],[.155,.185,.24],'chest','hide',k=.08).ell([0,.68,-.12],[.118,.135,.24],'spine','hide',k=.09).ell([0,.67,-.36],[.125,.140,.17],'hips','hide',k=.08)
    s.cap([0,.76,.30],[0,.92,.55],.110,.080,'neck','hide',k=.07).ell([0,.95,.60],[.080,.078,.110],'head','hide',k=.04).cap([0,.945,.66],[0,.915,.85],.054,.040,'head','hide',k=.03).cap([0,.895,.63],[0,.862,.81],.036,.027,'jaw','hide',k=.012)
    for m in (1,-1):
        s.cap([m*.018,1.000,.690],[m*.070,1.02,.62],.018,.014,'head','hide',k=.014).ell([m*.045,.978,.695],[.019,.0125,.014],'head','emb',R=rot(0,m*30,m*16),k=.001)
        s.cone([m*.062,1.00,.55],[m*.115,1.14,.47],.034,'head','hide',k=.02).curve([[m*.050,1.01,.57],[m*.12,1.08,.50],[m*.15,1.05,.38]],.022,.004,'head','horn',n=7,ridges=.05,k=.005)
        for i in range(5): z=.72+.030*i; x=m*(.040-.003*i); s.cone([x,.915,z],[x,.880-(.02 if i in(1,4) else 0),z+.004],.0085,'head','tooth',k=.002).cone([x*.85,.872,z-.012],[x*.85,.902,z-.008],.0075,'jaw','tooth',k=.002)
    s.ell([0,.893,.78],[.030,.012,.09],None,'dark',op=1,k=.004).ell([0,.90,.70],[.022,.010,.05],'jaw','emb',k=.004)
    for i in range(10): z=.50-.115*i; y=.985-.012*i-(.06 if i>2 else .02*i); s.cone([0,y-.07,z],[0,y+.075-.004*abs(i-4),z-.075],.026,('neck','neck','chest','chest','spine','spine','spine','hips','hips','hips')[i],'horn',k=.012)
    for i in range(4):
        for m in (1,-1): s.cap([m*.150,.70-.01*i,.20-.095*i],[m*.120,.58,.23-.095*i],.010,.007,'chest' if i<2 else 'spine','hide',k=.02).cap([m*.150-.0*m,.66,.155-.095*i],[m*.128,.60,.165-.095*i],.0075,.005,'chest' if i<2 else 'spine','emb',k=.004)
    s.curve([[0,.72,-.48],[0,.74,-.64],[0,.64,-.80],[0,.60,-.98]],.040,.012,['tail1','tail2','tail2'],'hide',n=9,k=.02).cone([0,.605,-.95],[0,.62,-1.10],.026,'tail2','emb',k=.01)
    for sd,m in (('l',1),('r',-1)):
        a,b,c=(J[f'fl{i}.{sd}'] for i in (1,2,3)); s.ell(a+A3(0,.0,0),[.062,.13,.095],f'fl1.{sd}','hide',k=.05).cap(a,b,.062,.040,f'fl1.{sd}','hide',k=.04).cap(b,c,.040,.027,f'fl2.{sd}','hide',k=.025).ell([c[0],.040,c[2]+.03],[.042,.036,.062],f'fl3.{sd}','hide',k=.025).cap(c,[c[0],.05,c[2]+.02],.027,.030,f'fl3.{sd}','hide',k=.02)
        for i in range(3): s.cone([c[0]+(i-1)*.024,.036,c[2]+.075],[c[0]+(i-1)*.030,.008,c[2]+.128],.013,f'fl3.{sd}','horn',k=.004)
        a,b,c=(J[f'bl{i}.{sd}'] for i in (1,2,3)); s.ell(a+A3(m*.01,-.05,.03),[.070,.155,.115],f'bl1.{sd}','hide',k=.05).cap(a,b,.075,.045,f'bl1.{sd}','hide',k=.04).cap(b,c,.040,.027,f'bl2.{sd}','hide',k=.02).cap(c,[c[0],.05,c[2]+.10],.028,.026,f'bl3.{sd}','hide',k=.02).ell([c[0],.036,c[2]+.13],[.038,.032,.055],f'bl3.{sd}','hide',k=.02)
        for i in range(3): s.cone([c[0]+(i-1)*.022,.032,c[2]+.17],[c[0]+(i-1)*.028,.007,c[2]+.215],.012,f'bl3.{sd}','horn',k=.004)
    return s,J,HP,HB,dict(lo=(-.30,-.02,-1.14),hi=(.30,1.22,.95),soft=SOFT)

def wraith(crown=False):
    J=joints(H=.92,torso=.56,sh=.19,arm=.31,fore=.30,hipw=.09,neck=.10,lean=.05);J,p,o=rig(J,False,True)
    for i,b in enumerate(('tail1','tail2','tail3')): J[b]=A3(0,.90-.28*i,-.02-.05*i);p[b]='hips' if i==0 else f'tail{i}';o.append(b)
    s=Sculpt(o);sy=J['upperarm.l'][1]
    pal(s,robe=dict(color=(.20,.27,.30),rough=.9,detail=(.013,30,2),color2=(.09,.12,.16),dirt=(.22,.28,.36),var=.2),glow=dict(color=(.1,.4,.4),emis=(.40,1.,.92)),bone=dict(color=(.60,.62,.60)))
    s.ell([0,1.30,0],[.165,.17,.115],'chest','robe',k=.06).ell([0,1.08,0],[.120,.17,.095],'spine','robe',k=.07)
    s.cap([0,.98,0],[0,.72,-.02],.135,.165,'tail1','robe',k=.09,flat=.8).cap([0,.70,-.02],[0,.44,-.06],.165,.150,'tail2','robe',k=.08,flat=.75).cap([0,.42,-.06],[0,.18,-.12],.150,.10,'tail3','robe',k=.08,flat=.6)
    r=np.random.RandomState(3)
    for i in range(12): a=np.radians(i*30);x,z=np.sin(a)*.15,np.cos(a)*.11-.08; L=r.uniform(.05,.40); s.cone([x*.8,.40,z],[x*1.25,.36-L,z*1.2-.05],.052,'tail3','robe',k=.03)
    for i in range(6): a=np.radians(i*60+15); s.cone([np.sin(a)*.17,.02,np.cos(a)*.13-.08],[np.sin(a)*.12,.42,np.cos(a)*.09-.06],.045,None,'dark',op=1,k=.012)
    s.sph([0,1.27,.085],.034,'chest','glow',k=.004); ribs(s,J,'bone',q=.78,n=5)
    y=J['head'][1];z=J['head'][2]; s.ell([0,y+.10,z-.03],[.132,.165,.140],'head','robe',k=.03).cone([0,y+.18,z-.06],[0,y+.27,z-.26],.085,'head','robe',k=.06).ell([0,y+.0,z-.01],[.135,.08,.12],'head','robe',k=.05).ell([0,y+.08,z+.12],[.090,.125,.105],None,'dark',op=1,k=.015); skull(s,y+.01,z+.022,'bone','dark','glow','tooth',q=.98,jaw=.035)
    for sd,m in (('l',1),('r',-1)):
        a=J[f'upperarm.{sd}'];l=J[f'lowerarm.{sd}'];h=J[f'hand.{sd}']; s.cap(a,l,.075,.070,f'upperarm.{sd}','robe',k=.05).cap(l,l*.45+h*.55,.070,.110,f'lowerarm.{sd}','robe',k=.05).cap(l*.4+h*.6,h+A3(m*.2,0,0),.090,.14,None,'dark',op=1,k=.01)
        for i in range(4): q=l*.5+h*.5+A3(0,-.06,(i-1.5)*.045); s.cone(q,q+A3(m*.05,-.14-.05*(i%2),0),.032,f'lowerarm.{sd}','robe',k=.02)
        s.cap(l,h,.026,.020,f'lowerarm.{sd}','bone',k=.01); claws(s,J,sd,m,'bone','bone',q=1.15,L=1.5)
    if crown:
        for i in range(9):
            a=np.radians(-80+20*i);d=A3(np.sin(a),np.cos(a),0);c=A3(0,y+.14,z-.10);s.cone(c+d*.10,c+d*(.40 if i%2==0 else .28),.020,'head','gold',k=.006)
        s.tor([0,y+.175,z-.015],.128,.014,'head','gold',R=rot(-8,0,0),e=1.05,k=.004).sph([0,y+.185,z+.125],.022,'head','glow',k=.003)
        for sd,m in (('l',1),('r',-1)): s.ell(J[f'upperarm.{sd}']+A3(m*.05,.03,0),[.10,.075,.11],f'upperarm.{sd}','gold',k=.008,shell=.006,cut=-.01).cone(J[f'upperarm.{sd}']+A3(m*.06,.08,0),J[f'upperarm.{sd}']+A3(m*.16,.30,-.05),.028,f'upperarm.{sd}','gold',k=.012)
    return s,J,p,o,dict(lo=(-1.08,-.06,-.40),hi=(1.08,2.10 if crown else 1.92,.32),soft=SOFT)
# ---- guardians
def ferryman():
    s,J,p,o,x=hexer.__wrapped__() if hasattr(hexer,'__wrapped__') else hexer(); sy=J['upperarm.l'][1];y=J['head'][1];z=J['head'][2]
    for n,c,c2 in (('robe',(.16,.22,.23),(.07,.10,.12)),('cloth',(.10,.13,.14),(.05,.07,.08)),('glow',None,None)):
        m=s.ml[s.mats[n]]
        if c: m['c']=np.array(c);m['c2']=np.array(c2)
        else: m['e']=np.array((.30,1.,.82));m['c']=np.array((.05,.3,.25))
    for sd,m in (('l',1),('r',-1)):   # antlers
        B=lambda *q:[A3(m*a,y+b,z+c) for a,b,c in q]
        s.curve(B((.06,.20,-.02),(.16,.33,-.06),(.21,.48,-.05),(.30,.62,-.02)),.026,.006,'head','bone',n=9,k=.006).curve(B((.16,.33,-.06),(.28,.37,.0),(.36,.46,.02)),.018,.005,'head','bone',n=6,k=.006).curve(B((.20,.46,-.05),(.14,.58,.0),(.15,.66,.03)),.015,.004,'head','bone',n=5,k=.006)
        a=J[f'upperarm.{sd}'];s.ell(a+A3(m*.05,.04,0),[.12,.085,.13],f'upperarm.{sd}','bone',k=.02)
        for i in range(3): s.cone(a+A3(m*(.02+.04*i),.10-.01*i,.03*(i-1)),a+A3(m*(.05+.09*i),.24-.03*i,.05*(i-1)),.022,f'upperarm.{sd}','bone',k=.01)
    # soul lantern at the belt
    s.cyl([-.20,.86,.06],.045,.060,'hips','iron',rnd=.01,k=.004,shell=.005).sph([-.20,.86,.06],.036,'hips','glow',k=.002).cone([-.20,.92,.06],[-.20,.975,.06],.052,'hips','iron',k=.003).tor([-.20,.99,.06],.018,.005,'hips','iron',R=rot(90,0,0),k=.002)
    x['hi']=(.95,2.30,.40);return s,J,p,o,x
def glutton():
    J=joints(H=.72,torso=.86,sh=.42,arm=.36,fore=.33,hipw=.22,neck=.06,lean=.08);J,p,o=rig(J,False,True);s=Sculpt(o);sy=J['upperarm.l'][1]
    pal(s,flesh=dict(color=(.42,.44,.24),rough=.42,detail=(.0055,16,0),color2=(.46,.28,.24),dirt=(.22,.16,.10),edge=(.62,.60,.38),var=.2),emb=dict(color=(.3,.5,.05),emis=(.62,1.,.16)),gum=dict(color=(.50,.10,.12),rough=.3,detail=(.006,30,0),color2=(.28,.04,.08)),cloth=dict(color=(.18,.14,.08),rough=.95,detail=(.012,28,2)))
    flesh(s,J,'flesh',bulk=1.75,arm=1.75,leg=1.60,belly=0,chest=1.05,det=False)
    s.ell([0,1.08,.16],[.52,.46,.44],'spine','flesh',k=.12).ell([0,.86,.18],[.47,.28,.40],'hips','flesh',k=.12)
    for m in (1,-1): s.ell([m*.19,1.42,.24],[.20,.13,.14],'chest','flesh',k=.06).ell([m*.42,1.0,.0],[.14,.22,.22],'spine','flesh',k=.10)
    # the belly maw
    s.ell([0,1.06,.60],[.345,.155,.22],None,'gum',op=1,k=.03).tor([0,1.06,.545],.335,.040,'spine','gum',R=rot(80,0,0),e=.50,k=.03).ell([0,1.0,.42],[.22,.05,.20],'spine','gum',k=.02).sph([0,1.08,.30],.09,'spine','emb',k=.01)
    for i in range(13):
        a=np.pi*(i/12);px=.30*np.cos(a); py=.138*np.sin(a); L=.11 if i%2 else .075
        s.cone([px,1.06+py,.575-abs(px)*.16],[px*.92,1.06+py-L,.625-abs(px)*.2],.024,'spine','tooth',k=.004).cone([px,1.06-py,.575-abs(px)*.16],[px*.92,1.06-py+L*.8,.630-abs(px)*.2],.022,'spine','tooth',k=.004)
    demonhead(s,J,'flesh','horn','tooth','emb','dark',q=1.05,horns='bull',jaw=.02); y=J['head'][1]; s.ell([0,y-.06,J['head'][2]+.02],[.17,.10,.15],'head','flesh',k=.06)
    r=np.random.RandomState(5)
    for i in range(22): a,b=r.uniform(-2.6,2.6),r.uniform(.8,1.6); s.sph([(.47-.34*abs(b-1.1))*np.sin(a),b,.10+(.36-.2*abs(b-1.1))*np.cos(a)],r.uniform(.022,.050),'spine','flesh' if i%3 else 'emb',k=.03)
    for sd,m in (('l',1),('r',-1)): hand(s,J,sd,m,'flesh',claw='horn',scale=1.85,k=.02);l=J[f'lowerarm.{sd}'];h=J[f'hand.{sd}'];s.cyl(l*.25+h*.75,.078,.05,f'lowerarm.{sd}','iron',R=rot(0,0,90),rnd=.01,k=.004);s.tor(J[f'foot.{sd}']+A3(0,.03,0),.085,.024,f'lowerleg.{sd}','iron',k=.004)
    s.curve([[-.40,1.52,.10],[-.14,1.40,.42],[.20,1.42,.40],[.44,1.52,.06]],.024,.024,'chest','iron',n=16,ridges=.35,k=.002)
    for x in (-.16,.02,.2): skull(s,1.32,.50-abs(x)*.25,'bone','dark','dark',None,q=.55,bone='chest',jaw=0) if x==.02 else None
    for b,z0 in (('skirtF',.44),('skirtB',-.26)): s.box([0,.56,z0],[.26,.22,.015],b,'cloth',R=rot(-4 if z0>0 else 4,0,0),tx=-.5,rnd=.01,k=.02,wave=.025,wf=22)
    return s,J,p,o,dict(lo=(-1.45,-.02,-.50),hi=(1.45,2.14,.86),soft={**SOFT,'gum':.03,'flesh':.05})
def hoarder():
    s,J,p,o,x=brute(); sy=J['upperarm.l'][1]
    s.ml[s.mats['flesh']].update(c=np.array((.24,.17,.13)),c2=np.array((.13,.09,.09)));s.ml[s.mats['emb']].update(e=np.array((1.,.78,.22)),c=np.array((.5,.35,.05)));s.ml[s.mats['iron']].update(c=np.array((.75,.52,.18)),c2=np.array((.50,.30,.10)),edge=np.array((1,.88,.52)),r=.30,m=1.)
    s.ml[s.mats['cloth']].update(c=np.array((.30,.06,.16)),c2=np.array((.16,.02,.08)))
    s.ell([0,1.50,.035],[.330,.27,.255],'chest','gold',k=.01).box([0,1.46,.285],[.02,.18,.03],'chest','gold',R=rot(-6,0,0),rnd=.01,k=.05).sph([0,1.56,.285],.055,'chest','emb',k=.006).tor([0,1.56,.275],.075,.014,'chest','gold',R=rot(80,0,0),k=.004)
    for i,(y,r) in enumerate(((1.24,.265),(1.16,.275),(1.08,.285))): s.cyl([0,y,.03],r,.050,'spine','gold',e=.92,taper=-1.2,rnd=.01,k=.004)
    a=J['upperarm.r'];s.ell(a+A3(-.05,.05,0),[.165,.150,.180],'upperarm.r','gold',k=.006,shell=.010,cut=-.02).tor(a+A3(-.05,.032,0),.170,.016,'upperarm.r','gold',e=1.08,k=.005)
    for x_,z in ((.02,0),(.10,.08),(.10,-.08)): s.cone(a+A3(-x_,.15,z),a+A3(-x_*1.9,.30,z*1.8),.030,'upperarm.r','gold',k=.01)
    y=J['head'][1];z=J['head'][2];s.tor([0,y+.150,z],.108,.018,'head','gold',e=1.1,k=.004)
    for i in range(9): a=np.radians(i*40);s.cone([.108*np.sin(a),y+.155,z+.118*np.cos(a)],[.135*np.sin(a),y+.27+.04*(i%2==0),z+.146*np.cos(a)],.020,'head','gold',k=.006)
    s.curve([[-.30,1.72,.02],[-.16,1.50,.30],[.16,1.50,.30],[.30,1.72,.02]],.020,.020,'chest','gold',n=18,ridges=.4,k=.002)
    for sd,m in (('l',1),('r',-1)):
        k_=J[f'lowerleg.{sd}'];f=J[f'foot.{sd}'];s.cap(k_*.85+f*.15,f+A3(0,.05,0),.098,.080,f'lowerleg.{sd}','gold',k=.006).ell(k_+A3(0,.02,.05),[.08,.085,.07],f'lowerleg.{sd}','gold',k=.006)
    return s,J,p,o,x
def queen():
    s,J,p,o,x=wraith(True)
    s.ml[s.mats['robe']].update(c=np.array((.30,.17,.42)),c2=np.array((.12,.06,.22)));s.ml[s.mats['glow']].update(e=np.array((.55,1.,.35)),c=np.array((.2,.4,.1)));s.ml[s.mats['gold']].update(c=np.array((.52,.50,.60)),c2=np.array((.30,.26,.40)),edge=np.array((.9,.9,1.)))
    sy=J['upperarm.l'][1]
    for sd,m in (('l',1),('r',-1)):   # second pair of arms, folded forward on the chest
        a=A3(m*.13,sy-.15,.02);e=a+A3(m*.20,-.13,.12);h=e+A3(-m*.12,.13,.20);s.cap(a,e,.040,.030,'chest','robe',k=.03).cap(e,h,.024,.018,'chest','bone',k=.02).ell(h,[.030,.040,.018],'chest','bone',k=.01)
        for i in range(4): s.cone(h+A3((i-1.5)*.016,.02,0),h+A3((i-1.5)*.034,.15,.02),.0095,'chest','bone',k=.006)
    return s,J,p,o,x
def butcher():
    J=joints(H=1.0,torso=.76,sh=.345,arm=.37,fore=.35,hipw=.15,neck=.09,lean=.08);J,p,o=rig(J,False,True);wings(None,J,p,o,0,0,span=1.22,up=.55);s=Sculpt(o);sy=J['upperarm.l'][1]
    pal(s,flesh=dict(color=(.36,.075,.055),rough=.48,detail=(.0040,17,1),color2=(.12,.035,.045),dirt=(.2,.05,.05),edge=(.72,.26,.14)),emb=dict(color=(.5,.15,.02),emis=(1.,.46,.07)),cloth=dict(color=(.12,.07,.07),rough=.95,detail=(.012,28,2)),wing=dict(color=(.17,.045,.045),rough=.55,detail=(.005,22,1),color2=(.42,.10,.05)))
    flesh(s,J,'flesh',bulk=1.50,arm=1.52,leg=1.30,chest=1.10,waist=.92); demonhead(s,J,'flesh','horn','tooth','emb','dark',q=1.28,horns='lord',jaw=.035)
    # molten seams
    for m in (1,-1):
        s.curve([[m*.03,sy-.12,.245],[m*.12,sy-.17,.245],[m*.20,sy-.10,.19]],.011,.006,'chest','emb',n=6,k=.004).curve([[m*.02,sy-.22,.225],[m*.07,sy-.32,.19],[m*.03,sy-.42,.165]],.010,.006,'spine','emb',n=6,k=.004)
        a=J['upperarm.l']*A3(m,1,1);l=J['lowerarm.l']*A3(m,1,1);h=J['hand.l']*A3(m,1,1);sd='l' if m>0 else 'r'
        s.curve([a+A3(m*.06,.10,.06),a*.5+l*.5+A3(0,.055,.055),l*.9+a*.1+A3(0,.02,.055)],.010,.005,f'upperarm.{sd}','emb',n=6,k=.004)
        s.cap(l*.70+h*.30,h*.95+l*.05,.082,.062,f'lowerarm.{sd}','iron',k=.006)
        for i in range(3): q=l*(.62-.2*i)+h*(.38+.2*i); s.tor(q,.086-.008*i,.012,f'lowerarm.{sd}','iron',R=rot(0,0,90),k=.004).cone(q+A3(0,.065,0),q+A3(-m*.03,.17,0),.022,f'lowerarm.{sd}','horn',k=.006)
        hand(s,J,sd,m,'flesh',claw='horn',scale=1.66,k=.016)
        s.ell(a+A3(m*.045,.045,0),[.150,.120,.160],f'upperarm.{sd}','iron',k=.006,shell=.009,cut=-.02)
        for i in range(4): s.cone(a+A3(m*(.0+.04*i),.15-.012*i,(i%2-.5)*.09),a+A3(m*(.03+.08*i),.33-.03*i,(i%2-.5)*.16),.028,f'upperarm.{sd}','horn',k=.01)
        f=J[f'foot.{sd}'];k_=J[f'lowerleg.{sd}'];s.cap(k_*.8+f*.2+A3(0,0,.01),f+A3(0,.03,0),.080,.066,f'lowerleg.{sd}','iron',k=.006).cone(k_+A3(0,.0,.05),k_+A3(0,.11,.15),.040,f'lowerleg.{sd}','horn',k=.012)
    for i in range(7): s.cone([0,sy+.08-.10*i,-.17],[0,sy+.15-.10*i,-.32],.032,'chest' if i<4 else 'spine','horn',k=.014)
    s.tor([0,1.08,.01],.215,.032,'hips','cloth',e=.84,k=.01); skull(s,1.02,.17,'bone','dark','emb',None,q=.72,bone='hips',jaw=0)
    for m in (1,-1): skull(s,1.03,.12,'bone','dark','dark',None,q=.50,bone='hips',jaw=0) if False else s.sph([m*.15,1.03,.14],.045,'hips','bone',k=.01)
    for b,z0 in (('skirtF',.19),('skirtB',-.17)): s.box([0,.74,z0],[.125,.30,.014],b,'cloth',R=rot(-4 if z0>0 else 4,0,0),tx=-.4,rnd=.01,k=.02,wave=.022,wf=28)
    wingmesh(s,J,'wing','horn',span=1.22)
    return s,J,p,o,dict(lo=(-1.55,-.02,-.62),hi=(1.55,2.62,.48),soft=SOFT)
def knightbody(s,J,o,A,B,glow,bulk=1.12,wide=1.):
    """dark plate used by the last two guardians: A plate, B trim"""
    sy=J['upperarm.l'][1];H=J['hips'][1];T=sy-H
    s.ell([0,H+.04,0],[.17*bulk,.13,.125*bulk],'hips',A,k=.04).ell([0,H+T*.35,0],[.15*bulk,T*.3,.115*bulk],'spine',A,k=.05).ell([0,H+T*.74,.01],[.215*bulk,T*.36,.155*bulk],'chest',A,k=.03)
    s.box([0,H+T*.72,.158*bulk],[.014,.15,.03],'chest',B,R=rot(-6,0,0),rnd=.01,k=.03).tor([0,H+T*.42,.004],.170*bulk,.013,'chest',B,e=.80,k=.004).sph([0,H+T*.84,.168*bulk],.030,'chest',glow,k=.004)
    for m in (1,-1):
        for i in range(4): s.curve([[m*.02,H+T*(.60+.09*i),.165*bulk],[m*.11,H+T*(.66+.09*i),.14*bulk],[m*.19*bulk,H+T*(.72+.08*i),.06]],.009,.004,'chest',B,n=6,k=.004)
    s.tor([0,sy+.03,0],.120,.024,'chest',A,e=.95,k=.012)
    for i in range(3): s.cyl([0,H+.03-.06*i,0],(.175+.018*i)*bulk,.042,'hips',A,e=.84,taper=-1.8,rnd=.008,k=.003)
    s.tor([0,H+.085,.0],.168*bulk,.018,'hips',B,e=.84,k=.004)
    for sd,m in (('l',1),('r',-1)):
        a=J[f'upperarm.{sd}'];l=J[f'lowerarm.{sd}'];h=J[f'hand.{sd}'];u=J[f'upperleg.{sd}'];k_=J[f'lowerleg.{sd}'];f=J[f'foot.{sd}'];t=J[f'toes.{sd}'];q=bulk
        s.cap(a,l,.072*q,.060*q,f'upperarm.{sd}',A,k=.02).ell(l,[.060*q,.070*q,.074*q],f'lowerarm.{sd}',A,k=.006).cap(l*.78+h*.22,h,.074*q,.056*q,f'lowerarm.{sd}',A,k=.006).cone(l+A3(0,0,-.05),l+A3(m*.02,.02,-.18),.040*q,f'lowerarm.{sd}',B,k=.012).tor(l*.78+h*.22,.073*q,.010,f'lowerarm.{sd}',B,R=rot(0,0,90),k=.003)
        hand(s,J,sd,m,A,scale=1.3*q)
        s.cap(u,k_,.105*q,.080*q,f'upperleg.{sd}',A,k=.02).ell(k_+A3(0,.005,.03),[.074*q,.080*q,.074*q],f'lowerleg.{sd}',A,k=.006).cone(k_+A3(0,.03,.08),k_+A3(0,.15,.14),.034*q,f'lowerleg.{sd}',B,k=.012).cap(k_*.84+f*.16+A3(0,0,.008),f+A3(0,.02,.004),.084*q,.064*q,f'lowerleg.{sd}',A,k=.006).tor(k_*.86+f*.14,.082*q,.009,f'lowerleg.{sd}',B,k=.003)
        for i in range(4): s.ell(f+A3(0,-.032-.006*i,.015+.046*i),[.064-.003*i,.048-.005*i,.055],f'foot.{sd}',A,k=.005)
        s.cone(t+A3(0,.0,.02),t+A3(0,.0,.16),.044,f'toes.{sd}',A,k=.01)
        for i,(dx,r,dy) in enumerate(((.045,.165*wide,.045),(.105,.140*wide,.015),(.155,.115*wide,-.008))): s.ell(a+A3(m*dx,dy,0),[r*.75,r*.88,r],f'upperarm.{sd}',A,k=.004).tor(a+A3(m*(dx+.04),dy-.004,0),r*.86,.010,f'upperarm.{sd}',B,R=rot(0,0,90),e=1.05,k=.003)
def oathless():
    J=joints(H=1.02,torso=.70,sh=.29,arm=.33,fore=.31,hipw=.14,neck=.12);J,p,o=rig(J,True,True);s=Sculpt(o);sy=J['upperarm.l'][1]
    pal(s,plate=dict(color=(.16,.20,.27),rough=.38,metal=1.,detail=(.0022,8,3),edge=(.66,.78,.92),color2=(.08,.10,.16)),trim=dict(color=(.42,.52,.62),rough=.3,metal=1.,detail=(.0015,20,3),edge=(.95,1.,1.)),ice=dict(color=(.55,.80,.95),rough=.12,detail=(.004,18,0),emis=(.10,.34,.52),color2=(.30,.60,.90)),glow=dict(color=(.2,.5,.7),emis=(.45,.88,1.)),cloth=dict(color=(.12,.17,.28),rough=.92,detail=(.012,28,2),color2=(.05,.08,.15)))
    knightbody(s,J,o,'plate','trim','glow',bulk=1.16,wide=1.18); y=J['head'][1];z=J['head'][2]
    s.ell([0,y+.115,z],[.115,.150,.135],'head','plate',k=.02).cone([0,y+.06,z+.08],[0,y+.02,z+.19],.075,'head','plate',k=.04).box([0,y+.125,z+.12],[.090,.010,.08],None,'dark',op=1,k=.004).box([0,y+.125,z+.075],[.085,.011,.02],'head','glow',k=.002).cap([0,y+.27,z-.02],[0,y+.05,z+.155],.012,.010,'head','trim',k=.01)
    r=np.random.RandomState(2)
    for i in range(7): a=np.radians(-72+24*i); s.cone([.095*np.sin(a),y+.20,z-.02],[.22*np.sin(a),y+.24+.24*np.cos(a),z-.05],.030,'head','ice',k=.004)
    for sd,m in (('l',1),('r',-1)):
        a=J[f'upperarm.{sd}']
        for i in range(8): q=a+A3(m*r.uniform(0,.12),.10,r.uniform(-.10,.10)); s.cone(q,q+A3(m*r.uniform(.02,.17),r.uniform(.14,.36),r.uniform(-.08,.08)),r.uniform(.022,.042),f'upperarm.{sd}','ice',k=.003)
        l=J[f'lowerarm.{sd}'];h=J[f'hand.{sd}']
        for i in range(4): q=l*(.7-.15*i)+h*(.3+.15*i)+A3(0,.05,-.02); s.cone(q,q+A3(-m*.05,.14-.02*i,-.04),.022,f'lowerarm.{sd}','ice',k=.003)
    s.box([0,.78,.20],[.105,.30,.013],'skirtF','cloth',R=rot(-3,0,0),tx=-.3,rnd=.01,k=.006,wave=.02,wf=34).box([0,.78,-.20],[.13,.30,.013],'skirtB','cloth',R=rot(4,0,0),tx=-.3,rnd=.01,k=.006)
    capesheet(s,sy,'cloth',.25,.44,.08,z0=-.20,lean=7,wave=.06,tat=10,seed=6)
    return s,J,p,o,dict(lo=(-1.12,-.02,-.55),hi=(1.12,2.42,.40),soft=SOFT)
def lucent():
    J=joints(H=1.06,torso=.68,sh=.27,arm=.33,fore=.31,hipw=.13,neck=.13);J,p,o=rig(J,False,True);sy=J['upperarm.l'][1]
    for i,(yy,b) in enumerate(((.02,'wingA'),(-.12,'wingB'))):
        for sd,m in (('l',1),('r',-1)): J[f'{b}.{sd}']=A3(m*.07,sy+yy,-.15);p[f'{b}.{sd}']='chest';o.append(f'{b}.{sd}');J[f'{b}2.{sd}']=A3(m*(.42 if i==0 else .36),sy+(.40 if i==0 else .02),-.24);p[f'{b}2.{sd}']=f'{b}.{sd}';o.append(f'{b}2.{sd}')
    s=Sculpt(o)
    pal(s,plate=dict(color=(.82,.80,.76),rough=.30,metal=.55,detail=(.0018,8,3),edge=(1,1,1),color2=(.62,.58,.56),dirt=(.42,.34,.30)),glow=dict(color=(1,.8,.5),emis=(1.,.86,.52)),feather=dict(color=(.86,.84,.82),rough=.8,detail=(.004,60,1),color2=(.40,.34,.38),dirt=(.4,.33,.35)),cloth=dict(color=(.56,.10,.14),rough=.9,detail=(.012,28,2),color2=(.32,.03,.08)),mask=dict(color=(.88,.70,.36),rough=.22,metal=1.,edge=(1,.95,.7)))
    knightbody(s,J,o,'plate','gold','glow',bulk=1.02,wide=1.0); y=J['head'][1];z=J['head'][2]
    s.ell([0,y+.11,z-.01],[.095,.125,.110],'head','mask',k=.02).ell([0,y+.075,z+.045],[.072,.095,.075],'head','mask',k=.03).cone([0,y+.11,z+.10],[0,y+.06,z+.135],.018,'head','mask',k=.015)
    for m in (1,-1): s.ell([m*.034,y+.108,z+.112],[.021,.008,.02],None,'dark',op=1,k=.003).ell([m*.034,y+.108,z+.098],[.020,.008,.010],'head','glow',k=.001).cap([m*.04,y+.05,z+.108],[m*.05,y-.06,z+.09],.007,.003,'head','glow',k=.002)
    s.curve([[0,y+.23,z-.02],[0,y+.16,z-.12],[0,y-.02,z-.15],[0,y-.18,z-.16]],.085,.03,'head','feather',n=8,k=.04)
    c=A3(0,y+.17,z-.14);s.tor(c,.235,.012,'head','gold',R=rot(88,0,0),k=.003).tor(c,.205,.006,'head','glow',R=rot(88,0,0),k=.002)
    for i in range(16): d=rot(0,0,i*22.5)@A3(0,1,0); s.cone(c+d*.235,c+d*(.40 if i%4==0 else .315 if i%2==0 else .285),.015,'head','gold',k=.004)
    for w,(nf,L,a0,a1,b) in enumerate(((10,.98,8,118,'wingA'),(8,.74,62,158,'wingB'))):
        for sd,m in (('l',1),('r',-1)):
            q=J[f'{b}.{sd}'];e=J[f'{b}2.{sd}'];s.cap(q,e,.040,.030,f'{b}.{sd}','feather',k=.03)
            for i in range(nf):
                t=i/(nf-1);ang=np.radians(a0+(a1-a0)*t);d=A3(m*np.sin(ang),np.cos(ang),-.10);d/=np.linalg.norm(d);o0=e if i<nf-3 else q*(.25*(i-nf+4))+e*(1-.25*(i-nf+4));LL=L*(1-.38*t)*(1 if i else .92);bn=f'{b}2.{sd}' if i<nf-3 else f'{b}.{sd}'
                R_=look(d); s.add(BOX,o0+d*LL*.52+A3(0,0,-.012*(i%2)),R_,[.074-.010*w,LL*.50,.0065,-.42/LL,0],bn,'feather',k=.004,rnd=.005,bz=-.10)
                s.add(BOX,o0+d*LL*.26+A3(0,0,.020+.008*(i%2)),R_,[.062,LL*.25,.0065,-.3/LL,0],bn,'feather',k=.004,rnd=.005)
            for i in range(5): s.ell(q*(1-i/4)+e*(i/4)+A3(0,0,.012),[.06,.045,.030],f'{b}.{sd}','feather',k=.02)
    s.box([0,.76,.185],[.100,.34,.012],'skirtF','cloth',R=rot(-3,0,0),tx=-.3,rnd=.01,k=.006,wave=.02,wf=34).box([0,.76,.198],[.012,.33,.008],'skirtF','gold',R=rot(-3,0,0),rnd=.004,k=.003).box([0,.74,-.185],[.15,.36,.012],'skirtB','cloth',R=rot(5,0,0),tx=-.3,rnd=.01,k=.006,wave=.03,wf=26)
    return s,J,p,o,dict(lo=(-1.55,-.02,-.50),hi=(1.55,2.95,.36),soft=SOFT)
