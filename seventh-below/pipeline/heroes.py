import numpy as np
from sdf import *
from rig import joints, BONES, PARENT
CAPE=['cape1','cape2','cape3']; SK=['skirtF','skirtB']
def rig(J,cape=True,skirt=True,capeY=0.,capeZ=-.16):
    J=dict(J);o=list(BONES);p=dict(PARENT)
    if cape:
        y=J['upperarm.l'][1]+capeY; ln=y-.12
        for i,b in enumerate(CAPE): J[b]=np.array([0,y-ln*i/3.,capeZ-.02*i]); p[b]='chest' if i==0 else CAPE[i-1]; o.append(b)
    if skirt:
        h=J['hips'][1]; J['skirtF']=np.array([0,h-.02,.13]);J['skirtB']=np.array([0,h-.02,-.13])
        for b in SK: p[b]='hips';o.append(b)
    return J,p,o
def hand(s,J,sd,m,mat,r=.026,claw=None,grip=True,scale=1.,k=.012):
    """mitten-proof fist curled round a haft (slot runs along z in T-pose)"""
    h=J[f'hand.{sd}'];b=f'hand.{sd}';q=scale
    s.ell(h+np.array([m*.055*q,-.004,0]),[.055*q,.024*q,.045*q],b,mat,k=.02)
    for i in range(4):
        z=(.034-.0225*i)*q;x0=h+np.array([m*.095*q,.004,z]);x1=x0+np.array([m*.034*q,-.022*q,0]);x2=x1+np.array([-m*.012*q,-.038*q,0]);x3=x2+np.array([-m*.034*q,-.012*q,0])
        s.cap(x0,x1,.0135*q,.0125*q,b,mat,k=k);s.cap(x1,x2,.0125*q,.0115*q,b,mat,k=.004)
        if claw: s.cone(x2,x2+np.array([-m*.02*q,-.065*q,0]),.011*q,b,claw,k=.003)
        else: s.cap(x2,x3,.0115*q,.010*q,b,mat,k=.004)
    t=h+np.array([m*.03*q,-.012,.045*q]);s.cap(t,t+np.array([m*.045*q,-.035*q,.012*q]),.015*q,.012*q,b,mat,k=.01)

def capesheet(s,sy,mat,w0,w1,hem,z0=-.165,lean=6.5,wave=.055,wf=21,tat=9,bones=CAPE,wrap=1.0,seed=1):
    top=sy+.01;L=(top-hem)/np.cos(np.radians(lean));mid=np.array([0,(top+hem)/2,z0-np.sin(np.radians(lean))*L/2]);R=rot(lean,0,0)
    n=len(bones)
    for i,b in enumerate(bones):   # same sheet, windowed along y, so there is no seam
        c=L/2-L*(i+.5)/n; h=L/n/2+.004; w=w0+(w1-w0)*(i+.5)/n
        p=mid+R@np.array([0,c,0])
        s.box(p,[w,h,.011],b,mat,R=R,tx=-(w1-w0)/n/(w*2*h)*1.0,k=.0,wave=wave,wf=wf,wrap=wrap,wg=.0001); s.P[-1][26]=0; s.P[-1][23]=wave*(.35+.65*i/(max(n-1,1)))
    r=np.random.RandomState(seed)
    for x in np.linspace(-w1*.92,w1*.92,tat):
        h=r.uniform(.07,.26); s.cone([x,hem-.03,mid[2]*2-z0-.0],[x+r.uniform(-.02,.02),hem+h,mid[2]*2-z0+h*.11],r.uniform(.022,.05),None,mat,op=1,k=.004)

