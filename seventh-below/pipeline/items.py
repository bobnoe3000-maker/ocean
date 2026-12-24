"""Weapons, shields and dungeon props. Weapons: y runs up the haft from the grip, shields face +z."""
import numpy as np
from sdf import *
from monsters import pal, skull, A3
def W():
    s=Sculpt(['w']); pal(s,wood=dict(color=(.27,.17,.10),rough=.8,detail=(.004,40,1),edge=(.48,.33,.2),color2=(.16,.09,.06)),steel=dict(color=(.42,.43,.47),rough=.36,metal=1.,detail=(.0016,14,3),edge=(.88,.88,.9),color2=(.28,.29,.33)),leather=dict(color=(.24,.13,.08),rough=.75,detail=(.003,50,0)),red=dict(color=(.50,.06,.07),rough=.85,detail=(.004,40,2)),
      holy=dict(color=(1,.8,.4),emis=(1.,.80,.36)),arc=dict(color=(.2,.5,.8),rough=.15,emis=(.28,.68,1.)),ice=dict(color=(.55,.8,.95),rough=.12,detail=(.003,20,0),emis=(.16,.46,.66)),teal=dict(color=(.05,.3,.25),emis=(.3,1.,.82)),emb=dict(color=(.5,.15,.02),emis=(1.,.46,.07)),stone=dict(color=(.40,.39,.41),rough=.9,detail=(.010,9,0),color2=(.27,.26,.30),edge=(.60,.59,.60),dirt=(.3,.28,.32)),gem=dict(color=(.6,.05,.15),rough=.1,emis=(.5,.02,.10)))
    return s
def haft(s,a,b,r=.016,m='wood',wrap=(-.10,.12)):
    s.cap([0,a,0],[0,b,0],r,r,'w',m,k=.004)
    if wrap:
        for i in range(8): y=wrap[0]+(wrap[1]-wrap[0])*i/7; s.tor([0,y,0],r+.001,.006,'w','leather',R=rot(8,0,6),k=.004)
def mace1():
    s=W();haft(s,-.16,.52);s.sph([0,-.17,0],.026,'w','iron',k=.006).cyl([0,.53,0],.045,.075,'w','iron',rnd=.01,k=.01)
    for i in range(6): R=rot(0,i*60,0); s.box(A3(0,.535,0)+R@A3(.062,0,0),[.034,.070,.007],'w','iron',R=R,tx=.0,rnd=.004,k=.006).cone(A3(0,.54,0)+R@A3(.08,0,0),A3(0,.55,0)+R@A3(.125,.0,0),.022,'w','iron',k=.01)
    s.cone([0,.60,0],[0,.70,0],.024,'w','iron',k=.01);return s,dict(lo=(-.15,-.22,-.15),hi=(.15,.73,.15))
def mace2():
    s=W();haft(s,-.20,.52,m='steel');s.sph([0,-.21,0],.028,'w','gold',k=.006).tor([0,.42,0],.026,.010,'w','gold',k=.004).sph([0,.58,0],.058,'w','holy',k=.004).tor([0,.58,0],.085,.012,'w','gold',R=rot(90,0,0),k=.004).tor([0,.58,0],.085,.012,'w','gold',R=rot(90,90,0),k=.004)
    for i in range(8): d=rot(0,0,i*45)@A3(0,1,0); s.cone(A3(0,.58,0)+d*.085,A3(0,.58,0)+d*(.185 if i%2==0 else .145),.022,'w','gold',k=.006)
    for z in (1,-1): s.cone([0,.58,z*.085],[0,.58,z*.15],.022,'w','gold',k=.006)
    return s,dict(lo=(-.21,-.26,-.18),hi=(.21,.79,.18))
def mace3():
    s=W();haft(s,-.24,.52,r=.018,m='gold');s.cone([0,-.23,0],[0,-.31,0],.028,'w','gold',k=.006)
    s.box([0,.60,0],[.150,.075,.070],'w','steel',rnd=.014,k=.01).box([0,.60,0],[.155,.018,.075],'w','gold',rnd=.006,k=.004)
    for m in (1,-1):
        s.box([m*.158,.60,0],[.016,.092,.085],'w','gold',rnd=.008,k=.005).cyl([m*.12,.60,.0],.045,.078,'w','holy',R=rot(90,0,0),rnd=.004,k=.002)
        s.curve([[m*.03,.68,0],[m*.10,.77,0],[m*.08,.86,0],[m*.155,.95,0]],.020,.004,'w','gold',n=7,k=.004)
        for i in range(3): s.add(BOX,A3(m*(.07+.04*i),.50-.04*i,0),rot(0,0,m*(125+12*i)),[.020,.075,.006,-3,0],'w','gold',k=.004,rnd=.004)
    s.sph([0,.60,.075],.036,'w','holy',k=.003).sph([0,.60,-.075],.036,'w','holy',k=.003).cone([0,.67,0],[0,.90,0],.024,'w','holy',k=.006);return s,dict(lo=(-.24,-.34,-.13),hi=(.24,.99,.13))
def shieldbase(s,m,rim,w=.24,h=.33,t=.018,curve=.9):
    s.box([0,.03,0],[w,h*.62,t],'w',m,rnd=.012,k=.05,wrap=-curve).cone([0,-.10,0],[0,-h-.10,.0],w*.93,'w',m,k=.06) if False else None
    for y0,y1,w0,w1 in ((.26,.05,w,w),(.05,-.20,w,w*.72),(-.20,-.42,w*.72,.03)):
        c=(y0+y1)/2;hh=(y0-y1)/2;wm=(w0+w1)/2; s.box([0,c,0],[wm,hh+.006,t],'w',m,tx=(w0-w1)/(2*hh)/wm*1.0,rnd=.010,k=.006,wrap=-curve)
        for q in (1,-1): s.cap([q*w0,y0,-curve*w0*w0],[q*w1,y1,-curve*w1*w1],.015,.015,'w',rim,k=.004)
    for q in (1,-1): s.cap([0,.30,0],[q*w,.26,-curve*w*w],.015,.015,'w',rim,k=.004)
