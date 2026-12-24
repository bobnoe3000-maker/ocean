"""make.py chars|items|props [names]  -> ../public/assets"""
import sys,os,subprocess,time
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/assets')
C=dict(cleric=(6500,1024,.0075),mage=(6000,1024,.0075),husk=(3000,512,.008),skel=(4200,512,.007),imp=(3400,512,.0075),hexer=(3200,512,.0085),brute=(3600,512,.011),hound=(3000,512,.0085),wraith=(3200,512,.0085),ferryman=(5500,1024,.0085),glutton=(6000,1024,.012),hoarder=(6000,1024,.011),queen=(6000,1024,.0085),butcher=(7500,1024,.0115),oathless=(6500,1024,.0095),lucent=(8000,1024,.0095))
I=dict(mace1=(700,256),mace2=(900,256),mace3=(1100,256),shield1=(700,256),shield2=(700,256),shield3=(1000,256),staff1=(800,256),staff2=(900,256),staff3=(1300,256),bonesword=(350,128),cleaver=(400,256),scythe=(1000,256),greataxe=(1000,256),greatsword=(700,256),focus1=(500,128),focus2=(500,256),focus3=(900,256),lance=(800,256),meathook=(900,256))
P=dict(pillar=(900,512,.03),pillarB=(900,256,.022),rockA=(260,256,.03),rockB=(300,256,.03),spire=(500,256,.025),skullpile=(1100,256,.014),brazier=(900,256,.013),gate=(3200,512,.036),statue=(900,256,.02),tomb=(500,256,.02),ribcage=(1100,256,.03),crystal=(500,256,.02),goldpile=(1100,256,.016),deadtree=(900,256,.022),impaler=(700,256,.02),candles=(500,128,.01),fleshpod=(700,256,.02),chest=(700,256,.011),obelisk=(400,256,.022),rubble=(400,128,.018),ruinwall=(900,256,.028))
def one(kind,n):
    from build import export,export_static
    if kind=='chars':
        import heroes,monsters; from rig import SLOT
        s,J,p,o,x=getattr(heroes if hasattr(heroes,n) and n in('cleric','mage') else monsters,n)(); t,sz,st=C[n]
        export(s,J,p,o,f'{OUT}/{n}.glb',x['lo'],x['hi'],t,sz,st,x['soft'],{f'handslot.{k}':SLOT[k] for k in 'lr'},{'leg':float(J['upperleg.l'][1]) if 'upperleg.l' in J else 1.})
    elif kind=='items':
        import items; q=[]
        for k in n.split(','): s,x=getattr(items,k)(); q.append((k,s,x['lo'],x['hi'],*I[k],.0075))
        export_static(q,f'{OUT}/w_{n.split(",")[0]}.glb')
    else:
        import items; q=[]
        for k in n.split(','):
            s,x=dict(pillarB=lambda:items.pillar(True),rockA=lambda:items.rock(3,.9,.8,.8),rockB=lambda:items.rock(9,.6,1.3,.6)).get(k,getattr(items,k,None))(); t,sz,st=P[k]; q.append((k,s,x['lo'],x['hi'],t,sz,st))
        export_static(q,f'{OUT}/p_{n.split(",")[0]}.glb')
if __name__=='__main__':
    if len(sys.argv)==4 and sys.argv[1]=='-1': one(*sys.argv[2].split(':'),) if False else one(sys.argv[2],sys.argv[3])
    else:
        jobs=[]
        for a in sys.argv[1:]:
            k,_,n=a.partition(':')
            if k=='chars': jobs+=[(k,x) for x in (n.split(',') if n else C)]
            if k=='items': jobs+=[(k,x) for x in (['mace1,mace2,mace3,shield1,shield2,shield3','staff1,staff2,staff3,focus1,focus2,focus3','bonesword,cleaver,scythe,greataxe,greatsword,lance,meathook'] if not n else [n])]
            if k=='props': jobs+=[(k,x) for x in (['pillar,pillarB,rockA,rockB,spire,rubble','gate,statue,tomb,ruinwall,obelisk','skullpile,ribcage,brazier,candles,chest,impaler','crystal,goldpile,deadtree,fleshpod'] if not n else [n])]
        run=[]
        while jobs or run:
            while jobs and len(run)<4: k,n=jobs.pop(0); run.append(subprocess.Popen([sys.executable,__file__,'-1',k,n],env={**os.environ,'NUMBA_NUM_THREADS':'1'}))
            time.sleep(.05); run=[r for r in run if r.poll() is None]