def cleric():
    J=joints(H=.90,torso=.60,sh=.235,arm=.275,fore=.255,hipw=.115,neck=.115)
    J,p,o=rig(J); s=Sculpt(o); sy=J['upperarm.l'][1]
    s.mat('steel',(.36,.37,.41),.42,1.,detail=(.0016,9,3),edge=(.80,.80,.82),var=.10,color2=(.25,.26,.31))
    s.mat('gold',(.72,.50,.20),.36,1.,detail=(.0014,22,3),edge=(1,.86,.52),color2=(.52,.33,.12))
    s.mat('ivory',(.74,.68,.57),.92,0.,detail=(.006,46,2),dirt=(.42,.33,.27),color2=(.55,.47,.38),var=.16)
    s.mat('red',(.50,.07,.07),.88,0.,detail=(.010,30,2),dirt=(.3,.16,.18),color2=(.30,.03,.05),var=.16)
    s.mat('leather',(.24,.14,.09),.72,0.,detail=(.002,40,0),edge=(.45,.30,.2),color2=(.15,.09,.07))
    s.mat('mail',(.24,.25,.28),.5,.9,detail=(.0035,95,5),edge=(.6,.6,.62))
    s.mat('dark',(.02,.02,.025),.9)
    s.mat('glow',(.2,.15,.05),.6,0.,emis=(1.,.80,.36))
    ch='chest';sp='spine';hp='hips'
    # torso
    s.ell([0,.98,0],[.165,.13,.125],hp,'mail',k=.05).ell([0,1.12,0],[.150,.15,.115],sp,'mail',k=.05)
    s.ell([0,1.335,.012],[.205,.185,.150],ch,'steel',k=.03)                      # breastplate
    s.box([0,1.33,.150],[.012,.13,.03],ch,'steel',R=rot(-6,0,0),k=.05,rnd=.01)      # keel
    s.cyl([0,1.165,.005],.172,.035,ch,'steel',e=.80,taper=-1.2,rnd=.012,k=.01)
    s.tor([0,1.20,.006],.172,.012,ch,'gold',e=.82,k=.004)
    s.tor([0,1.478,.0],.118,.022,ch,'steel',e=.95,k=.012).tor([0,1.503,.0],.112,.010,ch,'gold',e=.95,k=.003)
    s.ell([0,1.46,0],[.11,.06,.10],ch,'mail',k=.02)
    # sun-cross on the breast
    s.cyl([0,1.375,.163],.050,.008,ch,'gold',R=rot(82,0,0),k=.004,rnd=.003)
    for a in range(8):
        d=rot(0,0,a*45)@np.array([0,1.,0]);L=.092 if a%2==0 else .066
        s.cone(np.array([0,1.375,.163])+d*.04,np.array([0,1.375,.158])+d*L,.013,ch,'gold',k=.003)
    s.sph([0,1.375,.172],.020,ch,'glow',k=.002)
    # belt, faulds
    s.tor([0,1.045,.004],.160,.022,hp,'leather',e=.82,k=.006).box([0,1.045,.146],[.040,.032,.016],hp,'gold',rnd=.008,k=.004)
    for i,(y,r) in enumerate(((1.005,.168),(.955,.185),(.905,.202))):
        s.cyl([0,y,0],r,.034,hp,'steel',e=.82,taper=-1.8,rnd=.008,k=.003,shell=.0)
        s.tor([0,y-.032,0],r+.010,.0065,hp,'gold' if i==2 else 'steel',e=.82,k=.002)
    # tabard: front, back, over thighs
    s.box([0,.70,.158],[.095,.27,.012],'skirtF','ivory',R=rot(-3,0,0),tx=-.25,rnd=.010,k=.004)
    s.box([0,.72,.170],[.026,.235,.008],'skirtF','red',R=rot(-3,0,0),rnd=.006,k=.003).box([0,.80,.172],[.062,.024,.008],'skirtF','red',R=rot(-3,0,0),rnd=.006,k=.003)
    s.box([0,.70,-.156],[.120,.27,.012],'skirtB','ivory',R=rot(4,0,0),tx=-.3,rnd=.010,k=.004)
    def side(sd,m):
        A=f'upperarm.{sd}';L=f'lowerarm.{sd}';a=J[A];l=J[L];h=J[f'hand.{sd}']
        # arm
        s.cap(a-np.array([m*.03,0,0]),l,.062,.052,A,'mail',k=.03).cap(l,h,.050,.036,L,'mail',k=.03)
        # layered pauldron
        for i,(dx,r,dy) in enumerate(((.045,.140,.032),(.095,.120,.012),(.140,.102,-.004))):
            s.ell(a+np.array([m*dx,dy,0]),[r*.72,r*.86,r*1.0],A if i else A,'steel',k=.004,cut=0)
            s.tor(a+np.array([m*(dx+.035),dy-.004,0]),r*.86,.0085,A,'gold' if i==0 else 'steel',R=rot(0,0,90),e=1.05,k=.003)
        s.cone(a+np.array([m*.03,.12,0]),a+np.array([m*.075,.235,-.01]),.030,A,'gold',k=.02)
        # arm harness
        s.cyl((a*.38+l*.62),.060,.055,A,'steel',R=rot(0,0,90),rnd=.01,k=.004)
        s.ell(l,[.052,.062,.066],L,'steel',k=.006).cone(l+np.array([0,0,-.04]),l+np.array([m*.01,0,-.125]),.034,L,'steel',k=.012)
        s.cap(l*.75+h*.25,h-np.array([m*.012,0,0]),.063,.050,L,'steel',k=.006)
        s.tor(l*.78+h*.22,.062,.009,L,'gold',R=rot(0,0,90),k=.003).tor(h-np.array([m*.012,0,0]),.052,.011,L,'gold',R=rot(0,0,90),k=.003)
        hand(s,J,sd,m,'steel',scale=1.16)
        # legs
        U=f'upperleg.{sd}';K=f'lowerleg.{sd}';FT=f'foot.{sd}';u=J[U];k_=J[K];f=J[FT];t=J[f'toes.{sd}']
        s.cap(u,k_,.092,.064,U,'mail',k=.03).cap(k_,f,.062,.046,K,'mail',k=.03)
        s.cap(u*.72+k_*.28+np.array([m*.006,0,.010]),u*.12+k_*.88+np.array([0,0,.012]),.092,.074,U,'steel',k=.008)
        s.ell(k_+np.array([0,.005,.030]),[.066,.070,.066],K,'steel',k=.006).cone(k_+np.array([0,.02,.07]),k_+np.array([0,.095,.112]),.030,K,'gold',k=.012)
        s.cap(k_*.84+f*.16+np.array([0,0,.008]),f+np.array([0,.02,.004]),.074,.056,K,'steel',k=.006).box((k_+f)/2+np.array([0,.02,.066]),[.008,.13,.018],K,'steel',rnd=.006,k=.03)
        s.tor(k_*.86+f*.14+np.array([0,0,.008]),.073,.008,K,'gold',k=.003).tor(f+np.array([0,.018,.004]),.058,.009,K,'gold',k=.003)
        for i in range(4): s.ell(f+np.array([0,-.030-.006*i,.015+.042*i]),[.056-.003*i,.045-.005*i,.050],FT,'steel',k=.005)
        s.ell(t+np.array([0,.002,.055]),[.047,.030,.072],f'toes.{sd}','steel',k=.008).box(f+np.array([0,-.066,.03]),[.040,.010,.080],FT,'leather',rnd=.008,k=.02)
    s.lr(side)
    # great helm
    hd=J['head'];H='head';y=hd[1]
    s.cyl([0,y+.105,.012],.112,.135,H,'steel',e=1.12,taper=-.5,rnd=.03,k=.006).ell([0,y+.225,.010],[.106,.060,.120],H,'steel',k=.02)
    s.box([0,y+.10,.128],[.016,.135,.026],H,'gold',R=rot(-4,0,0),rnd=.006,k=.01).box([0,y+.150,.118],[.108,.015,.024],H,'gold',rnd=.006,k=.006)
    for m in (1,-1):
        s.box([m*.051,y+.126,.146],[.033,.0085,.05],H,'dark',R=rot(0,m*16,0),op=1,k=.002,rnd=.002)
        s.box([m*.050,y+.126,.112],[.036,.011,.010],H,'glow',R=rot(0,m*16,0),k=.001)
        for i in range(3): s.box([m*.052,y+.075-.024*i,.150],[.020,.0045,.04],H,'dark',R=rot(0,m*18,0),op=1,k=.001)
    s.tor([0,y-.022,.010],.112,.012,H,'gold',e=1.12,k=.004)
    # broken halo
    c=np.array([0,y+.17,-.115])
    for i in range(11):
        a=-150+i*30
        if i in (3,): continue
        d=rot(0,0,a)@np.array([0,1.,0]);e=rot(0,0,a+15)@np.array([0,1.,0]);g=rot(0,0,a-15)@np.array([0,1.,0])
        s.cap(c+g*.175,c+e*.175,.0115,.0115,H,'gold',k=.004)
        s.cone(c+d*.17,c+d*(.285 if i%2==0 else .235),.0125,H,'gold',k=.006)
    s.cap([0,y+.17,-.09],c+np.array([0,-.0,0]),.02,.014,H,'steel',k=.01).cap(c+np.array([-.17,0,0]),c+np.array([.17,0,0]),.008,.008,H,'gold',k=.004)
    # cape: one wavy sheet cut into three bones
    capesheet(s,sy,'red',.20,.36,.07)
    s.tor([0,sy-.005,-.01],.180,.036,ch,'red',e=.86,k=.03,R=rot(-14,0,0))
    # tatters
    return s,J,p,o,dict(lo=(-.98,-.02,-.36),hi=(.98,2.08,.30),soft={'steel':.008,'gold':.008,'ivory':.05,'red':.06,'mail':.03,'dark':.01,'glow':.006,'leather':.02})