def shield1():
    s=W();s.cyl([0,0,-.01],.255,.018,'w','wood',R=rot(90,0,0),rnd=.008,k=.004)
    for i in range(6): s.box([-.20+.08*i,0,.012],[.003,.24,.01],None,'dark',op=1,k=.003)
    s.tor([0,0,0],.255,.018,'w','iron',R=rot(90,0,0),k=.004).ell([0,0,.02],[.075,.075,.055],'w','iron',k=.006).box([0,0,.012],[.24,.018,.008],'w','iron',rnd=.004,k=.004).box([0,0,.012],[.018,.24,.008],'w','iron',rnd=.004,k=.004).cone([0,0,.06],[0,0,.13],.022,'w','iron',k=.01)
    for i in range(12): a=np.radians(i*30); s.sph([.255*np.cos(a),.255*np.sin(a),.014],.011,'w','iron',k=.002)
    return s,dict(lo=(-.30,-.30,-.06),hi=(.30,.30,.16))
def shield2():
    s=W();shieldbase(s,'steel','gold');s.box([0,-.04,.022],[.022,.26,.010],'w','red',rnd=.004,k=.003).box([0,.08,.018],[.15,.022,.010],'w','red',rnd=.004,k=.003,wrap=-.9).cyl([0,.08,.030],.050,.012,'w','gold',R=rot(90,0,0),rnd=.004,k=.004).sph([0,.08,.045],.024,'w','holy',k=.002);return s,dict(lo=(-.28,-.47,-.12),hi=(.28,.34,.10))
def shield3():
    s=W();shieldbase(s,'gold','steel',w=.27);s.sph([0,.05,.03],.072,'w','holy',k=.006).tor([0,.05,.022],.098,.013,'w','steel',R=rot(90,0,0),k=.004)
    for i in range(16): d=rot(0,0,i*22.5)@A3(0,1,0); L=.235 if i%4==0 else .185 if i%2==0 else .15; s.cone(A3(0,.05,.020)+d*.105,A3(0,.05,.008)+d*L,.016,'w','steel' if i%2 else 'holy',k=.003)
    for q in (1,-1):
        for i in range(4): s.add(BOX,A3(q*(.27+.02*i),.22-.085*i,-.07),rot(0,0,-q*(28+18*i)),[.030,.14,.007,-3.2,0],'w','gold',k=.004,rnd=.005)
    s.cone([0,.29,0],[0,.43,0],.032,'w','gold',k=.01);return s,dict(lo=(-.42,-.48,-.14),hi=(.42,.46,.14))
def staff1():
    s=W();s.curve([[0,-.72,0],[.012,-.3,.01],[-.010,.2,0],[.015,.62,.0],[0,.80,0]],.020,.026,'w','wood',n=14,k=.02)
    for a in (0,1,2): R=rot(0,a*120,0); s.curve([A3(0,.72,0),R@A3(.085,.84,0),R@A3(.095,.98,0),R@A3(.030,1.08,0)],.018,.006,'w','wood',n=8,k=.012)
    s.ell([0,.93,0],[.045,.072,.045],'w','arc',k=.002)
    for i in range(6): s.tor([0,-.06+.03*i,0],.021,.006,'w','leather',R=rot(6,0,5),k=.004)
    return s,dict(lo=(-.15,-.76,-.15),hi=(.15,1.13,.15))
def staff2():
    s=W();haft(s,-.74,.76,r=.015,m='steel',wrap=(-.08,.12));s.cone([0,-.72,0],[0,-.86,0],.024,'w','gold',k=.004)
    for y in (-.35,.30,.60,.74): s.tor([0,y,0],.018,.009,'w','gold',k=.004)
    s.curve([[.0,.76,0],[.13,.83,0],[.155,.98,0],[.05,1.13,0]],.024,.004,'w','gold',n=10,k=.006).curve([[.0,.76,0],[-.13,.83,0],[-.155,.98,0],[-.05,1.13,0]],.024,.004,'w','gold',n=10,k=.006)
    s.sph([0,.96,0],.062,'w','arc',k=.002).tor([0,.96,0],.082,.006,'w','gold',R=rot(24,0,18),k=.002)
    for q in (1,-1): s.cone([q*.14,.92,0],[q*.225,.96,0],.018,'w','gold',k=.006)
    return s,dict(lo=(-.24,-.88,-.11),hi=(.24,1.17,.11))
def staff3():
    s=W();haft(s,-.78,.72,r=.017,m='gold',wrap=(-.08,.12));s.cone([0,-.76,0],[0,-.92,0],.026,'w','arc',k=.004)
    for i in range(16): y=-.60+.085*i; s.sph(A3(0,y,0)+rot(0,i*50,0)@A3(.019,0,0),.008,'w','arc',k=.002)
    c=A3(0,1.0,0); s.sph(c,.070,'w','arc',k=.002)
    for R,r in ((rot(80,0,0),.135),(rot(35,40,0),.165),(rot(60,-50,30),.195)): s.tor(c,r,.0075,'w','gold',R=R,k=.002).sph(c+R@A3(r,0,0),.018,'w','arc',k=.002)
    for a in range(4): R=rot(0,a*90,0); s.curve([A3(0,.70,0),R@A3(.09,.78,0),R@A3(.12,.90,0),R@A3(.10,.99,0)],.016,.004,'w','gold',n=7,k=.006)
    s.cone([0,1.06,0],[0,1.30,0],.022,'w','gold',k=.006);return s,dict(lo=(-.24,-.95,-.24),hi=(.24,1.33,.24))
def bonesword():
    s=W();haft(s,-.10,.08,r=.014,m='bone',wrap=(-.07,.07));s.box([0,.09,0],[.085,.014,.018],'w','iron',rnd=.006,k=.006).box([0,.42,0],[.036,.33,.0065],'w','iron',tx=-.35,rnd=.004,k=.01).cone([0,.74,0],[0,.86,0],.024,'w','iron',k=.02)
    for i,(x,y) in enumerate(((.036,.28),(-.034,.40),(.032,.55),(-.028,.65))): s.sph([x*1.15,y,0],.016,None,'dark',op=1,k=.006)
    return s,dict(lo=(-.12,-.14,-.05),hi=(.12,.90,.05))
def cleaver():
    s=W();haft(s,-.30,.36,r=.030,m='wood',wrap=(-.24,.2));s.box([.10,.72,0],[.20,.36,.016],'w','iron',tx=.25,rnd=.006,k=.02).cap([.29,.38,0],[.35,1.06,0],.012,.012,'w','steel',k=.01).sph([.02,.98,0],.045,None,'dark',op=1,k=.004).cone([-.06,1.02,0],[-.17,1.16,0],.040,'w','iron',k=.03)
    for y in (.44,.58): s.cyl([0,y,0],.020,.032,'w','steel',R=rot(90,0,0),k=.002)
    return s,dict(lo=(-.20,-.36,-.07),hi=(.40,1.20,.07))
def scythe():
    s=W();s.curve([[0,-1.0,0],[.02,-.3,0],[-.02,.4,0],[.0,1.15,0]],.022,.024,'w','wood',n=14,k=.02)
    s.curve([[0,1.12,0],[.24,1.22,0],[.52,1.12,0],[.74,.86,0]],.060,.008,'w','iron',n=14,k=.012,flat=.22).curve([[.04,1.10,0],[.26,1.17,0],[.51,1.07,0],[.72,.85,0]],.018,.006,'w','teal',n=12,k=.004,flat=.4)
    skull(s,1.05,.0,'bone','dark','teal',None,q=.62,bone='w',jaw=0);s.tor([0,.78,0],.030,.012,'w','iron',k=.004).box([0,-1.02,0],[.075,.20,.014],'w','wood',rnd=.01,k=.03);return s,dict(lo=(-.13,-1.26,-.12),hi=(.80,1.34,.14))
def greataxe():
    s=W();haft(s,-.70,.92,r=.026,m='wood',wrap=(-.35,.25))
    for q in (1,-1): s.cyl([q*.17,.74,0],.27,.020,'w','iron',R=rot(90,0,0),rnd=.006,k=.03).cyl([q*.02,1.12,0],.26,.06,None,'dark',R=rot(90,0,0),op=1,k=.01).cyl([q*.02,.36,0],.26,.06,None,'dark',R=rot(90,0,0),op=1,k=.01)
    for q in (1,-1): s.curve([[q*.33,.56,0],[q*.445,.74,0],[q*.33,.93,0]],.012,.012,'w','emb',n=8,k=.004,flat=.5)
    s.cap([0,.52,0],[0,.98,0],.044,.044,'w','iron',k=.01).cone([0,.96,0],[0,1.20,0],.036,'w','iron',k=.01);skull(s,.70,.03,'bone','dark','emb',None,q=.70,bone='w',jaw=0);return s,dict(lo=(-.48,-.76,-.09),hi=(.48,1.24,.14))
def greatsword():
    s=W();haft(s,-.26,.10,r=.018,m='steel',wrap=(-.20,.07));s.sph([0,-.29,0],.034,'w','ice',k=.004)
    for q in (1,-1): s.curve([[0,.12,0],[q*.11,.14,0],[q*.20,.10,0],[q*.24,.19,0]],.022,.006,'w','steel',n=7,k=.006)
    s.box([0,.72,0],[.058,.58,.011],'w','steel',tx=-.35,rnd=.004,k=.01).box([0,.66,0],[.012,.50,.016],'w','ice',rnd=.004,k=.004).cone([0,1.26,0],[0,1.46,0],.040,'w','steel',k=.03)
    for i in range(6): y=.28+.16*i; q=1 if i%2 else -1; s.cone([q*.045,y,0],[q*.115,y+.10,0],.020,'w','ice',k=.004)
    return s,dict(lo=(-.27,-.34,-.06),hi=(.27,1.50,.06))
def lance():
    s=W();haft(s,-.85,1.0,r=.018,m='gold',wrap=(-.12,.14));s.cone([0,-.83,0],[0,-1.0,0],.026,'w','gold',k=.006).box([0,1.26,0],[.050,.26,.010],'w','holy',tx=-1.6,rnd=.004,k=.01).cone([0,1.42,0],[0,1.66,0],.034,'w','holy',k=.02)
    for q in (1,-1):
        s.curve([[0,1.0,0],[q*.13,1.05,0],[q*.17,1.20,0],[q*.12,1.36,0]],.022,.004,'w','gold',n=9,k=.006)
        for i in range(3): s.add(BOX,A3(q*(.05+.02*i),.94-.06*i,0),rot(0,0,-q*(62+20*i)),[.022,.10,.006,-3,0],'w','steel',k=.004,rnd=.004)
    return s,dict(lo=(-.22,-1.04,-.05),hi=(.22,1.70,.05))