def limbs_plain(s,J,mat,r=1.,legs=True):
    for sd,m in (('l',1),('r',-1)):
        a=J[f'upperarm.{sd}'];l=J[f'lowerarm.{sd}'];h=J[f'hand.{sd}'];s.cap(a,l,.055*r,.045*r,f'upperarm.{sd}',mat,k=.03).cap(l,h,.045*r,.032*r,f'lowerarm.{sd}',mat,k=.03)

def robe(s,J,mat,r0=.155,r1=.175,floor=.035,spread=.02,k=.13,trim=None):
    """floor-length robe split between the leg bones so it strides with the legs"""
    H=J['hips'][1]
    s.cyl([0,H+.02,0],r0,.12,'hips',mat,e=.82,taper=-.6,rnd=.03,k=.06)
    for sd,m in (('l',1),('r',-1)):
        u=J[f'upperleg.{sd}'];kn=J[f'lowerleg.{sd}']
        s.cap(u+np.array([-m*.02,.02,0]),kn+np.array([m*spread*.5,0,.01]),.120,.145,f'upperleg.{sd}',mat,k=k)
        s.cap(kn+np.array([m*spread*.5,0,.01]),[kn[0]+m*spread,floor+.10,.015],.145,r1,f'lowerleg.{sd}',mat,k=k)
        s.cap([kn[0]+m*spread,floor+.10,.015],[kn[0]+m*spread*1.3,floor+.045,.02],r1,r1*1.03,f'lowerleg.{sd}',mat,k=k)
    s.box([0,-.30+floor,0],[1,.30,1],None,mat,op=1,k=.01)