def meathook():
    s=W();haft(s,-.34,.70,r=.032,m='bone',wrap=(-.28,.1));s.ell([0,.88,0],[.15,.26,.14],'w','wood',k=.05)
    r=np.random.RandomState(4)
    for i in range(26): a=r.uniform(0,6.28);y=r.uniform(.70,1.08);q=.145*np.sqrt(max(1-((y-.88)/.27)**2,.1)); d=A3(np.cos(a),.15,np.sin(a)); s.cone(A3(0,y,0)+d*q,A3(0,y,0)+d*(q+.10),.020,'w','iron',k=.004)
    s.tor([0,.70,0],.080,.018,'w','iron',k=.004);return s,dict(lo=(-.28,-.38,-.28),hi=(.28,1.20,.28))

# ------------------------------------------------------------ props (metres, y up, base at 0)
def Pr():
    s=W(); s.bones=['w']; return s
def pillar(broken=False):
    s=Pr();s.box([0,.14,0],[.52,.14,.52],'w','stone',rnd=.05,k=.02).box([0,.34,0],[.43,.09,.43],'w','stone',rnd=.04,k=.02)
    H=1.35 if broken else 3.5
    s.cyl([0,.4+H/2,0],.33,H/2,'w','stone',taper=0 if broken else -.03,rnd=.02,k=.02)
    for i in range(12): a=np.radians(i*30); s.cap([.345*np.cos(a),.45,.345*np.sin(a)],[.335*np.cos(a),.4+H,.335*np.sin(a)],.040,.038,None,'stone',op=1,k=.02)
    s.tor([0,.50,0],.34,.055,'w','stone',k=.02)
    if broken:
        r=np.random.RandomState(1)
        for i in range(7): s.box([r.uniform(-.3,.3),1.75+r.uniform(-.12,.25),r.uniform(-.3,.3)],[.22,.26,.22],None,'stone',R=rot(*r.uniform(-50,50,3)),op=1,k=.02)
        s.box([.62,.16,.32],[.24,.15,.20],'w','stone',R=rot(12,30,18),rnd=.03,k=.01).box([-.55,.10,.50],[.15,.10,.17],'w','stone',R=rot(-8,50,8),rnd=.03,k=.01)
    else:
        s.tor([0,3.72,0],.31,.055,'w','stone',k=.02).box([0,3.98,0],[.44,.10,.44],'w','stone',rnd=.03,k=.03).box([0,4.16,0],[.54,.09,.54],'w','stone',rnd=.03,k=.02)
        for a in range(4): R=rot(0,a*90,0); s.ell(R@A3(0,3.86,.42),[.11,.13,.08],'w','stone',k=.03)
    return s,dict(lo=(-.95,-.02,-.75),hi=(.95,2.2 if broken else 4.3,.8))
def rock(seed,sx,sy,sz,n=9):
    s=Pr();r=np.random.RandomState(seed)
    for i in range(n): p=r.uniform(-1,1,3)*A3(sx,sy*.5,sz)*.55;p[1]=abs(p[1])+sy*.12; s.box(p,A3(sx,sy,sz)*r.uniform(.28,.55,3),'w','stone',R=rot(*r.uniform(-40,40,3)),rnd=.05,k=.06)
    return s,dict(lo=(-sx*1.5,-.05,-sz*1.5),hi=(sx*1.5,sy*1.6,sz*1.5))
def spire(seed=3):
    s=Pr();r=np.random.RandomState(seed)
    for i in range(6): a=i*1.05;q=.30 if i else 0; s.curve([[q*np.cos(a),-.05,q*np.sin(a)],[q*1.1*np.cos(a),.8,q*1.1*np.sin(a)],[q*1.4*np.cos(a)+.1,(2.8 if i==0 else r.uniform(.8,1.8)),q*1.4*np.sin(a)]],.30 if i==0 else .17,.02,'w','stone',n=8,ridges=.08,k=.08)
    return s,dict(lo=(-.75,-.03,-.75),hi=(.8,2.95,.75))
def skullpile():
    s=Pr();r=np.random.RandomState(2);s.ell([0,.02,0],[.55,.20,.50],'w','bone',k=.05)
    P=[(0,.42,0),(.24,.25,.12),(-.22,.27,.16),(.05,.24,.32),(-.10,.25,-.26),(.30,.18,-.22),(-.42,.10,-.08),(.42,.08,.34),(-.30,.08,.40),(.52,.08,.0)]
    for i,(x,y,z) in enumerate(P):
        R=rot(r.uniform(-25,15),r.uniform(-180,180) if i else 10,r.uniform(-25,25));q=1.15; o=A3(x,y,z)
        s.ell(o+R@A3(0,.03,0),[.105*q,.105*q,.125*q],'w','bone',R=R,k=.012).ell(o+R@A3(0,-.05,.075),[.065*q,.055*q,.065*q],'w','bone',R=R,k=.02)
        for m in (1,-1): s.sph(o+R@A3(m*.042,.0,.125),.030,None,'dark',op=1,k=.008)
    for i in range(12): a=r.uniform(0,6.28);q=r.uniform(.35,.7);d=r.uniform(0,6.28); c=A3(q*np.cos(a),.05,q*np.sin(a));e=A3(np.cos(d),r.uniform(-.1,.15),np.sin(d))*.16; s.cap(c-e,c+e,.022,.022,'w','bone',k=.004).sph(c-e,.036,'w','bone',k=.014).sph(c+e,.036,'w','bone',k=.014)
    return s,dict(lo=(-.95,-.02,-.95),hi=(.95,.70,.95))
def brazier():
    s=Pr()
    for i in range(3): R=rot(0,i*120+20,0); s.curve([R@A3(.36,0,0),R@A3(.16,.35,0),R@A3(.14,.72,0),R@A3(.34,1.02,0)],.030,.024,'w','iron',n=8,k=.01).cone(R@A3(.34,1.0,0),R@A3(.42,1.22,0),.026,'w','iron',k=.01)
    s.ell([0,1.02,0],[.36,.22,.36],'w','iron',k=.006).ell([0,1.13,0],[.32,.17,.32],None,'iron',op=1,k=.006).box([0,1.35,0],[.6,.22,.6],None,'iron',op=1,k=.004).tor([0,1.13,0],.335,.028,'w','iron',k=.006).tor([0,.45,0],.15,.022,'w','iron',k=.006)
    r=np.random.RandomState(1)
    for i in range(16): a=r.uniform(0,6.28);q=r.uniform(0,.24); s.box([q*np.cos(a),1.08+r.uniform(0,.06),q*np.sin(a)],[.055,.045,.05],'w','emb',R=rot(*r.uniform(-60,60,3)),rnd=.012,k=.004)
    return s,dict(lo=(-.5,-.02,-.5),hi=(.5,1.28,.5))
def gate():
    s=Pr()
    for m in (1,-1):
        for i in range(6): s.box([m*(1.75+.04*(i%2)),.32+.62*i,0],[.40-.02*i,.30,.42-.02*i],'w','stone',R=rot(0,m*3*(i%3-1),0),rnd=.05,k=.012)
        s.box([m*1.75,.10,0],[.56,.14,.56],'w','stone',rnd=.04,k=.02); s.curve([[m*1.9,3.6,.1],[m*2.4,4.2,.15],[m*2.35,5.0,.35],[m*1.9,5.4,.55]],.20,.02,'w','horn',n=12,ridges=.05,k=.02)
        for i in range(4): s.cone([m*(2.05-.02*i),.9+.7*i,.10],[m*(2.45),1.15+.7*i,.22],.07,'w','iron',k=.02)
    for i in range(9): a=np.radians(-80+20*i); s.box([1.72*np.sin(a),2.75+1.55*np.cos(a),0],[.33,.30,.40],'w','stone',R=rot(0,0,-np.degrees(a)),rnd=.05,k=.012)
    skull(s,4.15,.30,'bone','dark','emb','tooth',q=4.2,bone='w',jaw=.10);
    return s,dict(lo=(-2.65,-.02,-.75),hi=(2.65,5.6,1.1))
def statue():
    s=Pr();s.box([0,.25,0],[.52,.25,.52],'w','stone',rnd=.04,k=.02).box([0,.56,0],[.42,.08,.42],'w','stone',rnd=.03,k=.02).cap([0,.8,0],[0,1.7,0],.33,.24,'w','stone',k=.08).ell([0,1.95,0],[.30,.26,.20],'w','stone',k=.08).ell([0,2.36,.0],[.17,.22,.19],'w','stone',k=.05).ell([0,2.33,.15],[.11,.15,.12],None,'dark',op=1,k=.02).ell([0,2.32,.04],[.09,.12,.09],'w','dark',k=.002)
    for m in (1,-1): s.cap([m*.28,2.02,0],[m*.33,1.62,.16],.09,.08,'w','stone',k=.05).cap([m*.33,1.62,.16],[m*.05,1.62,.30],.075,.055,'w','stone',k=.03).sph([m*.045,2.36,.135],.018,'w','emb',k=.001)
    s.box([0,1.15,.34],[.045,.72,.022],'w','iron',rnd=.01,k=.004,tx=-.2).box([0,1.66,.34],[.20,.03,.03],'w','iron',rnd=.01,k=.004)
    for i in range(7): a=np.radians(-60+20*i); s.cap([.30*np.sin(a),.72,.28*np.cos(a)],[.22*np.sin(a),1.6,.22*np.cos(a)],.030,.018,None,'stone',op=1,k=.03)
    return s,dict(lo=(-.6,-.02,-.6),hi=(.6,2.65,.6))
def tomb():
    s=Pr();s.box([0,.32,0],[.52,.32,1.05],'w','stone',rnd=.04,k=.01).box([0,.06,0],[.62,.07,1.15],'w','stone',rnd=.03,k=.02).box([.07,.72,.05],[.56,.085,1.08],'w','stone',R=rot(0,7,2),rnd=.03,k=.004)
    for z in (-.6,0,.6):
        for m in (1,-1): s.box([m*.53,.34,z],[.03,.18,.20],None,'stone',op=1,k=.02)
    s.box([.07,.81,.05],[.045,.02,.62],'w','iron',R=rot(0,7,0),rnd=.008,k=.004).box([.03,.81,-.28],[.26,.02,.045],'w','iron',R=rot(0,7,0),rnd=.008,k=.004);return s,dict(lo=(-.75,-.02,-1.25),hi=(.8,.92,1.25))
def ribcage():
    s=Pr()
    for i in range(6):
        z=-1.5+.6*i;q=1-.10*abs(i-2.2)
        for m in (1,-1): s.curve([[m*.15,.05,z],[m*1.15*q,.35,z+.05],[m*1.30*q,1.35*q,z+.12],[m*.45*q,2.15*q,z+.28]],.13*q,.03,'w','bone',n=10,k=.02)
        s.ell([0,.10,z],[.20,.15,.24],'w','bone',k=.05)
    return s,dict(lo=(-1.5,-.05,-1.85),hi=(1.5,2.3,2.1))