def sleeve(s,J,sd,m,mat,r0=.07,r1=.135,trim=None,drop=.09):
    a=J[f'upperarm.{sd}'];l=J[f'lowerarm.{sd}'];h=J[f'hand.{sd}']
    s.cap(a,l,.082,.074,f'upperarm.{sd}',mat,k=.05)
    e=h+np.array([-m*.02,-drop*.35,0])
    s.cap(l,e,r0,r1,f'lowerarm.{sd}',mat,k=.05,flat=.72)
    s.cap(h+np.array([-m*.05,-drop*.35,0]),h+np.array([m*.25,-drop*.55,0]),r1*.86,r1*1.25,None,mat,op=1,k=.01,flat=.72)
    if trim: s.tor(e+np.array([m*.068,0,0]),r1*.93,.0115,f'lowerarm.{sd}',trim,R=rot(0,0,90),e=.72,k=.004)

def mage():
    J=joints(H=.90,torso=.58,sh=.195,arm=.27,fore=.25,hipw=.10,neck=.12,lean=.02)
    J,p,o=rig(J); s=Sculpt(o); sy=J['upperarm.l'][1]
    s.mat('robe',(.17,.14,.40),.86,0.,detail=(.011,34,2),dirt=(.28,.25,.40),color2=(.09,.07,.24),var=.16)
    s.mat('inner',(.36,.12,.42),.85,0.,detail=(.008,34,2),dirt=(.3,.2,.35),color2=(.2,.05,.26))
    s.mat('gold',(.74,.55,.25),.34,1.,detail=(.0012,26,3),edge=(1,.9,.6),color2=(.55,.36,.14))
    s.mat('skin',(.50,.44,.50),.6,0.,detail=(.002,40,1),color2=(.36,.30,.40))
    s.mat('leather',(.25,.15,.10),.7,0.,detail=(.002,40,0),edge=(.5,.34,.22),color2=(.15,.09,.07))
    s.mat('dark',(.008,.008,.016),1.)
    s.mat('glow',(.05,.1,.2),.5,0.,emis=(.35,.80,1.))
    s.mat('beard',(.70,.70,.78),.85,0.,detail=(.006,60,1),color2=(.45,.45,.56))
    s.mat('crys',(.2,.4,.6),.2,0.,emis=(.25,.62,1.))
    ch='chest';sp='spine';hp='hips'
    robe(s,J,'robe',r1=.165)
    s.ell([0,1.13,0],[.140,.16,.112],sp,'robe',k=.06).ell([0,1.33,0],[.175,.17,.125],ch,'robe',k=.06)
    # front stole and sash
    s.box([0,.60,.196],[.062,.44,.012],'skirtF','inner',R=rot(-3.5,0,0),tx=-.35,rnd=.008,k=.006,wave=.006,wf=60)
    for m in (1,-1): s.box([m*.060,.60,.202],[.0065,.44,.012],'skirtF','gold',R=rot(-3.5,0,m*1.6),rnd=.004,k=.003)
    for i,y in enumerate((.26,.42,.58,.74)): s.cyl([0,y,.232-.062*(y)],.024,.007,'skirtF','gold',R=rot(86,0,0),rnd=.003,k=.002).cyl([0,y,.238-.062*(y)],.011,.007,'skirtF','glow',R=rot(86,0,0),k=.001)
    s.tor([0,1.045,.004],.142,.030,hp,'leather',e=.84,k=.008).tor([0,1.045,.004],.150,.010,hp,'gold',e=.84,k=.003).cyl([0,1.045,.136],.036,.014,hp,'gold',R=rot(90,0,0),rnd=.006,k=.004).sph([0,1.045,.150],.018,hp,'crys',k=.002)
    # satchel, book and vials
    s.box([.165,.965,.03],[.030,.075,.062],hp,'leather',R=rot(0,14,-6),rnd=.010,k=.006).box([.196,.965,.034],[.006,.062,.050],hp,'gold',R=rot(0,14,-6),rnd=.003,k=.003).sph([.203,.965,.036],.016,hp,'crys',k=.002)
    for i in range(3): s.cap([-.155,1.0,.075-.052*i],[-.160,.94,.075-.052*i],.014,.018,hp,'crys',k=.003).cyl([-.155,1.012,.075-.052*i],.010,.010,hp,'gold',k=.002)
    # layered mantle with points
    s.cyl([0,sy-.012,-.005],.205,.060,ch,'robe',e=.78,taper=-6.5,rnd=.02,k=.05)
    for sd,m in (('l',1),('r',-1)):
        a=J[f'upperarm.{sd}'];A=f'upperarm.{sd}'
        s.ell(a+np.array([m*.045,.022,0]),[.115,.070,.125],A,'robe',R=rot(0,0,-m*16),k=.05)
        s.tor(a+np.array([m*.085,.000,0]),.100,.0105,A,'gold',R=rot(0,0,90-m*18),e=1.05,k=.004)
        s.cone(a+np.array([m*.07,.055,0]),a+np.array([m*.185,.150,-.015]),.034,A,'gold',k=.02,r1=.004)
        s.sph(a+np.array([m*.075,.075,.055]),.017,A,'crys',k=.003)
        sleeve(s,J,sd,m,'robe',trim='gold')
        hand(s,J,sd,m,'skin',scale=1.05); h=J[f'hand.{sd}']; s.cap(J[f'lowerarm.{sd}']*.4+h*.6,h,.030,.026,f'lowerarm.{sd}','skin',k=.02)
        s.tor(h+np.array([m*.004,0,0]),.031,.007,f'hand.{sd}','gold',R=rot(0,0,90),k=.002)
        f=J[f'foot.{sd}'];s.ell(f+np.array([0,-.045,.085]),[.05,.036,.105],f'foot.{sd}','leather',k=.02)
    s.tor([0,sy+.028,.012],.118,.017,ch,'gold',e=.92,k=.006,R=rot(8,0,0)).cyl([0,sy-.05,.140],.034,.010,ch,'gold',R=rot(74,0,0),rnd=.004,k=.004).sph([0,sy-.05,.150],.021,ch,'crys',k=.002)
    # hood
    hd=J['head'];H='head';y=hd[1]
    s.ell([0,y+.105,-.010],[.135,.168,.150],H,'robe',k=.03).cone([0,y+.20,-.06],[0,y+.285,-.235],.090,H,'robe',k=.06,r1=.012)
    s.ell([0,y+.00,.0],[.145,.085,.130],H,'robe',k=.05)
    s.ell([0,y+.085,.125],[.092,.128,.115],None,'dark',op=1,k=.018)
    s.tor([0,y+.090,.094],.104,.0095,H,'gold',R=rot(76,0,0),e=1.36,k=.004)
    s.ell([0,y+.075,.020],[.080,.100,.075],H,'dark',k=.002)
    s.cap([0,y+.075,.088],[0,y+.045,.104],.012,.016,H,'skin',k=.012)
    for m in (1,-1): s.ell([m*.034,y+.093,.092],[.0155,.0095,.010],H,'glow',R=rot(0,0,m*12),k=.001)
    s.cap([0,y+.022,.090],[0,y-.13,.150],.044,.012,H,'beard',k=.02)
    for m in (1,-1): s.cap([m*.022,y+.030,.096],[m*.055,y-.06,.135],.022,.007,H,'beard',k=.02)
    capesheet(s,sy-.02,'robe',.17,.30,.10,z0=-.135,lean=8,wave=.026,tat=7,seed=4)
    return s,J,p,o,dict(lo=(-.92,-.02,-.42),hi=(.92,1.98,.34),soft={'robe':.05,'inner':.05,'gold':.012,'crys':.008,'skin':.03,'dark':.02,'beard':.05,'leather':.02})