def crystal():
    s=Pr();r=np.random.RandomState(6)
    s.mat('cr',(.62,.70,.80),.12,0.,emis=(.34,.42,.52),detail=(.004,8,0),color2=(.40,.46,.60),edge=(1,1,1))
    for i in range(9):
        a=r.uniform(0,6.28);t=0 if i==0 else r.uniform(.25,.62);L=2.0 if i==0 else r.uniform(.6,1.4);d=A3(np.cos(a)*t,1,np.sin(a)*t);d/=np.linalg.norm(d);w=.20 if i==0 else r.uniform(.08,.15);R=look(d)
        s.box(d*L*.42+A3(np.cos(a)*t*.3,-.05,np.sin(a)*t*.3),[w,L*.5,w],'w','cr',R=R,tx=-.35/L,tz=-.35/L,rnd=.008,k=.01).cone(d*L*.86+A3(np.cos(a)*t*.3,-.05,np.sin(a)*t*.3),d*L*1.14+A3(np.cos(a)*t*.3,-.05,np.sin(a)*t*.3),w*.92,'w','cr',k=.02)
    s.ell([0,.0,0],[.55,.16,.5],'w','stone',k=.05);return s,dict(lo=(-1.0,-.03,-1.0),hi=(1.0,2.35,1.0))
def goldpile():
    s=Pr();r=np.random.RandomState(7);s.ell([0,0,0],[.85,.36,.75],'w','gold',k=.04)
    for i in range(80): a=r.uniform(0,6.28);q=np.sqrt(r.uniform(0,1));x,z=.92*q*np.cos(a),.82*q*np.sin(a);y=.36*np.sqrt(max(1-q*q,0))+.01; s.cyl([x,y,z],.062,.012,'w','gold',R=rot(*r.uniform(-45,45,3)),rnd=.004,k=.002)
    s.cyl([.25,.42,.12],.085,.10,'w','gold',taper=2.2,rnd=.01,k=.004).tor([-.28,.36,.18],.12,.022,'w','gold',R=rot(35,0,20),k=.004).sph([.1,.36,-.25],.055,'w','gem',k=.002).sph([-.1,.38,.05],.045,'w','arc',k=.002).box([-.45,.25,-.2],[.10,.06,.06],'w','gold',R=rot(10,30,20),rnd=.01,k=.003);return s,dict(lo=(-1.05,-.02,-.95),hi=(1.05,.62,.95))
def deadtree():
    s=Pr();s.curve([[0,-.05,0],[.08,.8,.05],[-.05,1.6,0],[.15,2.4,.1]],.24,.09,'w','wood',n=12,k=.05)
    for a,y,L in ((0,1.2,1.1),(1.9,1.5,1.0),(3.6,1.7,1.2),(5.0,2.1,.9),(.9,2.3,.8)):
        d=A3(np.cos(a),0,np.sin(a));p=A3(.02,y,.02);s.curve([p,p+d*L*.5+A3(0,.25,0),p+d*L*.85+A3(.1,.2,0),p+d*L*1.05+A3(0,.65,.1)],.085,.012,'w','wood',n=8,k=.04).curve([p+d*L*.5+A3(0,.25,0),p+d*L*.7+A3(-.1,.6,.2),p+d*L*.6+A3(-.2,.9,.3)],.045,.008,'w','wood',n=5,k=.02)
    for i in range(6): a=i*1.05; s.curve([[.1*np.cos(a),.35,.1*np.sin(a)],[.4*np.cos(a),.10,.4*np.sin(a)],[.8*np.cos(a),-.03,.8*np.sin(a)]],.10,.03,'w','wood',n=5,k=.05)
    return s,dict(lo=(-1.4,-.03,-1.4),hi=(1.5,3.1,1.4))
def impaler():
    s=Pr();r=np.random.RandomState(8)
    for i in range(7): a=i*.9;q=.12+.09*(i%4);x,z=q*2*np.cos(a),q*2*np.sin(a);L=r.uniform(1.2,2.4); s.cap([x,-.05,z],[x*1.35,L,z*1.35],.050,.030,'w','iron',k=.01).cone([x*1.35,L,z*1.35],[x*1.45,L+.32,z*1.45],.055,'w','iron',k=.006)
    skull(s,1.55,.32,'bone','dark','dark',None,q=1.3,bone='w',jaw=0);s.ell([0,0,0],[.55,.14,.55],'w','stone',k=.05);return s,dict(lo=(-1.0,-.03,-1.0),hi=(1.0,2.85,1.0))
def candles():
    s=Pr();r=np.random.RandomState(9);s.mat('wax',(.80,.74,.62),.6,0.,detail=(.004,30,0),color2=(.62,.52,.42))
    for i in range(11): a=r.uniform(0,6.28);q=.36*np.sqrt(r.uniform(0,1));h=r.uniform(.08,.42)*(1.2-q);x,z=q*np.cos(a),q*np.sin(a); s.cyl([x,h/2,z],.045,h/2,'w','wax',rnd=.012,k=.012).ell([x,h+.045,z],[.013,.036,.013],'w','emb',k=.001)
    s.ell([0,.0,0],[.42,.03,.40],'w','wax',k=.02);return s,dict(lo=(-.5,-.02,-.5),hi=(.5,.62,.5))
def fleshpod():
    s=Pr();s.mat('meat',(.42,.12,.13),.32,0.,detail=(.012,12,0),color2=(.30,.22,.10),edge=(.70,.36,.30));s.mat('pus',(.4,.5,.1),.3,0.,emis=(.45,.75,.10))
    s.ell([0,.55,0],[.42,.62,.40],'w','meat',k=.05).sph([.10,.80,.26],.17,'w','pus',k=.03).sph([-.20,.45,.28],.12,'w','pus',k=.03)
    for i in range(8): a=i*.785; s.curve([[.2*np.cos(a),.5,.2*np.sin(a)],[.5*np.cos(a),.18,.5*np.sin(a)],[.95*np.cos(a+.3),-.02,.95*np.sin(a+.3)]],.12,.03,'w','meat',n=6,k=.06)
    s.curve([[0,1.1,0],[.1,1.4,.05],[-.05,1.65,.1]],.12,.02,'w','meat',n=6,k=.06);return s,dict(lo=(-1.05,-.03,-1.05),hi=(1.05,1.75,1.05))
def chest():
    s=Pr();s.box([0,.24,0],[.42,.24,.27],'w','wood',rnd=.02,k=.004).cyl([0,.48,0],.27,.42,'w','wood',R=rot(0,0,90),rnd=.02,k=.004)
    for x in (-.40,-.14,.14,.40): s.box([x,.24,0],[.030,.25,.285],'w','iron',rnd=.008,k=.003).tor([x,.48,0],.272,.022,'w','iron',R=rot(0,0,90),k=.003)
    s.box([0,.485,0],[.435,.022,.29],'w','gold',rnd=.008,k=.003).box([0,.44,.29],[.075,.095,.03],'w','gold',rnd=.012,k=.004).sph([0,.45,.325],.026,'w','holy',k=.002);return s,dict(lo=(-.5,-.02,-.36),hi=(.5,.80,.38))
def obelisk():
    s=Pr();s.box([0,.16,0],[.50,.16,.50],'w','stone',rnd=.04,k=.02).box([0,1.65,0],[.30,1.4,.30],'w','stone',tx=-.20,tz=-.20,rnd=.02,k=.02).cone([0,3.0,0],[0,3.45,0],.28,'w','stone',k=.03)
    for a in range(4):
        R=rot(0,a*90,0)
        for i in range(5): s.box(R@A3(.0,.85+.42*i,.335-.030*i),[.05 if i%2 else .10,.03 if i%2 else .015,.02],'w','emb',R=R@rot(0,0,45*(i%3)),k=.001).box(R@A3(0,.85+.42*i,.335-.030*i),[.014,.12,.02],'w','emb',R=R,k=.001)
    return s,dict(lo=(-.6,-.02,-.6),hi=(.6,3.5,.6))
def rubble():
    s=Pr();r=np.random.RandomState(12)
    for i in range(12): a=r.uniform(0,6.28);q=r.uniform(.05,.75);h=r.uniform(.05,.17); s.box([q*np.cos(a),h*.6,q*np.sin(a)],[h*1.2,h*.8,h],'w','stone',R=rot(*r.uniform(-30,30,3)),rnd=.02,k=.006)
    return s,dict(lo=(-1.05,-.02,-1.05),hi=(1.05,.42,1.05))
def ruinwall():
    s=Pr()
    r=np.random.RandomState(13)
    for row in range(6):
        for c in range(5):
            if row>2+((c*7)%4): continue
            s.box([-1.3+.62*c+.31*(row%2),.26+.50*row,r.uniform(-.03,.03)],[.29,.235,.30],'w','stone',R=rot(r.uniform(-2,2),r.uniform(-3,3),r.uniform(-2,2)),rnd=.035,k=.006)
    return s,dict(lo=(-1.75,-.02,-.42),hi=(1.95,3.2,.42))
# ------------------------------------------------------------ mage foci and icon-only armour
def focus1():
    s=W();skull(s,.02,.0,'bone','dark','arc',None,q=.92,bone='w',jaw=.0);s.tor([0,.135,0],.080,.010,'w','iron',k=.003);return s,dict(lo=(-.13,-.10,-.14),hi=(.13,.17,.15))
def focus2():
    s=W()
    for q in (1,-1): s.box([q*.115,.04,.0],[.115,.155,.012],'w','red',R=rot(0,-q*16,0),rnd=.006,k=.002).box([q*.108,.04,.022],[.100,.140,.014],'w','bone',R=rot(0,-q*16,0),rnd=.006,k=.002).box([q*.215,.185,.03],[.020,.020,.020],'w','gold',rnd=.004,k=.002).box([q*.215,-.105,.03],[.020,.020,.020],'w','gold',rnd=.004,k=.002)
    s.box([0,.04,-.010],[.018,.158,.014],'w','gold',rnd=.004,k=.003).sph([.10,.06,.052],.028,'w','arc',k=.01).sph([-.10,.06,.052],.028,'w','arc',k=.01);return s,dict(lo=(-.26,-.15,-.06),hi=(.26,.23,.11))
def focus3():
    s=W();s.sph([0,.05,0],.085,'w','arc',k=.002)
    for R,r in ((rot(80,0,0),.125),(rot(20,60,0),.150),(rot(60,-50,30),.172)): s.tor([0,.05,0],r,.008,'w','gold',R=R,k=.002).sph(A3(0,.05,0)+R@A3(r,0,0),.020,'w','holy',k=.002)
    return s,dict(lo=(-.21,-.16,-.21),hi=(.21,.26,.21))
T3=[('iron','leather','dark'),('steel','gold','red'),('gold','steel','holy')]
def helm(t):
    a,b,c=T3[t];s=W();s.ell([0,.08,0],[.16,.19,.18],'w',a,k=.02).cyl([0,-.05,0],.158,.10,'w',a,e=1.1,k=.03).box([0,.05,.16],[.12,.016,.08],None,'dark',op=1,k=.004).box([0,-.06,.17],[.014,.09,.07],None,'dark',op=1,k=.004).tor([0,-.145,0],.160,.014,'w',b,e=1.1,k=.004).cap([0,.27,-.02],[0,.09,.185],.016,.014,'w',b,k=.01)
    if t: s.box([0,.05,.13],[.09,.012,.02],'w','holy',k=.002)
    for m in (1,-1):
        if t==0: s.sph([m*.16,.06,.03],.022,'w',b,k=.006)
        if t==1: s.curve([[m*.15,.12,0],[m*.25,.17,.02],[m*.27,.30,.06]],.034,.005,'w','horn',n=8,ridges=.05,k=.006)
        if t==2:
            for i in range(4): s.add(BOX,A3(m*(.18+.03*i),.16+.03*i,-.03),rot(0,0,-m*(20+24*i)),[.028,.13-.012*i,.008,-3,0],'w',b,k=.004,rnd=.004)
    return s
def cuirass(t):
    a,b,c=T3[t];s=W();s.ell([0,.08,0],[.21,.20,.14],'w',a,k=.04).ell([0,-.12,0],[.165,.17,.12],'w',a,k=.06).box([0,.0,.14],[.010,.18,.03],'w',b,rnd=.008,k=.03).tor([0,.245,0],.095,.020,'w',b,e=.9,k=.01).ell([0,.29,0],[.085,.07,.08],None,'dark',op=1,k=.01)
    for m in (1,-1): s.ell([m*.225,.16,0],[.09,.08,.10],'w',a,k=.006).tor([m*.25,.13,0],.085,.011,'w',b,R=rot(0,0,90),k=.004).ell([m*.25,.02,0],[.09,.10,.09],None,'dark',op=1,k=.02)
    for i in range(3): s.cyl([0,-.20-.05*i,0],.165+.012*i,.032,'w',a,e=.78,taper=-1.5,rnd=.006,k=.003)
    s.tor([0,-.165,0],.160,.014,'w',b,e=.78,k=.004)
    if t: s.sph([0,.10,.155],.032,'w','holy' if t==2 else 'gem',k=.003).tor([0,.10,.150],.050,.009,'w',b,R=rot(82,0,0),k=.003)
    return s
def glove(t):
    a,b,c=T3[t];s=W();s.cone([0,-.24,0],[0,-.02,0],.115,'w',a,k=.02,r1=.068).tor([0,-.235,0],.112,.014,'w',b,k=.004).tor([0,-.03,0],.072,.012,'w',b,k=.004).box([0,.06,0],[.070,.075,.036],'w',a,rnd=.03,k=.03)
    for i in range(4): x=-.052+.035*i; s.cap([x,.12,0],[x*1.15,.20-.012*abs(i-1.5),.012],.020,.018,'w',a,k=.006).cap([x*1.15,.20-.012*abs(i-1.5),.012],[x*1.2,.265-.02*abs(i-1.5),.035],.018,.014,'w',a,k=.004).sph([x,.125,.018],.018,'w',b,k=.004)
    s.cap([.065,.03,.01],[.125,.11,.03],.022,.017,'w',a,k=.012)
    if t: s.cyl([0,.05,.036],.030,.010,'w',b,R=rot(90,0,0),rnd=.004,k=.004).sph([0,.05,.048],.018,'w','holy' if t==2 else 'gem',k=.002)
    return s
def boot(t):
    a,b,c=T3[t];s=W();s.cap([0,.22,-.05],[0,-.10,-.04],.088,.068,'w',a,k=.02).ell([0,-.185,.05],[.066,.055,.155],'w',a,k=.04).box([0,-.225,.03],[.066,.014,.155],'w','leather',rnd=.01,k=.006).tor([0,.225,-.05],.092,.016,'w',b,k=.005).cone([0,.19,.03],[0,.34,.075],.042,'w',b,k=.02).tor([0,-.085,-.04],.074,.012,'w',b,k=.004)
    for i in range(3): s.ell([0,-.165-.008*i,.03+.055*i],[.070-.004*i,.052-.006*i,.045],'w',a,k=.004)
    if t==2:
        for i in range(3): s.add(BOX,A3(.09,.06+.03*i,-.10-.02*i),rot(-30-25*i,0,-20),[.008,.10,.026,0,-3],'w',b,k=.004,rnd=.004)
    return s
def ring(t):
    a,b,c=T3[t];s=W();s.tor([0,-.05,0],.150,.026,'w',a,R=rot(90,0,0),k=.004).ell([0,.13,0],[.075,.055,.055],'w',b if t else a,k=.03).ell([0,.17,0],[.055,.060,.050],'w',('gem','arc','holy')[t],k=.003)
    for i in range(4): s.cone([(.05 if i%2 else -.05),.13,(.03 if i<2 else -.03)],[(.045 if i%2 else -.045),.20,(.03 if i<2 else -.03)],.016,'w',b if t else a,k=.006)
    return s
def amulet(t):
    a,b,c=T3[t];s=W();g=b if t==1 else a
    for m in (1,-1): s.curve([[0,-.04,0],[m*.12,.06,0],[m*.17,.20,-.02],[m*.09,.30,-.04],[0,.32,-.05]],.012,.012,'w',g,n=16,ridges=.4,k=.002)
    s.tor([0,-.12,0],.080,.015,'w',g,R=rot(90,0,0),k=.004).sph([0,-.12,0],.052,'w',('teal','gem','holy')[t],k=.003)
    for i in range(4+4*t): d=rot(0,0,i*360/(4+4*t))@A3(0,1,0); s.cone(A3(0,-.12,0)+d*.085,A3(0,-.12,0)+d*(.15 if i%2==0 else .125),.018,'w',g,k=.005)
    return s
def flask():
    s=W();s.sph([0,-.06,0],.15,'w','gem',k=.02).cyl([0,.12,0],.045,.07,'w','steel',rnd=.01,k=.02).tor([0,.06,0],.060,.014,'w','gold',k=.004).cyl([0,.22,0],.036,.04,'w','wood',rnd=.01,k=.004)
    for i in range(4): R=rot(0,45+i*90,0); s.curve([R@A3(0,-.21,.0),R@A3(0,-.10,.155),R@A3(0,.06,.06)],.012,.012,'w','gold',n=8,k=.003)
    return s
